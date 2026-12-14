# Thalamus cell sets: Phase 0 survey (2026-12-04)

No KB writes. Inputs: `kb/graphs/thalamus/` (47 node files), the 15 thalamus AT
runs, `find-candidates` at ranks 0 and 1, top 5 (`candidates/`, 31 nodes with
markers or `at_source_sets`), and per-cell tables joining deposited metadata,
run labels and the shared MapMyCells output (`scripts/build_cells.py`,
`scripts/landing.py`; MERFISH anatomy from the taxonomy DB, `scripts/wmb_anat.py`).
Shares quoted below are of **all** cells in the group (bootstrap ≥ 0.8 at that
level), not of passing cells.

## 1. Datasets and what selects their cells

| Dataset | Unit | Per-cell observation (OBSERVATION labelset) | Author clusters | Derived labels | Cell-set nodes possible |
|---|---|---|---|---|---|
| Bakken 2021 GSE182211 (mouse) | 2,187 SMART-seq v4 cells | `dissection_roi` (dLGN core / shell, LP, LGv); `full_genotype` (4 Cre lines; Snap25 for LP and LGv) | `cluster_label` (15 + Low Quality), `class_label`; `old.cluster` (undocumented) | — | dissection **within** a cluster (LGd core, LGd shell); unions of clusters (dLGN GABA, LGv/IGL GABA) |
| Phillips 2019 GSE133912 | 1,972 cells (plate, UMI) | `Projection` (retrograde label from 5 cortical areas) | `cluster` within Projection (17), `joint_cluster` (9) | — | the 5 projection sets and their union; projection within a cluster |
| Phillips 2019 GSE133911 | **120 bulk pools**, not nuclei: 14–200 hand-sorted retrogradely labelled neurons from one dissected nucleus each (22 nuclei) | `region` + injection site per pool | — | — | none (bulk), but a per-nucleus expression reference for the GSE133912 clusters |
| Kapustina 2024 GSE227627 | 1,344 wells; 696 neurons after the paper's QC | none (plate, animal and date only) | not deposited | AD / AV / AM / peri-ATN (697 cells; DERIVED_FROM_EXPRESSION) | none (a whole ATN dissection is not a node) |
| Gao 2023 GSE208707 | 20,503 nuclei (10x) | none (punches through the whole PVT; sex per sample) | `cluster.ids` Neurons (1)–(8) etc. | PVT1–5, MD/IMD/Hb/BSTpr (DERIVED_FROM_EXPRESSION) | none |
| Li 2020 GSE145273 / SCP344 | 670 nuclei (Smart-seq2; ln(TPM+1)) | TRN dissection × Pvalb-tdTomato sort (whole set) | SCP344 `Type` (Spp1+ / Ecel1+ / DP / DN): author labels, but binarised marker calls | — | the TRN Pvalb+ sorted set (dissection + driver) |

Correction to prior notes: GSE133911 is pooled bulk per nucleus, not
single-nucleus. It cannot be mapped cell by cell. It can, however, test which
nucleus a GSE133912 cluster resembles, using pseudobulk correlation with the
nucleus pools.

## 2. Region-wide view (node → markers → sets → AT → candidates → edges)

Marker types: T = TRANSCRIPT, P = PROTEIN, R = TRANSGENE_REPORTER, N = NOT_STATED.

