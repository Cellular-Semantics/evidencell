# Can the data tell the thalamus types apart? — review

2026-12-04, branch `content/thalamus-cell-sets-generic`. Survey: `survey.md`.
Decisions and loop-backs: `LOG.md`. Marker items: 
`planning/content-notes/thalamus_cellsets_generic_marker_review.md`.
No Stage B was run, no mapping edges were written and no reports generated.

## What was built

| | Records |
|---|---|
| Dataset records | GSE133912 (Phillips), GSE182211 (Bakken), GSE227627 (Kapustina), GSE208707 (Gao), GSE145273 (Li) |
| Small taxonomies | author clusters (Phillips per-system + joint; Bakken; Gao phase 1; Li Type) and derived labels (Kapustina nuclei; Gao PVT region / AP / subtype), origin recorded on each term |
| Cell-set nodes | Phillips 14 (5 projections, pooled umbrella, Motor/Som × joint 1/2/4, 2 FROM_RESULTS unions); Bakken 9 (LGd × core/shell, LP × dissection, GABA5 × dissection, GABA6 × dLGN, 2 pools); Li 1 |
| Quotes | `references/GSE*/`, 69 verbatim, each checked against the saved full text |
| AT runs (re-scored, no new mapping) | `at_run_20261204_phillips2019_projjoint_mmc_wmbv1`, `…_projjoint_pooled_…`, `at_run_20261204_bakken2021_lgn_dissection_mmc_wmbv1` |
| DE / expression runs | `de_run_20261204_phillips2019_motor_vs_som`, `…_phillips2019_joint_calibration`, `…_bakken2021_lgn_sets`, `…_kapustina2024_atn_nuclei`, `…_gao2023_pvt_subtypes` |
| Links | `source_node` on 24 of 25 declared thalamus at_source_sets (Kapustina "ATN" can't have one: it is a whole dissection) |

Only Phillips (retrograde label) and Bakken (dissection, Cre driver) carry an
observation for their sequenced cells. Kapustina, Gao and Li labels are
expression-derived or marker calls, so their questions can only be read
against that.

---

## Q1. M1- vs S1-projecting PO neurons

**Evidence together.**
- Phillips Motor- and Somatosensory-projecting cells that share the authors'
  joint cluster 2 (PO-like) land on the same WMB targets: 2663 (PO 0.68 in
  MERFISH) 45% vs 67%, 2662 20% vs 8%, 2648 12% vs 20%. Pooled, they reach 2663
  at purity 0.97, F1 0.80 (members 0.52 / 0.61; pool chosen on that result).
- With library held fixed, Motor vs Somatosensory in joint 2 (105 vs 133
  cells) gives 4 DE genes, fewer than two Somatosensory animals give each other
  (12, glial genes). Joint clusters compared within one projection and the
  same animals give 262–339 at the same cell numbers.
- Calibration that matters: in joint 1, Motor and Somatosensory cells part
  in WMB (VAL-like 0666/2686 vs VPM-like 0654/2649) although DE finds 0 genes.
  WMBv1 resolves differences this DE can't, and it still does not split M1-
  from S1-projecting PO-like cells.
- Joint 4 (VM-like, 2687): the two projections also land alike (pooled purity
  0.99).

**Reading.** WMBv1 does not resolve M1- and S1-projecting PO neurons, and
the transcriptome at this depth doesn't either. The data fit one PO
population projecting to both (the KB's own sources report dual S1/MC axons
for a minority), but cannot exclude two populations below this resolution.
Caveats: nucleus is not recorded per cell; all Motor joint-2 cells in the held
library come from one animal.

**Proposed correspondences** (all CANDIDATE: no source says a single-cell set
is PO):
- `po_m1_projecting_neuron` ← `phillips2019_motor_projecting_joint2`, PARTIAL.
- `po_s1_projecting_neuron` ← `phillips2019_somatosensory_projecting_joint2`, PARTIAL.
- `po_glutamatergic_projection_neuron` ←
  `phillips2019_motor_or_somatosensory_projecting_joint2`, PARTIAL.
  Evidence: projjoint and projjoint_pooled runs; WMB MERFISH puts 2663 in PO.

**WMBv1 targets.** 2663 (cluster), 0659 (supertype; also LP-heavy).

**Edges worth making.** `po_glutamatergic_projection_neuron` → 2663. For
`po_m1_projecting_neuron` and `po_s1_projecting_neuron`, → 2663 only as
"same cluster as the other": each is narrower than the cluster.

**Inseparable.** M1- vs S1-projecting PO; also rostral vs caudal POm (no
position). Would settle: dual retrograde labelling (M1 and S1 tracers in one
animal) with sequencing of single- and double-labelled cells, or
position-resolved spatial data within PO.

**Side results worth nodes.** The same runs give clean, projection-backed
WMB targets for types the KB lacks: S1-projecting VPM-like cells → 2649
(purity 0.84); M1-projecting VAL-like → 2686 / 0666; M1- and S1-projecting
VM-like → 2687 (pooled purity 0.99).

## Q2. Visual-projecting thalamus: dLGN vs LP vs LD

**Evidence together.**
- Phillips Visual: Vis_1 → 2650 (LGd 0.72); Vis_2 → 2655 (LD 0.53) / 0658 and
  LP clusters; Vis_3 → 2660 (LP 0.76), 2654.
- Bakken LP cluster, LP dissection → 0659 53%, 0657 19%, 0660, 0661 (all
  LP-dominant): the same LP clusters Phillips' visual-projecting cells reach.
  Two independent selections agree.
- Bakken LP cluster, dLGN dissection → 0659 45% and **0658 (LD 0.77) 32%**. The
  authors' LP cluster contains LD-like cells that entered through the dLGN
  dissection. With Phillips Vis_2, two independent routes reach 0658, neither
  of them an LD selection.
- LP vs LGd DE (Bakken, 155 vs 1,012; LP-up direction only): 198 genes, at
  the cap (Sphkap, Glp1r, Calb2, Grm2). They are clearly distinct types. LP from LP vs from dLGN dissections
  differs by batch genes plus Zbtb16, Wnt9b, Gbx2 (batch-confounded).

**Proposed correspondences.**
- `laterodorsal_thalamic_nucleus_excitatory_neuron` ← `phillips2019_visual_projecting`,
  SUPERSET, **CANDIDATE** (20% of Visual cells in LD-dominant 0658; the KB
  cites LD → visual cortex projection).
- `laterodorsal_thalamic_nucleus_excitatory_neuron` ← `bakken2021_lp_dlgn_dissected`,
  PARTIAL, **CANDIDATE** (12/38 in 0658).
- No LP node exists. Proposed new classical node "LP glutamatergic relay
  neuron" with `bakken2021_lp_lp_dissected` as source (the paper names the
  LP type; quote 237389962_efeb9148 in the thalamus store).
