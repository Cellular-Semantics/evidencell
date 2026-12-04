# Decision log: thalamus cell sets (2026-12-04)

Session: clone evidencell_2, branch `content/thalamus-cell-sets`. Each entry has what
was searched or checked, what was ambiguous, the decision and why, and what tooling
or guidance was missing. Loop-backs are marked **LOOP**.

## Setup

- Data folders symlinked into `inputs/datasets/{GSE…_name}/` and excluded via
  `.git/info/exclude` (they point into other checkouts).
  **Decision:** panel specs go in `research/thalamus/cellsets_20261204/panels/`,
  not beside the data. `local_de.py` says specs are "kept next to the retrieved
  data under inputs/datasets/", but here those folders are symlinks into other
  clones, and writing there would edit another checkout. The run stores the spec
  in `raw/` anyway.
  **Gap:** no guidance on where specs live when the data is shared or symlinked.
- `uv run` warns that `VIRTUAL_ENV` points at evidencell_1's venv, inherited from
  the launching shell. `unset VIRTUAL_ENV` before each call. **Gap:** the launcher
  should not export another clone's venv.

## Phase 0: survey

### Know the data (principle 2)

- **Bakken GEO readme vs data.** The deposited readme says "RNA sequencing data of
  single nuclei isolated from human lateral geniculate nucleus" and describes
  `cell_prep_type` as "Indicates that the samples are nuclei". The mouse metadata
  has `cell_prep_type = Cells` for all 2,187 rows, and the paper's mouse data are
  SMART-seq v4 single cells. The readme is a template copied from the human
  series. **Decision:** trust the per-cell metadata and the paper; record the
  mismatch in the Dataset notes.
- **Bakken `full_genotype` is a second observation.** Snap25-IRES2-Cre 1,141;
  Slc17a6-IRES-Cre 506; Slc32a1-IRES-Cre 297; Gad2-IRES-Cre 243 (all ;Ai14,
  tdT+ FACS). It is confounded with dissection: LP and LGv cells are all from
  Snap25-Cre, and only dLGN core and shell used the other drivers. Within dLGN,
  Slc17a6-Cre gives only LGd/LP glutamatergic cells and Gad2/Slc32a1-Cre only
  GABA/oligo clusters, as expected. **Decision:** record it as an OBSERVATION
  labelset (GENETIC_DRIVER). A driver set says nothing a cluster doesn't already
  say here, so no node is built on it.
- **Bakken `old.cluster`.** A second, older author labelling (e.g. 'RT Inh Pvalb',
  'vLGN Inh Shox2 Sox14'), NA for 212 cells. It is not described in the paper
  (pending the grounding agent). **Decision:** labelset kind CLUSTER, no taxonomy
  built, notes say its origin is undocumented.
- **Phillips batch × cluster.** Confirms the appendix confound, with one
  correction. Visual: 403 cells in 2/21/2018, 32 with no `date_lib` (435 cells;
  the appendix's 399/429 counts exclude something, perhaps the ODC cells; to
  check). Somatosensory: all 285 in 2017-10-06. **New:** `Pfr_3` is 113/113 in
  2017-06-12, so one cluster is wholly one library batch. Its landing
  (0644 PVT-PT, 0665, 0650) is midline/intralaminar. **Ambiguous:** batch-driven
  cluster, or that batch's dissection reached further medial. Not decidable from
  the metadata; noted on the term.
- **Kapustina cell counts.** GEO 1,344 wells; the AT run used 912 cells; the
  derived AD/AV/AM/peri-ATN labels cover 697. The paper's QC text (quote
  268122794_693c5e10) keeps **696** neurons after removing oligodendrocytes and
  non-neuronal cells (Snap25 < 10). So the 697 labelled cells correspond to the
  paper's neurons. The 912 are the AT run's own QC and include non-neurons. The
  appendix's "912 after QC" mixes the two. **Decision:** the coverage
  denominator for AD/AV/AM is the derived-label cells, not 912.
- **Gao author coarse clusters vs derived PVT1–5.** Crossed in the per-cell
  table. The derived labels cut across the AUTHOR `cluster.ids`: PVT3 is 848/1013
  in `Neurons (4)`, and PVT4 is 672/953 in `Neurons (2)`. PVT1 and PVT2 are both
  mostly in `Neurons (1)`. **This matters for PVT3 vs PVT4.** The author labels
  Neurons (4) and Neurons (2) are not derived from the PVT3/PVT4 marker genes, so
  AT and DE on them are not circular the way DERIVED_FROM_EXPRESSION labels are.
- **MapMyCells bootstrap is conditional per level.** Phillips Vis_1: 55/101 cells
  pass 0.8 at supertype but 85/101 at cluster. In the hierarchical mapper each
  level's bootstrap probability is conditional on its parent, so "cells passing"
  is not nested across levels. **Gap:** the AT guidance reads coverage per level
  as if the denominators were nested. Say which denominator each number uses.

