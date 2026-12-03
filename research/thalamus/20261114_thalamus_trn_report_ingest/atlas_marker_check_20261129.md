# Atlas check: do Sst / Calb1 / Pvalb-only track the Spp1 core / Ecel1 shell poles? (2026-11-29)

Question (content note `planning/content-notes/thalamus_igl_trn_subtypes_to_ingest.md`,
decision 1): are the SOM+ / PV-only (Clemente-Perez 2017) and CB+ core / SOM+ edge
(Martinez-Garcia 2020) populations the same as `trn_spp1_core_neuron` /
`trn_ecel1_shell_neuron` under other markers?

## Method

- Taxonomy: WMBv1 (CCN20230722). Expression: cluster means from
  `precomputed_stats_ABC_revision_230821.h5` via `TaxonomyDB.expression()` (log2 scale;
  Gad2 ≈ 11 in every cluster). All 11 genes resolved; none unmeasured.
- Clusters: the 25 rank-0 clusters of subclass `RT-ZI Gnb3 Gaba` (supertypes Gaba_1–5).
  These are every cluster with ≥ 20% of its MERFISH cells in MBA:262 (one ZI Pax6 cluster
  at 21% excepted). `rt_ratio` / `zi_ratio` = max `cell_ratio` for MBA:262 / MBA:797 (ZI)
  from the DB `anat` table. "RT-dominant" below = `rt_ratio` ≥ 0.6 (16 clusters).
- Raw values: `atlas_marker_check_20261129.json`. Script: a one-off in the session
  scratchpad; it re-runs from the description above.

## Results (RT-dominant clusters)

| cluster (supertype) | rt | Pvalb | Sst | Calb1 | Spp1 | Ecel1 | Kcnc3 |
|---|---|---|---|---|---|---|---|
| 1604 (Gaba_5) | 0.89 | 11.2 | 6.0 | 2.6 | **7.6** | 0.9 | 9.2 |
| 1601 (Gaba_5) | 0.69 | 10.8 | 8.0 | 0.3 | 1.2 | 5.7 | 6.5 |
| 1602 (Gaba_5) | 0.80 | 11.1 | 8.1 | 0.4 | 0.8 | 4.2 | 6.6 |
| 1603 (Gaba_5) | 0.85 | 10.9 | 5.7 | 0.6 | 0.3 | 5.2 | 6.2 |
| 1600 (Gaba_5) | 0.63 | 10.8 | 9.2 | 0.5 | 0.0 | 6.1 | 4.5 |
| 1591 (Gaba_3) | 0.83 | 10.3 | 5.2 | 4.0 | 0.2 | 5.8 | 6.5 |
| 1592 (Gaba_3) | 0.84 | 10.4 | 7.8 | 1.6 | 0.1 | 5.6 | 6.1 |
| 1593 (Gaba_3) | 0.93 | 10.4 | 10.7 | 1.3 | 0.1 | 5.2 | 5.8 |
| 1586 (Gaba_2) | 0.91 | 10.8 | 9.9 | 0.5 | 0.0 | 6.1 | 4.8 |
| 1587 (Gaba_2) | 0.90 | 7.3 | 8.9 | 3.0 | 0.0 | 7.2 | 4.7 |
| 1588 (Gaba_2) | 0.99 | 10.5 | 7.5 | 5.5 | 0.0 | 6.8 | 5.4 |
| 1590 (Gaba_2) | 0.94 | 7.7 | 1.3 | 5.1 | 0.0 | 6.6 | 3.8 |
| 1581 (Gaba_1) | 0.78 | 9.8 | 0.5 | 1.9 | 0.0 | 5.8 | 5.3 |
| 1582 (Gaba_1) | 0.86 | 8.1 | 1.3 | 4.3 | 0.0 | 6.1 | 4.9 |
| 1583 (Gaba_1) | 0.81 | 0.7 | 1.3 | 2.7 | 0.0 | 7.0 | 4.6 |
| 1585 (Gaba_1) | 0.89 | 10.4 | 2.1 | 0.5 | 0.0 | 6.3 | 5.7 |

Spearman over the 16 RT-dominant clusters: Spp1–Ecel1 −0.78; Calb1–Ecel1 +0.48,
Calb1–Spp1 −0.28; Sst–Spp1 +0.26, Sst–Ecel1 −0.20. The Spp1 correlations rest on one
cluster (Spp1 ≈ 0 elsewhere), so read the table, not the coefficients.

## Findings

1. **Spp1 core = one cluster.** Only 1604 is Spp1-high / Ecel1-low (with high Kcnc3 and
   Vamp1); 1601/1602 are faintly Spp1+. Every other TRN cluster is Ecel1+ Spp1−. The atlas
   represents the core pole as a single cluster and the shell side as ~15 clusters.
2. **Calb1 does not mark the core.** Calb1 in 1604 is moderate (2.6); the highest Calb1
   clusters (1588, 1590, 1582, 1591) are all Ecel1+ Spp1−. This does not support
   Martinez-Garcia's CB+ central zone = Spp1 core. Recording Calb1 on the Spp1 core node
   (option 1b) is not supported.
3. **Sst does not mark the shell.** Sst is close to bimodal across the Ecel1+ clusters:
   high (≈ 7.5–10.7) in Gaba_3, Gaba_5 and most of Gaba_2; low (≈ 0.5–2.1) in Gaba_1 and
   1590. The core cluster 1604 is intermediate (6.0). So Sst+ / Sst− is a split that cuts
   across the shell side, not the shell pole under another name. Option 1b (Sst on the
   Ecel1 node) is not supported.
4. **PV-only (Pvalb+ Sst−) clusters are on the shell side.** 1581, 1582, 1585 and 1590 are
   Pvalb+ Sst-low and Ecel1+ Spp1−. Clemente-Perez's PV-only cells (VPM/VPL targets) are
   therefore not obviously the Spp1 core either.
5. 1583 is Pvalb-low (0.7) in RT (rt 0.81): consistent with Li 2020's Pvalb-low GABAergic
   TRN clusters.

## Caveats

- Cluster means cannot show co-expression in single cells (Clemente-Perez: 10–20% of cells
  co-express PV and SOM). An intermediate mean (1604 Sst 6.0) may be a mixture.
- Clusters span all TRN sectors; Clemente-Perez worked in somatosensory TRN and
  Martinez-Garcia in somatosensory/visual TRN. A sector-restricted relationship could be
  hidden here. The DB `anat` table has no TRN subdivisions to test this.
- Gaba_1 clusters have some ZI cells (zi 0.12–0.55), so part of the Sst-low group may be
  ZI-adjacent.
- This is atlas evidence only. It is not a published statement, and no KB claim should
  cite it as one.
