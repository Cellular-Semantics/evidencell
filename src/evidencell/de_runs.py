"""Differential expression run store: kb/de_runs/{run_id}/.

A DE run is an immutable snapshot of differential expression retrieved from
an external service (today CAP, via ``cap degs``). CAP results depend on the
server, the computation path (precomputed or on demand) and the seed, so they
cannot be recomputed on demand; they are stored, and looked up by key.

Layout, mirroring kb/annotation_transfer_runs/:

    kb/de_runs/{run_id}/
      manifest.yaml       DifferentialExpressionRun
      de_results.yaml     DifferentialExpressionResultSet
      raw/cap_degs.json   the tool output, verbatim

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
import shutil
import sqlite3
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import yaml

from evidencell import paths
from evidencell._models import (
    DifferentialExpressionResultSet,
    DifferentialExpressionRun,
)

RAW_RELPATH = "raw/cap_degs.json"
ALL_OTHER_CELLS = "all other cells"

_COMPUTATION = {"on-demand": "ON_DEMAND", "precomputed": "PRECOMPUTED"}
_SORT_BY = {"log_fold_change": "LOG_FOLD_CHANGE", "score": "SCORE", "p_value": "P_VALUE"}


class DERunError(RuntimeError):
    """A DE run could not be imported or read."""


# ── Import ───────────────────────────────────────────────────────────────────


def _resolve_labels(con: sqlite3.Connection, labels: set[str]) -> dict[str, str]:
    """Map taxonomy labels to accessions; every label must resolve."""
    found: dict[str, str] = {}
    for label in sorted(labels):
        rows = con.execute("SELECT node_id FROM nodes WHERE label = ?", (label,)).fetchall()
        if len(rows) == 1:
            found[label] = rows[0][0]
    missing = sorted(labels - found.keys())
    if missing:
        raise DERunError(
            f"{len(missing)} label(s) are not exactly one node of the taxonomy: "
            f"{missing[:10]}{' …' if len(missing) > 10 else ''}. Is taxonomy_id right?"
        )
    return found


def _resolve_genes(con: sqlite3.Connection, names: set[str], taxonomy_id: str) -> dict[str, dict]:
    """Gene name → {ncbi_gene_id, symbol} for names that resolve to one gene
    with an NCBI ID. Others keep name_in_source only."""
    from evidencell.gene_identity import resolve_names

    out: dict[str, dict] = {}
    for name, match in resolve_names(con, sorted(names), taxonomy_id=taxonomy_id).items():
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


def import_cap_degs(
    raw_json: Path,
    *,
    run_id: str,
    dataset_accession: str,
    tool: str,
    dataset_name: str | None = None,
    taxonomy_id: str | None = None,
    dataset_scope: str | None = None,
    notes: str | None = None,
    runs_root: Path | None = None,
) -> Path:
    """Store one ``cap degs`` JSON output as a new run. Returns the run dir.

    With ``taxonomy_id``, every cell set label (and comparator label) must be
    exactly one node of that taxonomy, and gene names are resolved through
    the taxonomy's gene identity tables.
    """
    runs_root = runs_root or paths.de_runs_dir()
    run_dir = runs_root / run_id
    if run_dir.exists():
        raise DERunError(f"{run_dir} exists. DE runs are immutable; import under a new run id.")

    raw = json.loads(Path(raw_json).read_text(encoding="utf-8"))
    for key in ("labelset", "sort_by", "rows"):
        if key not in raw:
            raise DERunError(f"{raw_json}: not `cap degs` JSON output (no {key!r}).")
    sort_by = _SORT_BY.get(raw["sort_by"])
    if sort_by is None:
        raise DERunError(f"{raw_json}: unknown sort_by {raw['sort_by']!r}.")

    raw_rows = raw["rows"]
    comparators = {r.get("compared_to") or ALL_OTHER_CELLS for r in raw_rows}
    accessions: dict[str, str] = {}
    genes: dict[str, dict] = {}
    if taxonomy_id:
        from evidencell.taxonomy_db import TaxonomyDB, require_taxonomy_db

        con = TaxonomyDB(require_taxonomy_db(taxonomy_id))._connect()
        try:
            labels = {r["cell_type"] for r in raw_rows}
            labels |= {c for c in comparators if not c.startswith("all other")}
            accessions = _resolve_labels(con, labels)
            genes = _resolve_genes(con, {r["gene"] for r in raw_rows}, taxonomy_id)
        finally:
            con.close()

    rows: list[dict] = []
    rank: dict[tuple[str, str], int] = {}
    for r in raw_rows:
        comparator = r.get("compared_to") or ALL_OTHER_CELLS
        key = (r["cell_type"], comparator)
        rank[key] = rank.get(key, 0) + 1
        computation = _COMPUTATION.get(str(r.get("method", "")).lower())
        if computation is None:
            raise DERunError(f"{raw_json}: unknown CAP method {r.get('method')!r}.")
        row = {
            "source_label": r["cell_type"],
            "source_accession": accessions.get(r["cell_type"]),
            "comparator_label": comparator,
            "comparator_accession": accessions.get(comparator),
            "n_cells": r.get("n_cells"),
            "gene": {"name_in_source": r["gene"], **genes.get(r["gene"], {})},
            "rank": rank[key],
            "log_fold_change": r.get("logFC"),
            "score": r.get("score"),
            "p_value": r.get("pValue"),
            "computation": computation,
        }
        rows.append({k: v for k, v in row.items() if v is not None})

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
    DifferentialExpressionRun(**manifest)
    DifferentialExpressionResultSet(**results)

    (run_dir / "raw").mkdir(parents=True)
    shutil.copyfile(raw_json, run_dir / RAW_RELPATH)
    _dump(run_dir / "manifest.yaml", manifest)
    _dump(run_dir / "de_results.yaml", results)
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
    several runs do, the latest by run id is used and ``alternatives`` lists
    the others.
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
    for run_dir in sorted(p for p in runs_root.iterdir() if p.is_dir()):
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
    """DE rows for one cell set, by label (with dataset and labelset) or by
    taxonomy accession. ``comparator`` is a comparator label, a comparator
    accession or ``"all other cells"``; None means all other cells.

    ``sort_by`` (LOG_FOLD_CHANGE / SCORE / P_VALUE) picks the ranking. The two
    rankings can tell different stories, so when matching runs differ in
    ranking and none is asked for, this raises rather than choose one."""
    if not source_label and not source_accession:
        raise ValueError("lookup needs source_label or source_accession")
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
    chosen = sorted(hits)[-1]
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
    look.add_argument("--sort-by", choices=sorted(_SORT_BY.values()))
    look.add_argument("--top", type=int, default=20)

    args = ap.parse_args(argv)
    try:
        if args.cmd == "import":
            run_dir = import_cap_degs(
                args.raw_json, run_id=args.run_id, dataset_accession=args.dataset,
                tool=args.tool, dataset_name=args.dataset_name, taxonomy_id=args.taxonomy_id,
                dataset_scope=args.dataset_scope, notes=args.notes,
            )
            print(f"Wrote {run_dir}")
            return 0
        result = lookup(
            source_label=args.label, source_accession=args.accession, comparator=args.vs,
            dataset_accession=args.dataset, labelset=args.labelset, sort_by=args.sort_by,
        )
    except DERunError as exc:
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
