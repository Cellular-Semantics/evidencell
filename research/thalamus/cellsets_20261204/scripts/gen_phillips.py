"""Generate the Phillips 2019 single-cell dataset record, small taxonomy and cell sets.

Quotes: references/GSE133912/ (grounding/GSE133912.json). Same workflow as
gen_bakken.py: write to OUT_DIR, hook-check, then copy into kb/.

Usage: uv run python -I gen_phillips.py OUT_DIR
"""
import sys
from pathlib import Path

import pandas as pd
import yaml

DS = "GSE133912"
ACC = "GEO:GSE133912"
PMID = "PMID:31527803"
META = "inputs/datasets/GSE133912_phillips2019/GSE133912_thal_singlecell_metadata.csv.gz"
Q = "202579938_"
MOUSE = {"id": "NCBITaxon:10090", "label": "Mus musculus", "name_in_source": "mouse"}
SCOPE = "adult mouse thalamus, retrogradely labelled single cells (manual picking, 3' UMI)"
SYSTEMS = {"Motor": "motor", "Somatosensory": "somatosensory", "Visual": "visual",
           "Auditory": "auditory", "Prefrontal": "prefrontal"}
RUN_PROJ = "at_run_20261115_phillips2019_projection_mmc_wmbv1"
RUN_POOL = "at_run_20261127_phillips2019_pooled_mmc_wmbv1"


def src(key, method, scope=SCOPE):
    return {"ref": PMID, "method": method, "scope": scope, "quote_key": Q + key}


RETRO = [src("fb2109fd", "Methods: retrograde viral or tracer injection into the projection field"),
         src("717ed27e", "Methods: retrogradely labelled cells isolated and collected individually"),
         src("9ec9148a", "Methods: only the major projection complex collected; midline avoided"),
         src("1e301e96", "Methods: single-cell dissections not matched to pooled; motor midline not dissected")]


def dump(obj, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(obj, sort_keys=False, allow_unicode=True, width=100))


def batches(sub):
    return ", ".join(f"{k} {v}" for k, v in sub.date_lib.fillna("NA").value_counts().items())


def taxonomy(meta, out):
    tdir = out / "kb/taxonomy" / DS
    q = meta[meta.is_ODC == 0]
    dump({
        "taxonomy_id": DS,
        "taxonomy_name": "Phillips 2019 thalamic projection neurons, clusters within each projection system",
        "dataset": DS, "species_id": MOUSE["id"], "species_label": MOUSE["label"],
        "source_file": "GSE133912_thal_singlecell_metadata.csv.gz (GEO)",
        "ingest_date": "2026-12-04",
        "level_counts": {"CLUSTER": int(q.cluster.nunique())},
        "level_labelsets": {"CLUSTER": "cluster"},
        "notes": ("Clusters made separately within each Projection value (labelset "
                  "within_labelset), so each term holds cells of one projection system. The "
                  "joint clusters (joint_cluster, all systems together) are not built as a "
                  "taxonomy. 20 is_ODC cells have no cluster."),
    }, tdir / "taxonomy_meta.yaml")
    nodes = []
    for cl, sub in q.groupby("cluster"):
        proj = sub.Projection.iloc[0]
        notes = (f"{len(sub)} cells, all {proj}-projecting (clustered within that system; "
                 f"quote 202579938_2e3b89e8). Library batches (date_lib): {batches(sub)}. "
                 "The paper places clusters only along the pooled-cell PC1 axis and assigns "
                 "none to a nucleus (quote 202579938_160d7b06).")
        if cl == "Pfr_3":
            notes += (" All 113 cells are in one library batch (2017-06-12): the cluster may "
                      "reflect batch or that batch's dissection; not decidable from the data.")
        nodes.append({
            "id": f"{DS}:{cl}", "name": cl, "taxonomy_id": DS, "taxonomy_level": "CLUSTER",
            "taxonomy_rank": 0, "definition_basis": "PRIOR_TRANSCRIPTOMIC", "label_origin": "AUTHOR",
            "species": MOUSE, "definition_references": [PMID], "notes": notes,
        })
    dump({"taxonomy_id": DS, "taxonomy_level": "CLUSTER", "taxonomy_rank": 0, "nodes": nodes},
         tdir / "cluster.yaml")


