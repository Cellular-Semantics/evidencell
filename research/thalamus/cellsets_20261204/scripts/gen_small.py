"""Dataset records and small taxonomies for Li 2020 (GSE145273), Gao 2023
(GSE208707) and Kapustina 2024 (GSE227627).

None of the three has a per-cell observation that selects cells (each is a
whole dissection), so the only cell-set nodes are groupings of Gao's derived
labels that existing at_source_sets entries name. Derived labels (ours, from
expression) are terms of the dataset's own taxonomy with label_origin
DERIVED_FROM_EXPRESSION, apart from the authors' labels.

Usage: uv run python -I gen_small.py CELLS_DIR OUT_DIR   (CELLS_DIR from build_cells.py)
"""
import sys
from pathlib import Path

import pandas as pd
import yaml

MOUSE = {"id": "NCBITaxon:10090", "label": "Mus musculus", "name_in_source": "mouse"}
K = "kb/annotation_transfer_runs/"


def dump(obj, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(obj, sort_keys=False, allow_unicode=True, width=100))


def term(tax, label, level, rank, origin, pmid, notes, parent=None):
    n = {"id": f"{tax}:{label}", "name": label, "taxonomy_id": tax, "taxonomy_level": level,
         "taxonomy_rank": rank, "definition_basis": "PRIOR_TRANSCRIPTOMIC", "label_origin": origin,
         "species": MOUSE, "definition_references": [pmid], "notes": notes}
    if parent:
        n["parent_hierarchy"] = [{"level": parent[0], "name": parent[1]}]
    return n


def meta(tax, name, ds, levels, notes):
    return {"taxonomy_id": tax, "taxonomy_name": name, "dataset": ds,
            "species_id": MOUSE["id"], "species_label": MOUSE["label"],
            "ingest_date": "2026-12-04", "level_counts": levels, "notes": notes}


# ── Li 2020 ────────────────────────────────────────────────────────────────

