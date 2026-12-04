"""Annotation-transfer run catalogue: what each stored run contains, read loudly.

Every consumer of AT runs (the run resolver, ``at-coverage``, the
consistency check, the reverse index) reads runs through :func:`scan_runs`,
so they all see the same thing and none of them skips a run it can't read.

- :func:`scan_runs`: run id → :class:`RunSummary` (dataset, target
  taxonomy, result files and their rows). Raises :class:`ATRunError` naming
  every unreadable run; it never skips one.
- :func:`label_status`: is a label in a run, and if not, how close is it
  (decorated, combined, absent)?
- :func:`check_at_consistency`: for a KB document, every AT evidence item
  and every ``at_source_sets`` entry checked against the runs (#288).
- :func:`at_landing`: reverse index, atlas accession → AT rows landing on it.

Principles: CLAUDE_dev.md, "Node access principles" (loud failures; facts
reachable from the node, not only through mapping edges).
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from evidencell import paths

CANONICAL_RESULTS = "at_results.yaml"

ERROR = "ERROR"
WARN = "WARN"

# Label statuses.
OK = "OK"
DECORATED = "DECORATED"      # bare label is in the run; a trailing "(…)" was added
COMBINED = "COMBINED"        # "A + B" / "A / B", every part in the run
NOT_IN_RUN = "NOT_IN_RUN"

_TRAILING_NOTE = re.compile(r"\s*\([^()]*\)\s*$")
F1_TOLERANCE = 0.005
_COMBINERS = re.compile(r"\s+(?:\+|/)\s+")


class ATRunError(RuntimeError):
    """An AT run can't be read, or which of its result files to read is not stated."""


@dataclass(frozen=True)
class RunSummary:
    run_id: str
    dataset_accession: str | None
    target_taxonomy: str | None
    # result file (relative to the run dir) → its rows, as stored
    rows_by_file: dict[str, tuple[dict, ...]] = field(default_factory=dict)

    def default_file(self) -> str | None:
        """The file read when none is named: ``at_results.yaml``, or the only
        file. None when several variant files exist and none is canonical."""
        if CANONICAL_RESULTS in self.rows_by_file:
            return CANONICAL_RESULTS
        if len(self.rows_by_file) == 1:
            return next(iter(self.rows_by_file))
        return None

    def rows(self, relpath: str | None = None) -> tuple[dict, ...]:
        """Rows of ``relpath`` (default: :meth:`default_file`). Raises
        :class:`ATRunError` when the file is absent or the default is ambiguous."""
        chosen = relpath or self.default_file()
        if chosen is None:
            raise ATRunError(
                f"AT run {self.run_id} has several result files "
                f"{sorted(self.rows_by_file)} and no {CANONICAL_RESULTS}; name the "
                "one meant (f1_source_relpath on the evidence item)."
            )
        if chosen not in self.rows_by_file:
            raise ATRunError(
                f"AT run {self.run_id} has no result file {chosen!r} "
                f"(has {sorted(self.rows_by_file)})."
            )
        return self.rows_by_file[chosen]

    def labels(self, relpath: str | None = None) -> frozenset[str]:
        return frozenset(r.get("source_label") for r in self.rows(relpath)
                         if r.get("source_label"))

    def all_labels(self) -> frozenset[str]:
        return frozenset(r.get("source_label") for rows in self.rows_by_file.values()
                         for r in rows if r.get("source_label"))


def runs_root_default() -> Path:
    return paths.repo_root() / "kb" / "annotation_transfer_runs"


_CACHE: dict[Path, tuple[tuple, dict[str, RunSummary]]] = {}


def _stamp(runs_root: Path) -> tuple:
    files = sorted(runs_root.glob("*/manifest.yaml")) + sorted(
        runs_root.glob("*/at_results*.yaml"))
    dirs = sorted(p.name for p in runs_root.iterdir() if p.is_dir())
    return tuple(dirs), tuple((str(p), p.stat().st_mtime_ns) for p in files)


