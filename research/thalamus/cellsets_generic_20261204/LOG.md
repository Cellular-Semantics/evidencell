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

## 1.2 Phillips records (part 1) and Q1 analysis

- Quotes: 16 added to `references/GSE133912/` (14 Europe PMC, 2 SUPPLEMENTARY;
  the grounding agent wrote "SUPPLEMENTARY_PDF", not a SourceMethod value, so
  `add_quotes.py` maps it). Code-repository quotes (thal_singlecell.Rmd) and
  GEO text have no SourceMethod and were not stored; the joint-cluster
  numbering rule (PC1 order) is therefore stated in notes, unquoted.
- `dataset.yaml`: OBSERVATION Projection; CLUSTER cluster (within_labelset
  Projection) and joint_cluster; TECHNICAL date_lib, animal_id, is_ODC.
- Small taxonomy GSE133912 has two level files: `cluster.yaml` (rank 0) and
  `joint_cluster.yaml` (no rank: an orthogonal clustering, not a parent
  level). Joint terms are `GSE133912:1`…`9` because a term id must be
  `{taxonomy}:{label}` and GEO writes the bare number. Ambiguity: two CLUSTER
  labelsets in one small taxonomy is allowed by the validator but not
  described anywhere.

### Q1 — M1- vs S1-projecting cells

Prompted by the survey: per-system clusters Mot_2 and Som_2 both land on 2663.
Holding the profile fixed needs a clustering shared by the two systems, which
the authors' joint_cluster is (cross-system; Fig 5a). Joint 1, 2, 4 are the
three that both systems populate (from metadata alone).

**Exploration** (`mmc_xtab.py`): joint 2 lands alike for both projections;
joint 1 splits (Motor → VAL clusters 2686/2683; Somatosensory → VPM 2649);
joint 4 alike (VM 2687, RE-Xi 0669). Per-library check for Motor joint 2:
2663 50% / 2662 19% in 2017-10-06 and 40% / 18% in 2/21/2018 — library does
not change the landing.

**AT runs** (re-scored, no new mapping):
- `at_run_20261204_phillips2019_projjoint_mmc_wmbv1`: six Projection × joint
  labels + "other". Per-label purity at a shared target is split between the
  two projections (2663: 0.46 + 0.52), which is why purity alone misleads.
- `at_run_20261204_phillips2019_projjoint_pooled_mmc_wmbv1`: Motor ∪ Som in
  joint 2 and joint 4 (FROM_RESULTS). Joint 2 → 2663 purity 0.97, F1 0.80
  (members 0.52/0.61); joint 4 → 2687 purity 0.99, F1 0.72. Joint 1 left split.

**DE runs** (`just de-local`, library 2017-10-06 held fixed):
- First design used Motor vs Som in joint 1 as the positive control; it gave
  0 genes, so the absence in joint 2 could have been low power. **LOOP**:
  added `de_run_20261204_phillips2019_joint_calibration` (joint clusters
  compared within one projection and the same animals): 262–339 genes at the
  cap. Motor vs Som in joint 2: 4 genes (Erdr1, Tenm2, Scn3b; Necab1 just
  misses), fewer than the animal-to-animal null (12; Cd9, Tspo, Runx1, Lyn:
  glial/microglial, one animal). Conclusion changed from "not tested" to
  "M1- and S1-projecting PO-like cells are not separable by transcriptome at
  this depth, and WMBv1 doesn't separate them".
- Caveat that limits the reading: all 105 Motor joint-2 cells in that library
  come from one animal (ANm399516). Animal and projection can't be separated;
  the null shows animals differ little, which is what makes the result
  usable.
- Also notable: Motor vs Som in joint 1 gives 0 DE genes, yet WMBv1 sends them
  to different clusters (VAL vs VPM). WMBv1 resolves differences that DE on
  30 vs 80 plate-seq cells can't. So "no DE" alone is weak; the stronger
  statement is the combination: WMBv1 resolves VAL/VPM but not
  M1-/S1-projecting PO cells.

