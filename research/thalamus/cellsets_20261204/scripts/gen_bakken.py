"""Generate the Bakken 2021 mouse dataset record, small taxonomy and cell-set nodes.

Counts come from the deposited GEO metadata; every claim about how cells were
chosen cites a quote in references/GSE182211_mouse/ (grounding/GSE182211_mouse.json).
Writes to OUT_DIR mirroring kb/; files are copied into kb/ only after the
pre-edit hook accepts them (scripts/hookcheck.sh).

Usage: uv run python -I gen_bakken.py OUT_DIR
"""
import sys
from pathlib import Path

import pandas as pd
import yaml

DS = "GSE182211_mouse"
ACC = "GEO:GSE182211"
PMID = "PMID:34473054"
META = "inputs/datasets/GSE182211_bakken2021/GSE182211_mouse_LGN_2021_metadata.csv.gz"
Q = "237389962_"
MOUSE = {"id": "NCBITaxon:10090", "label": "Mus musculus", "name_in_source": "Mouse"}
ROI = {  # dissection_roi value -> UBERON term (core/shell have no UBERON term)
    "dLGN - Core": ("UBERON:0002479", "dorsal lateral geniculate nucleus"),
    "dLGN - Shell": ("UBERON:0002479", "dorsal lateral geniculate nucleus"),
    "LP": ("UBERON:0002983", "lateral posterior nucleus of thalamus"),
    "LGv": ("UBERON:0002480", "ventral lateral geniculate nucleus"),
}
AT_CLUSTER = "at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1"


def src(key, method, scope="adult male mouse dLGN, LP and LGv dissections, SMART-seq v4 single cells"):
    return {"ref": PMID, "method": method, "scope": scope, "quote_key": Q + key}


def dump(obj, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(obj, sort_keys=False, allow_unicode=True, width=100))


def taxonomy(meta: pd.DataFrame, out: Path):
    tdir = out / "kb/taxonomy" / DS
    q = meta[meta.cluster_label != "Low Quality"]
    classes = sorted(q.class_label.unique())
    dump({
        "taxonomy_id": DS,
        "taxonomy_name": "Bakken 2021 mouse LGN (SMART-seq v4 single cells)",
        "dataset": DS,
        "species_id": MOUSE["id"],
        "species_label": MOUSE["label"],
        "source_file": "GSE182211_mouse_LGN_2021_metadata.csv.gz (GEO)",
        "ingest_date": "2026-12-04",
        "level_counts": {"CLASS": len(classes), "CLUSTER": q.cluster_label.nunique()},
        "level_labelsets": {"CLUSTER": "cluster_label", "CLASS": "class_label"},
        "notes": ("Author clusters of the mouse part of GEO:GSE182211 (Bakken et al. 2021, "
                  "PMID:34473054). 'Low Quality' (73 cells) is not a term. Term ids are "
                  "{taxonomy_id}:{label}. No MapMyCells stats file: expression on these terms "
                  "comes from local expression runs (just de-local)."),
    }, tdir / "taxonomy_meta.yaml")
    dump({"taxonomy_id": DS, "taxonomy_level": "CLASS", "taxonomy_rank": 1, "nodes": [
        {"id": f"{DS}:{c}", "name": c, "taxonomy_id": DS, "taxonomy_level": "CLASS",
         "taxonomy_rank": 1, "definition_basis": "PRIOR_TRANSCRIPTOMIC", "label_origin": "AUTHOR",
         "species": MOUSE, "definition_references": [PMID]}
        for c in classes]}, tdir / "class.yaml")
    nodes = []
    for cl, sub in q.groupby("cluster_label"):
        n = len(sub)
        locs = []
        for roi, k in sub.dissection_roi.value_counts().items():
            term, label = ROI[roi]
            locs.append({
                "id": term, "label": label, "name_in_source": roi,
                "cell_count": int(k), "cell_ratio": round(k / n, 3),
                "sources": [{"ref": PMID,
                             "method": "dissection_roi (GEO per-cell metadata); dissections are enrichments, not clean separations",
                             "scope": f"{n} cells of cluster {cl}",
                             "quote_key": Q + "7f2e4fd0"}],
            })
        geno = "; ".join(f"{g.split('-')[0]}-Cre {k}" for g, k in sub.full_genotype.value_counts().items())
        nodes.append({
            "id": f"{DS}:{cl}", "name": cl, "taxonomy_id": DS, "taxonomy_level": "CLUSTER",
            "taxonomy_rank": 0, "definition_basis": "PRIOR_TRANSCRIPTOMIC", "label_origin": "AUTHOR",
            "parent_hierarchy": [{"level": "CLASS", "name": sub.class_label.iloc[0]}],
            "species": MOUSE,
            "definition_references": [PMID],
            "anatomical_location": locs,
            "notes": (f"{n} cells (GEO cluster_label {cl!r}). Driver lines: {geno}. "
                      + TERM_NOTES.get(cl, "")).strip(),
        })
    dump({"taxonomy_id": DS, "taxonomy_level": "CLUSTER", "taxonomy_rank": 0, "nodes": nodes},
         tdir / "cluster.yaml")