def scan_runs(runs_root: Path | None = None) -> dict[str, RunSummary]:
    """Every AT run under ``runs_root``, keyed by run directory name.

    Raises :class:`ATRunError` listing every run directory that has no
    manifest, an unparseable manifest, a manifest ``id`` that differs from
    its directory name, no result file, or an unparseable result file.
    Nothing is skipped: a run that can't be read can't be ruled out either.
    Cached per process, keyed on the files' mtimes.
    """
    runs_root = runs_root or runs_root_default()
    if not runs_root.is_dir():
        return {}
    stamp = _stamp(runs_root)
    cached = _CACHE.get(runs_root)
    if cached and cached[0] == stamp:
        return cached[1]

    runs: dict[str, RunSummary] = {}
    problems: list[str] = []
    for run_dir in sorted(p for p in runs_root.iterdir()
                          if p.is_dir() and not p.name.startswith(".")):
        manifest_path = run_dir / "manifest.yaml"
        if not manifest_path.is_file():
            problems.append(f"{run_dir.name}: no manifest.yaml")
            continue
        try:
            manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError) as exc:
            problems.append(f"{run_dir.name}: manifest.yaml unreadable ({exc})")
            continue
        if not isinstance(manifest, dict):
            problems.append(f"{run_dir.name}: manifest.yaml is not a mapping")
            continue
        if manifest.get("id") and manifest["id"] != run_dir.name:
            problems.append(f"{run_dir.name}: manifest id is {manifest['id']!r}")
            continue
        rows_by_file: dict[str, tuple[dict, ...]] = {}
        for results_path in sorted(run_dir.glob("at_results*.yaml")):
            try:
                doc = yaml.safe_load(results_path.read_text(encoding="utf-8")) or {}
            except (OSError, yaml.YAMLError) as exc:
                problems.append(f"{run_dir.name}: {results_path.name} unreadable ({exc})")
                continue
            rows = doc.get("rows") if isinstance(doc, dict) else None
            if not isinstance(rows, list):
                problems.append(f"{run_dir.name}: {results_path.name} has no rows list")
                continue
            rows_by_file[results_path.name] = tuple(r for r in rows if isinstance(r, dict))
        if not rows_by_file:
            problems.append(
                f"{run_dir.name}: no readable at_results*.yaml (run "
                f"`uv run python -m evidencell.at_metrics migrate {run_dir}`)"
            )
            continue
        runs[run_dir.name] = RunSummary(
            run_id=run_dir.name,
            dataset_accession=manifest.get("source_dataset_accession"),
            target_taxonomy=manifest.get("target_taxonomy_id"),
            rows_by_file=rows_by_file,
        )
    if problems:
        raise ATRunError(
            f"{len(problems)} AT run(s) under {runs_root} can't be read:\n  "
            + "\n  ".join(problems)
        )
    _CACHE[runs_root] = (stamp, runs)
    return runs


# ── Labels ───────────────────────────────────────────────────────────────────


def label_status(label: str, labels: frozenset[str] | set[str]) -> str:
    """How ``label`` relates to a run's labels: OK, DECORATED (a trailing
    parenthetical was added to a label the run has), COMBINED (every part of
    "A + B" or "A / B" is in the run) or NOT_IN_RUN."""
    if label in labels:
        return OK
    bare = _TRAILING_NOTE.sub("", label).strip()
    if bare != label and bare in labels:
        return DECORATED
    parts = [p.strip() for p in _COMBINERS.split(bare)]
    if len(parts) > 1 and all(p in labels for p in parts):
        return COMBINED
    return NOT_IN_RUN


def close_labels(label: str, labels, n: int = 3) -> list[str]:
    bare = _TRAILING_NOTE.sub("", label).strip()
    return difflib.get_close_matches(bare, sorted(labels), n=n, cutoff=0.5)


# ── Consistency check (#288) ─────────────────────────────────────────────────


@dataclass(frozen=True)
class ATFinding:
    severity: str
    category: str
    where: str      # node id or edge id
    label: str
    message: str

    def __str__(self) -> str:
        return f"[{self.category}] {self.where} ({self.label!r}): {self.message}"

    @property
    def key(self) -> tuple[str, str, str]:
        """Identity across edits of a file: (category, where, label)."""
        return self.category, self.where, self.label


def _at_items(doc: dict):
    """(edge id, evidence item) for every ANNOTATION_TRANSFER item."""
    for edge in doc.get("edges") or []:
        if not isinstance(edge, dict):
            continue
        for item in edge.get("evidence") or []:
            if isinstance(item, dict) and item.get("evidence_type") == "ANNOTATION_TRANSFER":
                yield str(edge.get("id")), item


def _source_sets(doc: dict):
    for node in doc.get("nodes") or []:
        if not isinstance(node, dict):
            continue
        for entry in node.get("at_source_sets") or []:
            if isinstance(entry, dict):
                yield str(node.get("id")), entry