Tooling notes:
- `de-local` raw tables hold only genes passing adjusted p, capped at
  `limit_per_ranking`; the count of passing genes is therefore capped (100
  per ranking). For calibration you want the uncapped count; it had to be
  recomputed by hand (scanpy) to confirm. A `n_passing` field per comparison
  in the stored run would help.
- `de-local` spec says to keep specs under `inputs/datasets/`; those folders
  are symlinks to staging here, so specs live in
  `research/thalamus/cellsets_generic_20261204/de_specs/` (each run stores a copy).
- A DE cell set that holds a TECHNICAL factor fixed (date_lib) does not match a
  cell-set node without that clause, so the node can't list the DE run in
  `runs`. Nodes cite DE runs in notes instead.

## 2/3. Bakken: dissection within cluster (Q2, Q4) and expression/DE (Q3, Q4)

**AT** `at_run_20261204_bakken2021_lgn_dissection_mmc_wmbv1` (cluster × dissection
for LP, GABA3, GABA5, GABA6; "other" for the rest):
- LP | LP dissection → LP supertypes 0659/0657/0660/0661. Phillips Vis_2/Vis_3
  (visual-projecting) land on the same LP clusters (2664, 2660, 2654): two
  independent selections agree.
- LP | dLGN dissection → 0659 45%, **0658 (LD 0.77) 32%**. The authors' "LP"
  cluster holds LD-like cells entering through the dLGN dissection. Second
  independent route (after Phillips Vis_2) to WMB's LD supertype. Neither is
  an LD selection.
- GABA5 split explained by dissection (see 1.1).

**DE/expression** `de_run_20261204_bakken2021_lgn_sets` (exon + intron counts;
`--region-markers thalamus` plus named genes):
- Q3 core vs shell held at batch R8S4-151102 × driver: Snap25 (172 vs 61)
  152 genes, Vglut2 (135 vs 31) 4 genes; core-vs-core across two batches (null)
  92 genes, mostly |lfc| < 1. Genes consistent across strata: Necab1, Trhde
  (shell), Etl4, Foxp2, Scnn1a (core). Necab1 detection 42% → 89% (Snap25
  stratum); Pvalb 95% → 82% (CPM 53 → 24); Calb1 88% → 97%. Graded, not
  on/off: Pvalb and Calb1 are in most cells on both sides. The paper derived
  its core/shell genes from these same cells (validated by RNAscope), so this
  is a reproduction with confounds held, not independent evidence.
- Q4: Sox14 in GABA4 (95%) and GABA6 (82%), not GABA3/GABA5. Penk high in
  GABA4 and GABA6; Npy high in a GABA6 subset. **LOOP** prompted by the
  expression table: per-cell check (not a stored run; computed from the
  matrix) shows Npy-high (>100 CPM) and Penk-high GABA6 cells are almost
  disjoint (16 and 47, 3 both), and the Npy-high ones land 12/16 on WMB
  0836 while Npy-low land on 0837/0838. Atlas expression
  (`TaxonomyDB.expression`) agrees: 0836 Npy 3.1, Penk 0.3; 0837/0838 Penk
  5.6/7.3; Sox14 ~4 in 0835–0838, 0.2 in 0840. This changed Q4's answer from
  "IGL NPY vs Penk not reachable" to "reachable as a CANDIDATE through
  expression". An Npy-high subset is DERIVED_FROM_EXPRESSION and cannot be a
  cell-set node; it is reported, not stored as a set.
- GABA5 LGv- vs dLGN-dissected DE is dominated by rRNA, ribosomal
  pseudogenes and Tuba1c — the batch confound shows up exactly as expected,
  so the DE list is not usable. The expression of Pax6 (76% vs 42%) is the one
  identity signal that points the same way as the ZI landing.

Tooling note: `TaxonomyDB('CCN20230722')` fails (`unable to open database
file`); it wants the DB path. The skill text gives the id form.

## 1.3 Records for datasets without observation columns (Kapustina, Gao, Li)

