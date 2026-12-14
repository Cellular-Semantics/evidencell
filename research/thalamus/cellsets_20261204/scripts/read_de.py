"""Summaries of a local DE/expression run pair for the review.

Prints, per comparison, the top genes by score (with log2FC), and a table of
KB thalamus marker detection (fraction of cells with count > 0) per cell set,
each marker annotated with its node(s) and MarkerSource.marker_type(s).

Usage: uv run python -I read_de.py RUN_BASE [--top 15] [--genes G1,G2] [--sets a,b]
"""
import argparse
import glob
from collections import defaultdict

import yaml

# marker_type codes: T transcript, P protein, R transgene reporter, N not stated
CODE = {"TRANSCRIPT": "T", "PROTEIN": "P", "TRANSGENE_REPORTER": "R", "NOT_STATED": "N"}
HOUSEKEEPING = ("Rpl", "Rps", "mt-", "Cox", "Nduf", "Atp5", "Uqcr")


def kb_markers():
    out = defaultdict(set)
    for f in glob.glob("kb/graphs/thalamus/*.yaml"):
        for n in yaml.safe_load(open(f)).get("nodes", []):
            if n.get("definition_basis") == "ATLAS_TRANSCRIPTOMIC":
                continue
            for k in ("defining_markers", "negative_markers", "neuropeptides"):
                for g in n.get(k) or []:
                    sym = g.get("symbol") or g.get("name_in_source")
                    types = "".join(sorted({CODE.get(s.get("marker_type"), "?") for s in g.get("sources") or []}))
                    out[sym].add(f"{'-' if k == 'negative_markers' else ''}{n['id']}[{types}]")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--genes", default="")
    ap.add_argument("--sets", default="")
    ap.add_argument("--comparisons", default="")
    a = ap.parse_args()
    de = yaml.safe_load(open(f"kb/de_runs/{a.run}_de/de_results.yaml"))
    keep = set(a.comparisons.split(",")) if a.comparisons else None
    for c in de["comparisons"]:
        if keep and c["comparison"] not in keep:
            continue
        genes = [g for g in c["genes"] if g.get("rank_score") and not g["name_in_run"].startswith(HOUSEKEEPING)]
        genes.sort(key=lambda g: g["rank_score"])
        print(f"{c['comparison']}: " + ", ".join(f"{g['name_in_run']} ({g['log_fold_change']:.1f})" for g in genes[:a.top]))
    expr = yaml.safe_load(open(f"kb/de_runs/{a.run}_expr/expr_results.yaml"))["rows"]
    markers = kb_markers()
    want = set(a.genes.split(",")) if a.genes else set(markers)
    sets = a.sets.split(",") if a.sets else sorted({r["cell_set"] for r in expr})
    tab = defaultdict(dict)
    for r in expr:
        name = r.get("symbol") or r["name_in_run"]
        if name in want and r["cell_set"] in sets:
            tab[name][r["cell_set"]] = (r["n_detected"] / r["n_cells"], r["n_cells"])
    print("\nmarker detection (fraction of cells):\n" + f"{'gene':10s} " + " ".join(f"{s[:12]:>12s}" for s in sets))
    for g in sorted(tab):
        row = " ".join(f"{tab[g][s][0]:12.2f}" if s in tab[g] else f"{'-':>12s}" for s in sets)
        print(f"{g:10s} {row}  {'; '.join(sorted(markers.get(g, [])))[:110]}")
    missing = sorted(want - set(tab)) if a.genes else []
    if missing:
        print("not in run (not measured or not requested):", ", ".join(missing))