def check_at_consistency(doc: dict, runs_root: Path | None = None) -> list[ATFinding]:
    """Check AT evidence items and ``at_source_sets`` entries against the runs.

    Evidence item with a ``run_ref``: the run exists; its dataset equals the
    item's ``source_dataset_accession``; the result file is named when the
    run has several; ``source_cluster_label`` is in that file. An item with
    no ``run_ref`` is checked against every run of its dataset, and is a
    warning when there is none (imported results, not traceable to a stored
    run).

    ``at_source_sets`` entry: when runs of its dataset exist, one of them has
    exactly ``source_label`` (the run resolver matches exactly). No run at
    all is not an inconsistency: ``at-coverage`` reports it.

    Severity: ERROR for anything that makes the cited numbers untraceable or
    a lookup fail; WARN for a decorated or combined label (readable, but not
    the run's key) and for items with no stored run.
    """
    findings: list[ATFinding] = []
    items = list(_at_items(doc))
    entries = list(_source_sets(doc))
    if not items and not entries:
        return findings
    try:
        runs = scan_runs(runs_root)
    except ATRunError as exc:
        return [ATFinding(ERROR, "RUN_UNREADABLE", "-", "-", str(exc))]

    by_dataset: dict[str, list[RunSummary]] = {}
    for run in runs.values():
        by_dataset.setdefault(run.dataset_accession, []).append(run)

    def add(sev, cat, where, label, msg):
        findings.append(ATFinding(sev, cat, where, label, msg))

    def label_findings(where, label, labels, context):
        status = label_status(label, labels)
        if status == DECORATED:
            add(WARN, DECORATED, where, label,
                f"label {label!r} is {context}'s {_TRAILING_NOTE.sub('', label).strip()!r} "
                "plus a note; the run's label is the key.")
        elif status == COMBINED:
            add(WARN, COMBINED, where, label,
                f"label {label!r} combines labels of {context}; each part is there.")
        elif status == NOT_IN_RUN:
            hint = close_labels(label, labels)
            add(ERROR, NOT_IN_RUN, where, label,
                f"label {label!r} is not in {context}"
                + (f" (close: {hint})" if hint else "") + ".")

    for where, item in items:
        label = item.get("source_cluster_label")
        dataset = item.get("source_dataset_accession")
        run_ref = item.get("run_ref")
        if not label:
            continue
        if run_ref:
            run = runs.get(run_ref)
            if run is None:
                add(ERROR, "RUN_MISSING", where, label, f"run_ref {run_ref!r} has no run.")
                continue
            if dataset and run.dataset_accession and dataset != run.dataset_accession:
                add(ERROR, "DATASET_MISMATCH", where, label,
                    f"source_dataset_accession {dataset!r} but run {run_ref} is of "
                    f"{run.dataset_accession!r}.")
            relpath = item.get("f1_source_relpath")
            try:
                labels = run.labels(relpath)
            except ATRunError as exc:
                add(ERROR, "VARIANT_UNSTATED" if relpath is None else "RESULT_FILE_MISSING",
                    where, label, str(exc))
                continue
            label_findings(where, label, labels, f"run {run_ref}")
            if label_status(label, labels) in (OK, DECORATED):
                bare = label if label in labels else _TRAILING_NOTE.sub("", label).strip()
                for msg in _metric_mismatches(item, run.rows(relpath), bare):
                    add(ERROR, "METRICS_MISMATCH", where, label, msg)
            continue
        if not dataset and not item.get("source_cell_set_accession"):
            add(ERROR, "NO_DATASET", where, label,
                "AT evidence names neither source_dataset_accession nor "
                "source_cell_set_accession.")
            continue
        dataset_runs = by_dataset.get(dataset, []) if dataset else []
        if not dataset_runs:
            add(WARN, "NO_RUN", where, label,
                f"no stored AT run of {dataset or item.get('source_cell_set_accession')!r}; "
                "the numbers can't be traced to a run.")
            continue
        labels = frozenset().union(*(r.all_labels() for r in dataset_runs))
        label_findings(where, label, labels, f"the runs of {dataset}")

    for where, entry in entries:
        dataset, label = entry.get("dataset_accession"), entry.get("source_label")
        if not dataset or not label:
            continue
        dataset_runs = by_dataset.get(dataset, [])
        if not dataset_runs:
            continue
        labels = frozenset().union(*(r.all_labels() for r in dataset_runs))
        if label in labels:
            continue
        hint = close_labels(label, labels)
        add(ERROR, "LABEL_NOT_MATCHED", where, label,
            f"at_source_sets label {label!r} is in no run of {dataset}; the run "
            "lookup matches exactly" + (f" (close: {hint})" if hint else "") + ".")
    return findings