TERM_NOTES = {
    "LGd": ("The paper's 'dLGN' cluster: all glutamatergic dLGN cells, graded along core-shell "
            "(quotes 237389962_45eeb70e, _72e7c5bb). WMBv1: 0655 / CLUS 2650 (AT run "
            f"{AT_CLUSTER})."),
    "LP": "Glutamatergic LP cluster; 38 of its cells came from dLGN dissections.",
    "LGv": ("Glutamatergic 'LGv' cluster (quote 237389962_b395129c). 15 cells; maps to L4/5 IT "
            "CTX Glut in WMBv1 and 11 cells carry old.cluster 'HIP Exc Neurod6': treat as "
            "dissection contamination (see the AT run caveat 4)."),
    "GABA1": "The paper identifies GABA1 as RT neurons captured through imperfect dissection (quote 237389962_5a6e80e9). WMBv1: 0435 RT-ZI Gnb3 Gaba_5.",
    "GABA2": "Placed by the paper outside dLGN (quote 237389962_6fbaf310). 24 of 26 cells map to 0465 ZI Pax6 Gaba_7: likely zona incerta.",
    "GABA3": "Figure 4C schematic: LGv. WMBv1: 0840 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_7 (40/42).",
    "GABA4": "Figure 4C schematic: IGL and LGv. 19 cells. WMBv1: 0835 (13) / 0838 (5).",
    "GABA5": "Figure 4C schematic: LGv. Split between LGv and dLGN dissections. WMBv1: spread over 109 LGv-ZI Otx2 Gaba supertypes.",
    "GABA6": "Figure 4C schematic: IGL. 72 of 82 cells from dLGN dissections, consistent with IGL lying beside dLGN. WMBv1: 0837 / 0838 / 0836.",
    "Chrna1": "One of the three dLGN GABAergic (Chrna6/Sox14) types; the paper does not name the deposited labels, so the Chrna1-3 = dLGN-interneuron reading is ours (by count and markers).",
    "Chrna2": "As Chrna1.",
    "Chrna3": "As Chrna1.",
}


