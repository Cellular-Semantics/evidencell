"""Where a grouping's cells land in WMBv1, from a per-cell table (build_cells.py).

For each group: n cells, n passing the bootstrap threshold at the level, and the
top targets with their share of ALL cells in the group (coverage on the full
denominator) and of passing cells. Exploration only; stored runs go through
`just at-score`.

Usage:
    uv run python -I landing.py CELLS_TSV GROUP_COLUMN [--level supertype] [--top 3]
        [--where "col=value" ...] [--threshold 0.8]
"""
import argparse

import pandas as pd


def landing(df: pd.DataFrame, group: str, level: str, top: int, threshold: float) -> pd.DataFrame:
    rows = []
    for g, sub in df.groupby(group, dropna=False):
        passing = sub[sub[f"bs_{level}"] >= threshold]
        counts = passing[f"wmb_{level}"].value_counts()
        row = {"group": g, "n": len(sub), "n_pass": len(passing)}
        for i, (target, n) in enumerate(counts.head(top).items(), 1):
            row[f"t{i}"] = f"{target} [{n}, {n / len(sub):.2f}]"
        rows.append(row)
    return pd.DataFrame(rows).set_index("group")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cells")
    ap.add_argument("group")
    ap.add_argument("--level", default="supertype")
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--threshold", type=float, default=0.8)
    ap.add_argument("--where", action="append", default=[])
    a = ap.parse_args()
    df = pd.read_csv(a.cells, sep="\t", index_col=0, dtype=str)
    for lvl in ("class", "subclass", "supertype", "cluster"):
        df[f"bs_{lvl}"] = df[f"bs_{lvl}"].astype(float)
    for w in a.where:
        col, val = w.split("=", 1)
        df = df[df[col] == val] if not val.startswith("!") else df[df[col] != val[1:]]
    with pd.option_context("display.width", 250, "display.max_colwidth", 60):
        print(landing(df, a.group, a.level, a.top, a.threshold).to_string())
