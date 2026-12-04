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

## 1.0 Grounding results (four subagents, one per paper)

Each agent fetched full text, saved it under `_fulltext/` (gitignored), and
wrote `grounding/{paper}.json` with verbatim quotes checked character-for-
character by script. What decides the cell-set design:

| Dataset | Observation that chose the sequenced cells | Cell-set nodes possible? |
|---|---|---|
| Phillips GSE133912 | retrograde label from one cortical target per animal (Projection) | **yes**: Projection, Projection × cluster |
| Bakken GSE182211 | dissection_roi; Cre-driver × Ai14 FACS (full_genotype) | **yes**: dissection within a cluster; driver within a cluster |
| Kapustina GSE227627 | whole ATN microdissected in one piece, hand-picked "neuron-like" cells; no label, no per-nucleus dissection | **no** (a whole dissection is not a node) |
| Gao GSE208707 | PVT punches covering the whole AP extent, pooled 4 mice/sample, no sorting | **no**; AP position of PVT1–5 is from ISH in separate mice |
| Li GSE145273 | Pvalb-tdTomato (BAC) only *guided* TRN dissection; FACS on a DNA dye (± NeuN); retrograde tracing in separate animals | **no**; the projection link is indirect via FISH of Spp1/Ecel1 |

Data-vs-paper discrepancies found (recorded in the dataset records' notes):
- **GSE133911 is pooled-cell bulk RNA-seq** (120 samples, 22 nuclei, labels
  `thalamic_area` × `injection_site`), not a single-nucleus companion as the
  task brief says. Not usable for per-cell AT or `de-local`; it is a
  correlation-route dataset. Not retrieved; decision: out of scope here, noted
  as the route to nucleus-level declarations (it has PO and VB from barrel
  cortex, VA/VL/VM from M1, LGd/LP from V1, MD from orbital cortex; no MGB).
- Phillips: Plate_26 `date_lib` is NA in GEO (2018-02-21 in Source Data 3);
  animal ANM407216 appears under both Visual and Auditory; `ANm399516` case.
- Kapustina: key-resources table gives GSE227627, the methods paragraph
  GSE255953; 165 empty metadata rows; `source` meaning not stated (inferred:
  collection date + batch).
- Gao: figure legends keep pre-revision counts (13,220 nuclei, 4,067 PVT);
  female sample preparation not described; nuclei per sample 875–7,213.
- Li: 383 control nuclei (thalamus, GP) sit inside the GEO "TRN" table; the
  Spp1/Ecel1 on/off threshold is not stated (only ln(TPM+1) ≥ 1.1 elsewhere).
- Bakken: 2,187 (GEO) vs 2,118 (text) vs 2,020 (Fig 4A) cells.

Missing guidance: the quote store cannot hold GEO text (`DATABASE_RECORD` is
"not usable yet": the store is keyed by paper corpus id). Facts that only the
deposit states (driver × dissection allocation, batch confound) therefore live
in `notes`, unquoted.

## 1.1 Bakken records

- Quotes added to `references/GSE182211/` with a script
  (`scripts/add_quotes.py`) that refuses any quote not found verbatim in the
  saved full text, then calls `write_quote_to_refs()` and sets
  status VERIFIED / verified_against EUROPEPMC_FULLTEXT. Three quotes already in
  `references/thalamus/` were re-added (same keys).
- Generated YAML (taxonomy terms, cell sets) is written through
  `scripts/hook_write.sh`, which feeds the file to the repo's pre-edit hook as a
  simulated Write and copies it only on pass (tested on a broken file: blocked).
  Reason: hand-retyping generated YAML into Write wastes effort and invites
  typos; the validation is the same.
- `kb/datasets/GSE182211/dataset.yaml`: OBSERVATION dissection_roi and
  full_genotype; CLUSTER cluster_label; TECHNICAL batch, donor.
- `kb/taxonomy/GSE182211/cluster.yaml`: 15 terms.
- `cell_sets.yaml`: LGd × core, LGd × shell (FILTER, within LGd); Chrna1–3 pool
  (SOURCE_STATES_EQUIVALENT); GABA3–6 pool (CURATOR_JUDGEMENT, GABA2 excluded
  with reason and run).
- Ambiguity: `label_origin` for a pool of AUTHOR clusters — set to
  DERIVED_GROUPING ("our union of AUTHOR sets"). For a FILTER of two AUTHOR
  columns, AUTHOR.

**Exploration that will drive a new grouping (Q4).** GABA5 splits across WMB
LGv-ZI Otx2 and ZI Pax6 supertypes. Cross-tabulated by dissection
(`scripts/mmc_xtab.py`): LGv-dissected GABA5 → 52/63 LGv-ZI Otx2 (0496–0500),
2/63 ZI Pax6; dLGN-dissected (core+shell, 58) → 33/58 LGv-ZI Otx2, 14/58 ZI Pax6
(0469, 0461, 0466). The ZI landing concentrates in cells from the leaky dLGN
dissection, as for GABA2. Caveat: dissection is confounded with batch for LGv.
→ nodes and an AT run for GABA5 × dissection.
