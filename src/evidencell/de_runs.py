"""Differential expression run store: kb/de_runs/{run_id}/.

A DE run is an immutable snapshot of differential expression for cell sets
of one single-cell dataset. DE from an external service or a costly
computation can't be reproduced on demand, so it is stored and looked up by
key. The store is source-neutral; importers are per source. The one importer
today reads ``cap degs`` output (CAP, via the cap-tools plugin).

Layout, mirroring kb/annotation_transfer_runs/:

    kb/de_runs/{run_id}/
      manifest.yaml       DifferentialExpressionRun
      de_results.yaml     DifferentialExpressionResultSet
      raw/                the tool output, verbatim

Rules (CLAUDE_dev.md, "Node access principles"):

- Importing never overwrites a run. A new retrieval is a new run.
- Nodes never record run ids. A MarkerSource names dataset_accession,
  labelset, source_label and comparator; :func:`lookup` finds the run.
- A run that cannot be read is an error, not a skip.
- Nothing here writes to kb/taxonomy, so a taxonomy flush and re-ingest
  cannot remove DE evidence.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import yaml
from pydantic import ValidationError

from evidencell import paths
from evidencell._models import (
    DifferentialExpressionResultSet,
    DifferentialExpressionRun,
)

RAW_RELPATH = "raw/cap_degs.json"
ALL_OTHER_CELLS = "all other cells"

# DERanking value → (cap degs sort_by, row field, highest first?)
_RANKINGS = {
    "LOG_FOLD_CHANGE": ("log_fold_change", "logFC", True),
    "SCORE": ("score", "score", True),
    "P_VALUE": ("p_value", "pValue", False),
}


class DERunError(RuntimeError):
    """A DE run could not be imported or read."""


# ── Import ───────────────────────────────────────────────────────────────────


def _resolve_labels(db, labels: set[str], level: str) -> dict[str, str]:
    """Map labels to accessions at one taxonomy level; every label must resolve."""
    found: dict[str, str] = {}
    for label in sorted(labels):
        nodes = db.get_nodes_by_label(label, level)
        if len(nodes) == 1:
            found[label] = nodes[0]["node_id"]
    missing = sorted(labels - found.keys())
    if missing:
        raise DERunError(
            f"{len(missing)} label(s) are not exactly one {level!r} node of the taxonomy: "
            f"{missing[:10]}{' …' if len(missing) > 10 else ''}. Are taxonomy_id and the "
            "labelset right?"
        )
    return found


def _resolve_genes(db, names: set[str]) -> dict[str, dict]:
    """Gene name → {ncbi_gene_id, symbol} for names that resolve to one gene
    with an NCBI ID. Others keep name_in_source only."""
    out: dict[str, dict] = {}
    for name, match in db.resolve_gene_names(sorted(names)).items():
        gene = match.gene
        if gene is not None and gene.ncbi_gene_id and gene.label:
            out[name] = {"ncbi_gene_id": gene.ncbi_gene_id, "symbol": gene.label}
    return out


def _missing_entries(raw: dict) -> list[dict]:
    missing = raw.get("missing")
    if not missing or isinstance(missing, int):
        return []
    if isinstance(missing, dict):
        return [{"source_label": k, "reason": str(v)} for k, v in missing.items()]
    entries = []
    for item in missing:
        if isinstance(item, dict):
            label = item.get("cell_type") or item.get("label") or item.get("source_label")
            entries.append({"source_label": str(label), "reason": str(item.get("reason", ""))})
        else:
            entries.append({"source_label": str(item)})
    return entries


def _labels_of(entries) -> set[str]:
    """Cell type labels named in a cap degs list such as ``fellback``."""
    out = set()
    for item in entries or []:
        if isinstance(item, dict):
            item = item.get("cell_type") or item.get("label") or item.get("source_label")
        if item:
            out.add(str(item))
    return out


def _comparators(raw: dict, raw_json: Path) -> list[str]:
    """The comparator of each row.

    A row's own ``compared_to`` wins; otherwise the file's top-level
    ``compared_to``; otherwise all other cells. A row that disagrees with the
    top level, or a cell type CAP lists under ``fellback`` (the requested
    comparator could not be used) whose rows don't say what they were
    compared to, is refused: the comparator would be guessed.
    """
    top = raw.get("compared_to") or None
    fellback = _labels_of(raw.get("fellback"))
    out = []
    for r in raw["rows"]:
        own = r.get("compared_to") or None
        if own is None and r["cell_type"] in fellback:
            raise DERunError(
                f"{raw_json}: {r['cell_type']!r} is listed under fellback but its rows "
                "do not say what it was compared to."
            )
        if own and top and own != top and r["cell_type"] not in fellback:
            raise DERunError(
                f"{raw_json}: a {r['cell_type']!r} row is compared to {own!r} but the "
                f"file says compared_to {top!r}."
            )
        out.append(own or top or ALL_OTHER_CELLS)
    return out


def _ranks(raw_rows: list[dict], comparators: list[str], sort_by: str,
           raw_json: Path) -> list[int]:
    """Rank of each row within its (cell set, comparator), computed here from
    the ``sort_by`` metric. The file's row order is not trusted."""
    _, metric, highest_first = _RANKINGS[sort_by]
    groups: dict[tuple[str, str], list[int]] = {}
    for i, (r, comparator) in enumerate(zip(raw_rows, comparators)):
        if not isinstance(r.get(metric), (int, float)):
            raise DERunError(f"{raw_json}: a row has no numeric {metric!r} to rank by.")
        groups.setdefault((r["cell_type"], comparator), []).append(i)
    ranks = [0] * len(raw_rows)
    for (label, comparator), idx in groups.items():
        methods = {raw_rows[i]["method"] for i in idx}
        if len(methods) > 1:
            raise DERunError(
                f"{raw_json}: {label!r} vs {comparator!r} mixes methods {sorted(methods)}; "
                "values from different methods can't be ranked together."
            )
        # Stable sort: ties keep file order.
        idx = sorted(idx, key=lambda i: raw_rows[i][metric], reverse=highest_first)
        for rank, i in enumerate(idx, start=1):
            ranks[i] = rank
    return ranks


