"""Programmatic AT metrics: migration, lookup, and edge-payload writers.

This module is the structural fix for the AT metrics divergence audit
(planning/at_metrics_divergence_audit_2026-05-14.md). It takes the LLM
out of the F1-transcription loop:

  1. ``migrate_csv``  — convert legacy ``f1_*.csv`` files in
     ``kb/annotation_transfer_runs/{run_id}/`` into schema-compliant
     ``at_results.yaml`` (an ``AnnotationTransferResultSet``).
  2. ``load_result_set`` / ``lookup_metrics`` — read the YAML and
     return F1 rows for a (run_id, source_label, target_accession).
  3. ``compute_edge_metrics``  — given (run_ref, source_label,
     edge_target), return a populated
     ``AnnotationTransferEvidence``-ready payload
     (metrics_by_level, best_mapping_rank, supports defaulted from the
     best-rank F1 against a noise floor).

Step 4 will land lookup + compute_edge_metrics; this commit lands
migration.

CSV shape notes (two variants in use across the 7 known runs):

  Shape A — "best per (source, level)":
    columns: source_label, level, best_target, n_cells, coverage,
             purity, f1, median_boot
    files: ``f1_scores_best.csv``, ``f1_scores_aggregated_best.csv``
    one row per (source_label, level), describing the source's
    single best target.

  Shape B — "full matrix":
    columns: source_label, level, target_name, n_cells, coverage,
             purity, f1, mean_boot, median_boot
    files: ``f1_matrix*.csv``
    many rows per (source_label, level), one per observed target.

Both map onto ``AnnotationTransferMetricRow``; Shape A simply yields
fewer rows. The migration preserves every row as-is. CSVs produced
before the 2026-05-25 nomenclature standardisation used the old
column names ``group_purity`` / ``target_purity``; the migration
reader accepts either pair (new names take precedence).
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

from ._models import (
    AnnotationTransferLevelResult,
    AnnotationTransferMetricRow,
    AnnotationTransferResultSet,
)
from .at_runs import ATRunError
from .cell_sets import curated_at_source_sets
from .paths import repo_root

# ─── Taxonomy ancestry lookup (lineage-aware mode) ────────────────────


def ancestor_accession_by_level(
    edge_target: str, taxonomy_id: str
) -> dict[str, str]:
    """For a node's accession, return ``{taxonomy_level: ancestor_accession}``
    walking parent_ids in the taxonomy SQLite DB. The result includes the
    node itself (at its own level) plus every ancestor up to the root.

    Levels below the node's own (e.g. CLUSTER level for an edge to a
    supertype) are absent — clusters are descendants, not ancestors.

    Used by lineage-aware `compute_edge_metrics` to fill `metrics_by_level`
    with F1 of (source, ancestor) at each rank.
    """
    from evidencell.kb_io import connect_readonly
    from evidencell.taxonomy_db import require_taxonomy_db

    # Raises when the DB is missing: an empty result here would fill
    # metrics_by_level with nothing and read as "no ancestors".
    conn = connect_readonly(require_taxonomy_db(taxonomy_id))
    if conn is None:  # removed between the check and the open
        raise RuntimeError(f"Taxonomy DB for {taxonomy_id} became unavailable")
    try:
        out: dict[str, str] = {}
        # The taxonomy DB keys nodes by either `node_id` (CURIE-style)
        # or `short_form` (bare accession). Edge targets in KB graphs
        # use the bare accession (e.g. CS20230722_SUPT_0216), so try
        # short_form first.
        cur = edge_target
        seen: set[str] = set()
        while cur and cur not in seen:
            seen.add(cur)
            row = conn.execute(
                "SELECT short_form, taxonomy_level, parent_id "
                "FROM nodes WHERE short_form = ? OR node_id = ?",
                (cur, cur),
            ).fetchone()
            if not row:
                break
            sf, level, parent = row
            if level:
                out[str(level).upper()] = sf
            if not parent:
                break
            cur = parent
        return out
    finally:
        conn.close()

# ─── Level / rank conventions ─────────────────────────────────────────

_LEVEL_TO_INFIX: dict[str, str] = {
    "CLASS": "CLAS",
    "SUBCLASS": "SUBC",
    "SUPERTYPE": "SUPT",
    "CLUSTER": "CLUS",
}

_LEVEL_TO_RANK: dict[str, int] = {
    "CLASS": 3,
    "SUBCLASS": 2,
    "SUPERTYPE": 1,
    "CLUSTER": 0,
}

# Taxonomy ID → accession ID prefix. CCN20230722 (the WMBv1 internal ID)
# emits accessions of the form CS20230722_{INFIX}_{N} — the "CN" is
# dropped. Other taxonomies use their full ID as the prefix. Extend this
# map when new taxonomies are added.
_TAXONOMY_ACCESSION_PREFIX: dict[str, str] = {
    "CCN20230722": "CS20230722",
}


def _accession_prefix(taxonomy_id: str) -> str:
    return _TAXONOMY_ACCESSION_PREFIX.get(taxonomy_id, taxonomy_id)


def _normalise_level(raw: str) -> str:
    """Lowercase 'cluster' / mixed-case → canonical 'CLUSTER'."""
    s = (raw or "").strip().upper()
    if s in _LEVEL_TO_INFIX:
        return s
    raise ValueError(f"Unrecognised taxonomy level: {raw!r}")


def _derive_target_accession(
    taxonomy_id: str, level: str, target_name: str
) -> str:
    """Reconstruct ``{taxonomy_id}_{INFIX}_{NN}`` from the leading
    digits of a target_name like "0206 Pvalb Gaba_2" → "CS20230722_SUPT_0206".

    Raises ValueError when target_name doesn't start with the expected
    numeric ID — these are real curation errors and should fail loud.
    """
    infix = _LEVEL_TO_INFIX[level]
    m = re.match(r"^\s*(\d+)\s", str(target_name))
    if not m:
        raise ValueError(
            f"Cannot derive accession at level {level} from "
            f"target_name={target_name!r} (no leading numeric ID)"
        )
    digits = m.group(1)
    return f"{_accession_prefix(taxonomy_id)}_{infix}_{digits}"


# ─── Migration: CSV → at_results.yaml ─────────────────────────────────

_BEST_PREFIXES = ("f1_scores_best", "f1_scores_aggregated_best")
_MATRIX_PREFIX = "f1_matrix"


def _variant_suffix_for(csv_path: Path) -> str | None:
    """Pick the YAML basename suffix for this CSV.

    Returns the variant portion (or empty string for the canonical
    base file). E.g.:
        f1_scores_best.csv            → ""        → at_results.yaml
        f1_scores_aggregated_best.csv → ""        → at_results.yaml
        f1_matrix.csv                 → ""        → at_results.yaml
        f1_matrix_chamberland.csv     → "_chamberland"
                                                  → at_results_chamberland.yaml
        f1_matrix_chamberland_by_class.csv
                                       → "_chamberland_by_class"
                                                  → at_results_chamberland_by_class.yaml
        f1_matrix_harris_class.csv    → "_harris_class"
                                                  → at_results_harris_class.yaml

    Returns ``None`` for files that don't match either prefix (e.g.
    ``mmc_results.csv`` — raw cell-level output, not metrics).
    """
    name = csv_path.stem
    if name.startswith(_BEST_PREFIXES):
        return ""
    if name.startswith(_MATRIX_PREFIX):
        rest = name[len(_MATRIX_PREFIX) :]
        return rest  # may be "" for plain f1_matrix.csv
    return None


def _read_csv_rows(csv_path: Path) -> list[dict[str, str]]:
    with csv_path.open("r", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _row_to_metric_row(
    raw: dict[str, str], taxonomy_id: str
) -> AnnotationTransferMetricRow:
    """Convert one CSV dict-row into an AnnotationTransferMetricRow.

    Handles both Shape A (`best_target` column) and Shape B
    (`target_name` column). Floats are coerced; missing columns become
    None. The Pydantic model enforces the required-field contract.
    """
    level = _normalise_level(raw["level"])
    target_name = raw.get("target_name") or raw.get("best_target")
    if not target_name:
        raise ValueError(
            f"CSV row has neither target_name nor best_target: {raw}"
        )
    target_accession = _derive_target_accession(
        taxonomy_id, level, target_name
    )

    def _float(*keys: str) -> float | None:
        """Read the first present key as float; tolerates old column names."""
        for key in keys:
            v = raw.get(key)
            if v not in (None, ""):
                try:
                    return float(v)
                except (TypeError, ValueError):
                    return None
        return None

    def _int(*keys: str) -> int | None:
        for key in keys:
            v = raw.get(key)
            if v not in (None, ""):
                try:
                    return int(float(v))
                except (TypeError, ValueError):
                    return None
        return None

    return AnnotationTransferMetricRow(
        source_label=raw["source_label"],
        taxonomy_level=level,
        taxonomy_rank=_LEVEL_TO_RANK[level],
        target_name=str(target_name),
        target_accession=target_accession,
        n_cells=_int("n_cells"),
        # CSV column names: prefer the new (coverage / purity); fall
        # back to the pre-2026-05-25 names (group_purity / target_purity)
        # so legacy f1_*.csv files still migrate cleanly.
        coverage=_float("coverage", "group_purity"),
        purity=_float("purity", "target_purity"),
        f1=_float("f1"),
        median_bootstrap=_float("median_boot"),
        mean_bootstrap=_float("mean_boot"),
    )


def migrate_csv(
    run_dir: Path,
    csv_name: str,
    taxonomy_id: str,
    *,
    generator: str = "src/evidencell/at_metrics.py::migrate_csv",
) -> tuple[Path, AnnotationTransferResultSet]:
    """Migrate one CSV in ``run_dir`` into a sibling
    ``at_results[<variant>].yaml`` file.

    Returns ``(yaml_path, result_set)``. Writes the YAML atomically
    (temp + rename). Existing YAML at the target path is overwritten;
    callers can diff externally before invoking.
    """
    csv_path = run_dir / csv_name
    if not csv_path.is_file():
        raise FileNotFoundError(csv_path)
    suffix = _variant_suffix_for(csv_path)
    if suffix is None:
        raise ValueError(
            f"CSV {csv_path.name} doesn't match the expected "
            f"f1_scores_*.csv / f1_matrix*.csv naming convention."
        )

    raw_rows = _read_csv_rows(csv_path)
    metric_rows = [_row_to_metric_row(r, taxonomy_id) for r in raw_rows]

    run_id = run_dir.name
    result_set = AnnotationTransferResultSet(
        run_id=run_id,
        taxonomy_id=taxonomy_id,
        normalisation=(suffix.lstrip("_") if suffix else None),
        source_csv_relpath=csv_path.name,
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        generator=generator,
        rows=metric_rows,
    )

    yaml_path = run_dir / f"at_results{suffix}.yaml"
    _atomic_write_yaml(yaml_path, result_set.model_dump(exclude_none=True))
    return yaml_path, result_set


def _atomic_write_yaml(path: Path, payload: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(
        yaml.safe_dump(payload, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    tmp.replace(path)


def _taxonomy_id_from_manifest(run_dir: Path) -> str | None:
    manifest = run_dir / "manifest.yaml"
    if not manifest.is_file():
        return None
    try:
        doc = yaml.safe_load(manifest.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return None
    return doc.get("target_taxonomy_id") or doc.get("taxonomy_id")


def migrate_run(
    run_dir: Path,
    *,
    taxonomy_id: str | None = None,
) -> list[Path]:
    """Migrate every metric-bearing CSV in ``run_dir``.

    Resolves taxonomy_id from the manifest if not supplied. Falls back
    to deriving mapping proportions from a per-cell ``mapping_result.csv``
    / ``mmc_output.csv`` (referenced by manifest ``output.relpath``)
    when no f1_*.csv exists in the run dir — Bhatt-2025 pattern. Returns
    the list of YAML paths written. Skips files that aren't metric CSVs
    (e.g. raw ``mmc_results.csv`` in the run dir).
    """
    tax_id = taxonomy_id or _taxonomy_id_from_manifest(run_dir)
    if not tax_id:
        raise ValueError(
            f"Cannot resolve taxonomy_id for {run_dir} — "
            f"pass --taxonomy or add target_taxonomy_id to manifest.yaml."
        )
    written: list[Path] = []
    for csv_path in sorted(run_dir.glob("*.csv")):
        suffix = _variant_suffix_for(csv_path)
        if suffix is None:
            continue  # not a metrics CSV
        yaml_path, _ = migrate_csv(run_dir, csv_path.name, tax_id)
        written.append(yaml_path)
    if not written:
        prop_path = migrate_proportions_from_manifest(run_dir, tax_id)
        if prop_path is not None:
            written.append(prop_path)
    return written


# ─── Proportions migration (no F1 available) ──────────────────────────


_LEVEL_COLS: list[tuple[str, str, str]] = [
    # (taxonomy_level, accession_column, name_column)
    ("CLASS",     "class_label",     "class_name"),
    ("SUBCLASS",  "subclass_label",  "subclass_name"),
    ("SUPERTYPE", "supertype_label", "supertype_name"),
    ("CLUSTER",   "cluster_label",   "cluster_name"),
]


def _read_mmc_results(path: Path) -> tuple[list[str], list[list[str]]]:
    """Parse a MapMyCells per-cell output CSV.

    Skips leading comment lines starting with ``#`` (the metadata
    header). Returns ``(header, rows)`` of column-aligned data.
    """
    header: list[str] = []
    rows: list[list[str]] = []
    with path.open("r", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        for raw in reader:
            if not raw or raw[0].startswith("#"):
                continue
            if not header:
                header = raw
                continue
            rows.append(raw)
    return header, rows


def derive_proportions_from_mmc(
    mmc_rows: list[dict[str, str]],
    *,
    source_label: str,
    taxonomy_id: str,
) -> list[AnnotationTransferMetricRow]:
    """Aggregate per-cell mapping output into per-(level, target)
    proportions.

    For each level, counts cells per target_label and emits a row with
    ``coverage = count / total`` (fraction of source cells landing on
    this target), ``n_cells = count``, and ``purity / f1 = None`` (no
    source-side cluster labels = no purity / F1 to compute).
    """
    total = len(mmc_rows)
    if total == 0:
        return []
    out: list[AnnotationTransferMetricRow] = []
    for level, accn_col, name_col in _LEVEL_COLS:
        counts: dict[str, tuple[str, int]] = {}  # accn → (name, count)
        for r in mmc_rows:
            accn = r.get(accn_col)
            if not accn:
                continue
            name = r.get(name_col) or ""
            existing = counts.get(accn)
            if existing is None:
                counts[accn] = (name, 1)
            else:
                counts[accn] = (existing[0], existing[1] + 1)
        for accn, (name, n) in counts.items():
            out.append(
                AnnotationTransferMetricRow(
                    source_label=source_label,
                    taxonomy_level=level,
                    taxonomy_rank=_LEVEL_TO_RANK[level],
                    target_name=name,
                    target_accession=accn,
                    n_cells=n,
                    coverage=n / total,
                    purity=None,
                    f1=None,
                )
            )
    return out


def migrate_proportions_from_manifest(
    run_dir: Path, taxonomy_id: str
) -> Path | None:
    """Read the manifest's ``output.relpath``, resolve relative to
    ``run_dir``, parse the per-cell MMC CSV, and write proportions
    into an ``at_results.yaml``.

    Returns the YAML path, or ``None`` if the manifest doesn't declare
    an output path or the file is missing. Source label is read from
    the manifest's ``source_cluster_label`` field.
    """
    manifest_path = run_dir / "manifest.yaml"
    if not manifest_path.is_file():
        return None
    doc = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    output = doc.get("output") or {}
    relpath = output.get("relpath")
    if not relpath:
        return None
    # Try several resolution strategies: as-given (absolute), relative
    # to run_dir, and relative to repo root. The third covers manifests
    # whose ../../.. counts are stale (e.g. after a run dir rename) or
    # written as if from a different root.
    candidates = [
        (run_dir / relpath).resolve(),
        (repo_root() / relpath.lstrip("./")).resolve()
        if not relpath.startswith("/")
        else Path(relpath),
    ]
    # Also try matching a research/ subpath of the manifest's relpath
    # against the repo root — strips any leading `../`.
    stripped = relpath
    while stripped.startswith("../"):
        stripped = stripped[3:]
    candidates.append((repo_root() / stripped).resolve())

    csv_path = next((c for c in candidates if c.is_file()), None)
    if csv_path is None:
        print(
            f"  WARNING: manifest output relpath {relpath!r} not found via any of "
            f"{[str(c) for c in candidates]}",
            file=sys.stderr,
        )
        return None

    source_label = (doc.get("source_cluster_label") or "").strip()
    if not source_label:
        print(
            f"  WARNING: manifest missing source_cluster_label; skipping {run_dir}",
            file=sys.stderr,
        )
        return None

    header, raw_rows = _read_mmc_results(csv_path)
    mmc_rows = [dict(zip(header, r)) for r in raw_rows]
    rows = derive_proportions_from_mmc(
        mmc_rows, source_label=source_label, taxonomy_id=taxonomy_id
    )
    if not rows:
        return None

    rs = AnnotationTransferResultSet(
        run_id=run_dir.name,
        taxonomy_id=taxonomy_id,
        normalisation="proportions",
        source_csv_relpath=relpath,
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        generator=(
            "src/evidencell/at_metrics.py::migrate_proportions_from_manifest"
        ),
        rows=rows,
    )
    yaml_path = run_dir / "at_results.yaml"
    _atomic_write_yaml(yaml_path, rs.model_dump(exclude_none=True))
    return yaml_path


def migrate_all(
    runs_root: Path | None = None,
) -> dict[str, list[Path]]:
    """Migrate every CSV across every run dir under
    ``kb/annotation_transfer_runs/``. Returns ``{run_id: [yaml_paths]}``.
    """
    runs_root = runs_root or (repo_root() / "kb" / "annotation_transfer_runs")
    out: dict[str, list[Path]] = {}
    for run_dir in sorted(runs_root.iterdir()):
        if not run_dir.is_dir():
            continue
        try:
            written = migrate_run(run_dir)
        except (ValueError, FileNotFoundError) as exc:
            print(f"  SKIP {run_dir.name}: {exc}", file=sys.stderr)
            continue
        out[run_dir.name] = written
    return out


# ─── Lookup + edge-payload writers ────────────────────────────────────

# F1 noise floor below which an AT evidence item should not assert
# positive support — `supports: NO_EVIDENCE` rather than PARTIAL/SUPPORT.
# The compute_edge_metrics() helper applies this when callers don't
# override. Chosen conservatively: 0.10 corresponds to roughly 10%
# F1 — well below anything we'd want to cite as positive evidence.
NOISE_FLOOR_F1: float = 0.10


def load_result_set(
    run_ref: str,
    *,
    variant: str | None = None,
    runs_root: Path | None = None,
) -> AnnotationTransferResultSet:
    """Load the at_results YAML for ``run_ref``.

    ``variant`` selects between sibling files (e.g. ``"by_class"`` for
    Chamberland's within-class-normalised result set). ``None`` loads
    the canonical ``at_results.yaml`` if present, else the only
    ``at_results_*.yaml``. A run with several variant files and no
    canonical one raises :class:`~evidencell.at_runs.ATRunError`: which file
    is meant must be stated (``variant``, or the evidence item's
    ``f1_source_relpath``), never picked alphabetically (#288).
    """
    runs_root = runs_root or (repo_root() / "kb" / "annotation_transfer_runs")
    run_dir = runs_root / run_ref
    if not run_dir.is_dir():
        raise FileNotFoundError(f"AT run dir not found: {run_dir}")

    candidates = sorted(run_dir.glob("at_results*.yaml"))
    if not candidates:
        raise FileNotFoundError(
            f"No at_results YAML in {run_dir} — run "
            f"`uv run python -m evidencell.at_metrics migrate {run_dir}` first."
        )

    if variant is None:
        canonical = run_dir / "at_results.yaml"
        if canonical.is_file():
            chosen = canonical
        elif len(candidates) == 1:
            chosen = candidates[0]
        else:
            raise ATRunError(
                f"{run_dir.name} has several result files "
                f"{[p.name for p in candidates]} and no at_results.yaml; pass "
                "variant= (or set f1_source_relpath on the evidence item)."
            )
    else:
        wanted = run_dir / f"at_results_{variant}.yaml"
        if not wanted.is_file():
            raise FileNotFoundError(
                f"No at_results variant {variant!r} in {run_dir} — "
                f"available: {[p.name for p in candidates]}"
            )
        chosen = wanted

    doc = yaml.safe_load(chosen.read_text(encoding="utf-8"))
    return AnnotationTransferResultSet(**doc)


def run_manifest_path(
    run_ref: str, *, runs_root: Path | None = None,
) -> Path:
    """Path of ``run_ref``'s ``manifest.yaml`` (whether or not it exists)."""
    runs_root = runs_root or (repo_root() / "kb" / "annotation_transfer_runs")
    return runs_root / run_ref / "manifest.yaml"


def load_run_manifest(
    run_ref: str, *, runs_root: Path | None = None,
) -> dict:
    """Return the parsed ``manifest.yaml`` for ``run_ref`` (``{}`` if the
    file is absent). Used to surface run-level provenance (e.g.
    ``target_atlas``, ``query_normalization``) without hardcoding it on
    the evidence item.

    A manifest that exists but cannot be parsed raises rather than
    returning ``{}``: "absent" and "unreadable" are different facts, and
    collapsing them lets a YAML syntax error masquerade as a run with
    default provenance — which silently downgrades every evidence item
    that cites the run (a ``log2CPM`` caveat would be dropped as if the
    run were ``raw``).
    """
    manifest = run_manifest_path(run_ref, runs_root=runs_root)
    if not manifest.is_file():
        return {}
    try:
        return yaml.safe_load(manifest.read_text(encoding="utf-8")) or {}
    except Exception as exc:  # noqa: BLE001 — surface, don't swallow
        raise ValueError(
            f"Run manifest {manifest} exists but could not be parsed: "
            f"{exc}. Fix the manifest — treating it as absent would drop "
            "the run's provenance (e.g. a query_normalization caveat) "
            "from every evidence item that cites it."
        ) from exc


# ─── query normalisation: validation + caveat text ───────────────────

#: Query normalisations recognised on a run manifest and on an
#: AnnotationTransferEvidence item. Mirrors the ``QueryNormalization``
#: enum in ``schema/celltype_mapping.yaml``.
QUERY_NORMALIZATIONS = ("raw", "log2CPM")

#: Appended to an AT evidence item's explanation when the backing run used
#: a non-raw query normalisation. Prose, not a tier code: the downstream
#: consumer is an LLM reading the evidence item.
QUERY_NORM_CAVEAT = {
    "log2CPM": (
        "CAVEAT: the query was mapped as pre-normalised log2(CPM+1), not "
        "raw counts — typically a full-length (Smart-seq/TPM) dataset "
        "published without counts. TPM is gene-length normalised while "
        "the reference taxonomy is not, which biases the marker-wise "
        "correlation MapMyCells optimises, and the integer-count input "
        "check does not apply to such a run. Weigh these F1 values as "
        "indicative rather than on a par with a counts-based run."
    ),
}


def validate_query_normalization(value: object, *, context: str) -> str:
    """Return ``value`` as a known query normalisation, or raise.

    ``query_normalization`` is hand-authored into a run manifest by a
    curator (``workflows/annotation-transfer.md`` Step 4), so a typo
    (``log2cpm``, a trailing space) is an expected failure mode. Catch it
    here with a diagnostic naming the manifest, rather than letting it
    surface as a bare ``KeyError`` from the caveat table or as a schema
    validation failure long after the value was written into KB YAML.
    """
    if value is None or value == "":
        return "raw"
    norm = value.strip() if isinstance(value, str) else value
    if norm not in QUERY_NORMALIZATIONS:
        raise ValueError(
            f"{context}: unknown query_normalization {value!r}. "
            f"Must be one of {', '.join(QUERY_NORMALIZATIONS)} "
            "(case-sensitive; check the run manifest for a typo or "
            "stray whitespace)."
        )
    if norm != "raw" and norm not in QUERY_NORM_CAVEAT:  # pragma: no cover
        raise ValueError(
            f"{context}: query_normalization {norm!r} is valid but has no "
            "caveat text in QUERY_NORM_CAVEAT — add one before using it."
        )
    return norm


def apply_query_norm_caveat(
    method: str, explanation: str, norm: str,
) -> tuple[str, str]:
    """Stamp ``norm``'s caveat onto ``(method, explanation)``.

    The caveat lives in three places on an evidence item — the structured
    ``query_normalization`` field, a ``method`` suffix, and a sentence in
    ``explanation``. This is the single writer of the latter two, so
    emit and refresh cannot drift apart.
    """
    if norm == "raw":
        return method, explanation
    method = f"{method}, {norm} query normalization"
    caveat = QUERY_NORM_CAVEAT[norm]
    explanation = f"{explanation} {caveat}".strip()
    return method, explanation


def strip_query_norm_caveat(
    method: str, explanation: str,
) -> tuple[str, str]:
    """Inverse of :func:`apply_query_norm_caveat` for every known norm.

    Used before re-stamping, so a corrected run (``log2CPM`` → ``raw``)
    does not leave a withdrawn caveat behind in the prose.
    """
    for norm, caveat in QUERY_NORM_CAVEAT.items():
        suffix = f", {norm} query normalization"
        if method.endswith(suffix):
            method = method[: -len(suffix)]
        for marker in (f" {caveat}", caveat):
            if marker in explanation:
                explanation = explanation.replace(marker, "").strip()
                break
    return method, explanation


def resolve_run_for_source(
    dataset_accession: str,
    target_taxonomy: str,
    source_label: str,
    *,
    runs_root: Path | None = None,
) -> str | None:
    """Resolve the AT run that supplies numbers for a node-declared
    ``(dataset_accession, source_label)`` correspondence against
    ``target_taxonomy``.

    ``run_ref`` is deliberately kept off the node (issue #126 point 3):
    re-running AT against a new atlas version must not churn KB YAML. This
    helper does the operational lookup at map time.

    Runs are read through :func:`evidencell.at_runs.scan_runs`, which raises
    :class:`~evidencell.at_runs.ATRunError` for any run it can't read: an
    unreadable run can't be ruled out, so it is never skipped (#288).
    ``(dataset_accession, target_taxonomy)`` is a coarse filter; the key is
    ``source_label``, matched exactly against the run's default result file
    (a run with several variant files and no ``at_results.yaml`` raises, as
    which file to read is not stated). Several matching runs: the latest by
    date-stamped run id, with a warning. None: returns ``None``; use
    :func:`resolve_source` to learn why.
    """
    survivors = [
        run.run_id for run in _coarse_runs(dataset_accession, runs_root)
        if run.target_taxonomy == target_taxonomy and source_label in run.labels()
    ]
    if not survivors:
        return None
    if len(survivors) == 1:
        return survivors[0]

    chosen = sorted(survivors)[-1]
    print(
        f"WARNING: resolve_run_for_source({dataset_accession!r}, "
        f"{target_taxonomy!r}, {source_label!r}) matched {len(survivors)} "
        f"runs {sorted(survivors)}; using latest {chosen!r}.",
        file=sys.stderr,
    )
    return chosen


def _coarse_runs(dataset_accession: str, runs_root: Path | None):
    from .at_runs import scan_runs

    runs_root = runs_root or (repo_root() / "kb" / "annotation_transfer_runs")
    return [run for run in scan_runs(runs_root).values()
            if run.dataset_accession == dataset_accession]


#: :func:`resolve_source` statuses.
RESOLVED = "RESOLVED"
NO_RUN = "NO_RUN"                          # no run of the dataset at all
NO_RUN_ON_TAXONOMY = "NO_RUN_ON_TAXONOMY"  # label found, but only on other taxonomies
LABEL_NOT_MATCHED = "LABEL_NOT_MATCHED"    # runs of the dataset exist; none has the label


def resolve_source(
    dataset_accession: str,
    target_taxonomy: str,
    source_label: str,
    *,
    runs_root: Path | None = None,
) -> dict:
    """:func:`resolve_run_for_source` plus the reason when it finds nothing.

    Returns ``{status, run_ref, other_taxonomy_runs, close_labels}``.
    ``LABEL_NOT_MATCHED`` (the dataset has runs but no run has this exact
    label: usually a spelling or decoration mismatch) lists the closest
    labels the runs do have.
    """
    from .at_runs import close_labels

    out = {"status": RESOLVED, "run_ref": None, "other_taxonomy_runs": [],
           "close_labels": []}
    run_ref = resolve_run_for_source(dataset_accession, target_taxonomy, source_label,
                                     runs_root=runs_root)
    if run_ref:
        out["run_ref"] = run_ref
        return out
    coarse = _coarse_runs(dataset_accession, runs_root)
    if not coarse:
        out["status"] = NO_RUN
        return out
    other = runs_on_other_taxonomies(dataset_accession, target_taxonomy, source_label,
                                     runs_root=runs_root)
    if other:
        out["status"] = NO_RUN_ON_TAXONOMY
        out["other_taxonomy_runs"] = other
        return out
    out["status"] = LABEL_NOT_MATCHED
    labels = frozenset().union(*(run.all_labels() for run in coarse))
    out["close_labels"] = close_labels(source_label, labels)
    return out


def runs_on_other_taxonomies(
    dataset_accession: str,
    target_taxonomy: str,
    source_label: str,
    *,
    runs_root: Path | None = None,
) -> list[dict]:
    """List AT runs of ``(dataset_accession, source_label)`` against any
    taxonomy *other than* ``target_taxonomy``.

    A node's ``at_source_sets`` entry names no taxonomy, so when
    :func:`resolve_run_for_source` finds nothing, "no run at all" and "a run
    exists, against a different taxonomy" look the same. This tells them
    apart. It never substitutes for a resolved run: the caller still has no
    run against ``target_taxonomy``.

    Returns ``[{taxonomy_id, run_ref}]`` sorted by taxonomy then run id.
    """
    found = [
        {"taxonomy_id": run.target_taxonomy, "run_ref": run.run_id}
        for run in _coarse_runs(dataset_accession, runs_root)
        if run.target_taxonomy and run.target_taxonomy != target_taxonomy
        and source_label in run.labels()
    ]
    return sorted(found, key=lambda r: (r["taxonomy_id"], r["run_ref"]))


def lookup_metrics(
    result_set: AnnotationTransferResultSet,
    source_label: str,
    target_accession: str,
) -> dict[str, AnnotationTransferMetricRow]:
    """Return the metric row for each level where ``source_label`` has
    a recorded mapping to ``target_accession``.

    Keyed by ``taxonomy_level``. Empty dict if the (source, target)
    pair never appears in the set — typical when the AT run only
    persisted source-best rows (Shape A) and ``target_accession`` is
    not the source's best at any level.
    """
    out: dict[str, AnnotationTransferMetricRow] = {}
    for row in result_set.rows:
        if row.source_label == source_label and row.target_accession == target_accession:
            out[row.taxonomy_level] = row
    return out


def source_best_at_each_level(
    result_set: AnnotationTransferResultSet, source_label: str
) -> dict[str, AnnotationTransferMetricRow]:
    """Return the source's highest-F1 row at each taxonomy level.

    Useful when ``lookup_metrics(... edge_target)`` is empty — surfaces
    where the source *did* map, so the report-time agent has context
    about what the AT signal actually says.
    """
    by_level: dict[str, AnnotationTransferMetricRow] = {}
    for row in result_set.rows:
        if row.source_label != source_label:
            continue
        existing = by_level.get(row.taxonomy_level)
        if existing is None or (row.f1 or 0) > (existing.f1 or 0):
            by_level[row.taxonomy_level] = row
    return by_level


def _row_to_level_result(
    row: AnnotationTransferMetricRow,
) -> AnnotationTransferLevelResult:
    """Project a MetricRow → LevelResult (the slot type on
    AnnotationTransferEvidence.metrics_by_level).
    """
    return AnnotationTransferLevelResult(
        taxonomy_level=row.taxonomy_level,
        taxonomy_rank=row.taxonomy_rank,
        best_target_name=row.target_name or "",
        best_target_accession=row.target_accession,
        coverage=row.coverage,
        purity=row.purity,
        f1_score=row.f1,
        n_cells_mapped=row.n_cells,
        median_bootstrap=row.median_bootstrap,
    )


def compute_edge_metrics(
    run_ref: str,
    source_label: str,
    edge_target: str,
    *,
    variant: str | None = None,
    noise_floor: float = NOISE_FLOOR_F1,
    runs_root: Path | None = None,
    lineage_aware: bool = True,
) -> dict:
    """Build the AT-payload subset to write onto a MappingEdge's AT
    evidence item.

    Default mode is **lineage-aware**: for each taxonomy level L from
    CLASS down to ``edge_target``'s own level, look up F1 for
    ``(source, ancestor_of_edge_target_at_L)`` in the AT result set.
    A row at level L tells the reader whether the source converged
    toward the edge target's lineage at that level. Missing rows
    above ``edge_target``'s own level are themselves signal —
    the source did not reach the right lineage at L. See
    ``docs/at_data_flow.md`` § "Decision record: lineage-aware".

    Set ``lineage_aware=False`` for the strict semantic (only rows
    where ``(source, edge_target)`` matches exactly).

    Returns a dict with keys:
      ``metrics_by_level``      — list of AnnotationTransferLevelResult dicts.
                                  Under lineage-aware: one row per
                                  ancestor of ``edge_target`` that has
                                  AT data for ``source_label``. Under
                                  strict: at most one row.
      ``best_mapping_rank``     — taxonomy_rank of the row with highest F1.
      ``best_f1_score``         — best F1 across emitted rows.
      ``f1_source_relpath``     — filename of the at_results YAML used.
      ``supports_default``      — suggested ``supports``: SUPPORT if
                                  best_f1 >= 0.6, PARTIAL if >= noise_floor,
                                  NO_EVIDENCE otherwise.
      ``source_best_summary``   — dict[level → {target_accession, f1,
                                  is_edge_target_lineage}]: where the
                                  source actually went at each level, with
                                  a flag for whether the source's best at
                                  that level is in edge_target's lineage.
      ``lineage_aware``         — True / False, the mode used.

    The function is read-only — it doesn't write to the edge.
    """
    rs = load_result_set(run_ref, variant=variant, runs_root=runs_root)

    target_per_level: dict[str, str]
    if lineage_aware:
        ancestors = ancestor_accession_by_level(
            edge_target, rs.taxonomy_id
        )
        if ancestors:
            target_per_level = ancestors
        else:
            # Taxonomy DB missing — fall back to strict (lookup
            # edge_target itself at whichever level it appears).
            target_per_level = {
                row.taxonomy_level: edge_target
                for row in rs.rows
                if row.target_accession == edge_target
            }
    else:
        # Strict: only the row where target == edge_target.
        target_per_level = {
            row.taxonomy_level: edge_target
            for row in rs.rows
            if row.target_accession == edge_target
        }

    # The edge target's OWN rank (0 = cluster/leaf, incrementing toward
    # root). Under lineage-aware mode `target_per_level` maps each level to
    # the ancestor accession at that level; the level whose accession equals
    # `edge_target` is the edge's own level. `SUPPORT` must be earned at that
    # rank or finer — a coarse-level match (e.g. subclass) that is weaker at
    # the edge's own cluster level must not read as SUPPORT (issue #126 pt 5).
    _LEVEL_RANK = {"CLUSTER": 0, "SUPERTYPE": 1, "SUBCLASS": 2, "CLASS": 3}
    edge_target_own_rank = next(
        (_LEVEL_RANK[lvl] for lvl, acc in target_per_level.items()
         if acc == edge_target and lvl in _LEVEL_RANK),
        None,
    )

    metrics_by_level: list[AnnotationTransferLevelResult] = []
    best_f1 = None
    best_rank = None
    # Best F1 among rows at the edge target's own rank or finer — the
    # signal that gates SUPPORT (issue #126 pt 5). Distinct from the global
    # best_f1 (reported as best_f1_score / best_mapping_rank), which may sit
    # at a coarser ancestor level.
    qualifying_f1 = None
    # Emit in canonical rank order (root → leaf) for stable diffs.
    for level in ("CLASS", "SUBCLASS", "SUPERTYPE", "CLUSTER"):
        wanted_target = target_per_level.get(level)
        if not wanted_target:
            continue
        rows = lookup_metrics(rs, source_label, wanted_target)
        row = rows.get(level)
        if row is None:
            continue
        metrics_by_level.append(_row_to_level_result(row))
        f1 = row.f1 or 0
        if best_f1 is None or f1 > best_f1:
            best_f1 = f1
            best_rank = row.taxonomy_rank
        if (
            edge_target_own_rank is not None
            and row.taxonomy_rank is not None
            and row.taxonomy_rank <= edge_target_own_rank
            and (qualifying_f1 is None or f1 > qualifying_f1)
        ):
            qualifying_f1 = f1

    # `SUPPORT` requires an F1 >= 0.6 at the edge target's own rank or finer —
    # a coarse-level match (e.g. subclass) that is weaker at the edge's own
    # level must not earn SUPPORT. When `edge_target_own_rank` is unknown
    # (taxonomy-DB fallback left `target_per_level` without an edge-target
    # row), fall back to the global best (pre-#126 behaviour).
    support_f1 = qualifying_f1 if edge_target_own_rank is not None else best_f1
    if best_f1 is None:
        supports_default = "NO_EVIDENCE"
    elif support_f1 is not None and support_f1 >= 0.6:
        supports_default = "SUPPORT"
    elif best_f1 >= noise_floor:
        supports_default = "PARTIAL"
    else:
        supports_default = "NO_EVIDENCE"

    source_best = source_best_at_each_level(rs, source_label)
    lineage = (
        ancestor_accession_by_level(edge_target, rs.taxonomy_id)
        if lineage_aware
        else {}
    )
    source_best_summary = {
        lvl: {
            "target_accession": r.target_accession,
            "target_name": r.target_name,
            "f1": r.f1,
            "is_edge_target": r.target_accession == edge_target,
            "is_edge_target_lineage": (
                r.target_accession == lineage.get(lvl)
                if lineage_aware
                else (r.target_accession == edge_target)
            ),
        }
        for lvl, r in source_best.items()
    }

    return {
        "metrics_by_level": [
            m.model_dump(exclude_none=True) for m in metrics_by_level
        ],
        "best_mapping_rank": best_rank,
        "best_f1_score": best_f1,
        "f1_source_relpath": _yaml_relpath_for(rs),
        "supports_default": supports_default,
        "source_best_summary": source_best_summary,
        "lineage_aware": lineage_aware,
    }


def variant_for_relpath(relpath: str | None) -> str | None:
    """``at_results_by_class.yaml`` → ``"by_class"``; ``at_results.yaml`` or
    None → None (the default file)."""
    if not relpath or relpath == "at_results.yaml":
        return None
    m = re.fullmatch(r"at_results_(.+)\.yaml", Path(relpath).name)
    if not m:
        raise ATRunError(f"f1_source_relpath {relpath!r} is not an at_results file name.")
    return m.group(1)


def _yaml_relpath_for(rs: AnnotationTransferResultSet) -> str:
    """Reconstruct the at_results filename from a loaded result set."""
    if rs.normalisation:
        return f"at_results_{rs.normalisation}.yaml"
    return "at_results.yaml"


# ─── research/{region}/at/{classical}_{taxonomy}_f1.json regen ────────


_LEVEL_TO_STR = {
    "CLASS": "class",
    "SUBCLASS": "subclass",
    "SUPERTYPE": "supertype",
    "CLUSTER": "cluster",
}


def _project_hit(row: AnnotationTransferMetricRow) -> dict:
    """Project one AT result row into the ``{accession → hit}`` shape consumed
    by ``find_candidates`` Stage A scoring / filter-bypass."""
    return {
        "target_accession": row.target_accession,
        "target_level": _LEVEL_TO_STR.get(
            row.taxonomy_level, row.taxonomy_level.lower()
        ),
        "target_name": row.target_name,
        "f1": row.f1,
        "n_cells": row.n_cells,
        "coverage": row.coverage,
        "purity": row.purity,
    }


def at_hits_for_node(
    at_source_sets: list[dict],
    taxonomy_id: str,
    *,
    f1_floor: float = 0.2,
    runs_root: Path | None = None,
) -> dict[str, dict]:
    """Build the ``{atlas_accession → hit}`` map for Stage A candidate
    discovery from a classical node's curated ``at_source_sets``.

    This is the discovery-side counterpart to ``stage_b_emit``'s use of
    ``at_source_sets``: the node declares *which* external cell sets
    correspond to this type (``dataset_accession`` + ``source_label``); the
    resolved AT run's F1 rows map each source cluster *to candidate atlas
    nodes*. Replaces the legacy, hand-produced
    ``research/{region}/at/{classical}_{taxonomy}_f1.json`` artifact — the
    same computation, now derived directly from the curated correspondence
    and the canonical ``at_results.yaml``.

    For each source set: resolve its run via :func:`resolve_run_for_source`
    (``None`` → skip, loud), load the result set, and project every row for
    that ``source_label`` with ``f1 >= f1_floor``. Merged across sources into
    one ``{accession → hit}`` map; on collision the higher-F1 hit wins and the
    driving ``source_label`` / ``dataset_accession`` are recorded on the hit.

    Returns the same map shape ``find_candidates`` expects for ``at_hits`` /
    ``at_bypass`` (``set(hits)``).
    """
    hits: dict[str, dict] = {}
    for src in at_source_sets or []:
        if not isinstance(src, dict):
            continue
        dataset_accession = src.get("dataset_accession")
        source_label = src.get("source_label")
        if not dataset_accession or not source_label:
            continue
        run_ref = resolve_run_for_source(
            dataset_accession, taxonomy_id, source_label, runs_root=runs_root
        )
        if run_ref is None:
            print(
                f"WARNING: at_hits_for_node: no AT run resolves "
                f"({dataset_accession}, {taxonomy_id}, {source_label}); "
                f"skipping this source.",
                file=sys.stderr,
            )
            continue
        try:
            rs = load_result_set(run_ref, runs_root=runs_root)
        except Exception as exc:  # noqa: BLE001 — soft-skip on artifact issues
            print(
                f"WARNING: at_hits_for_node: load_result_set({run_ref}) "
                f"failed: {exc}; skipping this source.",
                file=sys.stderr,
            )
            continue
        for row in rs.rows:
            if row.source_label != source_label:
                continue
            if (row.f1 or 0) < f1_floor:
                continue
            hit = _project_hit(row)
            hit["source_label"] = source_label
            hit["source_dataset_accession"] = dataset_accession
            prev = hits.get(row.target_accession)
            if prev is None or (hit["f1"] or 0) > (prev["f1"] or 0):
                hits[row.target_accession] = hit
    return hits


#: AT-best guarantee (at_linking_proposal fix 1). Every target of a
#: declared source at the taxonomy's two most specific ranks (0 = leaf, 1)
#: with this coverage and purity always gets a candidate slot and an edge.
#: Ranks, not level names, so the rule holds for any taxonomy.
AT_GUARANTEE_MAX_RANK = 1
AT_GUARANTEE_COVERAGE = 0.7
AT_GUARANTEE_PURITY = 0.5


def at_best_targets(
    at_source_sets: list[dict],
    taxonomy_id: str,
    *,
    coverage: float = AT_GUARANTEE_COVERAGE,
    purity: float = AT_GUARANTEE_PURITY,
    max_rank: int = AT_GUARANTEE_MAX_RANK,
    runs_root: Path | None = None,
) -> dict[str, dict]:
    """``{atlas_accession → hit}``: per declared source, every target at a
    taxonomy rank ``<= max_rank`` where at least ``coverage`` of the
    source's cells land and at least ``purity`` of the target's mapped
    cells are the source's. With coverage above 0.5 at most one target per
    (source, rank) passes, so a source yields at most ``max_rank + 1``
    targets, nested (a cluster and its supertype): the pair gen-report's
    supertype + best-child verdict needs.

    Coverage alone would pull in coarse targets the source shares with
    everything (any source covers its class). Purity is relative to the
    query: it can only see impurity from cells the AT run included, so a
    query restricted to one region or cell class overstates it. It is a
    floor against the obviously unspecific, not a measure of specificity.

    A source whose best target reaches ``coverage`` only above
    ``max_rank`` is coarser than the node; it gets no guarantee (the
    source is the finding, not a mapping). Hits carry ``taxonomy_rank``,
    ``source_label`` and ``source_dataset_accession``. Unresolvable sources
    are skipped loudly, as in :func:`at_hits_for_node`.
    """
    out: dict[str, dict] = {}
    for src in at_source_sets or []:
        if not isinstance(src, dict):
            continue
        dataset_accession = src.get("dataset_accession")
        source_label = src.get("source_label")
        if not dataset_accession or not source_label:
            continue
        run_ref = resolve_run_for_source(
            dataset_accession, taxonomy_id, source_label, runs_root=runs_root
        )
        if run_ref is None:
            print(
                f"WARNING: at_best_targets: no AT run resolves "
                f"({dataset_accession}, {taxonomy_id}, {source_label}); "
                f"no guaranteed edge from this source.",
                file=sys.stderr,
            )
            continue
        try:
            rs = load_result_set(run_ref, runs_root=runs_root)
        except Exception as exc:  # noqa: BLE001 — same handling as at_hits_for_node
            print(
                f"WARNING: at_best_targets: load_result_set({run_ref}) failed: "
                f"{exc}; no guaranteed edge from {source_label!r}.",
                file=sys.stderr,
            )
            continue
        passing = [
            row for row in rs.rows
            if row.source_label == source_label
            and row.taxonomy_rank is not None and row.taxonomy_rank <= max_rank
            and (row.coverage or 0) >= coverage and (row.purity or 0) >= purity
        ]
        for row in passing:
            hit = _project_hit(row)
            hit.update(taxonomy_rank=row.taxonomy_rank, source_label=source_label,
                       source_dataset_accession=dataset_accession, run_ref=run_ref)
            prev = out.get(row.target_accession)
            if prev is None or (hit["f1"] or 0) > (prev["f1"] or 0):
                out[row.target_accession] = hit
    return out


# ─── KB sweep / refresh ───────────────────────────────────────────────


def _kb_graph_files(kb_root: Path | None = None) -> list[Path]:
    kb_root = kb_root or (repo_root() / "kb" / "graphs")
    return sorted(kb_root.rglob("*.yaml"))


def _is_at_evidence(item: dict) -> bool:
    return item.get("evidence_type") == "ANNOTATION_TRANSFER"


def _format_payload_for_diff(payload: dict) -> str:
    """One-line summary of an edge's AT-evidence-payload, for diff
    output."""
    n = len(payload.get("metrics_by_level") or [])
    bf = payload.get("best_f1_score")
    bf_s = f"{bf:.3f}" if isinstance(bf, (int, float)) else "—"
    return (
        f"metrics_levels={n} best_f1={bf_s} "
        f"supports_default={payload.get('supports_default')} "
        f"f1_source={payload.get('f1_source_relpath')}"
    )


def refresh_kb(
    *,
    dry_run: bool = True,
    only_with_run_ref: bool = True,
    kb_root: Path | None = None,
    runs_root: Path | None = None,
) -> dict:
    """Walk every MappingEdge.evidence[] AT item with a ``run_ref``,
    recompute the payload via ``compute_edge_metrics()``, and report a
    diff against what's stored.

    With ``dry_run=False`` writes the recomputed metrics_by_level back
    to the edge YAML (preserving everything else, including comments
    and block-scalar styles, via a ruamel.yaml round-trip). The
    ``supports`` field is **not** automatically overwritten — that's
    a curator call; we surface the suggested ``supports_default`` in
    the diff output instead.

    Returns a summary dict ``{file: [{edge_id, evidence_index, diff,
    old_supports, suggested_supports}]}``.
    """
    from evidencell.kb_io import roundtrip_yaml

    def _load_rt(p: Path):
        y = roundtrip_yaml()
        with p.open("r", encoding="utf-8") as fh:
            return y, y.load(fh)

    def _dump_rt(y, doc, p: Path) -> None:
        with p.open("w", encoding="utf-8") as fh:
            y.dump(doc, fh)

    out: dict[str, list[dict]] = {}
    for path in _kb_graph_files(kb_root):
        yaml_rt, doc = _load_rt(path)
        if doc is None:
            continue
        rows: list[dict] = []
        changed = False
        for edge in doc.get("edges") or []:
            edge_target = edge.get("taxonomy_type") or edge.get("type_b")
            if not edge_target:
                continue
            for idx, ev in enumerate(edge.get("evidence") or []):
                if not _is_at_evidence(ev):
                    continue
                run_ref = ev.get("run_ref")
                if not run_ref:
                    if only_with_run_ref:
                        continue
                    rows.append(
                        {
                            "edge_id": edge.get("id"),
                            "evidence_index": idx,
                            "status": "skipped:no_run_ref",
                        }
                    )
                    continue
                src = ev.get("source_cluster_label")
                if not src:
                    rows.append(
                        {
                            "edge_id": edge.get("id"),
                            "evidence_index": idx,
                            "status": "skipped:no_source_label",
                        }
                    )
                    continue
                try:
                    variant = variant_for_relpath(ev.get("f1_source_relpath"))
                    rs_check = load_result_set(run_ref, variant=variant,
                                               runs_root=runs_root)
                except (FileNotFoundError, ValueError, ATRunError) as exc:
                    rows.append(
                        {
                            "edge_id": edge.get("id"),
                            "evidence_index": idx,
                            "status": f"skipped:{type(exc).__name__}",
                            "detail": str(exc),
                        }
                    )
                    continue
                # If the source_label is not present in the result set
                # at all (typical of pooled cohorts whose metrics live
                # in a figure-render sidecar, not at_results.yaml —
                # e.g. "OLM-pooled" combining Sst-OLM + Htr3a-OLM),
                # leave the stored metrics alone. The pool-aware sweep
                # path is a deferred follow-up.
                if not any(r.source_label == src for r in rs_check.rows):
                    rows.append(
                        {
                            "edge_id": edge.get("id"),
                            "evidence_index": idx,
                            "source_label": src,
                            "edge_target": edge_target,
                            "status": "skipped:source_label_not_in_results",
                            "detail": (
                                f"source_label {src!r} absent from "
                                f"{run_ref}/at_results.yaml — likely a "
                                "pooled cohort; metrics preserved."
                            ),
                        }
                    )
                    continue
                payload = compute_edge_metrics(
                    run_ref=run_ref,
                    source_label=src,
                    edge_target=edge_target,
                    variant=variant,
                    runs_root=runs_root,
                )
                old_levels = ev.get("metrics_by_level") or []
                new_levels = payload["metrics_by_level"]
                old_supports = ev.get("supports")
                # Keep the run's query normalisation stamped on the
                # evidence item. Edges emitted before the field existed
                # (or before the run was re-declared) pick it up here, so
                # a consumer reading the item alone still sees how the
                # F1 was produced.
                # A manifest that is missing is *unknown*, not raw: if we
                # defaulted here we would strip a correct log2CPM stamp
                # off the item and report it as a legitimate transition.
                manifest_available = run_manifest_path(
                    run_ref, runs_root=runs_root
                ).is_file()
                stored_norm = validate_query_normalization(
                    ev.get("query_normalization"),
                    context=f"{path}[{idx}] (stored on evidence item)",
                )
                if manifest_available:
                    run_norm = validate_query_normalization(
                        load_run_manifest(
                            run_ref, runs_root=runs_root
                        ).get("query_normalization"),
                        context=f"{run_ref}/manifest.yaml",
                    )
                else:
                    run_norm = stored_norm
                row = {
                    "edge_id": edge.get("id"),
                    "evidence_index": idx,
                    "source_label": src,
                    "edge_target": edge_target,
                    "old_n_levels": len(old_levels),
                    "new_n_levels": len(new_levels),
                    "diff": _format_payload_for_diff(payload),
                    "old_supports": old_supports,
                    "suggested_supports": payload["supports_default"],
                    "f1_source_relpath": payload["f1_source_relpath"],
                }
                rows.append(row)
                if not manifest_available:
                    row["query_normalization"] = (
                        f"{stored_norm} (kept; no manifest at "
                        f"{run_ref}/manifest.yaml to confirm it)"
                    )
                elif run_norm != stored_norm:
                    row["query_normalization"] = (
                        f"{stored_norm} → {run_norm}"
                    )
                if old_levels != new_levels and not dry_run:
                    ev["metrics_by_level"] = new_levels
                    ev["f1_source_relpath"] = payload["f1_source_relpath"]
                    changed = True
                if run_norm != stored_norm and not dry_run:
                    if run_norm == "raw":
                        ev.pop("query_normalization", None)
                    else:
                        ev["query_normalization"] = run_norm
                    # The caveat lives in three places; re-derive all of
                    # them, or a withdrawn caveat survives in the prose
                    # (and gen-report's synthesis reads the prose).
                    method, explanation = strip_query_norm_caveat(
                        str(ev.get("method") or ""),
                        str(ev.get("explanation") or ""),
                    )
                    method, explanation = apply_query_norm_caveat(
                        method, explanation, run_norm
                    )
                    if method:
                        ev["method"] = method
                    if explanation:
                        ev["explanation"] = explanation
                    changed = True
        if rows:
            try:
                key = str(path.relative_to(repo_root()))
            except ValueError:
                key = str(path)
            out[key] = rows
        if changed and not dry_run:
            _dump_rt(yaml_rt, doc, path)
    return out


def print_refresh_report(summary: dict) -> None:
    for path, rows in summary.items():
        print(f"\n=== {path} ===")
        for r in rows:
            head = (
                f"  [{r.get('evidence_index')}] {r.get('edge_id')} :: "
                f"{r.get('source_label','-')} -> {r.get('edge_target','-')}"
            )
            if "status" in r:
                print(f"{head}  STATUS={r['status']}")
                if "detail" in r:
                    print(f"      {r['detail']}")
                continue
            print(f"{head}")
            print(f"      {r['diff']}")
            if r["old_supports"] != r["suggested_supports"]:
                print(
                    f"      supports: {r['old_supports']} → "
                    f"{r['suggested_supports']}  (suggested; not auto-applied)"
                )
            if "query_normalization" in r:
                print(
                    f"      query_normalization: {r['query_normalization']}"
                )
            if r["old_n_levels"] != r["new_n_levels"]:
                print(
                    f"      metrics_by_level: {r['old_n_levels']} levels "
                    f"→ {r['new_n_levels']} levels"
                )


# ─── CLI ──────────────────────────────────────────────────────────────


def at_coverage(
    taxonomy_id: str,
    *,
    node_ids: list[str] | None = None,
    region: str | None = None,
    runs_root: Path | None = None,
) -> dict:
    """Report AT-run coverage for classical nodes, chosen by id or region.

    For each classical node (``definition_basis`` starting ``CLASSICAL``)
    in scope, resolve every declared ``at_source_sets`` entry
    ``(dataset_accession, source_label)`` against ``taxonomy_id`` via
    :func:`resolve_run_for_source`. This is the pre-mapping trigger check
    (issue #126 follow-up): an UNRESOLVED row means a curator asserted a
    dataset correspondence for which no AT run exists yet — the signal to
    run ``workflows/annotation-transfer.md`` before programmatic mapping.

    Scope is a set of nodes, read through the KB index: ``node_ids`` names
    them, ``region`` takes every classical node under ``kb/graphs/{region}/``,
    and neither takes every classical node in the KB. Files play no part, so a
    narrow run cannot pass for a wide one (#162). Raises ValueError for an
    unknown taxonomy, region or node id, or a named node that is not
    classical.

    Every row is resolved against the one ``taxonomy_id`` given: an
    ``at_source_sets`` entry names no taxonomy, and nothing on a node says
    which taxonomies it is meant to map to. So a scope that spans nodes
    mapped to different taxonomies (the whole KB, or a mixed region such as
    ``BG``) reports a node's source as unresolved when its run targets
    another taxonomy. Such rows carry ``other_taxonomy_runs`` so they can be
    told apart from a source with no run anywhere, but they still count as
    unresolved: the tool cannot know the node was not meant for
    ``taxonomy_id`` too.

    Report-only: it does not fetch, run AT, or gate mapping.

    Returns ``{scope, checked, undeclared, rows}``: ``checked`` is every node
    id in scope, ``undeclared`` those declaring no ``at_source_sets`` (an
    evidence-extraction gap, listed so it is not mistaken for coverage), and
    ``rows`` one dict per declared source set,
    ``{node_id, dataset_accession, source_label, status, run_ref,
    other_taxonomy_runs, close_labels}`` (see :func:`resolve_source`):
    ``status`` RESOLVED, NO_RUN (no run of the dataset), NO_RUN_ON_TAXONOMY
    (``other_taxonomy_runs`` lists where it ran) or LABEL_NOT_MATCHED (the
    dataset has runs but none has this exact label; ``close_labels`` lists
    the nearest). A run that can't be read raises ATRunError.
    """
    from . import paths
    from .kb_index import get_index

    if node_ids and region:
        raise ValueError("Give node ids or a region, not both.")
    if not paths.taxonomy_dir(taxonomy_id).is_dir():
        raise ValueError(
            f"Unknown taxonomy {taxonomy_id!r}: no store under kb/taxonomy/."
        )

    index = get_index()

    def classical(node_id: str) -> dict | None:
        for record in index.nodes.get(node_id, []):
            basis = record.node.get("definition_basis") or ""
            if not record.is_stub and basis.startswith("CLASSICAL"):
                return record.node
        return None

    if node_ids:
        candidates = list(dict.fromkeys(node_ids))
        scope = f"{len(candidates)} named node(s)"
        for node_id in candidates:
            if node_id not in index.nodes:
                raise ValueError(f"No KB node has id {node_id!r}.")
            if classical(node_id) is None:
                raise ValueError(f"{node_id!r} is not a classical node.")
    elif region:
        if region not in index.by_region:
            known = ", ".join(sorted(index.by_region))
            raise ValueError(f"Unknown region {region!r}. Known: {known}.")
        scope = f"region {region}"
        candidates = index.by_region[region]
    else:
        scope = "whole KB"
        candidates = sorted(index.nodes)

    checked: list[str] = []
    undeclared: list[str] = []
    candidate_only: list[str] = []
    rows: list[dict] = []
    for node_id in candidates:
        node = classical(node_id)
        if node is None:
            continue
        checked.append(node_id)
        sources = curated_at_source_sets(node)
        if not sources:
            # Entries that are all basis CANDIDATE are declared, but not curated.
            (candidate_only if node.get("at_source_sets") else undeclared).append(node_id)
        for src in sources:
            dataset_accession = src.get("dataset_accession")
            source_label = src.get("source_label")
            resolution = {"status": NO_RUN, "run_ref": None,
                          "other_taxonomy_runs": [], "close_labels": []}
            if dataset_accession and source_label:
                resolution = resolve_source(
                    dataset_accession, taxonomy_id, source_label,
                    runs_root=runs_root,
                )
            rows.append({
                "node_id": node_id,
                "dataset_accession": dataset_accession,
                "source_label": source_label,
                **resolution,
            })
    return {"scope": scope, "checked": checked, "undeclared": undeclared,
            "candidate_only": candidate_only, "rows": rows}


def format_at_coverage(report: dict, taxonomy_id: str) -> str:
    """Render an :func:`at_coverage` report as a human-readable table."""
    rows = report["rows"]
    checked = report["checked"]
    undeclared = report["undeclared"]
    candidate_only = report.get("candidate_only") or []
    lines = [
        f"AT coverage (taxonomy {taxonomy_id}, scope: {report['scope']}): "
        f"{len(checked)} classical node(s) checked, "
        f"{len(checked) - len(undeclared) - len(candidate_only)} declare "
        f"{len(rows)} source set(s).",
    ]
    if rows:
        w_node = max(len("node"), *(len(r["node_id"] or "") for r in rows))
        w_ds = max(len("dataset_accession"),
                   *(len(r["dataset_accession"] or "") for r in rows))
        w_lbl = max(len("source_label"),
                    *(len(r["source_label"] or "") for r in rows))
        lines += [
            "",
            f"{'node':<{w_node}}  {'dataset_accession':<{w_ds}}  "
            f"{'source_label':<{w_lbl}}  run",
            f"{'─' * w_node}  {'─' * w_ds}  {'─' * w_lbl}  {'─' * 30}",
        ]
        for r in rows:
            mark = "✓ " if r["run_ref"] else ""
            if r["run_ref"]:
                run = r["run_ref"]
            elif r.get("other_taxonomy_runs"):
                others = ", ".join(
                    f"{o['taxonomy_id']}: {o['run_ref']}"
                    for o in r["other_taxonomy_runs"]
                )
                run = f"✗ NO RUN ON {taxonomy_id} (run on {others})"
            elif r.get("status") == LABEL_NOT_MATCHED:
                close = ", ".join(repr(c) for c in r.get("close_labels") or [])
                run = "✗ LABEL NOT IN ANY RUN" + (f" (close: {close})" if close else "")
            else:
                run = "✗ UNRESOLVED"
            lines.append(
                f"{(r['node_id'] or ''):<{w_node}}  "
                f"{(r['dataset_accession'] or ''):<{w_ds}}  "
                f"{(r['source_label'] or ''):<{w_lbl}}  {mark}{run}"
            )
    lines.append("")
    if undeclared:
        lines.append(
            f"{len(undeclared)} node(s) declare no at_source_sets, so there is "
            f"nothing to check for them (an evidence-extraction gap, not "
            f"coverage): {', '.join(undeclared)}"
        )
    if candidate_only:
        lines.append(
            f"{len(candidate_only)} node(s) declare only CANDIDATE at_source_sets "
            f"(suggested by data, not quote-backed), which are not checked: "
            f"{', '.join(candidate_only)}"
        )
    missing = [r for r in rows if not r["run_ref"]]
    elsewhere = [r for r in missing if r.get("other_taxonomy_runs")]
    mismatched = [r for r in missing if r.get("status") == LABEL_NOT_MATCHED]
    unresolved = [r for r in missing
                  if not r.get("other_taxonomy_runs") and r not in mismatched]
    if mismatched:
        lines.append(
            f"{len(mismatched)} LABEL NOT IN ANY RUN → the dataset has runs, but "
            f"none has this exact label. Fix the at_source_sets label to the run's "
            f"(see 'close'); running annotation-transfer again will not help."
        )
    if unresolved:
        lines.append(
            f"{len(unresolved)} UNRESOLVED → run `annotation-transfer` for "
            f"these datasets before mapping (retrieve_dataset preflight gates "
            f"the load)."
        )
    if elsewhere:
        lines.append(
            f"{len(elsewhere)} with NO RUN ON {taxonomy_id} but a run on "
            f"another taxonomy → at_source_sets names no taxonomy, so check "
            f"whether the node is meant to map to {taxonomy_id}. If it is, "
            f"run `annotation-transfer` against it; if not, the row is out "
            f"of scope for this taxonomy (still counted in the exit status)."
        )
    if rows and not missing:
        lines.append("All declared AT sources resolve to a run.")
    elif not checked:
        lines.append("No classical nodes in scope. Nothing to attempt.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m evidencell.at_metrics",
        description=(
            "Programmatic AT metrics tooling: migrate legacy CSVs to "
            "schema-compliant at_results.yaml; (later) populate "
            "MappingEdge.evidence[].metrics_by_level by lookup."
        ),
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_migrate = sub.add_parser(
        "migrate",
        help="Convert f1_*.csv in a run dir to at_results[*].yaml",
    )
    p_migrate.add_argument(
        "run_dir", type=Path, help="kb/annotation_transfer_runs/<run_id>/"
    )
    p_migrate.add_argument(
        "--taxonomy",
        default=None,
        help="Taxonomy ID (e.g. CCN20230722); read from manifest.yaml if omitted.",
    )

    p_migrate_all = sub.add_parser(
        "migrate-all",
        help="Migrate every run dir under kb/annotation_transfer_runs/.",
    )
    p_migrate_all.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Override the runs root (default: repo's kb/annotation_transfer_runs/).",
    )

    p_refresh = sub.add_parser(
        "refresh",
        help=(
            "Recompute metrics_by_level on every AT evidence item across "
            "kb/graphs/ using compute_edge_metrics(). Dry-run by default; "
            "pass --apply to write."
        ),
    )
    p_refresh.add_argument(
        "--apply",
        action="store_true",
        help="Write recomputed metrics back to the edge YAMLs.",
    )
    p_refresh.add_argument(
        "--kb-root",
        type=Path,
        default=None,
        help="Override the KB graphs root.",
    )

    p_cov = sub.add_parser(
        "at-coverage",
        help=(
            "Report AT-run coverage for classical nodes' declared "
            "at_source_sets. Scope: the named node ids, --region, or the "
            "whole KB. Every row is checked against TAXONOMY_ID only. "
            "Report-only; exits non-zero if any declared source has no run "
            "against it."
        ),
    )
    p_cov.add_argument("taxonomy_id")
    p_cov.add_argument("node_ids", nargs="*", metavar="node_id")
    p_cov.add_argument(
        "--region", default=None,
        help="Every classical node under kb/graphs/REGION/.",
    )

    args = parser.parse_args(argv)

    if args.cmd == "migrate":
        written = migrate_run(args.run_dir, taxonomy_id=args.taxonomy)
        for p in written:
            print(f"Wrote {p}")
        return 0 if written else 1

    if args.cmd == "migrate-all":
        results = migrate_all(args.root)
        total = sum(len(v) for v in results.values())
        for run, paths in results.items():
            print(f"{run}: {len(paths)} file(s)")
            for p in paths:
                print(f"  {p}")
        print(f"--- Total: {total} at_results YAML files written")
        return 0

    if args.cmd == "refresh":
        summary = refresh_kb(dry_run=not args.apply, kb_root=args.kb_root)
        print_refresh_report(summary)
        n_files = len(summary)
        n_edges = sum(len(v) for v in summary.values())
        mode = "APPLIED" if args.apply else "DRY-RUN (use --apply to write)"
        print(f"\n--- {n_edges} AT evidence items across {n_files} files. {mode}")
        return 0

    if args.cmd == "at-coverage":
        try:
            report = at_coverage(
                args.taxonomy_id, node_ids=args.node_ids, region=args.region,
            )
        except (ValueError, ATRunError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        print(format_at_coverage(report, args.taxonomy_id))
        # Non-zero when any declared source lacks a resolvable run, so the
        # check can gate a scripted pipeline. Report-only otherwise.
        return 1 if any(not r["run_ref"] for r in report["rows"]) else 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
