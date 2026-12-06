"""Per-cell tables: deposited metadata + label files of existing AT runs + the
MapMyCells assignments those runs share. One TSV per dataset, used to choose
regroupings (Phase 0/2) before any run is stored.

Usage (from the clone root):
    uv run python -I research/thalamus/cellsets_20261204/scripts/build_cells.py OUT_DIR
"""
import json
import sys
from pathlib import Path

import pandas as pd

K = Path("kb/annotation_transfer_runs")
D = Path("inputs/datasets")
LI = Path("research/thalamus/annotation_transfer/li2020_trn")


def mmc(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, comment="#")
    keep = {"cell_id": "cell_id"}
    for lvl in ("class", "subclass", "supertype", "cluster"):
        keep[f"{lvl}_name"] = f"wmb_{lvl}"
        keep[f"{lvl}_bootstrapping_probability"] = f"bs_{lvl}"
    return df[list(keep)].rename(columns=keep).set_index("cell_id")


def labels(path: Path, name: str) -> pd.Series:
    return pd.Series(json.loads(path.read_text()), name=name)


def bakken() -> pd.DataFrame:
    meta = pd.read_csv(D / "GSE182211_bakken2021/GSE182211_mouse_LGN_2021_metadata.csv.gz")
    meta = meta.set_index("sample_name")[["cluster_label", "class_label", "dissection_roi",
                                          "full_genotype", "batch", "donor", "old.cluster"]]
    return meta.join(mmc(K / "at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1/mmc_results.csv"))


def phillips() -> pd.DataFrame:
    meta = pd.read_csv(D / "GSE133912_phillips2019/GSE133912_thal_singlecell_metadata.csv.gz",
                       index_col=0)
    meta = meta[["Projection", "cluster", "joint_cluster", "date_lib", "animal_id", "is_ODC",
                 "total_UMI", "genes_detected"]]
    return meta.join(mmc(K / "at_run_20261115_phillips2019_projection_mmc_wmbv1/mmc_results.csv"))


def kapustina() -> pd.DataFrame:
    m = mmc(K / "at_run_20261117_kapustina2024_atn_mmc_wmbv1/mmc_results.csv")
    lab = labels(K / "at_run_20261202_kapustina2024_atn_nuclei_mmc_wmbv1/labels_nuclei.json",
                 "derived_nucleus")
    meta = pd.read_csv(D / "GSE227627_kapustina2024/GSE227627_metadata.txt.gz", sep="\t")
    meta = meta.dropna(subset=["identifier"]).set_index("identifier")[["animalId", "source"]]
    return m.join(lab).join(meta)


def gao() -> pd.DataFrame:
    m = mmc(K / "at_run_20261126_gao2023_pvt_pooled_mmc_wmbv1/mmc_results.csv")
    lab = labels(K / "at_run_20261126_gao2023_pvt_cluster_mmc_wmbv1/labels_pvt_clusters.json",
                 "derived_pvt")
    meta = pd.read_csv(D / "GSE208707_gao2023/GSE208707_allnuclei_metadata.csv.gz", index_col=0)
    meta = meta[["sample", "Sex", "cluster.ids"]]
    return m.join(lab).join(meta)


def li() -> pd.DataFrame:
    return mmc(LI / "mmc_results.csv").join(labels(LI / "labels_spp1_ecel1_type.json", "Type"))


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in [("bakken", bakken), ("phillips", phillips), ("kapustina", kapustina),
                     ("gao", gao), ("li", li)]:
        df = fn()
        df.to_csv(out / f"{name}_cells.tsv.gz", sep="\t")
        print(name, df.shape, "unmapped:", int(df["wmb_subclass"].isna().sum()))