def _metric_mismatches(item: dict, rows: tuple[dict, ...], label: str) -> list[str]:
    """Each ``metrics_by_level`` entry must be a row of the run: same label,
    level and target, F1 within F1_TOLERANCE. Entries without an F1 are not
    compared."""
    out = []
    for m in item.get("metrics_by_level") or []:
        if not isinstance(m, dict) or m.get("f1_score") is None:
            continue
        level = m.get("taxonomy_level")
        acc, name = m.get("best_target_accession"), m.get("best_target_name")
        at_level = [r for r in rows if r.get("source_label") == label
                    and r.get("taxonomy_level") == level]
        match = [r for r in at_level
                 if (acc and r.get("target_accession") == acc)
                 or (not acc and name and r.get("target_name") == name)]
        target = acc or name
        if not match:
            best = max(at_level, key=lambda r: r.get("f1") or 0, default=None)
            out.append(
                f"{level} {target} F1 {m['f1_score']:.3f} is not a row of the run"
                + (f"; the run's best there is {best.get('target_accession')} "
                   f"F1 {best.get('f1') or 0:.3f}" if best else
                   f"; the run has no {level} row for {label!r}") + "."
            )
        elif abs((match[0].get("f1") or 0) - m["f1_score"]) > F1_TOLERANCE:
            out.append(f"{level} {target} F1 {m['f1_score']:.3f} but the run has "
                       f"{match[0].get('f1') or 0:.3f}.")
    return out


# ── Reverse index ────────────────────────────────────────────────────────────


def at_landing(accession: str, runs_root: Path | None = None) -> list[dict]:
    """Every AT result row whose target is ``accession``, across all runs and
    result files, best F1 first. Answers "what AT lands on this atlas node?"
    without going through mapping edges."""
    out = []
    for run in scan_runs(runs_root).values():
        for relpath, rows in run.rows_by_file.items():
            for r in rows:
                if r.get("target_accession") != accession:
                    continue
                out.append({
                    "run_ref": run.run_id,
                    "results_file": relpath,
                    "source_dataset_accession": run.dataset_accession,
                    "source_label": r.get("source_label"),
                    "taxonomy_level": r.get("taxonomy_level"),
                    "f1": r.get("f1"),
                    "purity": r.get("purity"),
                    "coverage": r.get("coverage"),
                    "n_cells": r.get("n_cells"),
                })
    return sorted(out, key=lambda h: (-(h["f1"] or 0), h["run_ref"], str(h["source_label"])))


def _declaring_nodes(hits: list[dict]) -> dict[tuple, list[str]]:
    """(dataset, source label) → lit nodes declaring it in at_source_sets."""
    from evidencell.cell_sets import curated_at_source_sets
    from evidencell.kb_index import get_index

    wanted = {(h["source_dataset_accession"], h["source_label"]) for h in hits}
    found: dict[tuple, list[str]] = {}
    for node_id, records in get_index().nodes.items():
        for record in records:
            if record.is_stub:
                continue
            for entry in curated_at_source_sets(record.node):
                key = (entry.get("dataset_accession"), entry.get("source_label"))
                if key in wanted:
                    found.setdefault(key, []).append(node_id)
    return found


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evidencell.at_runs")
    sub = ap.add_subparsers(dest="cmd", required=True)
    land = sub.add_parser("landing", help="AT results whose target is an atlas accession")
    land.add_argument("accession")
    land.add_argument("--min-f1", type=float, default=0.0)
    args = ap.parse_args(argv)

    try:
        hits = [h for h in at_landing(args.accession) if (h["f1"] or 0) >= args.min_f1]
    except ATRunError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if not hits:
        print(f"NO_RUN: no stored AT result targets {args.accession}.", file=sys.stderr)
        return 1
    declared = _declaring_nodes(hits)
    for h in hits:
        h["declared_by"] = declared.get((h["source_dataset_accession"], h["source_label"]), [])
    print(yaml.safe_dump({"accession": args.accession, "hits": hits},
                         sort_keys=False, allow_unicode=True, width=100), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
