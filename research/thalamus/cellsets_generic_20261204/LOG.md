# Decision log — thalamus cell sets, AT regrouping, within-dataset DE

Branch `content/thalamus-cell-sets-generic` (clone evidencell_4), started 2026-12-04.
Entries are chronological. Each says what was searched or run, what was
ambiguous, what was decided and why, and what guidance or tooling was missing.
Loop-backs (an earlier choice revisited because of a later result) are tagged
**LOOP**.

---

## 0. Orientation

**Data placement.** The five retrieved datasets were symlinked into
`inputs/datasets/{GSE…_name}/`. `inputs/datasets/` is *not* gitignored (earlier
runs committed matrices there, e.g. `GSE280167_bhatt2025/*.mtx.gz`), so the
symlinks were added to `.git/info/exclude` to keep them out of commits.
- Missing guidance: nothing says where a session should put retrieved data or
  that `inputs/datasets/` is tracked. A one-line rule (or a gitignore pattern for
  matrices) would prevent accidental commits.

**Schema / validator reading.** `planning/cell_set_nodes.md`, which CLAUDE.md
cites as the design doc (PR #326), does not exist in this checkout. The rules
were read from `schema/celltype_mapping.yaml` (Dataset, Labelset,
CellSetCollection, CellSetIdentification, GroupingRationale) and
`src/evidencell/cell_sets.py` + `tests/test_cell_sets.py`. Rules that matter and
are only discoverable in code:
- the small taxonomy id must equal the dataset id (`source_node` resolution
  looks for `kb/datasets/{taxonomy_id}/dataset.yaml`);
- a single cluster is never a node (it is a taxonomy term); a FILTER of an
  OBSERVATION label and a CLUSTER label needs `within: [{tax}:{label}]`;
- a whole dissection is not a node; a dissection may only narrow a cluster;
- a TECHNICAL-only filter is not a node;
- `DERIVED_FROM_EXPRESSION` is for taxonomy terms only (no cell-set node);
- quotes for a dataset record live in `references/{dataset_id}/`, not in the
  region store, so quotes already in `references/thalamus/` must be re-added
  there through `write_quote_to_refs()` (same key, since the key is derived from
  corpus id + text).
- Missing guidance: a worked example in the KB. No `kb/datasets/*/` directory
  exists yet (the two flat files there are BulkDataset records).

**Existing runs and notes read.** `planning/content-notes/thalamus_*` and the
manifests of the 13 thalamus AT runs. Key facts for this task:

| Dataset | Labels used by existing runs | Label origin |
|---|---|---|
| Phillips 2019 GSE133912 | Projection (5), cluster (17), pooled | AUTHOR (deposited) |
| Bakken 2021 GSE182211 | cluster_label, core/shell dissection within LGd, pools | AUTHOR |
| Kapustina 2024 GSE227627 | ATN (all cells), derived_k3, AD/AV/AM/peri-ATN | **re-derived from expression** (no labels deposited) |
| Gao 2023 GSE208707 | PVT pool, PVT1–5, AP groups | **re-derived from expression** (only phase-1 labels deposited) |
| Li 2020 GSE145273 | TRN Pvalb+, Spp1+/Ecel1+/DP/DN | AUTHOR (SCP344), but the labels are *binarised Spp1/Ecel1 expression calls* |

Consequence (principle 3): for Kapustina, Gao and Li, the label is itself an
expression readout. Expression or DE of the genes used to make it (Kapustina:
C1ql2, Slc17a7, Gjc1, Myo5c, Rreb1, Foxp1, Necab1, Calb2; Gao: the top-30
Supp. 1c DEGs per PVT type; Li: Spp1, Ecel1) is not evidence about the label.
Several KB markers are exactly these genes (AD C1ql2; TRN Spp1/Ecel1; PVT2
Col12a1). These datasets also have no cell-set nodes to offer unless they carry
an observation column.

`research/thalamus/annotation_transfer/li2020_trn/` and
`…/gao2023_pvt/derived/`, cited by run manifests, are not in this checkout
(they were on other branches). The per-cell MapMyCells outputs that matter are
in the run directories (`mmc_results.csv`) or the retrieved folders.

## 0.1 Metadata inventory and confounds (no KB writes)

Read every metadata column of the four tabular deposits.

- **Phillips GSE133912.** OBSERVATION: `Projection` (retrograde label).
  CLUSTER: `cluster` (per projection system) and `joint_cluster` (1–9, across
  systems; meaning to be grounded). TECHNICAL: `date_lib` (3 libraries),
  `plate`, `animal_id`, `date_sort`. All male.
  - **Confound:** Somatosensory cells are all in library 2017-10-06; Visual
    cells all in library 2/21/2018. Visual vs Somatosensory is fully
    confounded with library. Motor, Prefrontal and Auditory span all three
    libraries, so Motor vs Somatosensory can be held at library 2017-10-06
    (Motor 165, Somatosensory 285 cells).
  - Animal is nested in projection (one injection per animal). Unavoidable;
    stated, not fixable.
  - joint_cluster crosses systems: joint 2 = Mot_2 122 + Som_2 123 + Mot_4 31;
    joint 1 = Som_1 76 + Mot_1 45 + Pfr_1 24; joint 4 = Mot_3 146 + Som_3 56.
- **Bakken GSE182211.** OBSERVATION: `dissection_roi` (dLGN core / shell, LP,
  LGv) and `full_genotype` (Cre driver × Ai14, FACS RFP+: Snap25 1141,
  Slc17a6 506, Slc32a1 297, Gad2 243). CLUSTER: `cluster_label`. TECHNICAL:
  `batch`, `donor`.
  - **Confound:** LP and LGv dissections are all Snap25-Cre and all in batches
    R8S4-161028 / R8S4-190116; no dLGN cell is in those batches. Any LGv- or
    LP-dissected vs dLGN-dissected contrast is confounded with batch and year.
    Core vs shell is not: both span six batches and three drivers.
  - Driver lines behave as expected (no Slc17a6-Cre cell in a GABA cluster; no
    Slc32a1/Gad2 cell in LGd), which is a sanity check on the deposit.
- **Kapustina GSE227627.** Columns: well, barcode, animalId (1–3, −1),
  `source` (16 values "Mark_Anterior Thalamus_{date}_{n}", plate-like). No
  observation column is visible; meaning to be grounded.
- **Gao GSE208707.** `sample` (4 male, 6 female), `Sex`, phase-1
  `cluster.ids`, many `SCT_snn_res.*` columns. No dissection or position
  column is visible; to be grounded. Sex is perfectly nested in sample.

## 0.2 Mechanical candidates and survey

`just find-candidates {graph} {node} CCN20230722 {0,1} 5` for the 31 nodes with
markers or at_source_sets (62 files in `candidates/`, ~30 s each, so 30 min
serial; run in background). Output is a text preamble followed by JSON;
summarising needed a parser that skips to the first `{`. Missing tooling: a
`--json`-only flag and a batch mode over a region.

Survey written (`survey.md`). Seven questions chosen (Q1 PO M1 vs S1; Q2 dLGN /
LP / LD among visual-projecting cells; Q3 dLGN core vs shell; Q4 LGv/IGL GABA;
Q5 ATN; Q6 PVT; Q7 TRN). Decision: put most effort into Q1–Q4, where an
observation (projection, dissection, driver) exists and labels are AUTHOR; Q5–Q7
can only be read against derived labels and are handled to say what is and is
not circular.

Bakken grounding (subagent) returned 41 verbatim quotes. Two existing quotes in
`references/thalamus/quotes/237389962.json` differ from the Europe PMC text by
whitespace (`db017a91` "Calb1-and"; `1dd0f6d1`). Not touched: quote texts are
append-only; noted for a later pass. The paper never states which driver line
went into which dissection; the Snap25-only LGv/LP pattern is visible only in GEO.
