# Thalamus survey: what the data can and cannot separate (Phase 0)

2026-12-04. No KB writes. Inputs: the 47 classical nodes in `kb/graphs/thalamus/`,
13 thalamus AT runs onto WMBv1 (`CCN20230722`), `just find-candidates` at ranks 0
and 1 (top 5) for the 31 nodes with markers or `at_source_sets`
(`candidates/`), and the metadata of the five datasets.

Marker types: T = TRANSCRIPT, P = PROTEIN, N = NOT_STATED (a marker may carry
several sources of different type). AT numbers are coverage / purity / F1 at the
best target, bootstrap ≥ 0.8.

## 1. Region view

### Glutamatergic relay / projection nodes

| Node | Markers (type) | Dataset sets declared | Best AT target | Mechanical top candidate (r0 / r1) | Existing edges (best) |
|---|---|---|---|---|---|
| thalamic_glutamatergic_projection_neuron | Slc17a6 T, Pvalb N/T, Tnnt1 T, Calb1 N/T, Calb2 T, Necab1 T | Phillips all 5 projections pooled (SUBSET) | class 18 TH Glut 0.99 cov; subclass 151 F 0.93 | many TH Prkcd clusters, scores tied at 10 | CLAS_18 closeMatch MOD |
| dlgn_relay_neuron | Pvalb T, Calb1 T, Necab1 T | Bakken LGd (EXACT) | 2650 1.00/1.00/1.00 | 2650 (s9) / 0655 | 2650 closeMatch MOD |
| dlgn_core_relay_neuron | Pvalb T | Bakken LGd core (PARTIAL) | 2650 1.00/0.66/0.80 | 2650 only | 2650 broadMatch MOD |
| dlgn_shell_relay_neuron | Calb1 T, Necab1 T | Bakken LGd shell (PARTIAL) | 2650 1.00/0.34/0.51 | 2650 only | 2650 broadMatch |
| dlgn X/Y/W-like, relay-/combination-mode, binocular, direction-selective | none | none | — | not run (no markers) | none |
| laterodorsal (LD) | Slc17a6 N/P/T | none | — | 2655/2658, 0658 (weak, s4) | none |
| po_glutamatergic_projection_neuron | Slc17a6 T | none | — | 2663 / 0649, 0659, 0654 (s3–4, region_fraction low) | none |
| po_m1_projecting, po_s1_projecting, rostral/caudal POm | none | none | — | not run | none |
| ATN (umbrella) | Slc17a6, Sox2, Cadm1 T | Kapustina all cells (SUPERSET) | 0642 0.51/1.00/0.68 | 2615/2616, 0642 | 0642, 0662 narrowMatch LOW |
| AD | Htr2a T, C1ql2 T | Kapustina AD (EXACT; **derived label**) | 2614 0.95/1.00/0.97 | 2614 (s9), 0641 | uncurated |
| AV | none | Kapustina AV (derived) | 0642 0.96/0.98/0.97 | 2615/2616, 0642 | uncurated |
| AM | none | Kapustina AM (derived) | 0662 0.80/0.84/0.82 | 2676, 0662 | uncurated |
| PVT (umbrella) | Calb1 T, Calb2 P/T, Slc17a6 T, Drd3 T, Gal T, −Gad1 | Gao PVT (EXACT; derived) | subclass 149 0.79/0.86/0.83 | 0645 (s13), 0644, 0650 | none |
| aPVT | Slc17a6, −Gad1 | Gao PVT3+4 (PARTIAL; derived) | 0645 0.61/0.97/0.75 | 0645 (s9) | none |
| pPVT | Esr1, Col12a1, Slc17a6 T | Gao PVT1+2 (SUBSET; derived) | 0644 0.57/0.57/0.57 | 0644, 0650 | none |
| PVT1 / PVT2 / PVT3 / PVT4 | Esr1 Drd2 / Col12a1 Pde3a Calb1 / Npffr1 Insrr / Hcrtr1 Npsr1, all T | Gao PVT1–4 (EXACT; derived) | 2621 0.64 / 2639 0.71 / 2624 0.73 / 2626 0.67 F1 | agree with AT at r0 | none |
| aPVT Crh+, aPVT Gck+ | Crh T, Gck T | none | — | PVT-PT clusters, scores tied | none |