def dataset(meta: pd.DataFrame, out: Path):
    q = meta[meta.cluster_label != "Low Quality"]
    dump({
        "id": DS, "record_type": "Dataset", "accessions": [ACC],
        "describing_paper": PMID,
        "authors": ["Trygve E. Bakken", "Cindy T. J. van Velthoven", "Vilas Menon", "et al."],
        "year": 2021,
        "title": ("Single-cell and single-nucleus RNA-seq uncovers shared and distinct axes of "
                  "variation in dorsal LGN neurons in mice, non-human primates, and humans"),
        "assay": "SMART-seq v4 single cells (FACS-sorted tdTomato+ cells)",
        "species": MOUSE["id"],
        "dissection": [
            {"id": "UBERON:0002479", "label": "dorsal lateral geniculate nucleus",
             "name_in_source": "dLGN core- and shell-enriched dissections",
             "sources": [src("c1531158", "Methods: core/shell dissection from block-face images"),
                         src("63fa365f", "Methods: boundaries drawn by anatomists against CCFv3")]},
            {"id": "UBERON:0002983", "label": "lateral posterior nucleus of thalamus",
             "name_in_source": "LP (control)", "sources": [src("3769f157", "adjacent nuclei sampled"),
                                                           src("93431f28", "LP and LGv profiled as controls")]},
            {"id": "UBERON:0002480", "label": "ventral lateral geniculate nucleus",
             "name_in_source": "LGv (control)", "sources": [src("3769f157", "adjacent nuclei sampled")]},
        ],
        "n_cells": int(len(meta)),
        "labelsets": [
            {"name": "dissection_roi", "kind": "OBSERVATION", "origin": "AUTHOR",
             "meaning": "The microdissection the cell was sorted from: dLGN - Core, dLGN - Shell, LP, LGv.",
             "sources": [src("7f2e4fd0", "dissections enrich for core and shell; imperfect"),
                         src("63fa365f", "core/shell boundaries drawn against CCFv3"),
                         src("17579d9b", "author response: no core/shell driver or tracing; 'putative' core and shell neurons"),
                         src("dbdd05c3", "microdissections imperfect, include neighbouring regions")],
             "notes": ("Per-sample, not per-cell. Counts: " +
                       ", ".join(f"{k} {v}" for k, v in meta.dissection_roi.value_counts().items()) +
                       ". The core/shell boundary rule is not stated beyond anatomists' judgement "
                       "against CCFv3 (which has no core/shell subdivision); how LP and LGv were "
                       "dissected is not described. The dissections leak: 38 LP-cluster cells and "
                       "GABA2-6 cells come from dLGN dissections. A whole dissection is therefore "
                       "not a cell-set node; it selects cells only within a cluster.")},
            {"name": "full_genotype", "kind": "OBSERVATION", "origin": "AUTHOR",
             "meaning": "Cre driver line crossed to Ai14 (tdTomato); cells were FACS-sorted tdTomato+.",
             "sources": [src("54ea7e36", "four Cre lines x Ai14: pan-neuronal, pan-glutamatergic, pan-GABAergic"),
                         src("2a3c92ac", "FACS on tdTomato to enrich neurons")],
             "notes": ("Snap25-IRES2-Cre 1,141; Slc17a6-IRES-Cre 506; Slc32a1-IRES-Cre 297; "
                       "Gad2-IRES-Cre 243 (all ;Ai14). Confounded with dissection: LP and LGv "
                       "cells are all Snap25-Cre. Selects by transmitter class only, which the "
                       "clusters already resolve, so no cell-set node is built on it. The paper "
                       "spells the glutamatergic line Slc17a6-IRES2-Cre; the metadata IRES-Cre.")},
            {"name": "cluster_label", "kind": "CLUSTER", "origin": "AUTHOR", "taxonomy_id": DS,
             "parent_labelset": "class_label",
             "meaning": "The published clusters (Seurat, resolution 0.4).",
             "sources": [src("f0ebefe8", "FindClusters resolution 0.4 for mouse"),
                         src("7235b008", "12 neuronal (9 GABA, 3 Glut) and 3 non-neuronal types")],
             "notes": ("16 values including 'Low Quality' (73 cells, not a term). The paper "
                       "never uses the deposited names; it calls LGd 'dLGN'. org_cl.lab is a "
                       "1:1 permutation of these names.")},
            {"name": "class_label", "kind": "CLUSTER", "origin": "AUTHOR", "taxonomy_id": DS,
             "meaning": "Glut, GABA, Non-Neuronal (and 'Low Quality')."},
            {"name": "old.cluster", "kind": "CLUSTER", "origin": "AUTHOR",
             "meaning": "An older labelling deposited beside cluster_label (e.g. 'LGN Exc Scn4b', 'RT Inh Pvalb').",
             "notes": "Not described in the paper; NA for 212 cells. Not used to build sets."},
            {"name": "batch", "kind": "TECHNICAL", "meaning": "Sequencing batch (10 values)."},
            {"name": "donor", "kind": "TECHNICAL", "meaning": "Donor animal (29 ids; the paper says eight donors).",
             "notes": "29 donor ids against the paper's 'eight different donors' (quote 237389962_8b2c6e0f); unresolved."},
        ],
        "data_files": [
            {"relpath": "inputs/datasets/GSE182211_bakken2021/GSE182211_mouse_LGN_2021_exon-matrix.csv.gz",
             "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE182nnn/GSE182211/suppl/GSE182211_mouse_LGN_2021_exon-matrix.csv.gz",
             "sha256": "fd6148767afee344aa5c169a2d0e5f271b6de0b4811df03dd9ef1182ef5423cb",
             "keyed_by": "gene_symbol", "normalisation": "raw read counts (exon)"},
            {"relpath": "inputs/datasets/GSE182211_bakken2021/GSE182211_mouse_LGN_2021_intron-matrix.csv.gz",
             "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE182nnn/GSE182211/suppl/GSE182211_mouse_LGN_2021_intron-matrix.csv.gz",
             "sha256": "6f9ca915b441cbb2b84cab70d91211e31fdfdce55b0a79acab76aee320519ae2",
             "keyed_by": "gene_symbol", "normalisation": "raw read counts (intron)"},
            {"relpath": "inputs/datasets/GSE182211_bakken2021/GSE182211_mouse_LGN_2021_metadata.csv.gz",
             "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE182nnn/GSE182211/suppl/GSE182211_mouse_LGN_2021_metadata.csv.gz",
             "sha256": "c99ab4f2224f357b8c5a8879c53558d40d07594533fa98e388d46bc979f45eee",
             "keyed_by": "cell"},
        ],
        "scope_note": ("Observations: dissection_roi (anatomical dissection) and full_genotype "
                       "(Cre driver). Clusters: cluster_label under class_label, the small "
                       f"taxonomy {DS}. Cell-set nodes: dissection within the LGd cluster "
                       "(core, shell) and two cluster groupings (dLGN GABAergic, LGv/IGL "
                       "GABAergic). Macaque and human cells of the series are out of scope."),
        "notes": (f"{len(q)} cells after removing 'Low Quality'; the paper reports 2,118 "
                  "QC-qualified mouse cells and 2,020 in its Figure 4A taxonomy. The GEO "
                  "readme describes the files as human single nuclei and cell_prep_type as "
                  "'nuclei': it is a template from the human series; the mouse metadata says "
                  "Cells for all 2,187 and the paper describes FACS-sorted mouse cells. All "
                  "donors male."),
    }, out / "kb/datasets" / DS / "dataset.yaml")