| Node | Markers | Source sets (decl.) | AT best landing (share of all cells) | Mechanical rank-0 top | Existing edges (non-refuted) |
|---|---|---|---|---|---|
| dlgn_relay_neuron | Pvalb T, Calb1 T, Necab1 T | Bakken LGd (EXACT) | LGd → 2650 (0.98) / 0655 (0.95) | 2650 | 2650, 0655 MODERATE |
| dlgn_core_relay_neuron | Pvalb T | Bakken LGd core (PARTIAL) | → 2650; core and shell land identically | 2650 | 2650, 0655 MODERATE |
| dlgn_shell_relay_neuron | Calb1 T, Necab1 T | Bakken LGd shell (PARTIAL) | → 2650 | 2650 | 0655 MODERATE, 2650 LOW |
| dlgn_gabaergic_interneuron | Gad1 P/T/R, Sox14 R, Otx2 T, Grm5 N/P, Hcn3 T | Bakken Chrna1–3 (EXACT) | all → 0872 SCsg Gabrr2; cluster: Chrna1 → 3798 (0.75), Chrna2 → 3797/3799, Chrna3 → 3797/3798 | 3798 | 0872 MODERATE; 10 LOW |
| lgv_igl_gabaergic_neuron | Sox14 R | Bakken GABA3–6 (SUBSET) | pool splits 203 (0.54) / 109 (0.34); members: GABA3 → 0840 (0.95), GABA4 → 0835 (0.68), GABA5 → 109 spread (0500 0.25), GABA6 → 0837/0838/0836 | 3652 | 203 MODERATE |
| vlgn_gabaergic_neuron | — | Bakken GABA3, GABA5 (SUBSET), GABA4 (PARTIAL) | as above | 3645 | none |
| igl_gabaergic_neuron | Npy N/P, Penk N/T | Bakken GABA6 (SUBSET), GABA4 (PARTIAL) | as above | 3645 | stub |
| igl_npy / igl_enk / lgv_igl_sox14 / vlgn_local / vlgn_sc_projecting | Npy P; Penk T; Sox14 R; Gad1 P/R; Slc32a1/Gad2 R | none | — | LGv-SPFp/LGv-ZI clusters | none |
| thalamic_glutamatergic_projection_neuron | Slc17a6, Pvalb, Tnnt1, Calb1, Calb2, Necab1 | Phillips all 5 projections (SUBSET) | spread over 151 TH Prkcd Grin2c and others | 2684 | 151, 18 MODERATE |
| po_glutamatergic / po_s1 / po_m1 / rostral_pom / caudal_pom | Slc17a6 T (po only) | none | **Phillips Som_2 → 2663 (0.70; MERFISH PO 0.68)**, **Mot_2 → 2663 (0.48)**; Som_1 → 2648/2649 (VPM 0.64) | 2663 (po) | none |
| laterodorsal_thalamic_nucleus_excitatory_neuron | Slc17a6 N/P/T | none | **Phillips Vis_2 → 0658 (0.43) / 2655 (0.21; MERFISH LD 0.53)** | 2655 | none |
| AD / AV / AM nodes | AD: Htr2a T, C1ql2 T/R; AV, AM: none | Kapustina derived AD/AV/AM (EXACT) | AD → 0641/2614 (0.95/0.92); AV → 0642 (0.96), split 2615/2616; AM → 0662 (0.73), 2676/2674 | AD 2614; AV 2616; AM 2676 | unrated (no confidence yet) |
| anterior_thalamic_nucleus_excitatory_neuron | Slc17a6, Sox2, Cadm1 T | Kapustina ATN (SUPERSET) | 0642/0662/0641 | 2616 | AV LOW |
| pvt_glutamatergic_neuron | Calb1, Calb2 P/T, Slc17a6, Drd3, −Gad1, Gal | Gao PVT (EXACT) | 0644/0645/0650/0647 | 2625 | none |
| pvt1–4_gao2023_neuron | PVT1 Esr1, Drd2; PVT2 Col12a1, Pde3a, Calb1; PVT3 Npffr1, Insrr; PVT4 Hcrtr1, Npsr1 (all T) | Gao derived PVT1–4 (EXACT) | PVT1 → 2621 (0.52); PVT2 → 2639 (0.50, CM-IAD-CL-PCN); **PVT3 → 2624 (0.52); PVT4 → 2626 (0.46)** | PVT3, PVT4 both 2624/2626 family | none |
| apvt_* / ppvt_* | Esr1, Col12a1; Crh; Gck | Gao AP poolings | — | 0645 family | none |
| trn_gabaergic_neuron | Pvalb, Gad1/2, Sst, −Penk… | Li TRN Pvalb+ (PARTIAL) | → 093 (1.0) | 1604 | 0435, 093 MODERATE |
| trn_spp1_core_neuron | Spp1 N/T, −Ecel1 T | Li Spp1+ (EXACT) | → 1604 (0.92) | 1604, then DC NN, Astro-NT (marker artefact) | 1604, 0435 MODERATE |
| trn_ecel1_shell_neuron | Ecel1 T, −Spp1 T | Li Ecel1+ (EXACT) | spread: 1601 (0.15), 1593 (0.13), 1602, 1603 | 1580–1584 | 093 MODERATE, many LOW/UNCERTAIN |
| dLGN X/Y/W, relay/combination modes, direction-selective, LGv subtypes (vLGNe/i, LHb/LPBN/Re-projecting), Po subtypes | none | none | — | not run (no markers) | none |