### Tools written for the survey (exploration only; not runs)

- `scripts/build_cells.py`: per-cell table = deposited metadata + existing run
  labels + shared MapMyCells output.
- `scripts/landing.py`: per group, the top WMBv1 targets with counts and the
  share of **all** cells in the group.
- `scripts/wmb_anat.py`: MERFISH anatomy rows per WMBv1 node from the taxonomy DB.
- **Gap:** none of these exist as tools. The AT run store holds F1 per label but
  not the per-cell join with metadata, so every regrouping question starts by
  rebuilding it.

### Grounding by subagent (one per paper)

- Five grounding agents (Bakken, Phillips, Li, Gao, Kapustina) and one retrieval
  agent (GSE133911). Each wrote verified quotes through `write_quote_to_refs`
  into `references/{dataset_id}/` and a JSON summary in `grounding/`, with
  what the source leaves open. Narrow briefs worked; the agents found
  corrections the appendix did not have.
- **Appendix corrections:**
  - GSE133911 is pooled-cell nucleus-level RNA-seq (120 bulk pools, 22 dissected
    nuclei), not single nuclei (quote 202579938_f95df3ad; GEO protocol text).
  - Phillips 2019 is in Nature Neuroscience, not Nature Genetics.
  - The Visual 399/429 counts are after removing the 20 is_ODC cells (435 with them).
  - Kapustina 912 vs 696/697 (above).
  - Li 2020: the Spp1/Ecel1 cut-off is not stated in the paper. The README's
    "ln(TPM+1) > 1.1" is the paper's general detection threshold, applied by
    inference. The sort gate was a nuclear dye (NeuN in one batch), not tdTomato.
- **What the papers leave open** is listed per dataset in `grounding/*.json`
  `open`, and copied into the Dataset / Labelset notes.
- **Kapustina:** no Methods text could be retrieved. The paper is not in Europe
  PMC full text, and the PDF used before is in another clone. Dissection,
  collection and chemistry stay open. **Gap:** no shared, clone-independent
  paper store for open-access PDFs.
- **GEO metadata text can't be quoted:** SourceMethod DATABASE_RECORD is "not
  usable yet: the quote store is keyed by paper corpus ID". GEO protocol text
  (GSE133911 "Fluorescent neurons were manually sorted") is in the inspection
  report but not in a quote store.

## Phase 1: dataset records and cell sets

Generators (`scripts/gen_bakken.py`, `gen_phillips.py`, `gen_small.py`) write
to the scratchpad. `scripts/hookcheck.sh` feeds each file to the pre-edit hook
as a Write, and only accepted files are copied into kb/. Graph edits
(source_node) went through Edit, so the hook ran on each.

Decisions:

- **No cell-set nodes for Li, Gao or Kapustina's dissections.** Each is a whole
  dissection: Li's sort gate was not tdTomato, and Gao and Kapustina have no
  per-cell observation. Dataset records and small taxonomies only. Gao's three
  groupings of derived labels (PVT, aPVT-biased, pPVT-biased) are cell-set
  nodes because existing at_source_sets name them and runs hold them.
- **Derived labels share the dataset's taxonomy.** First attempt: separate
  `{id}_derived` taxonomies. The hook refused source_node to them: "small
  taxonomy 'GSE208707_derived' has no dataset record". The tooling assumes
  taxonomy_id = dataset id. So AUTHOR and DERIVED_FROM_EXPRESSION terms sit
  in one cluster.yaml and differ only by label_origin (Gao: Neurons (1)…(8)
  beside PVT1–5). **Gap:** a dataset can have more than one label system
  (author, derived, joint clustering); the taxonomy model allows one per dataset,
  and level files are limited to the WMB level names (`cluster.yaml`,
  `supertype.yaml`…). This is also why Phillips `joint_cluster` has no taxonomy.
- **Li `Type` labels.** Author-deposited, but assigned from two genes' on/off
  calls. LabelOrigin has no value for "author, from marker thresholds". Recorded
  as AUTHOR with notes that Spp1/Ecel1 on these sets are circular. **Gap:**
  marker-call labels behave like DERIVED_FROM_EXPRESSION for the genes used,
  whoever assigned them.
- **Projection targets not given UBERON terms.** Phillips names systems
  (motor, visual…) and gives coordinates, not areas. A term like "primary motor
  cortex" would claim more than the source says, so projection lives in the
  node name and identification, not anatomical_location.
- **Phillips projection nodes vs AT runs.** The node sets include the 20 is_ODC
  cells; the runs scored the 1,952 without them. Recorded in notes. **Gap:**
  no way to state "the run held this set minus QC exclusions".
