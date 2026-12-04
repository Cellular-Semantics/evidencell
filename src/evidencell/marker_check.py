"""
Literature markers checked on the datasets that correspond to a node (#318).

For each ``at_source_sets`` entry of a node, finds the local DE and
expression-summary runs of that dataset (made by :mod:`evidencell.local_de`)
and reports, per literature marker:

- its expression in the source cell set (fraction of cells detected, mean CPM);
- its DE against the rest of the dataset (log fold change, rank) and against
  each sibling cell set (in how many it is up);
- its atlas expression on the source's AT targets;
- a diagnostic class from the two sides together:

  =================  ===============================================
  CONSISTENT          the source set and the atlas target agree with the claim
  MAPPING             the source set agrees with the claim, the atlas target doesn't
  MARKER_CLAIM        neither agrees: the literature claim is in question
  SOURCE_DISAGREES    the atlas target agrees, the source set doesn't
                      (detection, platform or label scope: look closer)
  NOT_MEASURED        a side has no value
  =================  ===============================================

A report only: nothing is written to the node. To cite a result, add a
MarkerSource (DIFFERENTIAL_EXPRESSION or EXPRESSION_COMPARISON, cell_set on
the source dataset); the pre-edit hook checks it resolves.

An ``at_source_sets`` label is matched to the run's LABEL cell sets by label.
Labels that name a grouping (a union, or a cluster within a dissection) are
mapped in the panel spec's ``at_labels`` (label → cell set ids); a union is
reported member by member until cell-set nodes give it its own spec (#317).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from evidencell import de_runs
from evidencell.de_runs import DE, REST_ID

SOURCE_DETECTED = 0.2   # fraction of the set's cells with a count > 0
MARKER_FIELDS = (("defining_markers", False), ("neuropeptides", False),
                 ("negative_markers", True))


# ── Runs of a dataset ────────────────────────────────────────────────────────


@dataclass
class LocalRuns:
    dataset: str
    de: tuple[dict, dict] | None = None      # (manifest, results)
    expr: tuple[dict, dict] | None = None
    at_labels: dict[str, list[str]] = field(default_factory=dict)

    def set_ids_for(self, label: str) -> list[str]:
        if label in self.at_labels:
            return list(self.at_labels[label])
        ids = []
        for run in (self.de, self.expr):
            for cs in (run[0]["cell_sets"] if run else []):
                if cs["kind"] == "LABEL" and cs.get("label") == label:
                    ids.append(cs["id"])
        return list(dict.fromkeys(ids))


def local_runs(dataset: str, runs_root: Path | None = None) -> LocalRuns:
    """The newest local DE and expression runs of ``dataset`` (by run id)."""
    out = LocalRuns(dataset)
    for run_dir in sorted(de_runs.run_dirs(runs_root)):
        manifest, results = de_runs.checked_run(run_dir)
        if (manifest.get("scope") or {}).get("dataset_accession") != dataset:
            continue
        if not str(manifest.get("tool", "")).startswith("evidencell local_de"):
            continue
        key = "de" if manifest["kind"] == DE else "expr"
        setattr(out, key, (manifest, results))
        spec = run_dir / "raw" / "panel_spec.yaml"
        if spec.is_file():
            out.at_labels = (yaml.safe_load(spec.read_text(encoding="utf-8")) or {}).get(
                "at_labels") or {}
    return out


# ── Per-marker values ────────────────────────────────────────────────────────


def _gene_match(row: dict, marker: dict) -> bool:
    if marker.get("ncbi_gene_id"):
        return row.get("ncbi_gene_id") == marker["ncbi_gene_id"]
    name = marker.get("symbol") or marker.get("name_in_source")
    return name is not None and name in (row.get("symbol"), row.get("name_in_run"))


def source_expression(runs: LocalRuns, set_id: str, marker: dict) -> dict | None:
    if not runs.expr:
        return None
    for row in runs.expr[1]["rows"]:
        if row["cell_set"] == set_id and _gene_match(row, marker):
            n = row["n_cells"]
            return {"pct": row["n_detected"] / n if n else 0.0,
                    "mean_cpm": row["sum_expr"] / n if n else 0.0, "n_cells": n}
    return None


def source_de(runs: LocalRuns, set_id: str, marker: dict) -> dict:
    """vs_rest: the gene's row in set_id vs rest, or None; siblings: list of
    (sibling id, log fold change or None when not in the top lists)."""
    out = {"vs_rest": None, "rest_compared": False, "siblings": []}
    if not runs.de:
        return out
    manifest, results = runs.de
    by_id = {r["comparison"]: r for r in results["comparisons"]}
    for c in manifest["comparisons"]:
        if c["foreground"] != set_id:
            continue
        row = next((g for g in by_id[c["id"]]["genes"] if _gene_match(g, marker)), None)
        if c["background"] == REST_ID:
            out["rest_compared"] = True
            out["vs_rest"] = row
        else:
            out["siblings"].append((c["background"], row["log_fold_change"] if row else None))
    out["limit"] = manifest["parameters"].get("limit_per_ranking")
    return out


def atlas_targets(entry: dict, taxonomy_id: str) -> list[dict]:
    """Best AT target per rank (0, 1) for one at_source_sets entry."""
    from evidencell.at_metrics import at_best_targets

    hits = at_best_targets([entry], taxonomy_id, coverage=0.0, purity=0.0)
    best: dict[int, dict] = {}
    for acc, h in hits.items():
        r = h["taxonomy_rank"]
        if r not in best or (h.get("f1") or 0) > (best[r].get("f1") or 0):
            best[r] = {**h, "accession": acc}
    return [best[r] for r in sorted(best)]


def classify(source_present: bool | None, atlas_present: bool | None, negative: bool) -> str:
    if source_present is None or atlas_present is None:
        return "NOT_MEASURED"
    src_ok = source_present != negative
    atlas_ok = atlas_present != negative
    if src_ok and atlas_ok:
        return "CONSISTENT"
    if src_ok:
        return "MAPPING"
    if atlas_ok:
        return "SOURCE_DISAGREES"
    return "MARKER_CLAIM"


# ── Report ───────────────────────────────────────────────────────────────────


def _node(node_id: str) -> dict:
    from evidencell.kb_index import get_index

    for record in get_index().nodes.get(node_id, []):
        if not record.is_stub:
            return record.node
    raise de_runs.DERunError(f"no literature node {node_id!r} in kb/graphs.")


def declared_markers(dataset: str) -> list[str]:
    """Official symbols (else source names) of the markers on every node that
    declares ``dataset`` in at_source_sets: the genes a local expression run
    must cover."""
    from evidencell.kb_index import get_index

    out: set[str] = set()
    for records in get_index().nodes.values():
        for record in records:
            node = record.node
            if record.is_stub or not any(e.get("dataset_accession") == dataset
                                         for e in node.get("at_source_sets") or []):
                continue
            for m, _ in _markers(node):
                name = m.get("symbol") or m.get("name_in_source")
                if name:
                    out.add(name)
    return sorted(out)


def _markers(node: dict) -> list[tuple[dict, bool]]:
    out = []
    for fld, negative in MARKER_FIELDS:
        for m in node.get(fld) or []:
            out.append(({"name_in_source": m} if isinstance(m, str) else m, negative))
    return out


def check_node(node_id: str, taxonomy_id: str = "CCN20230722",
               runs_root: Path | None = None) -> list[dict]:
    """One block per (at_source_sets entry, source cell set), with a row per marker."""
    from evidencell.gene_identity import marker_gene_ids, marker_name
    from evidencell.taxonomy_db import MIN_DETECTABLE, TaxonomyDB, require_taxonomy_db

    node = _node(node_id)
    markers = _markers(node)
    db = TaxonomyDB(require_taxonomy_db(taxonomy_id))
    blocks = []
    for entry in node.get("at_source_sets") or []:
        runs = local_runs(entry["dataset_accession"], runs_root)
        block = {"dataset": entry["dataset_accession"], "label": entry["source_label"],
                 "correspondence": entry.get("correspondence"), "sets": [], "status": "OK"}
        blocks.append(block)
        if not (runs.de or runs.expr):
            block["status"] = "NO_LOCAL_RUN"
            continue
        set_ids = runs.set_ids_for(entry["source_label"])
        if not set_ids:
            block["status"] = "LABEL_NOT_IN_LOCAL_RUN"
            continue
        targets = atlas_targets(entry, taxonomy_id)
        names = [marker_name(m) for m, _ in markers]
        expr = db.expression(names, accessions=[t["accession"] for t in targets],
                             gene_ids=marker_gene_ids(node)) if targets else None
        block["targets"] = targets
        for sid in set_ids:
            rows = []
            for m, negative in markers:
                name = marker_name(m)
                src = source_expression(runs, sid, m)
                de = source_de(runs, sid, m)
                atlas = []
                for t in targets:
                    val = expr.for_node(t["accession"]).get(name) if expr else None
                    atlas.append(val)
                src_present = None if src is None else src["pct"] >= SOURCE_DETECTED
                vals = [v for v in atlas if v is not None]
                # The most specific target decides; others are shown.
                atlas_present = None if not vals else vals[0] >= MIN_DETECTABLE
                rows.append({"marker": name, "negative": negative, "source": src, "de": de,
                             "atlas": atlas,
                             "not_measured": (expr.not_measured.get(name) if expr else None),
                             "class": classify(src_present, atlas_present, negative)})
            block["sets"].append({"set_id": sid, "rows": rows})
    return blocks


def _fmt_de(de: dict) -> str:
    if not de["rest_compared"]:
        rest = "—"
    elif de["vs_rest"] is None:
        rest = f"not in top {de.get('limit')}"
    else:
        g = de["vs_rest"]
        ranks = ", ".join(f"{k} #{g[f]}" for k, f in (("score", "rank_score"),
                                                     ("lfc", "rank_log_fold_change"))
                          if g.get(f) is not None)
        rest = f"{g['log_fold_change']:+.1f} ({ranks})"
    sib = de["siblings"]
    if not sib:
        return rest
    up = sum(1 for _, lfc in sib if lfc is not None and lfc > 0)
    return f"{rest}; up vs {up}/{len(sib)} siblings"


_STATUS_TEXT = {
    "NO_LOCAL_RUN": "no local DE/expression run for this dataset (`just de-local SPEC`).",
    "LABEL_NOT_IN_LOCAL_RUN": "the local runs have no cell set with this label; map it in the "
                              "panel spec's `at_labels` and re-run.",
}


def render(node_id: str, blocks: list[dict]) -> str:
    lines = [f"# Marker check: {node_id}", "",
             f"Source detected = at least {SOURCE_DETECTED:.0%} of the set's cells with a count "
             "above 0. Atlas present = mean expression at or above MIN_DETECTABLE on the most "
             "specific AT target (values: most specific first). Siblings = the set's pairwise "
             "comparisons; 'up' = in that comparison's top lists with log fold change > 0. "
             "For a union label every member is checked against the union's AT targets. "
             "Report only; nothing is written to the node.", ""]
    for b in blocks:
        lines.append(f"## {b['dataset']} · {b['label']} ({b['correspondence']})")
        lines.append("")
        if b["status"] != "OK":
            lines += [f"{b['status']}: {_STATUS_TEXT[b['status']]}", ""]
            continue
        tnames = [f"{t['accession']} (rank {t['taxonomy_rank']}, F1 {t.get('f1') or 0:.2f})"
                  for t in b.get("targets") or []]
        lines += [f"AT targets: {', '.join(tnames) or 'none'}", ""]
        for s in b["sets"]:
            lines += [f"### cell set `{s['set_id']}`", "",
                      "| Marker | Source: % cells | mean CPM | DE vs rest; siblings | Atlas | Class |",
                      "|---|---|---|---|---|---|"]
            for r in s["rows"]:
                src = r["source"]
                pct = f"{src['pct']:.0%}" if src else "—"
                cpm = f"{src['mean_cpm']:.0f}" if src else "—"
                atlas = ", ".join("—" if v is None else f"{v:.2f}" for v in r["atlas"]) or "—"
                mk = ("NOT " if r["negative"] else "") + r["marker"]
                lines.append(f"| {mk} | {pct} | {cpm} | {_fmt_de(r['de'])} | {atlas} | "
                             f"{r['class']} |")
            lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="marker_check")
    ap.add_argument("node_id")
    ap.add_argument("--taxonomy", default="CCN20230722")
    a = ap.parse_args(argv)
    from evidencell.expression_cache import ExpressionUnavailable

    try:
        print(render(a.node_id, check_node(a.node_id, a.taxonomy)))
    except (de_runs.DERunError, ExpressionUnavailable) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