def import_cap_degs(
    raw_json: Path,
    *,
    run_id: str,
    dataset_accession: str,
    tool: str,
    sort_by: str,
    dataset_name: str | None = None,
    taxonomy_id: str | None = None,
    dataset_scope: str | None = None,
    notes: str | None = None,
    runs_root: Path | None = None,
) -> Path:
    """Store one ``cap degs`` JSON output as a new run. Returns the run dir.

    ``sort_by`` (LOG_FOLD_CHANGE / SCORE / P_VALUE) is the ranking the curator
    chose. It is required, must match the ranking CAP was asked for (a tool's
    default can change), and is recorded on the run. Ranks are computed from
    that metric, not taken from the file's row order.

    With ``taxonomy_id``, every cell set label (and comparator label) must be
    exactly one node of that taxonomy at the labelset's level, and gene names
    are resolved through the taxonomy's gene identity tables.

    The run is written to a temporary directory and renamed into place, so a
    failed import leaves nothing behind.
    """
    if sort_by not in _RANKINGS:
        raise DERunError(f"sort_by must be one of {sorted(_RANKINGS)}, not {sort_by!r}.")
    runs_root = runs_root or paths.de_runs_dir()
    run_dir = runs_root / run_id
    if run_dir.exists():
        raise DERunError(f"{run_dir} exists. DE runs are immutable; import under a new run id.")

    try:
        raw = json.loads(Path(raw_json).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise DERunError(f"Cannot read {raw_json}: {exc}") from exc
    for key in ("labelset", "sort_by", "rows"):
        if key not in raw:
            raise DERunError(f"{raw_json}: not `cap degs` JSON output (no {key!r}).")
    if raw["sort_by"] != _RANKINGS[sort_by][0]:
        raise DERunError(
            f"{raw_json} is ranked by {raw['sort_by']!r}, not {sort_by}. Re-run "
            f"`cap degs --sort-by {_RANKINGS[sort_by][0]}` or pass the ranking it used."
        )

    raw_rows = raw["rows"]
    for r in raw_rows:
        for key in ("cell_type", "gene", "method"):
            if not r.get(key):
                raise DERunError(f"{raw_json}: a row has no {key!r}.")
    comparators = _comparators(raw, raw_json)
    ranks = _ranks(raw_rows, comparators, sort_by, raw_json)

    accessions: dict[str, str] = {}
    genes: dict[str, dict] = {}
    if taxonomy_id:
        from evidencell.expression_cache import ExpressionUnavailable
        from evidencell.taxonomy_db import (
            TaxonomyDB,
            TaxonomyDBUnavailable,
            require_taxonomy_db,
        )

        try:
            db = TaxonomyDB(require_taxonomy_db(taxonomy_id))
            labels = {r["cell_type"] for r in raw_rows}
            labels |= {c for c in comparators if c != ALL_OTHER_CELLS}
            accessions = _resolve_labels(db, labels, raw["labelset"])
            genes = _resolve_genes(db, {r["gene"] for r in raw_rows})
        except (TaxonomyDBUnavailable, ExpressionUnavailable) as exc:
            raise DERunError(f"taxonomy {taxonomy_id}: {exc}") from exc

    rows: list[dict] = []
    for r, comparator, rank in zip(raw_rows, comparators, ranks):
        row = {
            "source_label": r["cell_type"],
            "source_accession": accessions.get(r["cell_type"]),
            "comparator_label": comparator,
            "comparator_accession": accessions.get(comparator),
            "n_cells": r.get("n_cells"),
            "gene": {"name_in_source": r["gene"], **genes.get(r["gene"], {})},
            "rank": rank,
            "log_fold_change": r.get("logFC"),
            "score": r.get("score"),
            "p_value": r.get("pValue"),
            "method": r["method"],
        }
        rows.append({k: v for k, v in row.items() if v is not None})
    rows.sort(key=lambda r: (r["source_label"], r["comparator_label"], r["rank"]))

    manifest = {
        "id": run_id,
        "record_type": "DifferentialExpressionRun",
        "dataset_accession": dataset_accession,
        "dataset_name": dataset_name,
        "labelset": raw["labelset"],
        "taxonomy_id": taxonomy_id,
        "dataset_scope": dataset_scope,
        "tool": tool,
        "sort_by": sort_by,
        "max_pvalue": raw.get("max_pvalue"),
        "limit": raw.get("limit"),
        "seed": raw.get("seed"),
        "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "raw_output": RAW_RELPATH,
        "missing": _missing_entries(raw) or None,
        "notes": notes,
    }
    manifest = {k: v for k, v in manifest.items() if v is not None}
    results = {"run_id": run_id, "rows": rows}

    # Validate against the schema before anything touches disk.
    try:
        DifferentialExpressionRun(**manifest)
        DifferentialExpressionResultSet(**results)
    except ValidationError as exc:
        raise DERunError(f"run {run_id} does not conform to the schema: {exc}") from exc

    runs_root.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".{run_id}.", dir=runs_root))
    try:
        (tmp / "raw").mkdir()
        shutil.copyfile(raw_json, tmp / RAW_RELPATH)
        _dump(tmp / "manifest.yaml", manifest)
        _dump(tmp / "de_results.yaml", results)
        if run_dir.exists():
            raise DERunError(f"{run_dir} appeared during import; not overwriting it.")
        os.rename(tmp, run_dir)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return run_dir