def li(cells, out):
    DS, PMID, Q = "GSE145273", "PMID:32699411", "220696191_"
    S = lambda k, m, s="adult female mouse TRN, Smart-seq2 snRNA-seq": {"ref": PMID, "method": m, "scope": s, "quote_key": Q + k}
    t = cells.Type.value_counts()
    tdir = out / "kb/taxonomy" / DS
    dump(meta(DS, "Li 2020 TRN Pvalb+ nuclei and their Spp1/Ecel1 segments", DS,
              {"CLASS": 1, "CLUSTER": 4},
              "CLASS: the authors' Gad2+ Pvalb+ TRN cluster (the 671 nuclei deposited as SCP344). "
              "CLUSTER: the SCP344 Type annotation, which is a binarised Spp1/Ecel1 call on a "
              "continuum, not a clustering."), tdir / "taxonomy_meta.yaml")
    dump({"taxonomy_id": DS, "taxonomy_level": "CLASS", "taxonomy_rank": 1, "nodes": [
        term(DS, "TRN Pvalb+", "CLASS", 1, "AUTHOR", PMID,
             "The predominant Gad2+ Pvalb+ cluster of the TRN dissection, identified by the authors as "
             "TRN inhibitory neurons (quote 220696191_b7eca63f). 671 nuclei in SCP344; 670 after the "
             "one-row name/annotation offset is corrected. Not deposited as a GEO column: membership "
             "is the SCP344 cell list. Label 'TRN Pvalb+' is ours (the AT run's); the authors say "
             "'this Pvalb+ cluster'.")]}, tdir / "class.yaml")
    notes = {
        "Spp1+": "Spp1 on, Ecel1 off. FISH: TRN core (quote 220696191_4670cd19); FO-projecting TRN cells are 85.7% Spp1+ in separate retrograde-bead animals (quote 220696191_6604c52c).",
        "Ecel1+": "Ecel1 on, Spp1 off. FISH: TRN shell; HO-projecting TRN cells are 86.0% Ecel1+ in separate animals (quote 220696191_6604c52c).",
        "DP": "Both on. Intermediate on the gradient, intermingled in situ (quotes 220696191_2010a401, _4670cd19). The DP/DN split counts are not in the paper.",
        "DN": "Both off. As DP.",
    }
    dump({"taxonomy_id": DS, "taxonomy_level": "CLUSTER", "taxonomy_rank": 0, "nodes": [
        term(DS, lab, "CLUSTER", 0, "AUTHOR", PMID,
             f"{int(t[lab])} nuclei (SCP344 Type). Assigned by the authors from whether Spp1 or Ecel1 is "
             "expressed (quote 220696191_9b59d333), along a continuum with no discrete subtypes "
             f"(quote 220696191_0771aa24): Spp1 and Ecel1 on these sets are circular. {notes[lab]}",
             parent=("CLASS", "TRN Pvalb+"))
        for lab in ("Spp1+", "Ecel1+", "DP", "DN")]}, tdir / "cluster.yaml")
    dump({
        "id": DS, "record_type": "Dataset", "accessions": [f"GEO:{DS}", "SCP:SCP344"],
        "describing_paper": PMID, "authors": ["Yinqing Li", "Violeta G. Lopez-Huerta", "et al."], "year": 2020,
        "title": "Distinct subnetworks of the thalamic reticular nucleus",
        "assay": "Smart-seq2-style plate snRNA-seq (Nextera XT, NextSeq 500); values ln(TPM+1)",
        "species": MOUSE["id"], "n_cells": 1687,
        "dissection": [{"id": "UBERON:0001903", "label": "thalamic reticular nucleus",
                        "name_in_source": "tdTomato+ TRN micro-dissected from Pvalb-tdTomato mice",
                        "sources": [S("f3beff4f", "TRN micro-dissected from Pvalb-tdTomato mice; 1,687 nuclei"),
                                    S("4dfca9de", "fluorescence-aided micro-dissection from 250 um slices")]}],
        "labelsets": [
            {"name": "source_file", "kind": "OBSERVATION", "origin": "AUTHOR",
             "meaning": "Which GEO matrix the nucleus is in: TRN (1,687 columns), nonTRN (thalamus and GPe controls, 871), patch (Patch-seq, 95).",
             "sources": [S("4dfca9de", "TRN and control dissections"), S("9967cc71", "control dissections: thalamus and globus pallidus"),
                         S("182ad28d", "Patch-seq of TRN neurons", "Pvalb-tdTomato slices, P25-30")],
             "notes": ("Not a metadata column: the file a nucleus was deposited in. The sort gate was a "
                       "nuclear dye (and NeuN in one batch), not tdTomato (quote 220696191_282846c5), so "
                       "the TRN set is a whole dissection, not a driver-selected set, and is not a "
                       "cell-set node. Per-dissection counts for the controls are not in the paper.")},
            {"name": "scp344_cell", "kind": "CLUSTER", "origin": "AUTHOR", "taxonomy_id": DS,
             "meaning": "Membership of the authors' Gad2+ Pvalb+ TRN cluster (the SCP344 cell list): value 'TRN Pvalb+'.",
             "sources": [S("b7eca63f", "671 TRN neurons = the Pvalb+ cluster within the Gad2+ clustering")]},
            {"name": "Type", "kind": "CLUSTER", "origin": "AUTHOR", "taxonomy_id": DS, "parent_labelset": "scp344_cell",
             "meaning": "SCP344 per-nucleus annotation: Spp1+, Ecel1+, DP, DN.",
             "sources": [S("9b59d333", "segments assigned by whether Spp1 or Ecel1 is expressed"),
                         S("0771aa24", "no distinct subtypes; a gradient")],
             "notes": ("Author-deposited but assigned from two genes' expression, not by clustering; "
                       "the on/off threshold is not stated in the paper. SCP344 cell names are offset one "
                       "row against Type (research/thalamus/annotation_transfer/li2020_trn/README.md).")},
        ],
        "data_files": [{"relpath": f"inputs/datasets/GSE145273_li2020/GSE145273_TPM.{p}.tsv.gz",
                        "url": f"https://ftp.ncbi.nlm.nih.gov/geo/series/GSE145nnn/GSE145273/suppl/GSE145273_TPM.{p}.tsv.gz",
                        "keyed_by": "gene_symbol", "normalisation": "ln(TPM+1) (named TPM)"}
                       for p in ("TRN", "nonTRN", "patch")],
        "scope_note": ("Observation: source_file (dissection; Patch-seq). Clusters: the TRN Pvalb+ cluster "
                       f"and its Type segments (small taxonomy {DS}). No cell-set nodes: the only "
                       "observation is a whole dissection. Projection and core/shell position were measured "
                       "in other animals, never on the sequenced nuclei."),
        "notes": "Female mice 13-15 weeks (quote 220696191_4dfca9de).",
    }, out / "kb/datasets" / DS / "dataset.yaml")