- `dlgn_relay_neuron`: unchanged (Bakken LGd EXACT). Phillips Vis_1 stays
  undeclared (that decision, PR #265, holds: the LGd identity would come from
  WMB anatomy).

**WMBv1 targets.** LGd 2650/0655; LP 0659 (2664), 0657, 0660 (2660), 0661;
LD 0658 (2655, 2658).

**Edges worth making.** LD → 0658 (LOW: candidate support only). A future LP
node → 0659/0657.

**Inseparable.** Nothing here is inseparable in WMB; what is missing is an
LD selection. Would settle: LD dissection or retrograde labelling from
retrosplenial cortex (LD's main target) with sequencing.

## Q3. dLGN core vs shell

**Evidence together.** Both dissections land 97–100% on 2650 (existing run).
With batch and driver held fixed (Snap25-Cre, batch 151102; 172 vs 61 cells):
152 DE genes; Necab1 42% → 89% detected, Scnn1a 51% → 15%, Pvalb CPM 53 → 24
(detected 95% → 82%), Calb1 88% → 97%. The Vglut2-Cre stratum (135 vs 31)
keeps only Necab1, Trhde, Etl4. A core-vs-core cross-batch null gives 92
genes, mostly small. In WMB, 2650 itself expresses Pvalb, Calb1 and Necab1.

**Reading.** A real but graded axis inside one transcriptomic type, as the
paper says. WMBv1's single cluster is the right resolution, not a failure to
resolve. The markers are enrichment markers (see notes file).

**Correspondences.** Unchanged (PARTIAL; source_node now set). **Targets.**
2650 for both, broadMatch as now. **Would settle:** cells whose core/shell
position is fixed independently of dissection (CCF-registered MERFISH, or
retrograde labelling from V1 layer 1 for shell vs layer 4 for core).

## Q4. LGv / IGL GABAergic types

**Evidence together.**
- GABA3 → 0840 (LGv 0.78) at F1 0.98, Sox14 2%, Otx2 93%. A clean vLGN type.
- GABA5 splits by dissection: from the LGv dissection, ~83% LGv-ZI Otx2
  (0496–0500); from dLGN dissections, ~24% ZI Pax6 (0469) and Pax6 76% vs 42%.
  The ZI-like part enters through the leaky dLGN dissection, as GABA2 does.
  Caveat: LGv dissection = other batches; GABA5 DE between dissections is
  batch genes.
- Sox14 transcript: GABA4 95%, GABA6 82%; GABA3, GABA5 ~0. The WMB atlas
  agrees: Sox14 ≈ 4 in 0835–0838, 0.2 in 0840.
- **IGL NPY vs enkephalinergic.** Within GABA6 (IGL), Npy-high and Penk-high
  cells are nearly disjoint (16 and 47 of 82; 3 both). Npy-high GABA6 cells
  land 12/16 on 0836; the rest go to 0837/0838. Atlas: 0836 Npy 3.1 / Penk
  0.3; 0837/0838 Penk 5.6/7.3. GABA4 (Penk 74%, mean 5,062 CPM, Npy ~0) →
  0835/0838.

**Proposed correspondences.**
- `vlgn_gabaergic_neuron` GABA5 entry: point `source_node` at
  `bakken2021_gaba5_lgv_dissected` instead of the whole cluster (curator
  judgement; the LITERATURE basis, Fig 4C places GABA5 in LGv, is unchanged).
  This needs the entry's source_label changed to the dissection run's label.
- `igl_npy_geniculohypothalamic_neuron` ← GSE182211:GABA6, PARTIAL,
  **CANDIDATE** (Npy-high subset; target 0836).
- `igl_enkephalinergic_geniculogeniculate_neuron` ← GSE182211:GABA4, PARTIAL,
  **CANDIDATE** (Penk-high, Npy-low; 0835/0838); and ← GABA6, PARTIAL,
  CANDIDATE (Penk-high subset; 0837/0838).
- `lgv_igl_sox14_gabaergic_neuron` ← GABA4 and GABA6, PARTIAL, **CANDIDATE**
  (Sox14 transcript; the node's Sox14 is a reporter marker).

**WMBv1 targets.** vLGN: 0840, LGv-ZI Otx2 0496–0500 (subclass 109); IGL NPY:
0836; IGL Penk: 0837/0838 (and 0835 for GABA4); Sox14+ LGv/IGL: 0835–0838.

**Edges worth making.** `igl_npy_geniculohypothalamic_neuron` → 0836;
`igl_enkephalinergic_geniculogeniculate_neuron` → 0837/0838;
`vlgn_gabaergic_neuron` → 0840 and → subclass 109 (vLGN is broader than
either).

**Markers to revisit.** `lgv_igl_gabaergic_neuron` Sox14 now covers
Sox14-negative LGv types (notes file).

**Inseparable / unreachable.** vLGNe vs vLGNi, and the projection-defined
vLGN/IGL types (SC, LHb, LPBN, reuniens): no lamina or projection label in
any dataset. IGL NPY vs Penk is separable only through an expression-defined
subset, which is not an observation: an NPY reporter line or GHT retrograde
labelling from SCN, with sequencing, would make it one.

## Q5. ATN: AD, AV, AM

**Evidence together.** The derived nucleus labels land on 0641 (AD, F1 0.96),
0642 (AV, 0.97) and 0662 (AM, 0.82); 33/34 held-out Xenium markers fall in the
expected label (run README). Within the data, any DE between these labels is
circular (they are clusters of the same genes). Htr2a (AD marker) is not
measured at this depth; Sox2 (ATN) is weak.

**Correspondences.** The AD/AV/AM entries now point at
`GSE227627:AD/AV/AM`, terms marked DERIVED_FROM_EXPRESSION. Proposed: keep
`basis: LITERATURE` (the paper says its clusters are the nuclei), but add to
each entry's notes that the operational label is a re-derivation, and that
C1ql2/Gjc1/Rreb1 expression on it is not evidence.

**Edges worth making.** AD → 0641/2614; AV → 0642; AM → 0662.
**Would settle:** the authors' per-cell cluster table (request from the lead
contact), or Kapustina's Xenium data (GSE255953) as an in-situ-position set.

## Q6. PVT subtypes and aPVT / pPVT

**Evidence together.** Derived PVT3 → 2624, PVT4 → 2626, PVT2 → 2639, PVT1 →
2621; aPVT-biased → 0645 at purity 0.97; pPVT splits 0644/0650 along
PVT1/PVT2 rather than along AP. Held-out Esr1, Npffr1, Hcrtr1 follow their
types as published. Crh ≤1% in every subtype; Gck pan-PVT, highest in PVT3/4;
Gal 18% in PVT3/4 vs 4–9%.

**Correspondences.** Now pointing at `GSE208707:*` derived terms. No new ones.
`apvt_crh_neuron` and `apvt_gck_neuron` stay without a source: Crh+ cells are
too rare here, and Gck is a PVT-wide gene.

**Edges worth making.** `apvt_glutamatergic_neuron` → 0645; PVT3 → 2624;
PVT4 → 2626; PVT2 → 2639; PVT1 → 2621 (MODERATE at most: derived labels).
**Would settle:** AP-resolved dissection or position (Gao's ISH used separate
mice); deposited PVT1–5 labels.

## Q7. TRN core vs shell

From existing runs only (see LOG 3b): Spp1+ → 1604 (F1 0.86); Ecel1+ spread
over 093 clusters other than 1604. The labels are Spp1/Ecel1 calls, and the
first-/higher-order projection was shown in separate animals, so the
projection link stays indirect. No change proposed. **Would settle:**
retrogradely labelled TRN neurons (FO vs HO injections) sequenced directly.

---

## Process

**What was hard.**
- Separating observation from label. Three of five datasets turned out to have
  no observation column for the sequenced cells, which only the methods say
  (whole-ATN dissection; whole-PVT punches; tdTomato used to guide dissection,
  not to sort). That needed full-text grounding per paper before any design.
- Confounds hide in technical columns. Phillips Visual and Somatosensory each
  sit in one library; Bakken LGv/LP are in separate batches and driver lines.
  The papers mention neither. Both shaped every contrast.
- "No DE" needs calibration. My first positive control (Motor vs Som in joint
  1) gave 0 genes although WMB separates them; I had to add within-projection
  contrasts and an animal null before the joint-2 result meant anything.
- Purity misleads when a dataset is split two ways at once: labels sharing a
  target split its purity (2663: 0.46 + 0.52).

**What guidance should have said.**
- Where retrieved data and specs go, and that `inputs/datasets/` is tracked.
- A worked cell-set example (the design doc cited in CLAUDE.md,
  `planning/cell_set_nodes.md`, is not in this checkout). Rules found only in
  code: small taxonomy id = dataset id; FILTER needs `within`; a dissection only
  narrows a cluster; two CLUSTER labelsets in one taxonomy; derived labels as
  terms; term ids with spaces and `+`.
- How to handle a whole-dataset label (Kapustina "ATN"): no node is possible,
  so the entry stays unlinked.
- That a DE cell set holding a technical factor fixed can't be attached to the
  node it refines.
- That `TaxonomyDB` takes the DB path, not the taxonomy id.

**What the tools lacked.**
- A way to quote GEO / deposited metadata (`DATABASE_RECORD` is not usable),
  so allocation facts (driver × dissection, batch) live unquoted in notes.
- `de-local`: stored DE rows are capped at `limit_per_ranking`, so the number
  of passing genes, the calibration statistic, is not recorded; spec location
  assumes data inside the repo.
- Derived-label runs don't store the gene list used to derive them, so
  circularity can't be checked automatically (Gao).
- `find-candidates`: JSON mixed with a text preamble; no region batch mode;
  marker type ignored. A COP oligodendrocyte cluster ranked second for TRN, and
  protein-only Npy is scored as transcript.
- No tool to cross-tabulate per-cell MapMyCells output against metadata. I
  wrote `scripts/mmc_xtab.py`, and it was the most-used tool in the analysis.
- No hook-checked write path for generated YAML; I used
  `scripts/hook_write.sh`, which feeds files to the pre-edit hook.
