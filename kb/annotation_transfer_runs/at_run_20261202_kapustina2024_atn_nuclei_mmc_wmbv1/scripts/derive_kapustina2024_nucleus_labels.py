"""Derive per-nucleus (AD / AV / AM) labels for the Kapustina et al. 2024 ATN
scRNA-seq cells from the paper's own markers and stated methods.

DERIVED labels. GEO:GSE227627 deposits counts and per-well metadata but no
cluster assignments; the analysis code (figshare doi:10.6084/m9.figshare.25091150)
reads an undeposited Seurat object, and the web portal (scrnaseq.janelia.org/atn)
serves cluster means only. So the authors' clusters are re-derived here.

NO WMBv1 OUTPUT IS READ. Labels are frozen (sha256 printed) before any
MapMyCells result is opened. Where a cell lands in WMB is never used to name or
assign it.

Steps (Kapustina et al. 2024, STAR Methods "Single-cell RNA sequencing data
acquisition and analysis"; deterministic, fixed seeds):
  A. QC exactly as stated: of the 1,344 harvested wells (ERCC / qRNA / blank
     control wells dropped), keep Olig1 = Olig2 = 0 counts, Snap25 >= 10 counts,
     percent mt < 5, nFeature >= 1500. The paper retains 696 cells.
  B. Clustering as stated (Seurat v4: SCTransform, 2,000 variable features, PCA,
     FindNeighbors dims 1:10, FindClusters resolution 0.6), approximated in
     scanpy: analytic Pearson residuals (the SCTransform model without its
     regularisation) on 2,000 HVG, PCA 10, kNN k=20, Leiden resolution 0.6
     (Seurat's default is Louvain; louvain does not build here).
  C. Name clusters with the paper's own markers ONLY (Results; Figures 1E, 3, 4):
       AD (cluster 1)       C1ql2, Slc17a7
       AV (cluster 2)       Gjc1, Myo5c
       AM (cluster 3)       Rreb1, Foxp1
       peri-ATN (cluster 4) Necab1, Calb2   (neurons adjacent to the ATN)
     Per cluster, the module score of a set is the mean over its genes of the
     cluster's z-scored mean log1p(CPM) (z across clusters). A cluster takes the
     set with the highest score if that score is > 0 and leads the runner-up by
     >= MARGIN; otherwise it is "unassigned". Clusters naming the same set are
     merged (the paper reports continuous AV1/AV2 variation within AV).
  D. Validate on held-out markers: the 34 additional Xenium-panel markers the
     paper lists per nucleus (Results, "Single-cell spatial transcriptomics..."),
     plus Foxp2 (AV; Discussion). None is used in A-C. For each, report the
     derived label with the highest mean and a Wilcoxon test of the expected
     label against all other ATN labels.
  E. Robustness: resolution 0.4-0.8, PCs 8-15 and five Leiden seeds; report
     agreement of the AD / AV / AM calls with the main run (adjusted Rand).

Outputs (RUN_DIR): labels_nuclei.json, derivation_report.md,
heldout_marker_validation.tsv, cluster_marker_scores.tsv, robustness.tsv.

Usage (from the clone root):
  <scanpy env>/bin/python -I <this script> COUNTS_TXT_GZ METADATA_TXT_GZ RUN_DIR
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scanpy as sc
import scipy.sparse as sp
from scipy.stats import mannwhitneyu
from sklearn.metrics import adjusted_rand_score

SEED = 0
MARGIN = 0.5
RESOLUTION = 0.6
N_PCS = 10

PUBLISHED = {
    "AD": ["C1ql2", "Slc17a7"],
    "AV": ["Gjc1", "Myo5c"],
    "AM": ["Rreb1", "Foxp1"],
    "peri-ATN": ["Necab1", "Calb2"],
}
HELD_OUT = {
    "AD": "Gng13 Rspo3 Sorl1 Eepd1 Prkca Hcn1 Arhgef5 Adcy2 Serpinf1 Ctbp2".split(),
    "AV": "Gbe1 Ppfibp1 Tenm3 Sox5 Ccdc151 Epha8 Etv5 Rab37 Nectin3 Car4 Nrp2 Dpy19l1 Foxp2".split(),
    "AM": "Zcchc12 Syt5 Khdrbs2 Marcks Pamr1 Car10 Enc1 Pcdh10 Trps1 Cpne6 Tox Calb1".split(),
}
# GEO (NCBIM37) symbols for genes renamed since: Nectin3 was Pvrl3
ALIASES = {"Nectin3": "Pvrl3"}


def load(counts_gz: Path, meta_gz: Path) -> sc.AnnData:
    meta = pd.read_csv(meta_gz, sep="\t").dropna(subset=["identifier"]).set_index("identifier")
    counts = pd.read_csv(counts_gz, sep="\t")
    counts = counts[~counts["gene_id"].str.startswith("ERCC")]
    sym = counts["gene_name"].astype(str).to_numpy()
    X = counts.drop(columns=["gene_id", "gene_name"])
    src = meta["source"].reindex(X.columns)
    wells = X.columns[src.str.contains("Anterior Thalamus", na=False)]
    print(f"wells: {X.shape[1]} total, {len(wells)} ATN (control wells dropped)")
    a = sc.AnnData(
        X=sp.csr_matrix(X[wells].to_numpy(dtype=np.float32).T),
        obs=meta.loc[wells, ["animalId"]].astype(str),
        var=pd.DataFrame(index=pd.Index(sym, name="symbol")),
    )
    a.var_names_make_unique()
    return a


def qc(a: sc.AnnData) -> sc.AnnData:
    def col(g):
        return np.asarray(a[:, g].X.todense()).ravel()

    tot = np.asarray(a.X.sum(axis=1)).ravel()
    mt = np.asarray(a[:, a.var_names.str.startswith("mt-")].X.sum(axis=1)).ravel()
    nfeat = np.asarray((a.X > 0).sum(axis=1)).ravel()
    steps = {
        "Olig1 = 0 and Olig2 = 0": (col("Olig1") == 0) & (col("Olig2") == 0),
        "Snap25 >= 10": col("Snap25") >= 10,
        "percent.mt < 5": 100 * mt / np.maximum(tot, 1) < 5,
        "nFeature >= 1500": nfeat >= 1500,
    }
    keep = np.ones(a.n_obs, bool)
    for k, m in steps.items():
        keep &= m
        print(f"  after {k}: {keep.sum()}")
    b = a[keep].copy()
    sc.pp.filter_genes(b, min_cells=3)
    return b


def cluster(a: sc.AnnData, res: float, n_pcs: int, seed: int) -> pd.Series:
    b = a.copy()
    sc.experimental.pp.highly_variable_genes(b, flavor="pearson_residuals", n_top_genes=2000)
    b = b[:, b.var["highly_variable"]].copy()
    sc.experimental.pp.normalize_pearson_residuals(b)
    sc.pp.pca(b, n_comps=max(n_pcs, 10), random_state=seed)
    sc.pp.neighbors(b, n_neighbors=20, n_pcs=n_pcs, random_state=seed)
    sc.tl.leiden(b, resolution=res, random_state=seed, flavor="leidenalg", key_added="cl")
    return b.obs["cl"].astype(str)


def logcpm(a: sc.AnnData) -> pd.DataFrame:
    n = a.copy()
    sc.pp.normalize_total(n, target_sum=1e6)
    sc.pp.log1p(n)
    return pd.DataFrame(n.X.toarray(), index=n.obs_names, columns=n.var_names)


def name_clusters(L: pd.DataFrame, cl: pd.Series) -> tuple[dict, pd.DataFrame]:
    means = L.groupby(cl.values).mean()
    z = (means - means.mean()) / means.std(ddof=0).replace(0, np.nan)
    scores = pd.DataFrame({k: z[g].mean(axis=1) for k, g in PUBLISHED.items()})
    names = {}
    for c, row in scores.iterrows():
        s = row.sort_values(ascending=False)
        names[c] = s.index[0] if s.iloc[0] > 0 and s.iloc[0] - s.iloc[1] >= MARGIN else "unassigned"
    out = scores.assign(n_cells=cl.value_counts().reindex(scores.index), name=pd.Series(names))
    for k, g in PUBLISHED.items():
        for gene in g:
            out[f"{gene}_meanlogcpm"] = means[gene]
    return names, out


def main(counts_gz: Path, meta_gz: Path, run_dir: Path) -> None:
    a = load(counts_gz, meta_gz)
    print("QC (paper STAR Methods):")
    a = qc(a)
    L = logcpm(a)

    cl = cluster(a, RESOLUTION, N_PCS, SEED)
    names, scores = name_clusters(L, cl)
    labels = cl.map(names)
    print(scores[["n_cells", *PUBLISHED, "name"]].round(2))
    print(labels.value_counts())

    path = run_dir / "labels_nuclei.json"
    path.write_text(json.dumps(dict(sorted(labels.items())), indent=0) + "\n")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print(f"FROZEN {path.name} sha256 {digest}")
    scores.round(4).to_csv(run_dir / "cluster_marker_scores.tsv", sep="\t", index_label="cluster")

    # D. held-out validation
    nuc = ["AD", "AV", "AM"]
    rows = []
    for exp, genes in HELD_OUT.items():
        for g in genes:
            gg = g if g in L.columns else ALIASES.get(g, g)
            if gg not in L.columns:
                rows.append({"gene": g, "expected": exp, "status": "not in data"})
                continue
            m = L[gg].groupby(labels.values).mean()
            top = m.reindex(nuc).idxmax()
            ins, outs = L.loc[labels == exp, gg], L.loc[labels.isin([x for x in nuc if x != exp]), gg]
            p = mannwhitneyu(ins, outs, alternative="greater").pvalue
            rows.append({"gene": g, "symbol_in_data": gg, "expected": exp, "top_label": top,
                         **{f"mean_logcpm_{x}": round(m.get(x, np.nan), 3) for x in nuc + ["peri-ATN"]},
                         "pct_expected": round(float((ins > 0).mean()), 3),
                         "pct_other_ATN": round(float((outs > 0).mean()), 3),
                         "p_greater": p, "status": "ok"})
    v = pd.DataFrame(rows)
    n_tested = int((v["status"] == "ok").sum())
    v.loc[v["status"] == "ok", "p_bonf"] = (v.loc[v["status"] == "ok", "p_greater"] * n_tested).clip(upper=1)
    v.to_csv(run_dir / "heldout_marker_validation.tsv", sep="\t", index=False)
    ok = v[v["status"] == "ok"]
    hit = (ok["top_label"] == ok["expected"]).sum()
    sig = ((ok["top_label"] == ok["expected"]) & (ok["p_bonf"] < 0.05)).sum()
    print(f"held-out: {hit}/{len(ok)} highest in expected label; {sig}/{len(ok)} also p_bonf < 0.05")

    # E. robustness
    main_nuc = labels.where(labels.isin(nuc), "other")
    rob = []
    for res in (0.4, 0.5, 0.6, 0.7, 0.8):
        for npc in (8, 10, 12, 15):
            for seed in range(5):
                c2 = cluster(a, res, npc, seed)
                n2, _ = name_clusters(L, c2)
                l2 = c2.map(n2).where(lambda s: s.isin(nuc), "other")
                rob.append({"resolution": res, "n_pcs": npc, "seed": seed, "n_clusters": c2.nunique(),
                            "ari_vs_main": round(adjusted_rand_score(main_nuc, l2), 4),
                            "frac_same_label": round(float((main_nuc == l2).mean()), 4),
                            **{f"n_{x}": int((l2 == x).sum()) for x in nuc}})
    r = pd.DataFrame(rob)
    r.to_csv(run_dir / "robustness.tsv", sep="\t", index=False)
    print(r.describe().loc[["min", "50%", "max"], ["n_clusters", "ari_vs_main", "frac_same_label"]])

    report = [
        "# Kapustina 2024 ATN: derived nucleus labels",
        "",
        "DERIVED by `scripts/derive_kapustina2024_nucleus_labels.py` (no WMBv1 output read).",
        "",
        f"- QC-passed cells: {a.n_obs} (paper: 696)",
        f"- clusters (Leiden res {RESOLUTION}, {N_PCS} PCs, seed {SEED}): {cl.nunique()}",
        f"- labels: {labels.value_counts().to_dict()}",
        f"- labels_nuclei.json sha256 `{digest}`",
        f"- held-out markers: {hit}/{len(ok)} highest in the expected label, {sig}/{len(ok)} also Bonferroni p < 0.05",
        f"- robustness ({len(r)} settings): median ARI {r['ari_vs_main'].median():.3f}, "
        f"min {r['ari_vs_main'].min():.3f}; median same-label fraction {r['frac_same_label'].median():.3f}",
        "",
        "## Cluster naming (published markers only)",
        "",
        scores[["n_cells", *PUBLISHED, "name"]].round(2).to_markdown(),
        "",
    ]
    (run_dir / "derivation_report.md").write_text("\n".join(report))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