### GABAergic nodes

| Node | Markers (type) | Dataset sets declared | Best AT target | Mechanical top candidate | Existing edges |
|---|---|---|---|---|---|
| trn_gabaergic_neuron | Pvalb N/P/T, Gad1 N/T, Gad2 T, Sst N/P/T; −Penk P | Li TRN Pvalb+ (PARTIAL) | subclass 093 1.00; 0435 0.83 cov | 1604 (s10); **COP NN 5274 ranks 2nd at s8** | 0435 narrowMatch MOD |
| trn_spp1_core_neuron | Spp1 N/T; −Ecel1 T | Li Spp1+ (EXACT; label = Spp1 call) | 1604 0.98/0.76/0.86 | 1604 (s7) | 1604 closeMatch MOD |
| trn_ecel1_shell_neuron | Ecel1 T; −Spp1 T | Li Ecel1+ (EXACT; label = Ecel1 call) | no target > F1 0.36 (spread over 093 minus 1604) | 1580–1584 tied s5 | 0433 narrowMatch LOW |
| dlgn_gabaergic_interneuron | Gad1 P/T, Sox14 T, Otx2 T, Grm5 N/P, Hcn3 T | Bakken Chrna1–3 pooled (EXACT) | 0872 1.00 | 3798, 0872 | 0872 broadMatch MOD |
| lgv_igl_gabaergic_neuron | Sox14 T | Bakken GABA3–6 pooled (SUBSET) | subclass 203 0.54/1.00/0.70 | 3652 / 0837 | SUBC_203 closeMatch MOD |
| vlgn_gabaergic_neuron | none | Bakken GABA3, GABA5 (SUBSET), GABA4 (PARTIAL) | GABA3 → 0840 0.98; GABA5 split 109 / 0469 | 3645, 0840 | none |
| igl_gabaergic_neuron | Npy N/P, Penk N/T | Bakken GABA6 (SUBSET), GABA4 (PARTIAL) | GABA6 → 0837 0.41/0.97/0.57; GABA4 → 0835/3645 | 3645 / 0835 | none |
| igl_npy_geniculohypothalamic | Npy N/P | none | — | 3652, LGv-ZI Otx2 (region_fraction ≤ 0.4) | none |
| igl_enkephalinergic | Penk N/T; −Npy P | none | — | 3653/3657, ZI Pax6 0469 | none |
| lgv_igl_sox14 | Sox14 T | none (Sox14 in GABA4/6 unchecked) | — | same list as lgv_igl umbrella | none |
| vLGN local / SC-, LHb-, LPBN-, reuniens-projecting; vLGNe/vLGNi | Gad1, Slc32a1, Gad2 or none | none | — | LGv-ZI Otx2 clusters, low scores | none |

## 2. What the datasets offer for separation

| Dataset | Observation columns (can make cell-set nodes) | Cluster columns (small taxonomy) | Technical | Label origin problem |
|---|---|---|---|---|
| Phillips GSE133912 (1,972 cells, plate 3′ UMI) | **Projection** (retrograde) | cluster (within Projection), joint_cluster | date_lib, plate, animal | none; but Visual and Somatosensory each sit in one library |
| Bakken GSE182211 (2,187 cells, SMART-seq v4) | **dissection_roi**, **full_genotype** (Cre driver, FACS tdT+) | cluster_label | batch, donor | none; LGv/LP dissections are Snap25-only and batch-separated from dLGN |
| Kapustina GSE227627 (plate) | none visible (grounding pending) | none deposited | source (plate?), animalId | all labels derived from expression |
| Gao GSE208707 (10x snRNA) | none visible (grounding pending) | phase-1 only | sample, Sex | PVT, PVT1–5 derived from expression |
| Li GSE145273 (Smart-seq2 nuclei, ln TPM) | possibly the sort (TRN vs nonTRN vs patch tables; pending) | Type = Spp1/Ecel1 calls | — | labels are binarised expression of the marker genes |

## 3. Questions worth answering

Picked because the types are hard to tell apart, collide in WMBv1, or are tested
by an observation the data hold. Ordered by how much the data can say.