def _dump(path: Path, data: dict) -> None:
    path.write_text(
        yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100),
        encoding="utf-8",
    )


# ── Lookup ───────────────────────────────────────────────────────────────────


@dataclass
class DELookup:
    """Rows for one cell set and comparator, from the run that supplied them.

    ``run_id`` is None when no run holds the cell set (status NO_RUN). When
    several runs do, the latest by ``retrieved_at`` is used and
    ``alternatives`` lists the others.
    """

    run_id: str | None
    rows: list[dict] = field(default_factory=list)
    manifest: dict = field(default_factory=dict)
    alternatives: list[str] = field(default_factory=list)

    @property
    def status(self) -> str:
        return "OK" if self.run_id else "NO_RUN"


def _read(path: Path) -> dict:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise DERunError(f"Cannot read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise DERunError(f"{path} is not a mapping.")
    return data


def iter_runs(runs_root: Path | None = None):
    """Yield (manifest, results) for every run. Unreadable runs raise."""
    runs_root = runs_root or paths.de_runs_dir()
    if not runs_root.is_dir():
        return
    # Dot-directories are imports in progress (or killed mid-write), not runs.
    for run_dir in sorted(p for p in runs_root.iterdir()
                          if p.is_dir() and not p.name.startswith(".")):
        manifest_path = run_dir / "manifest.yaml"
        results_path = run_dir / "de_results.yaml"
        if not manifest_path.is_file() or not results_path.is_file():
            raise DERunError(f"{run_dir} lacks manifest.yaml or de_results.yaml.")
        yield _read(manifest_path), _read(results_path)


def lookup(
    *,
    source_label: str | None = None,
    source_accession: str | None = None,
    comparator: str | None = None,
    dataset_accession: str | None = None,
    labelset: str | None = None,
    sort_by: str | None = None,
    runs_root: Path | None = None,
) -> DELookup:
    """DE rows for one cell set, by label (with ``dataset_accession``, and
    ``labelset`` if the dataset has several) or by taxonomy accession. ``comparator`` is a comparator label, a comparator
    accession or ``"all other cells"``; None means all other cells.

    ``sort_by`` (LOG_FOLD_CHANGE / SCORE / P_VALUE) picks the ranking. The two
    rankings can tell different stories, so when matching runs differ in
    ranking and none is asked for, this raises rather than choose one."""
    if not source_label and not source_accession:
        raise ValueError("lookup needs source_label or source_accession")
    if source_label and not dataset_accession:
        # A label means nothing outside its dataset.
        raise ValueError("lookup by source_label needs dataset_accession")
    wanted_comparator = comparator or ALL_OTHER_CELLS

    hits: dict[str, tuple[dict, list[dict]]] = {}
    for manifest, results in iter_runs(runs_root):
        if dataset_accession and manifest.get("dataset_accession") != dataset_accession:
            continue
        if labelset and manifest.get("labelset") != labelset:
            continue
        if sort_by and manifest.get("sort_by") != sort_by:
            continue
        rows = [
            r for r in results.get("rows") or []
            if (source_label and r.get("source_label") == source_label
                or source_accession and r.get("source_accession") == source_accession)
            and wanted_comparator in (r.get("comparator_label"), r.get("comparator_accession"))
        ]
        if rows:
            hits[manifest["id"]] = (manifest, sorted(rows, key=lambda r: r["rank"]))

    if not hits:
        return DELookup(None)
    rankings = sorted({m.get("sort_by") for m, _ in hits.values()})
    if len(rankings) > 1:
        raise DERunError(
            f"DE for {source_label or source_accession!r} vs {wanted_comparator!r} exists "
            f"ranked by {rankings} (runs {sorted(hits)}); pass sort_by to choose."
        )
    chosen = max(hits, key=lambda rid: (str(hits[rid][0].get("retrieved_at", "")), rid))
    others = sorted(set(hits) - {chosen})
    if others:
        print(
            f"WARNING: DE for {source_label or source_accession!r} vs {wanted_comparator!r} "
            f"is in {len(hits)} runs; using latest {chosen!r} (others: {others}).",
            file=sys.stderr,
        )
    manifest, rows = hits[chosen]
    return DELookup(chosen, rows, manifest, others)


# ── CLI ──────────────────────────────────────────────────────────────────────


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evidencell.de_runs")
    sub = ap.add_subparsers(dest="cmd", required=True)

    imp = sub.add_parser("import", help="store `cap degs` JSON output as a new run")
    imp.add_argument("raw_json", type=Path)
    imp.add_argument("--run-id", required=True)
    imp.add_argument("--dataset", required=True, help="dataset URL or accession")
    imp.add_argument("--tool", required=True, help='e.g. "cap-client 0.4.0 (cap degs)"')
    imp.add_argument("--sort-by", required=True, choices=sorted(_RANKINGS),
                     help="the ranking chosen; must match the cap degs --sort-by used")
    imp.add_argument("--dataset-name")
    imp.add_argument("--taxonomy-id")
    imp.add_argument("--dataset-scope")
    imp.add_argument("--notes")

    look = sub.add_parser("lookup", help="DE rows for one cell set and comparator")
    group = look.add_mutually_exclusive_group(required=True)
    group.add_argument("--label")
    group.add_argument("--accession")
    look.add_argument("--vs", help="comparator label or accession (default: all other cells)")
    look.add_argument("--dataset")
    look.add_argument("--labelset")
    look.add_argument("--sort-by", choices=sorted(_RANKINGS))
    look.add_argument("--top", type=int, default=20)

    args = ap.parse_args(argv)
    try:
        if args.cmd == "import":
            run_dir = import_cap_degs(
                args.raw_json, run_id=args.run_id, dataset_accession=args.dataset,
                tool=args.tool, sort_by=args.sort_by, dataset_name=args.dataset_name, taxonomy_id=args.taxonomy_id,
                dataset_scope=args.dataset_scope, notes=args.notes,
            )
            print(f"Wrote {run_dir}")
            return 0
        result = lookup(
            source_label=args.label, source_accession=args.accession, comparator=args.vs,
            dataset_accession=args.dataset, labelset=args.labelset, sort_by=args.sort_by,
        )
    except (DERunError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if result.run_id is None:
        print(f"NO_RUN: no DE run holds {args.label or args.accession!r} "
              f"vs {args.vs or ALL_OTHER_CELLS!r}.", file=sys.stderr)
        return 1
    print(yaml.safe_dump(
        {"run_id": result.run_id, "sort_by": result.manifest.get("sort_by"),
         "dataset": result.manifest.get("dataset_accession"),
         "rows": result.rows[: args.top]},
        sort_keys=False, allow_unicode=True, width=100,
    ), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