def dataset(meta, out):
    dump({
        "id": DS, "record_type": "Dataset", "accessions": [ACC],
        "describing_paper": PMID,
        "authors": ["James W. Phillips", "Anton Schulmann", "Erina Hara", "et al."],
        "year": 2019, "title": "A repeated molecular architecture across thalamic pathways",
        "assay": "plate-based 3' single-cell RNA-seq with UMIs (Smart-Seq2 lysis, Nextera XT), manually picked cells",
        "species": MOUSE["id"],
        "n_cells": int(len(meta)),
        "labelsets": [
            {"name": "Projection", "kind": "OBSERVATION", "origin": "AUTHOR",
             "meaning": "The cortical system the cell was retrogradely labelled from: Motor, Somatosensory, Visual, Auditory, Prefrontal.",
             "sources": RETRO + [src("39565068", "Supplementary Table 3: injection coordinates (motor, somatosensory, visual)", "single-cell injections"),
                                 src("9d6b0fd6", "Supplementary Table 3: injection coordinates (auditory, prefrontal)", "single-cell injections")],
             "notes": ("Which tracer (rAAV2-retro, DiI or retrobeads) each system used, and the "
                       "named cortical areas, are not stated (coordinates only). The thalamic "
                       "nuclei dissected per system are shown only in figures. Confounded with "
                       "library batch: Somatosensory all 2017-10-06; Visual all 2/21/2018 or NA.")},
            {"name": "cluster", "kind": "CLUSTER", "origin": "AUTHOR", "taxonomy_id": DS,
             "within_labelset": "Projection",
             "meaning": "Clusters made within each projection system (Seurat 2.1, SNN on 10 PCs, Louvain, resolution 0.6).",
             "sources": [src("2e3b89e8", "each projection system clustered separately, irrespective of nuclear boundaries"),
                         src("811094b0", "SNN clustering on the top 10 PCs"),
                         src("a0d1e535", "Louvain, resolution 0.6")],
             "notes": "NA for the 20 is_ODC cells."},
            {"name": "joint_cluster", "kind": "CLUSTER", "origin": "AUTHOR",
             "meaning": "Clusters of all projection systems together (Fig. 5), values 1-9.",
             "sources": [src("2add614a", "joint clustering of all systems"),
                         src("d7b56fc6", "joint clusters mix projections; only cluster 9 is projection-specific")],
             "notes": "Deposited as floats (1.0 ... 9.0). No small taxonomy built: not needed for the current questions."},
            {"name": "date_lib", "kind": "TECHNICAL", "meaning": "Library preparation date (2017-06-12, 2017-10-06, 2/21/2018; 51 NA).",
             "sources": [src("2176c10a", "replicates distributed across batches, not randomised")],
             "notes": "Hold fixed in any contrast between projection systems. Meaning of the batch columns is not described in the paper."},
            {"name": "date_sort", "kind": "TECHNICAL", "meaning": "Sort date (13 values, mixed date formats)."},
            {"name": "plate", "kind": "TECHNICAL", "meaning": "Plate (26)."},
            {"name": "animal_id", "kind": "TECHNICAL", "meaning": "Animal (20 ids; the paper: n=20 mice).",
             "sources": [src("ee29a91b", "20 mice for single-cell RNA-seq")]},
            {"name": "is_ODC", "kind": "TECHNICAL", "meaning": "1 for the 20 cells the authors flag as oligodendroglia-contaminated.",
             "sources": [src("96fa6605", "20 contaminated cells removed, leaving 1,952")]},
        ],
        "data_files": [
            {"relpath": "inputs/datasets/GSE133912_phillips2019/GSE133912_thal_singlecell_counts.csv.gz",
             "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE133nnn/GSE133912/suppl/GSE133912_thal_singlecell_counts.csv.gz",
             "keyed_by": "gene_symbol", "normalisation": "UMI counts"},
            {"relpath": "inputs/datasets/GSE133912_phillips2019/GSE133912_thal_singlecell_metadata.csv.gz",
             "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE133nnn/GSE133912/suppl/GSE133912_thal_singlecell_metadata.csv.gz",
             "keyed_by": "cell"},
        ],
        "scope_note": (f"Observation: Projection (retrograde label). Clusters: cluster, made within "
                       f"Projection (small taxonomy {DS}); joint_cluster recorded, no taxonomy. "
                       "Cell-set nodes: the five projection sets and their union. The companion "
                       "series GEO:GSE133911 is pooled-cell RNA-seq of 22 dissected nuclei (120 "
                       "samples, quote 202579938_1a083ad0), not single nuclei; it has no cell "
                       "sets and is used here only as a nucleus-level expression reference."),
        "notes": ("1,972 cells; 1,952 after removing is_ODC, matching the paper's per-system "
                  "counts (477, 282, 429, 376, 388; quote 202579938_6ba440d2). All animals male "
                  "in the metadata; the paper does not state sex. The paper names the journal "
                  "Nature Neuroscience 22:1925."),
    }, out / "kb/datasets" / DS / "dataset.yaml")


