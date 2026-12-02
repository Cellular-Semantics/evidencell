"""Rank of each ATN node marker in the WMB TH-Glut supertype DE panel run
(de_run_20261201_wmb_th_atn_supertype_panel: 9 comparisons x 2 rankings), and its
atlas expression from TaxonomyDB.expression(). Writes marker_check.tsv next to
this script. Run from the repo root: uv run python research/thalamus/de_atn_supertypes_20261201/marker_check.py
"""
import csv
import sqlite3
from pathlib import Path

import yaml

from evidencell.taxonomy_db import TaxonomyDB, require_taxonomy_db

HERE = Path(__file__).parent
ST = {"AD": "CS20230722_SUPT_0641", "AV": "CS20230722_SUPT_0642", "AM": "CS20230722_SUPT_0662"}
CODE = {"AD": "0641", "AV": "0642", "AM": "0662"}

# node markers (gene ids as curated on the nodes), then context genes
NODE_MARKERS = {
    "anterior_thalamic_nucleus_excitatory_neuron": {"Slc17a6": "NCBIGene:140919", "Sox2": "NCBIGene:20674", "Cadm1": "NCBIGene:54725"},
    "anterodorsal_thalamic_nucleus_excitatory_neuron": {"Pvalb": "NCBIGene:19293", "Htr2a": "NCBIGene:15558"},
    "anteroventral_thalamic_nucleus_excitatory_neuron": {"C1ql2": "NCBIGene:226359", "Bdnf": "NCBIGene:12064"},
    "anteromedial_thalamic_nucleus_excitatory_neuron": {"Rspo2": "NCBIGene:239405", "Tnnt1": "NCBIGene:21955"},
}
CONTEXT = ["Grp", "Serpinb7", "Col27a1", "Npsr1", "Calca", "Calb1", "Col5a1", "Cacna2d1",
           "Gpr139", "Slco1c1", "Rspo3", "Hcn1", "Adcy2", "Cntnap5c", "Cntnap5a", "Itga4",
           "Col25a1", "Cbln1", "Rgs6", "Foxp1", "Ramp3", "Nms", "Klhl14", "Dkk3", "Wnt16",
           "Steap3", "Slc44a5", "Prkca", "Galntl6", "Syndig1l"]

RUN = Path("kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel")
RANK_COL = {"score": "rank_score", "logfc": "rank_log_fold_change"}

# comparison id (st0641_vs_st0642, st0641_vs_rest, ...) -> {gene name in run: row}
runs = {
    c["comparison"]: {r["name_in_run"]: r for r in c["genes"]}
    for c in yaml.safe_load((RUN / "de_results.yaml").read_text())["comparisons"]}

db_path = require_taxonomy_db("CCN20230722")
db = TaxonomyDB(db_path)
con = sqlite3.connect(db_path)
th_supts = [r[0] for r in con.execute(
    "select s.node_id from nodes s join nodes sc on s.parent_id = sc.node_id "
    "where s.taxonomy_rank = 1 and sc.parent_id = 'CS20230722_CLAS_18'")]
labels = dict(con.execute("select node_id, label from nodes"))

genes = {}
for m in NODE_MARKERS.values():
    genes.update(m)
names = list(genes) + CONTEXT
ex = db.expression(names, accessions=th_supts, gene_ids=genes)


def rank(comparison, ranking, g):
    r = runs[comparison].get(g)
    return str(r[RANK_COL[ranking]]) if r and r.get(RANK_COL[ranking]) else "-"


out = []
for g in names:
    row = {"gene": g, "node": next((n for n, m in NODE_MARKERS.items() if g in m), "(context)")}
    if g in ex.not_measured:
        row["expr_note"] = ex.not_measured[g]
    vals = {acc: ex.for_node(acc).get(g) for acc in th_supts}
    for k, acc in ST.items():
        v = vals.get(acc)
        row[f"mean_{k}"] = "" if v is None else f"{v:.2f}"
    ranked = sorted(((v, a) for a, v in vals.items() if v is not None), reverse=True)
    if ranked:
        row["top_TH_supertype"] = f"{labels[ranked[0][1]]} ({ranked[0][0]:.2f})"
        row["rank_of_max_among_35"] = ", ".join(
            f"{k}:{[a for _, a in ranked].index(ST[k]) + 1}" for k in ST)
    for a in CODE:
        for b in list(CODE) + ["rest"]:
            if a == b:
                continue
            bb = f"st{CODE[b]}" if b in CODE else "rest"
            for s in ("score", "logfc"):
                row[f"{a}>{b}_{s}"] = rank(f"st{CODE[a]}_vs_{bb}", s, g)
    out.append(row)

cols = list(dict.fromkeys(k for r in out for k in r))
with open(HERE / "marker_check.tsv", "w", newline="") as fh:
    w = csv.DictWriter(fh, cols, delimiter="\t")
    w.writeheader()
    w.writerows(out)
print("source_file", ex.source_file, "n_TH_supertypes", len(th_supts))