- **Bakken GABA2-6 placement** rests on the Figure 4C schematic (the text says
  only "IGL, LGv, and LP"). Per-cluster IGL/LGv placement is therefore not
  quotable as text; the existing entries already say so.
- **Kapustina "ATN" entry** (anterior_thalamic_nucleus_excitatory_neuron) gets
  no source_node: the whole dataset is a whole dissection.

Tool findings:

- **hookcheck needs an absolute target path.** My first version built the path
  with `cd dirname`, which fails for a new directory, so the hook saw a path
  outside kb/ and exited 0 silently. An invalid enum "passed". Caught by
  planting errors. **Gap:** the hook exits 0 for any path it doesn't classify.
  A guard that echoes "not checked" would make that visible.
- The hook resolves a taxonomy file's quote store by directory name, so
  kb/taxonomy/GSE182211_mouse checks against references/GSE182211_mouse. Good.
  But `qc-content` skips kb/taxonomy/ entirely ("bulk atlas content, no
  provenance fields"). Small taxonomies now carry quotes and are not swept.
- `is_terminal: true` requires cell_set_accession, which small-taxonomy terms
  don't have. Dropped is_terminal. `species` needs name_in_source.

## Phase 2: annotation transfer on informative groupings

Tool: `scripts/make_at_run.py` + `at_specs/*.yaml`. Labels come from the
per-cell table; then `just at-score`, the vendored label-distribution
summary, a manifest derived from the parent run's, `at_metrics migrate`
and `just register-at-run`. **Gap:** there is no tool that writes an AT
manifest, so every re-scored run's manifest is assembled by a script.
First attempt failed: `migrate` needs the manifest's taxonomy id, so the
manifest has to come before migrate. That ordering is not documented.

Runs stored:

1. `at_run_20261204_gao2023_pvt_authorclusters_mmc_wmbv1`: AUTHOR
   `cluster.ids`. Neurons (4) → CLUS 2624, purity 1.00 (coverage 0.59 of
   passing cells); Neurons (2) → 2626, purity 0.74, coverage 0.29. These author
   clusters were not made from the PVT3/PVT4 marker genes, so this is the
   non-circular check that WMBv1 keeps PVT3-like and PVT4-like nuclei apart
   (2624 vs 2626). **Conclusion changed:** the appendix had "no literature marker
   separates PVT3 from PVT4 at cluster level". That stays true for markers, but
   the transcriptomes do separate onto different WMBv1 clusters.
2. `at_run_20261204_bakken2021_lgn_clusterbydissection_mmc_wmbv1`: GABA3–6
   and LP split by dissection.
   - LP cells from dLGN dissections land where LP-dissected LP cells do
     (2664): they are LP cells caught by the dLGN dissection, not shell cells.
   - GABA5 cells from dLGN dissections partly land on ZI Pax6 Gaba_11
     (8 cells at cluster 1784); LGv-dissected GABA5 cells do not.
   - GABA6 lands on 0837 whichever dissection it came from.
   - The thin rows (2–11 cells) are counts, not rates.
3. `at_run_20261204_phillips2019_polike_mmc_wmbv1`: **FROM_RESULTS** union
   Som_2+Mot_2. Pooled → 2663, purity 0.99, coverage 0.69, against members'
   purity 0.52 / 0.47 in the syscluster run. A classic sibling split, so pooled
   purity is high by construction. What the sameness means is decided in
   Phase 3 (no DE within batch).

Read against the query (principle 5):
- `at-score` coverage is the share of cells **passing** the level's bootstrap,
  not of all cells. Chrna1 at 3798: 108/126 passing = 0.87, but 108/146 of
  all cells = 0.74. My landing tables use all cells; the stored rows use
  passing cells. Both are reported in the review.
- Purity is informative only where the query holds non-sibling cells. Gao
  author clusters: yes (MD, IMD, Hb and BSTpr neurons are in the query).
  Po-like pool: no, it is a sibling union.
- **Gap:** IGL vs LGv cannot be read from WMBv1 MERFISH. The top
  IGL-fraction clusters have 1–8 IGL cells (3652 IGL 0.67 = 6 of 40 cells).
  `wmb_anat.py` prints ratios without counts by default; counts must sit
  beside the ratios.

## Phase 3: expression and DE

Panels in `panels/`, runs `de_run_20261204_{dataset}_cellsets_{de,expr}`
(just de-local, --region-markers thalamus). Reader: `scripts/read_de.py`.

Phillips (batch held fixed in every comparison):
- **som_2 vs mot_2 within the 2017-10-06 batch: zero DE genes** (padj ≤ 0.01).
  S1-projecting Som_2 and M1-projecting Mot_2 are transcriptionally
  indistinguishable, and both land on 2663. So the FROM_RESULTS union reads as
  one population projecting to both cortices, not as two types WMBv1 fails to
  resolve. Projection-level somatosensory vs motor within the batch: only weak
  housekeeping and metabolic genes.
- Som_1 vs Som_2: Pvalb (detected in 87% vs 9%), Scn4b, Kcnab3, Npy (57% vs
  4%), Eps8l2 up in Som_1; Som_2 up Tcf7l2, Cacng4, Fxyd7, Zcchc12.
- Vis_1 vs Vis_3 (one batch): Pvalb 70% vs 4%, Tnnt1, Scn4b, Kcna1 up in Vis_1;
  Calb2, Necab1, Calb1, Scn3b up in Vis_3. Vis_2: Calb2 82%, Necab1 84%.

LOOP: GSE133911 used as an independent nucleus reference
(`scripts/nucleus_reference.py`, `nucleus_signature.py`). Prompted by the
GSE133911 finding. These are exploration scripts, not runs. **Gap:** no run
type holds "correlation of a dataset's clusters to another dataset's
dissected-nucleus pools"; CorrelationRun is bulk-vs-atlas only.
- Centred Spearman, 1,000 genes, 22 nuclei: Vis_1 → LGd 0.69; Vis_2 → LD 0.48;
  Som_1 → VB 0.74; Som_3 → VM 0.57; Mot_1 → VL 0.67; Mot_3 → VA/VM;
  Pfr_3/4 → PVT/IMD; Som_2 → PO 0.59 and Mot_2 → PO 0.59, both with VB/LGd
  close behind.
- Focused on the five sensory relay and association nuclei (LGd, VB, PO, LP,
  LD): Vis_1 → LGd, Vis_2 → LD, Vis_3 → LP (0.75), Som_1 → VB (0.76).
  **Som_2 and Mot_2 are not separated: PO ≈ VB, both weak.**
- PO-vs-VB signature (25+25 genes from the pools, glial genes removed after the
  VB pools turned out to carry Plp1 and Mobp): Som_1 0% PO-like; Som_2 44%,
  Mot_2 60%, score about 0; Mot_4, Aud_2, Pfr_2/4 85–100% PO-like.
  **Conclusion changed:** Som_2/Mot_2 are not cleanly Po. Their Po reading rests
  on WMBv1 2663's MERFISH anatomy (PO 0.68). In expression they sit midway
  between VB and PO, on what is largely the PC1 primary–secondary axis (PO-up
  genes include Calb2 and Necab1).
- LGd-vs-LP signature from the pools (batch 2/21/2018): Vis_1 96% LGd-like,
  Vis_2 66%, Vis_3 7%. This reproduces the appendix's Bakken-based result with
  an independent, dissection-anchored reference. LD-vs-LP: Vis_2 66% LD-like,
  Vis_1 80% (LD and LGd are both PC1-primary-ish).

LOOP (Phase 3 → 1): the Som_2/Mot_2 result justified a FROM_RESULTS union
node, `phillips2019_som2_mot2` (runs: the syscluster AT run and the DE run).
The LGd core and shell nodes gained links to the Bakken DE and expression
runs; the hook checked that each run holds the node's FILTER set. Neither
changed a conclusion.

LOOP (marker type, principle 8): read_de.py first abbreviated marker types to
4 letters, which rendered TRANSCRIPT and TRANSGENE_REPORTER both as "TRAN"
and briefly showed Sox14 as a transcript marker. Fixed to one-letter codes.
Sox14 is R on every node, so its high transcript detection in Chrna1-3 and
GABA4/6 supports the reporter but is not needed by it.

Atlas side (`scripts/atlas_markers.py`, `expression/atlas_markers.txt`):
WMBv1 expression agrees with the source data on every flagged marker. LGd
2650 is low in Calb1/Necab1 against the LP clusters. 0872 is low in Hcn3.
0641 has Htr2a. 2624/2626 carry the Gao author-cluster DE genes. Sst is
shell-biased.

## Phase 4: review

Drafting found two gaps; both were closed before finishing:
1. A Po vs VB test (`nucleus_signature.py`). The 22-nucleus correlation alone
   overstated Som_2's Po identity. **Conclusion changed** (see Phase 3).
2. Checking the quote behind Hcn3 on dlgn_gabaergic_interneuron: "abundant
   expression of the HCN3 isoform" is relative to other HCN isoforms, which
   explains the low detection. It went into the curation note.

Not done, and why:
- No cell-set nodes for GABA5/GABA6 by dissection. Their DE was noise and their
  AT differed by 8–12 cells: no new grouping is justified.
- No Phillips joint-cluster taxonomy (not needed; see Phase 1).
- No TRN check of the non-circular Spp1+/Ecel1+ DE genes (Scn4b, Syt2 vs
  Slc6a1) on WMBv1 1604 vs 1601. A cheap next step; it would not change the
  one-to-many reading.