## 3. Questions worth answering

Collisions in WMBv1 and what can separate them:

1. **dLGN core vs shell vs LP** (Bakken; Phillips Vis). Core and shell both land on
   2650: AT cannot separate them, which is a known negative result. The tests are
   dissection-within-LGd DE (shell vs core) and the Phillips Vis_1/Vis_3
   placement, now with the GSE133911 nucleus pools (LGd vs LP) as an independent
   reference. Calb1 and Necab1 on dlgn_relay_neuron need reading against these.
2. **vLGN vs IGL among GABA3–6.** The members land on different supertypes
   (0840, 0835, 0837/0838, 0500…). The pool hides this. No observation separates
   IGL from LGv in Bakken (dissections are LGv vs dLGN only), so this rests on
   clusters + WMBv1 MERFISH anatomy + Npy/Penk expression (PROTEIN/NOT_STATED
   markers: weak).
3. **PVT3 vs PVT4.** AT on the derived labels separates them at cluster level
   (2624 vs 2626). The derived labels are circular for their own markers, but
   **the AUTHOR coarse clusters Neurons (4) and (2) track PVT3 and PVT4** (848/1013
   and 672/953) and land on 2624 and 2626 too. This is a non-circular check.
4. **AD / AV / AM.** AD and AV are clean (0641, 0642). AM spreads (0662 0.73,
   then 2676/2674 at cluster level). Labels are derived, so expression on them
   is descriptive only. Also, 215 of the 912 mapped cells have no label, and many
   of those land on AV/AM; read coverage on the 697 labelled cells.
5. **TRN core vs shell.** Spp1+ → 1604 (one cluster); Ecel1+ spreads over
   1601/1593/1602/1603. The Type labels are binarised Spp1/Ecel1 calls, so DE on
   them for Spp1/Ecel1 is circular. Other genes can still test them.
6. **Po vs VPM through Phillips Som/Mot (new, strongest).** Within one batch,
   S1-projecting Som_1 → VPM-like 2648/2649 and Som_2 → Po-like 2663 (MERFISH
   PO 0.68). Mot_2 (M1-projecting) also → 2663. This gives projection-selected
   candidates for po_s1_projecting_neuron and po_m1_projecting_neuron, currently
   unreachable nodes. GSE133911 PO and VB pools can test the placement.
7. **Phillips Vis_2 → LD-like 2655**: a candidate for
   laterodorsal_thalamic_nucleus_excitatory_neuron (GSE133911 has 5 LD pools).
8. **Unreachable** with this data: dLGN X/Y/W-like and the relay/combination-mode
   cells (functional or morphological definitions; no dataset selects them),
   direction-selective cells, vLGNe/vLGNi and the projection-defined LGv/IGL
   subtypes (no LGv retrograde data), rostral/caudal POm subdivisions (Phillips
   has no POm-subregion information).

Data gaps found: the GSE133911 nature (above); the Kapustina 696/697/912 counts;
Pfr_3 wholly in one library batch; the Bakken readme being a human-series
template.