# ── Gao 2023 ───────────────────────────────────────────────────────────────

GAO_RUNS = {"cluster": "at_run_20261126_gao2023_pvt_cluster_mmc_wmbv1",
            "pooled": "at_run_20261126_gao2023_pvt_pooled_mmc_wmbv1",
            "ap": "at_run_20261126_gao2023_pvt_ap_mmc_wmbv1"}


def gao(cells, out):
    DS, PMID, Q = "GSE208707", "PMID:36867023", "251021326_"
    S = lambda k, m, s="adult mouse PVT punches, 10x snRNA-seq": {"ref": PMID, "method": m, "scope": s, "quote_key": Q + k}
    allmeta = pd.read_csv("inputs/datasets/GSE208707_gao2023/GSE208707_allnuclei_metadata.csv.gz", index_col=0)
    tdir = out / "kb/taxonomy" / DS
    cid = allmeta["cluster.ids"].value_counts()
    xt = pd.crosstab(cells["cluster.ids"], cells.derived_pvt)
    nodes = []
    for lab, n in cid.items():
        note = f"{n} nuclei (phase-1 cluster; quote 251021326_b273b5ee)."
        if lab in xt.index:
            row = xt.loc[lab]
            top = ", ".join(f"{k} {v}" for k, v in row[row > 0].sort_values(ascending=False).head(4).items())
            note += f" Our derived labels within it: {top}."
        nodes.append(term(DS, lab, "CLUSTER", 0, "AUTHOR", PMID, note))
    DD = DS  # small taxonomies must share the dataset id; derived terms differ by label_origin only
    dv = cells.derived_pvt.value_counts()
    nodes += [term(DS, lab, "CLUSTER", 0, "DERIVED_FROM_EXPRESSION", PMID,
                   f"{n} nuclei. Derived by us from the paper's published markers (labels_pvt_clusters.json "
                   f"of {GAO_RUNS['cluster']}); the paper's PVT1-5 are not deposited. Not a source for "
                   "checks of the genes used to assign it.")
              for lab, n in dv.items()]
    dump(meta(DS, "Gao 2023 PVT snRNA-seq: phase-1 clusters (AUTHOR) and re-derived PVT1-5 (DERIVED)", DS,
              {"CLUSTER": len(nodes)},
              "Two labelsets share this taxonomy: cluster.ids (AUTHOR phase-1 clusters of all 20,503 nuclei) "
              "and derived_pvt (our labels for the 10,307 neuron nuclei, DERIVED_FROM_EXPRESSION). The "
              "two are not nested."), tdir / "taxonomy_meta.yaml")
    dump({"taxonomy_id": DS, "taxonomy_level": "CLUSTER", "taxonomy_rank": 0, "nodes": nodes}, tdir / "cluster.yaml")
    dump({
        "id": DS, "record_type": "Dataset", "accessions": [f"GEO:{DS}"], "describing_paper": PMID,
        "authors": ["Claire Gao", "Chiraag A. Gohel", "Yan Leng", "et al."], "year": 2023,
        "title": "Molecular and spatial profiling of the paraventricular nucleus of the thalamus",
        "assay": "10x Chromium single-nucleus 3' RNA-seq", "species": MOUSE["id"], "n_cells": int(len(allmeta)),
        "dissection": [{"id": "UBERON:0001920", "label": "paraventricular nucleus of thalamus",
                        "name_in_source": "punches through the whole antero-posterior PVT, with surrounding tissue",
                        "sources": [S("4907d87c", "punches covered the whole AP extent; 4 mice pooled per sample"),
                                    S("d05bfedf", "punches included PVT and surrounding regions")]}],
        "labelsets": [
            {"name": "cluster.ids", "kind": "CLUSTER", "origin": "AUTHOR", "taxonomy_id": DS,
             "meaning": "Phase-1 clusters: Neurons (1)-(8) and non-neuronal classes.",
             "sources": [S("b273b5ee", "phase-1 clusters assigned to cell types"), S("ab20a3df", "Neurons (1)-(8) re-clustered in phase 2")]},
            {"name": "derived_pvt", "kind": "CLUSTER", "origin": "DERIVED_FROM_EXPRESSION", "taxonomy_id": DD,
             "meaning": "Our PVT1-5 / MD / IMD / Hb / BSTpr / unassigned labels for the 10,307 neuron nuclei.",
             "notes": f"Not a GEO column: labels_pvt_clusters.json in {GAO_RUNS['cluster']}."},
            {"name": "Sex", "kind": "TECHNICAL", "meaning": "Sex of the pooled animals (per sample).",
             "sources": [S("c48ad581", "7,501 female nuclei added in revision"), S("26212d54", "sex differences not examined")]},
            {"name": "sample", "kind": "TECHNICAL", "meaning": "Library sample (10)."},
        ],
        "data_files": [{"relpath": f"inputs/datasets/GSE208707_gao2023/GSE208707_allnuclei_{p}",
                        "url": f"https://ftp.ncbi.nlm.nih.gov/geo/series/GSE208nnn/GSE208707/suppl/GSE208707_allnuclei_{p}",
                        "keyed_by": k} for p, k in (("matrix.mtx.gz", "matrix"), ("genes.tsv.gz", "gene_symbol"),
                                                    ("barcodes.tsv.gz", "cell"), ("metadata.csv.gz", "cell"))],
        "scope_note": ("No per-nucleus observation: every sample is a whole-PVT punch (aPVT/pPVT not separated). "
                       f"Author clusters: {DS}; our derived labels: {DD}. Cell-set nodes: groupings of derived "
                       "labels named by existing at_source_sets."),
        "notes": ("Paper vs deposit: figure legends are pre-revision (13,220 male nuclei, 14 clusters); the text "
                  "says 5,737 PVT nuclei but a supplementary UMAP shows 4,067. 10x chemistry and punch "
                  "coordinates are not stated."),
    }, out / "kb/datasets" / DS / "dataset.yaml")
    lab = lambda l: {"kind": "LABEL", "dataset_accession": f"GEO:{DS}", "labelset": "derived_pvt", "label": l}
    ap = [S("639993d2", "ISH: PVT1/2 posterior, PVT3/4 anterior-biased, PVT5 pan-PVT")]
    sets = [
        ("gao2023_pvt_all", "Gao 2023 PVT neurons (derived PVT1-5 pooled)", [1, 2, 3, 4, 5], "pooled", "PVT",
         "All five derived PVT labels: the PVT neuron set of the paper (quote 251021326_5d0d6920).",
         [S("5d0d6920", "PVT neurons are phase-2 clusters 0, 2, 3 and 4")]),
        ("gao2023_apvt_biased", "Gao 2023 aPVT-biased PVT neurons (derived PVT3+PVT4)", [3, 4], "ap",
         "aPVT-biased (PVT3+PVT4)", "The paper's anterior-biased pair (ISH, not per-nucleus position).", ap),
        ("gao2023_ppvt_biased", "Gao 2023 pPVT-biased PVT neurons (derived PVT1+PVT2)", [1, 2], "ap",
         "pPVT-biased (PVT1+PVT2)", "The paper's posterior-biased pair (ISH, not per-nucleus position).", ap),
    ]
    nodes = []
    for nid, name, members, run, slab, why, sources in sets:
        n = int(cells.derived_pvt.isin([f"PVT{i}" for i in members]).sum())
        nodes.append({
            "id": nid, "name": name, "definition_basis": "SELECTED_CELL_SET", "species": MOUSE,
            "cell_set": {"kind": "ANY_OF", "dataset_accession": f"GEO:{DS}", "members": [lab(f"PVT{i}") for i in members]},
            "label_origin": "DERIVED_GROUPING",
            "grouping_rationale": {"basis": ["SOURCE_STATES_EQUIVALENT"], "sources": sources,
                                   "notes": why + " Members are DERIVED_FROM_EXPRESSION labels, so the grouping is too."},
            "runs": [{"run_id": GAO_RUNS[run], "kind": "ANNOTATION_TRANSFER", "source_label": slab}],
            "notes": f"{n} nuclei.",
        })
    dump({"dataset_id": DS, "nodes": nodes, "notes": "Groupings of derived labels only; no observation sets exist for this dataset."},
         out / "kb/datasets" / DS / "cell_sets.yaml")


