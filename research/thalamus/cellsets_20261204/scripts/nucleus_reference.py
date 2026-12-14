"""Which dissected nucleus does each Phillips single-cell cluster resemble?

Reference: GSE133911, pooled retrogradely labelled neurons from 22 dissected
nuclei (bulk, full-length read counts). Query: GSE133912 cluster pseudobulks
(3' UMI counts). Platforms differ, so each side is log-CPM averaged per group
and then centred gene-wise across its own groups (each profile then says how a
group differs from the others of its dataset); the two are compared by Spearman
correlation on genes variable across the reference nuclei. Nuclei with a single
injection site / batch carry those confounds; this is exploration, not a run.

Usage: uv run python -I nucleus_reference.py OUT_TSV [--n-genes 1000] [--nuclei A,B] [--clusters X,Y]
"""
import argparse

import numpy as np
import pandas as pd

REF = "inputs/datasets/GSE133911_phillips2019_nuclei/"
SC = "inputs/datasets/GSE133912_phillips2019/"


def logcpm_mean(counts: pd.DataFrame, groups: pd.Series) -> pd.DataFrame:
    cpm = counts.div(counts.sum(axis=1), axis=0) * 1e6
    return np.log1p(cpm).groupby(groups).mean()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--n-genes", type=int, default=1000)
    ap.add_argument("--nuclei", default="", help="comma-separated subset of reference nuclei")
    ap.add_argument("--clusters", default="", help="comma-separated subset of clusters")
    a = ap.parse_args()
    raw = pd.read_csv(REF + "GSE133911_thal_nuclei_counts.csv.gz", header=[0, 1], index_col=0)
    symbols = [s.strip() for s in raw.columns.get_level_values(1)]
    ref = raw.apply(lambda c: pd.to_numeric(c.astype(str).str.strip()))
    ref.columns = symbols
    ref = ref.loc[:, ~pd.Index(symbols).duplicated(keep=False)]
    rmeta = pd.read_csv(REF + "GSE133911_thal_nuclei_metadata.csv.gz", index_col=0)
    ref_mean = logcpm_mean(ref, rmeta.loc[ref.index, "region"])

    sc = pd.read_csv(SC + "GSE133912_thal_singlecell_counts.csv.gz", index_col=0)
    smeta = pd.read_csv(SC + "GSE133912_thal_singlecell_metadata.csv.gz", index_col=0)
    smeta = smeta[smeta.is_ODC == 0]
    sc = sc.loc[smeta.index]
    sc_mean = logcpm_mean(sc, smeta.cluster)
    if a.nuclei:
        ref_mean = ref_mean.loc[a.nuclei.split(",")]
    if a.clusters:
        sc_mean = sc_mean.loc[a.clusters.split(",")]

    genes = ref_mean.columns.intersection(sc_mean.columns)
    var = ref_mean[genes].var().sort_values(ascending=False)
    genes = var.index[: a.n_genes]
    r = ref_mean[genes] - ref_mean[genes].mean()
    q = sc_mean[genes] - sc_mean[genes].mean()
    corr = pd.DataFrame({cl: r.T.corrwith(q.loc[cl], method="spearman") for cl in q.index}).T
    corr.round(3).to_csv(a.out, sep="\t")
    for cl, row in corr.iterrows():
        top = row.sort_values(ascending=False).head(4)
        print(f"{cl:6s} " + "  ".join(f"{k} {v:.2f}" for k, v in top.items()))
    print(f"\n{len(genes)} genes; reference nuclei: {', '.join(ref_mean.index)}")