- **Q1. M1- vs S1-projecting PO.** Phillips Motor and Somatosensory cells share
  WMB types (Mot_2 and Som_2 both → 2663; Mot_1/Som_1 → 0654; Mot_3/Som_3 →
  0666/2687) and the authors' own joint clusters (joint 1, 2, 4). Is there any
  transcriptomic difference between M1- and S1-projecting cells of the same
  profile once library is held fixed (2017-10-06 holds both)? This decides
  whether `po_m1_projecting_neuron` and `po_s1_projecting_neuron` can ever be
  told apart by expression, and whether the overlap is shared projection or
  label spread.
- **Q2. Visual-projecting thalamus: dLGN vs LP vs LD.** Phillips Visual
  (retrograde from visual cortex) splits Vis_1 → 2650 (LGd), Vis_2 → 0658
  (LD-dominant in MERFISH), Vis_3 → 0659/2660. Bakken LP (dissection) → 0659 /
  2664. Do Phillips Vis_3 and Bakken LP land alike (cross-dataset, independent
  selection)? Is Vis_2 the only route to an LD candidate?
- **Q3. dLGN core vs shell.** Both dissections land in 2650 (known negative
  result). Within Bakken, with batch and driver held fixed, do the TRANSCRIPT
  markers (Pvalb core; Calb1, Necab1 shell) differ by dissection, and how much?
  Graded difference + one WMB cluster = WMB does not resolve a gradient, not a
  wrong mapping.
- **Q4. LGv / IGL GABAergic types.** GABA3 → 0840 cleanly, GABA4 → 0835/3645,
  GABA6 → 0837/0838, GABA5 splits between 109 LGv-ZI Otx2 and 0469 ZI Pax6.
  Does dissection split GABA5 (an observation that explains a split AT)? Which
  of GABA3–6 express Npy, Penk, Sox14 (the IGL-NPY, IGL-Penk and Sox14 nodes)?
  Confound: LGv dissection = Snap25 + separate batches.
- **Q5. ATN AD / AV / AM.** WMBv1 resolves three types (0641, 0642, 0662), but
  every Kapustina label is derived from expression. What can be claimed without
  circularity (C1ql2 on AD is a derivation marker)? Is there any observation
  column?
- **Q6. PVT subtypes / aPVT vs pPVT.** Same situation: labels derived. WMB 0645
  is aPVT-like; pPVT splits 0644 / 0650. Is there any non-expression
  observation in GSE208707 (sample = dissection?) that tests AP?
- **Q7. TRN core vs shell.** Spp1+ → 1604, Ecel1+ spread over 093 minus 1604.
  Labels are marker calls, so only genes other than Spp1/Ecel1 can test them.

## 4. Not reachable with this data

- dLGN physiological classes (X/Y/W-like, relay vs combination mode, binocular,
  direction-selective): no dataset carries physiology or morphology.
- vLGNe vs vLGNi, vLGN local vs SC-/LHb-/LPBN-/reuniens-projecting: Bakken has
  no lamina or projection label; Stebbins 2026 is not deposited.
- Rostral vs caudal POm: Phillips records no position within PO.
- aPVT Crh+ / Gck+: only expression could address them; no observation.
- LD: no dataset dissected LD; only WMB MERFISH anatomy of Phillips Visual
  landings, which is a candidate route at best.

## 5. Mechanical candidate notes (marker type)

- `trn_gabaergic_neuron` r0 ranks COP NN 5274 second (s8): scoring of Pvalb/Sst
  where several sources are PROTEIN or NOT_STATED, with no NT/class gate at
  cluster level, lets a non-neuronal cluster score. Read as a tooling quirk.
- `igl_npy_geniculohypothalamic` and `igl_enkephalinergic` score only on Npy
  (N/P) or Penk (N/T). Npy as PROTEIN may reflect IGL fibres/somata stained with
  NPY antibody; absent Npy transcript in a WMB cluster would be weak evidence
  against, yet find-candidates scores it as if transcript.
- `laterodorsal`, `po_glutamatergic`: Slc17a6 only — class marker, no
  discriminating power; candidates are driven by region fraction.