# ── Kapustina 2024 ─────────────────────────────────────────────────────────

def kapustina(cells, out):
    DS, PMID, Q = "GSE227627", "PMID:38427564", "268122794_"
    S = lambda k, m, s="adult mouse anterior thalamus, plate scRNA-seq": {"ref": PMID, "method": m, "scope": s, "quote_key": Q + k}
    DD = DS  # small taxonomies must share the dataset id
    dv = cells.derived_nucleus.value_counts()
    ddir = out / "kb/taxonomy" / DD
    run = "at_run_20261202_kapustina2024_atn_nuclei_mmc_wmbv1"
    dump(meta(DD, "Kapustina 2024 ATN clusters re-derived from expression", DS, {"CLUSTER": len(dv)},
              f"Labels re-derived by us (GEO has no cluster column), validated against the authors' portal "
              f"cluster means (43/45 genes agree). See {run}."), ddir / "taxonomy_meta.yaml")
    paper = {"AD": "cluster 1 (quote 268122794_994e0038)", "AV": "cluster 2 (quote 268122794_16133020)",
             "AM": "cluster 3 (quote 268122794_5c9f0a4a)", "peri-ATN": "cluster 4, neurons adjacent to the ATN (quote 268122794_a20f250d)"}
    dump({"taxonomy_id": DD, "taxonomy_level": "CLUSTER", "taxonomy_rank": 0, "nodes": [
        term(DD, l, "CLUSTER", 0, "DERIVED_FROM_EXPRESSION", PMID,
             f"{int(n)} cells. Re-creates the paper's {paper[l]}. Derived label: not a source for checks of the genes used to assign it.")
        for l, n in dv.items()]}, ddir / "cluster.yaml")
    dump({
        "id": DS, "record_type": "Dataset", "accessions": [f"GEO:{DS}"], "describing_paper": PMID,
        "authors": ["Mariya Kapustina", "et al."], "year": 2024,
        "title": "The cell-type-specific spatial organization of the anterior thalamic nuclei of the mouse brain",
        "assay": "plate-based single-cell RNA-seq (chemistry not retrievable this session)", "species": MOUSE["id"],
        "n_cells": 1344,
        "labelsets": [
            {"name": "derived_nucleus", "kind": "CLUSTER", "origin": "DERIVED_FROM_EXPRESSION", "taxonomy_id": DD,
             "meaning": "Our AD / AV / AM / peri-ATN labels for 697 neurons.",
             "sources": [S("126cc313", "scRNA-seq clusters 1-4 and their markers"), S("693c5e10", "696 neurons kept after QC")],
             "notes": f"Not a GEO column: labels_nuclei.json in {run}. 215 further cells of the AT run's 912 are unlabelled."},
            {"name": "source", "kind": "TECHNICAL", "meaning": "Plate and collection date ('Mark_Anterior Thalamus_MMDDYY_n'), plus control wells (qRNA, ERCC, blank)."},
            {"name": "animalId", "kind": "TECHNICAL", "meaning": "Animal (1, 2, 3; -1 for control wells).",
             "notes": "Each animal matches one collection date with 9 exceptions; number and sex of animals not retrievable from the text this session."},
        ],
        "data_files": [{"relpath": f"inputs/datasets/GSE227627_kapustina2024/GSE227627_{p}",
                        "url": f"https://ftp.ncbi.nlm.nih.gov/geo/series/GSE227nnn/GSE227627/suppl/GSE227627_{p}",
                        "keyed_by": k} for p, k in (("merged_counts.txt.gz", "gene_name"), ("metadata.txt.gz", "cell"))],
        "scope_note": ("No per-cell observation: one ATN dissection, no cluster column. Our derived labels: "
                       f"{DD}. No cell-set nodes."),
        "notes": ("GEO 1,344 wells (incl. control wells); the paper keeps 696 neurons after QC, our labels cover 697; "
                  "the AT run's 912 include non-neurons. Methods text (dissection boundaries, collection, chemistry) "
                  "could not be retrieved: the paper is not in Europe PMC full text and the PDF is outside this clone."),
    }, out / "kb/datasets" / DS / "dataset.yaml")


if __name__ == "__main__":
    cdir, out = Path(sys.argv[1]), Path(sys.argv[2])
    read = lambda n: pd.read_csv(cdir / f"{n}_cells.tsv.gz", sep="\t", index_col=0, dtype=str)
    li(read("li"), out)
    gao(read("gao"), out)
    kapustina(read("kapustina"), out)