def label(lbl):
    return {"kind": "LABEL", "dataset_accession": ACC, "labelset": "cluster_label", "label": lbl}


def cell_sets(meta: pd.DataFrame, out: Path):
    lgd = meta[meta.cluster_label == "LGd"].dissection_roi.value_counts()
    dis_sources = [src("7f2e4fd0", "dissections enrich for core and shell; imperfect"),
                   src("63fa365f", "core/shell boundaries drawn against CCFv3"),
                   src("17579d9b", "author response: putative core and shell neurons")]
    nodes = []
    for part, roi in (("core", "dLGN - Core"), ("shell", "dLGN - Shell")):
        nodes.append({
            "id": f"bakken2021_lgd_{part}",
            "name": f"Bakken 2021 LGd cells from the dLGN {part} microdissection",
            "definition_basis": "SELECTED_CELL_SET",
            "species": MOUSE,
            "cell_set": {"kind": "FILTER", "dataset_accession": ACC, "where": [
                {"labelset": "dissection_roi", "label": roi},
                {"labelset": "cluster_label", "label": "LGd"}]},
            "within": [f"{DS}:LGd"],
            "identification": {"basis": ["ANATOMICAL_DISSECTION"], "sources": dis_sources,
                               "notes": ("Dissection is an enrichment, not a clean separation; "
                                         "the boundary rule is not stated. Restricted to the "
                                         "LGd cluster, so the contrast with the other part "
                                         "holds cluster fixed.")},
            "label_origin": "DERIVED_GROUPING",
            "anatomical_location": [{"id": "UBERON:0002479", "label": "dorsal lateral geniculate nucleus",
                                     "name_in_source": roi, "sources": dis_sources[:1]}],
            "runs": [{"run_id": "at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1",
                      "kind": "ANNOTATION_TRANSFER", "source_label": f"LGd {part}"},
                     {"run_id": "de_run_20261204_bakken2021_lgn_cellsets_de", "kind": "DIFFERENTIAL_EXPRESSION"},
                     {"run_id": "de_run_20261204_bakken2021_lgn_cellsets_expr", "kind": "EXPRESSION_COMPARISON"}],
            "notes": (f"{int(lgd[roi])} cells. AT: core and shell land on the same WMBv1 "
                      "cluster (2650) at every level; the coreshell run is a negative result "
                      "for separating them in WMBv1."),
        })
    nodes.append({
        "id": "bakken2021_dlgn_gaba",
        "name": "Bakken 2021 dLGN GABAergic clusters (Chrna1-3) pooled",
        "definition_basis": "SELECTED_CELL_SET",
        "species": MOUSE,
        "cell_set": {"kind": "ANY_OF", "dataset_accession": ACC,
                     "members": [label("Chrna1"), label("Chrna2"), label("Chrna3")]},
        "label_origin": "DERIVED_GROUPING",
        "grouping_rationale": {
            "basis": ["CURATOR_JUDGEMENT"],
            "sources": [src("d5bb7157", "three GABAergic types assigned to dLGN"),
                        src("35ac48b3", "mouse dLGN GABAergic types are Chrna6/Sox14-expressing")],
            "notes": ("The paper assigns three GABAergic types to dLGN and calls them "
                      "Chrna6/Sox14-expressing, but never names the deposited labels. Chrna1-3 "
                      "are those three by count (9 GABA = 3 Chrna + GABA1-6) and by name; that "
                      "reading is ours. Pooled because the three are subtypes of one classical "
                      "type and split purity between them in the per-cluster run.")},
        "runs": [{"run_id": "at_run_20261117_bakken2021_lgn_dlgnin_mmc_wmbv1",
                  "kind": "ANNOTATION_TRANSFER", "source_label": "dLGN GABA (Chrna1-3)"}],
        "notes": ("452 cells. All land on 0872 SCsg Gabrr2 Gaba_1; at cluster level Chrna1 "
                  "-> 3798 (109/146) and Chrna2 -> 3797/3799, so the members are not identical "
                  "in WMBv1. Pooled purity among 2,114 cells is informative (other GABAergic "
                  "types are in the query)."),
    })
    nodes.append({
        "id": "bakken2021_lgv_igl_gaba",
        "name": "Bakken 2021 LGv/IGL GABAergic clusters (GABA3-6) pooled",
        "definition_basis": "SELECTED_CELL_SET",
        "species": MOUSE,
        "cell_set": {"kind": "ANY_OF", "dataset_accession": ACC,
                     "members": [label(f"GABA{i}") for i in (3, 4, 5, 6)]},
        "label_origin": "DERIVED_GROUPING",
        "grouping_rationale": {
            "basis": ["CURATOR_JUDGEMENT"],
            "sources": [src("6fbaf310", "GABA2-6 not in dLGN; in IGL, LGv and LP"),
                        src("23c05f79", "GABA2-6 share Npy, Nkx2-2, Dlx1/2/5/6")],
            "notes": ("Clusters the paper places in LGv/IGL, pooled to match the classical "
                      "LGv/IGL GABAergic population. GABA2 left out on results (below)."),
            "excluded": [{"cell_set": label("GABA2"),
                          "reason": ("Only 3 of 26 cells from the LGv dissection; 24 of 26 map "
                                     "to WMBv1 0465 ZI Pax6 Gaba_7: likely zona incerta."),
                          "runs": [AT_CLUSTER]}]},
        "runs": [{"run_id": "at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1",
                  "kind": "ANNOTATION_TRANSFER", "source_label": "LGv/IGL GABA (GABA3-6)"}],
        "notes": ("269 cells. The pool hides its members: at supertype GABA3 -> 0840 (40/42), "
                  "GABA4 -> 0835 (13/19), GABA5 -> LGv-ZI Otx2 supertypes (spread), GABA6 -> "
                  "0837/0838/0836. Pooled supertype F1 is far below the members'; read the "
                  "member rows, not the pool."),
    })
    dump({"dataset_id": DS, "nodes": nodes,
          "notes": "Thalamus cell-set backfill, 2026-12-04 (research/thalamus/cellsets_20261204/)."},
         out / "kb/datasets" / DS / "cell_sets.yaml")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    meta = pd.read_csv(META)
    taxonomy(meta, out)
    dataset(meta, out)
    cell_sets(meta, out)