- Dataset records + small taxonomies whose terms carry the derived labels
  (`label_origin: DERIVED_FROM_EXPRESSION`; labelsets `derived_nucleus`,
  `derived_region` / `derived_pvt_ap` / `derived_pvt_subtype` chained by
  `parent_labelset`). Li's SCP344 `Type` is AUTHOR but a binarised
  Spp1/Ecel1 call (stated in the labelset notes).
- Term ids with spaces, `+` and parentheses (`GSE208707:aPVT-biased
  (PVT3+PVT4)`, `GSE145273:Spp1+`) pass the hook; they were needed because a
  term's label must equal the at_source_sets source_label.
- Li "TRN Pvalb+" is the union of the four Type terms, written as a
  CLUSTER_GROUPING node (SOURCE_STATES_EQUIVALENT: the paper's 671-nucleus
  Pvalb+ cluster divided into segments).
- Kapustina "ATN" (all 912 QC cells) has **no** source_node: it is a whole
  dissection, which cannot be a node, and it is not a cluster. Left unlinked;
  stated here and in the review.
- `source_node` now set on 24 of 25 declared thalamus at_source_sets.
- Grounding JSON `source_method` values were free text ("Europe PMC REST
  fullTextXML (PMC…) -> …"); `add_quotes.py` maps by prefix. The PDF-derived
  Kapustina text needed whitespace-normalised matching (pdftotext breaks lines
  inside sentences); quotes whose characters the agent had restored by hand
  (≥ read as "R") were not stored. Missing guidance: a fixed vocabulary for
  grounding agents' output, matching SourceMethod.
- Authors in Dataset records were first filled from memory, then checked
  against `references/thalamus/papers/*.json` and corrected (two initials).

## 3b. Q5 / Q6 expression on derived labels; Q7 not run

Derived-label tables written to `derived_labels/*.csv` (from the AT runs'
label JSON) and joined as a second metadata table with `origin:
DERIVED_FROM_EXPRESSION`.

- Q5 `de_run_20261204_kapustina2024_atn_nuclei`: Htr2a (AD, TRANSCRIPT)
  ≤3% everywhere though WMB 2614 has 3.4 → not measured at this depth. Sox2
  (ATN) 15% AD, ~50% AV/AM. Pairwise DE 110–183 genes per direction, but the
  labels are clusters of the same genes, so it doesn't test them.
- Q6 `de_run_20261204_gao2023_pvt_subtypes` (input: the sibling run's
  10,307-neuron h5ad, verified raw integer counts and all label ids present):
  Crh ≤1% in every subtype; Gck pan-PVT, highest PVT3/4; Gal 18% in PVT3/4 vs
  4–9%. The derivation's gene sets (Supp. 1c top-30 per type) are not stored
  in this checkout, so which KB markers are circular is known only for the six
  in `marker_check.tsv` (Col12a1, Drd2, Drd3 in the scoring sets; Esr1,
  Npffr1, Hcrtr1 held out). Missing tooling: a derived-label run should store
  the gene list it used so later checks can exclude it automatically.
- Q7 (TRN): no new run. The Type labels are Spp1/Ecel1 calls, so Spp1/Ecel1
  can't be tested; the AT question (Spp1+ → 1604, Ecel1+ spread over 093 minus
  1604) is already answered by existing runs; the corrected SCP344 label file
  (row-shift fixed) lives in `research/thalamus/annotation_transfer/li2020_trn/`,
  which is not in this checkout. Decision: report from existing runs only.

## 4. Review

Written as `review.md`. Drafting it surfaced three wrong numbers (links
22/23 → 24/25; quotes 64 → 69; an LP-vs-LGd gene count summed over a
direction that wasn't run), corrected by recounting from the files. No
further analysis was added at the review stage: the remaining gaps (LD
selection, core/shell position, IGL NPY reporter, Kapustina per-cell labels)
need data this checkout doesn't have, so another grouping or contrast would
not change a conclusion. Stopped there.
