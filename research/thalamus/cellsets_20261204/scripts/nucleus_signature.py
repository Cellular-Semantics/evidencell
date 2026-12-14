"""Score single cells on a two-nucleus signature from the GSE133911 pools.

Signature: top N genes up in nucleus A vs nucleus B (and the reverse) by
log-CPM difference of pool means, among genes with mean log-CPM > 2 in the
up nucleus. Per cell: mean z(log1p CPM) of A-up genes minus B-up genes, z
taken across the scored cells. Reports per group mean score and % cells > 0.
The reference pools are dissection + retrograde label; the genes are chosen
without looking at the single cells.

Usage: uv run python -I nucleus_signature.py A B GROUP_COLUMN [--n 25] [--where col=val ...]
"""
import argparse

import numpy as np
import pandas as pd

# Glial genes: some reference pools carry oligodendrocyte/astrocyte transcripts.
GLIA = {"Plp1", "Mobp", "Mbp", "Mag", "Mog", "Cldn11", "Cnp", "Ermn", "Apod", "Trf", "Ptgds", "Gfap",
        "Aqp4", "Slc1a3", "Gja1", "Sparc", "Olig1", "Olig2", "Pdgfra", "Cspg4", "St18", "Tspan2", "Gsn",
        "Car2", "Enpp6", "Opalin", "Klk6", "Mal", "Pllp", "Tmem88b", "Gpr37", "Ndrg1", "Fa2h"}

REF = "inputs/datasets/GSE133911_phillips2019_nuclei/"
SC = "inputs/datasets/GSE133912_phillips2019/"

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("group")
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--where", action="append", default=[])
    ap.add_argument("--show-genes", action="store_true")
    a = ap.parse_args()
    raw = pd.read_csv(REF + "GSE133911_thal_nuclei_counts.csv.gz", header=[0, 1], index_col=0)
    sym = [s.strip() for s in raw.columns.get_level_values(1)]
    ref = raw.apply(lambda c: pd.to_numeric(c.astype(str).str.strip()))
    ref.columns = sym
    ref = ref.loc[:, ~pd.Index(sym).duplicated(keep=False)]
    region = pd.read_csv(REF + "GSE133911_thal_nuclei_metadata.csv.gz", index_col=0).loc[ref.index, "region"]
    lc = np.log1p(ref.div(ref.sum(axis=1), axis=0) * 1e6).groupby(region).mean()
    sc = pd.read_csv(SC + "GSE133912_thal_singlecell_counts.csv.gz", index_col=0)
    meta = pd.read_csv(SC + "GSE133912_thal_singlecell_metadata.csv.gz", index_col=0, dtype=str)
    meta = meta[meta.is_ODC == "0"]
    for w in a.where:
        col, val = w.split("=", 1)
        meta = meta[meta[col] == val]
    shared = lc.columns.intersection(sc.columns).difference(GLIA)
    d = (lc.loc[a.a, shared] - lc.loc[a.b, shared])
    up_a = d[lc.loc[a.a, shared] > 2].sort_values(ascending=False).index[: a.n]
    up_b = d[lc.loc[a.b, shared] > 2].sort_values().index[: a.n]
    x = np.log1p(sc.loc[meta.index, list(up_a) + list(up_b)].div(sc.loc[meta.index].sum(axis=1), axis=0) * 1e6)
    z = (x - x.mean()) / x.std().replace(0, 1)
    score = z[up_a].mean(axis=1) - z[up_b].mean(axis=1)
    out = score.groupby(meta[a.group]).agg(["count", "mean", lambda s: (s > 0).mean()])
    out.columns = ["n", f"mean score ({a.a}-like > 0)", f"frac {a.a}-like"]
    print(out.round(2).to_string())
    if a.show_genes:
        print(f"{a.a}-up:", ", ".join(up_a))
        print(f"{a.b}-up:", ", ".join(up_b))