def cell_sets(meta, out):
    q = meta[meta.is_ODC == 0]
    nodes = []
    for proj, word in SYSTEMS.items():
        sub = meta[meta.Projection == proj]
        nodes.append({
            "id": f"phillips2019_{word}",
            "name": f"Phillips 2019 thalamic neurons retrogradely labelled from {word} cortex",
            "definition_basis": "SELECTED_CELL_SET", "species": MOUSE,
            "cell_set": {"kind": "LABEL", "dataset_accession": ACC, "labelset": "Projection", "label": proj},
            "identification": {"basis": ["RETROGRADE_LABEL"], "sources": RETRO,
                               "notes": ("Tracer per system and the exact cortical area are not stated. "
                                         "Only the major thalamic projection complex was collected, so "
                                         "the set is not every thalamic neuron projecting there.")},
            "label_origin": "AUTHOR",
            "runs": [{"run_id": RUN_PROJ, "kind": "ANNOTATION_TRANSFER"}],
            "notes": (f"{len(sub)} cells ({int((q.Projection == proj).sum())} after is_ODC removal, "
                      f"which the AT runs use). Batches: {batches(sub)}."),
        })
    nodes.append({
        "id": "phillips2019_cortex_projecting",
        "name": "Phillips 2019 thalamic neurons projecting to any of five cortical systems",
        "definition_basis": "SELECTED_CELL_SET", "species": MOUSE,
        "cell_set": {"kind": "ANY_OF", "dataset_accession": ACC, "members": [
            {"kind": "LABEL", "dataset_accession": ACC, "labelset": "Projection", "label": p}
            for p in SYSTEMS]},
        "identification": {"basis": ["RETROGRADE_LABEL"], "sources": RETRO},
        "label_origin": "DERIVED_GROUPING",
        "grouping_rationale": {"basis": ["CURATOR_JUDGEMENT"],
                               "notes": ("All five projection sets pooled to stand for cortex-projecting "
                                         "thalamic relay neurons in general. The pool is the whole query "
                                         "of the pooled AT run, so its purity there is 1 by construction.")},
        "runs": [{"run_id": RUN_POOL, "kind": "ANNOTATION_TRANSFER",
                  "source_label": "cortex-projecting TC (all 5 systems)"}],
        "notes": "1,972 cells; the pooled AT run scores the 1,952 that are not is_ODC.",
    })
    nodes.append({
        "id": "phillips2019_som2_mot2",
        "name": "Phillips 2019 clusters Som_2 and Mot_2 pooled (Po-like in WMBv1)",
        "definition_basis": "SELECTED_CELL_SET", "species": MOUSE,
        "cell_set": {"kind": "ANY_OF", "dataset_accession": ACC, "members": [
            {"kind": "LABEL", "dataset_accession": ACC, "labelset": "cluster", "label": c} for c in ("Som_2", "Mot_2")]},
        "label_origin": "DERIVED_GROUPING",
        "grouping_rationale": {
            "basis": ["FROM_RESULTS"],
            "runs": ["at_run_20261115_phillips2019_syscluster_mmc_wmbv1", "de_run_20261204_phillips2019_cellsets_de"],
            "notes": ("Som_2 (S1-projecting) and Mot_2 (M1-projecting) both land mainly on WMBv1 CLUS 2663 "
                      "(MERFISH: posterior complex 0.68) and split its purity between them (0.52 / 0.47). "
                      "Within the 2017-10-06 library batch, som_2 vs mot_2 has no DE gene at padj <= 0.01. "
                      "The pooled run's purity (0.99) is high by construction: read it beside the members.")},
        "runs": [{"run_id": "at_run_20261204_phillips2019_polike_mmc_wmbv1", "kind": "ANNOTATION_TRANSFER",
                  "source_label": "Som_2+Mot_2 (Po-like, pooled)"}],
        "notes": ("284 cells (132 + 152). Not cleanly Po by expression: against GSE133911 nucleus pools they "
                  "sit between VB and PO (research/thalamus/cellsets_20261204/review.md, Po vs VPM)."),
    })
    dump({"dataset_id": DS, "nodes": nodes,
          "notes": "Thalamus cell-set backfill, 2026-12-04 (research/thalamus/cellsets_20261204/)."},
         out / "kb/datasets" / DS / "cell_sets.yaml")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    meta = pd.read_csv(META, index_col=0)
    taxonomy(meta, out)
    dataset(meta, out)
    cell_sets(meta, out)
