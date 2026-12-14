# Can the data tell the thalamus types apart? Review (2026-12-04)

Session outputs: `survey.md` (Phase 0), `LOG.md` (decisions and loop-backs),
`grounding/` (per-dataset quote summaries), `cells/` (per-cell tables),
`at_specs/`, `panels/`, `expression/`, `scripts/`. Curation note for
markers: `planning/content-notes/thalamus_cellsets_marker_review.md`.

**New KB records** (Phase 1; one commit per dataset):

- Dataset records and small taxonomies for GSE182211_mouse, GSE133912,
  GSE145273, GSE208707 and GSE227627.
- Cell-set nodes for Bakken, Phillips and the Gao groupings.
- `source_node` on 23 `at_source_sets` entries.
- Quotes in `references/{dataset}/`.

**New runs:**

| Kind | Run ids |
|---|---|
| AT re-scores | `at_run_20261204_gao2023_pvt_authorclusters`, `…_bakken2021_lgn_clusterbydissection`, `…_phillips2019_polike` (each `…_mmc_wmbv1`) |
| DE / expression pairs | `de_run_20261204_{bakken2021_lgn, phillips2019, li2020_trn, kapustina2024_atn, gao2023_pvt}_cellsets_{de,expr}` |

Reading conventions:

- **Coverage.** "x/y" is cells landing on a target out of all cells in the
  set, at bootstrap ≥ 0.8. The stored AT rows use cells passing that level's
  bootstrap as denominator; that is stated where a stored number is quoted.
- **Purity** is called informative only when the query holds non-sibling cells.
- **Marker codes:** T = transcript, P = protein, R = transgene reporter,
  N = not stated.

---

## 1. dLGN relay: core vs shell vs LP

**Evidence together**

- **WMBv1 does not separate core from shell.**
  - Bakken LGd lands on CLUS 2650 / SUPT 0655 (992/1012). Core-dissected and
    shell-dissected LGd cells land identically.
  - 2650 is the only LGd-dominant WMBv1 cluster (MERFISH LGd 0.72, core 0.37).
- **In the source data they differ in grade, not kind** (shell vs core
  within LGd, cluster held fixed):
  - Necab1 detected in 86% vs 55% of cells; Scnn1a 11% vs 41%; Pvalb 76% vs 89%.
  - The authors say mouse TC cells "cannot be grouped into discrete types"
    (237389962_72e7c5bb).
- **dLGN vs LP is clean in every source:**
  - Bakken LP → 0659/2664 (LP MERFISH 0.65–0.76).
  - LP cells caught in dLGN dissections land the same way (16/38 on 2664)
    and barely differ by DE. They are LP cells, not shell cells.
- **Phillips visual-projecting cells (one library batch), three readings agree:**
  - *Vis_1:* → 2650 (48/101). GSE133911 nucleus pools: LGd (centred Spearman
    0.69). LGd-vs-LP signature from the pools: 96% LGd-like. Pvalb in 70% of
    cells.
  - *Vis_3:* → LP clusters 2660/2654. Nearest pool LP (0.75 among the sensory
    nuclei). 7% LGd-like.
  - *Vis_2:* → 0658/2655 (LD MERFISH 0.53). Nearest pool LD (0.55). See §8.

The Bakken LGd-vs-LP signature result from the appendix now has an independent,
dissection-anchored reference: the GSE133911 pools. Projection + AT + pool
correlation together place Vis_1 in dLGN.

**Correspondences proposed** (not made)

| Classical node | Source set | Basis | Evidence |
|---|---|---|---|
| dlgn_relay_neuron | GSE133912:Vis_1 | CANDIDATE | AT 2650; LGd pool 0.69; LGd-vs-LP signature 96%; retrograde label from visual cortex |
| dlgn_relay_neuron | phillips2019_visual | CANDIDATE (PARTIAL) | Visual holds LGd-, LD- and LP-like clusters. A LITERATURE basis would need a quote that the visual injections label dLGN; Phillips' text does not assign clusters to nuclei (202579938_160d7b06) |

**WMBv1 targets supported:** dlgn_relay_neuron → 0655 / 2650.
dlgn_core_relay_neuron and dlgn_shell_relay_neuron → 2650 only, as one-to-one
proxies of the whole relay population.

**Edges worth making:** none new. The existing dlgn_relay_neuron → 2650 / 0655
edges gain independent support from Vis_1. The core and shell edges to 2650
should stay at most as confident as now: they cannot be told apart.

**Markers to revisit**

- Calb1 and Necab1 on dlgn_relay_neuron (T):
  - Shell/LP-biased in Bakken, Phillips and the WMBv1 atlas (2650 at about 3
    vs LP clusters 7–10).
  - Cited to a general Bakken passage; the gradient quote 237389962_c534c424
    puts them in the shell.
  - Keep on the shell node; reconsider them on the relay node.
- Pvalb (T): core- and dLGN-biased. Fine.

**Inseparable, and what would settle it.** Core vs shell in WMBv1. It needs
spatially resolved single cells inside LGd (MERFISH cells of 2650 placed on a
core/shell axis), or shell-specific labelling: for example retrograde from
superior colliculus-recipient cortex, or a shell driver line, which the authors
said they lacked (237389962_17579d9b).

## 2. vLGN vs IGL (Bakken GABA3–6)

**Evidence together**

- **The pooled GABA3–6 run hides four distinct landings,** each on its own
  WMBv1 supertype(s):

  | Cluster | Figure 4C | Lands on | Expression (Bakken) |
  |---|---|---|---|
  | GABA3 | LGv | 0840 (40/42; MERFISH LGv 0.78) | Sox14 2%, Htr1a 74%, Gata3+ |
  | GABA4 | IGL and LGv | 0835 (13/19) / 0838 (5) | Sox14 95%, Penk 74%, Calb2 100% |
  | GABA5 | LGv | spread over LGv-ZI Otx2 supertypes (0500 32, 0499 19, 0496 17) | Dlx5/Dlx6/Sp9, Tcf7l2 low: the prethalamic lineage |
  | GABA6 | IGL | 0837 (32) / 0838 (21) / 0836 (17) | Sox14 82%, Penk 70%, Npy 34% |

- **The atlas agrees:**
  - 0840: Htr1a 4.7, Sox14 0.2.
  - 0837/0838: Penk 5.6/7.3.
  - 0836: Npy 3.1.
  - 0500: Dlx5 1.6.
- **Dissection does not split any cluster.** GABA5 and GABA6 cells from LGv vs
  dLGN dissections give only ribosomal noise in DE. The one AT difference:
  8–12 dLGN-dissected GABA5 cells land on ZI Pax6 Gaba_11.
- **WMBv1 MERFISH cannot say which supertype is IGL.** No cluster has more than
  8 IGL-registered cells. IGL fractions are highest for 0837 (0.21), 0840 (0.18)
  and 0838 (0.14), on tiny counts.

So the four clusters are separable from each other, in the source and in
WMBv1. Their LGv-vs-IGL placement rests only on the paper's Figure 4C schematic
(no text quote per cluster) and on the dissection counts: GABA6 is 72/82
dLGN-dissected, which fits an IGL lying beside dLGN.

**Correspondences proposed**

| Classical node | Source set | Basis | Evidence |
|---|---|---|---|
| lgv_igl_sox14_gabaergic_neuron | GSE182211_mouse:GABA4, :GABA6 | CANDIDATE | Sox14 transcript in 95% / 82% of cells (node marker is R). Bakken say "some types" in LGv/IGL express Sox14 (237389962_23ad2cf2) but do not name them |
| igl_enkephalinergic_geniculogeniculate_neuron | GABA6 (and GABA4) | CANDIDATE | Penk 70% / 74% of cells (marker N/T). Npy in about a third, against the node's −Npy (P): a mixed cluster, not a match |
| igl_npy_geniculohypothalamic_neuron | — | none | Npy (N/P) in about 34% of GABA4/GABA6 cells. No set isolates Npy+ cells without deriving labels from Npy (circular) |

**WMBv1 targets supported**

| Node | Targets |
|---|---|
| vlgn_gabaergic_neuron | 0840 (via GABA3); LGv-ZI Otx2 0500/0499/0496 (via GABA5) |
| igl_gabaergic_neuron | 0837 / 0838 / 0836 (via GABA6); 0835 partly (GABA4) |
| lgv_igl_sox14_gabaergic_neuron | the Sox14+ supertypes 0835–0838 of subclass 203. Not 0840, which is Sox14-low |

**Edges worth making:**

- vlgn_gabaergic_neuron → 0840, and → subclass 109 LGv-ZI Otx2 (with GABA5's
  spread as a caveat).
- igl_gabaergic_neuron → 0837 and 0838.

All are CANDIDATE-grade until a quote places each cluster.

**Inseparable.** IGL vs LGv as places, for any WMBv1 node. It needs
IGL-specific observation: retrograde label from the SCN or the contralateral IGL
(geniculo-hypothalamic and geniculo-geniculate cells), or spatial data with an
IGL annotation and enough cells.

## 3. PVT3 vs PVT4

**Evidence together**

- **Derived labels → distinct clusters:** PVT3 → 2624 (529/1013), PVT4 → 2626
  (442/953). These labels are DERIVED_FROM_EXPRESSION, so not on their own.
- **Non-circular check:** Gao's AUTHOR phase-1 clusters track them. Neurons (4)
  holds 848 of the PVT3 nuclei; Neurons (2) holds 672 of the PVT4.
  - Neurons (4) → 2624, purity 1.00 (informative: MD, IMD, Hb and BSTpr
    neurons are in the query); 503 cells, coverage 0.59 of passing.
  - Neurons (2) → 2626, purity 0.74, coverage 0.29. Neurons (2) is more mixed.
- **DE agrees across datasets.** Neurons (4) vs (2) gives almost the same genes
  as derived PVT3 vs PVT4: Cadps2, Glis3, Pbx3 / Dlgap1, Thsd7b, Frmpd4. The
  WMBv1 atlas shows the same split: 2624 Cadps2 10.0 / Glis3 8.7; 2626 Dlgap1
  9.8 / Thsd7b 8.8.
- **Literature markers are sparse in these nuclei:** Npffr1 19% of derived
  PVT3, Hcrtr1 16% of PVT4. On author clusters their direction holds (Npffr1
  21% vs 5%; Hcrtr1 7% vs 12%), as it does in the atlas (2624 vs 2626:
  Npffr1 3.3 vs 1.1; Hcrtr1 1.2 vs 2.9; Npsr1 1.8 vs 3.8).

**Conclusion.** PVT3 and PVT4 are separable, in the source and in WMBv1, at
cluster level: 2624 vs 2626. This revises the earlier reading. "No literature
marker separates them at cluster level" is about markers; the transcriptomes do
separate, and the KB markers point the right way at low detection.

**Correspondences:** existing LITERATURE entries (now with source_node to
the derived terms). Proposed CANDIDATE: pvt3_gao2023_neuron →
GSE208707:Neurons (4) and pvt4_gao2023_neuron → GSE208707:Neurons (2)
(PARTIAL). These are the non-circular sets.

**WMBv1 targets / edges worth making**

| Node | Target | Note |
|---|---|---|
| pvt3_gao2023_neuron | 2624 | |
| pvt4_gao2023_neuron | 2626 | |
| pvt1_gao2023_neuron | 2621 (714/1373) | |
| pvt2_gao2023_neuron | 2639 (475/952) | in CM-IAD-CL-PCN Sema5b, a cross-subclass landing already noted |
| apvt_glutamatergic_neuron | 0645 | |
| ppvt_glutamatergic_neuron | 0644 | |

None of these nodes has an edge yet.

**Markers:** none to change. Cadps2/Glis3 and Dlgap1/Thsd7b are data-only and
not markers.

## 4. AD / AV / AM

**Evidence:** all labels are DERIVED_FROM_EXPRESSION, so expression on them is
descriptive.

- AD → 0641 (37/39) / 2614.
- AV → 0642 (362/379), split between 2615 and 2616 (169 / 150). This fits the
  paper's within-nucleus gradient (268122794_96ea51fb).
- AM → 0662 (109/150), spread over 2676 / 2674 and 0652 CM-IAD.

Three distinct supertypes, matching the paper's three discrete types
(268122794_5b4ed2e9). The atlas agrees with the derived-label DE:

| Supertype | Atlas expression |
|---|---|
| 0641 | C1ql2 8.7, Htr2a 2.9 |
| 0642 | Sox2 5.4 |
| 0662 | Calb1 8.2, Tnnt1 6.2 |

**Correspondences:** existing (now with source_node). No new sets: there is no
per-cell observation.

**WMBv1 targets:** AD → 0641; AV → 0642 (2615 + 2616); AM → 0662. The
existing AD/AV/AM edges are unrated and worth rating on this basis.

**Markers:**

- Htr2a on AD (T): detected in 3% of AD cells (plate data, derived labels), but
  atlas 0641 2.9 vs 0. Keep.
- Sox2 on the ATN umbrella: low in AD in both the source and the atlas. Scope
  note.

**What stays open:** the paper's dissection and collection methods could not be
retrieved this session.

## 5. TRN core vs shell

**Evidence**

- **Landings:**
  - Spp1+ → 1604 (244/264).
  - Ecel1+ spreads: 1601 32, 1593 27, 1602 18, 1603 13 of 212.
  - DP → 1604 (20/34); DN → 1604 (55/160).
- **Labels:** the Type labels are the authors' Spp1/Ecel1 on/off calls on a
  continuum (220696191_9b59d333, _0771aa24), so Spp1/Ecel1 on them are circular.
- **Other genes separate them:**
  - Spp1+ up: Scn4b, Syt2, Pcp4l1, Kcna1.
  - Ecel1+ up: Slc6a1, Zcchc12, Atp1b2.
  - Sst: 41% (Spp1+) vs 74% (Ecel1+), shell-biased in the atlas too
    (1604 6.0 vs 8.0–10.7).
- **Projection and core/shell position** were measured in other animals only
  (220696191_68de30ae).

**WMBv1 targets:**

| Node | Targets |
|---|---|
| trn_spp1_core_neuron | 1604 / 0435 |
| trn_ecel1_shell_neuron | one-to-many: 093 minus 1604 (1601, 1593, 1602, 1603; 0431–0434) |
| trn_gabaergic_neuron | 093 |

This matches the existing edges. Reduce the shell node's many LOW/UNCERTAIN
edges to the clusters above.

**Markers:** Sst on trn_gabaergic_neuron is shell-biased (scope note).
−Gabra4/−Gabrd (N) are detected in 20–47% of nuclei: no conclusion.

**Inseparable:** whether DP/DN are a third population or the middle of the
gradient. In WMBv1 they land on the core cluster. The paper treats them as
intermediate (220696191_2010a401).

## 6. Po vs VPM (Phillips Som / Mot)

**Evidence** (one library batch, 2017-10-06)

| Cluster | Lands on | Nucleus pools | Expression |
|---|---|---|---|
| Som_1 | 0654 / 2648–2649 (VPM MERFISH 0.64) | VB 0.74 (0.76 among the five sensory nuclei); 0% PO-like | Pvalb 87%, Scn4b, Kcnab3, Npy 57% |
| Som_2 | 2663 (MERFISH posterior complex 0.68) | — | Pvalb 9%, Calb1 95% |
| Som_3 | 2687 (VM 0.54) | VM 0.57 | — |
| Mot_2 | 2663 (68/152) | — | — |

- **Som_2 and Mot_2 behave alike:**
  - Same target: the pooled run's purity is 0.99 vs members 0.52 / 0.47, a
    sibling split.
  - **No DE gene between them within the batch.** One population projecting to
    S1 and M1, not two types WMBv1 fails to resolve.
- **But they are not cleanly Po by expression.** Against the GSE133911 pools
  they sit between VB and PO:
  - 22-nucleus correlation: PO 0.59, with LGd and VB close behind.
  - Among the sensory nuclei: PO ≈ VB, both weak.
  - On a PO-vs-VB signature from the pools: 44% / 60% PO-like, score about 0.
    Mot_4, Aud_2 and Pfr_2/4 are 85–100% PO-like.

So the Po reading of Som_2 / Mot_2 rests on WMBv1 2663's MERFISH anatomy. Their
expression is mid-axis on Phillips' primary–secondary PC1.

**Correspondences proposed:**

| Classical node | Source set | Basis |
|---|---|---|
| po_s1_projecting_neuron | GSE133912:Som_2 | CANDIDATE |
| po_m1_projecting_neuron | GSE133912:Mot_2 | CANDIDATE |
| po_glutamatergic_projection_neuron | phillips2019_som2_mot2 | CANDIDATE |

All three are weak: AT + projection; the nucleus-pool test does not
discriminate. No KB node exists for VPM/VB relay cells; Som_1 is a ready source
set for one.

**WMBv1 targets / edges:** po_* → 2663 (0659) at LOW. There is no edge now. Make
it only with the caveat above.

**Inseparable:** Po vs VB for Som_2/Mot_2. It needs nucleus-resolved single
cells (spatial), or retrograde label from a Po-specific target (e.g. S2 or
the M1 L1/L5a pattern), with a VPM comparison in the same batch.
rostral_pom_trigeminal_recipient_neuron and caudal_pom_projection_neuron:
Phillips has no POm-subregion information, so unreachable.

## 7. thalamic_glutamatergic_projection_neuron

It has a source_node to the five-projection union (`phillips2019_cortex_projecting`).
The pooled run's purity is 1 by construction (the union is the whole query).
Its markers (Tnnt1, Calb2, Necab1, Pvalb) are PC1-position genes (primary vs
secondary/tertiary; 202579938_4c2e2aed), not umbrella markers. Each is
detected in some clusters only.

## 8. Further candidates the data reach

| Node | Source set | Basis | Evidence | Target |
|---|---|---|---|---|
| laterodorsal_thalamic_nucleus_excitatory_neuron | GSE133912:Vis_2 | CANDIDATE | AT 0658 (83/193) / 2655 (LD MERFISH 0.53); LD pool 0.48 (0.55 among the sensory nuclei); Calb2 82%, Necab1 84%. Retrograde from visual cortex fits LD's projection to retrosplenial/visual areas, but no quote is in hand | 0658 / 2655 (no edge now; worth making at LOW) |

Clusters with no classical node, recorded for future nodes:

- Vis_3 → LP;
- Mot_1 → VL (0.67);
- Mot_3 → VA/VM;
- Som_3 → VM;
- Pfr_3/4 → PVT/IMD-like. Pfr_3 is wholly one library batch.

## 9. Nodes this data cannot reach

| Node(s) | Why |
|---|---|
| dLGN X-, Y-, W-like relay cells; relay-mode, combination-mode and binocular combination-mode principal neurons; direction-selective neurons | Defined by morphology, physiology or input convergence. No dataset selects cells that way. Bakken found no transcriptomic types for X/Y/W (237389962_124594e8) |
| vLGNe / vLGNi; vlgn_local_gabaergic_interneuron; vlgn_sc_projecting; lgv_igl_lhb / lpbn / reuniens-projecting | No LGv retrograde, layer or interneuron/projection observation in any dataset. Only the cluster-level LGv/IGL split of §2 |
| rostral_pom_trigeminal_recipient_neuron, caudal_pom_projection_neuron | No POm subregion information (§6) |
| apvt_crh_neuron, apvt_gck_neuron | Crh is detected in ≤ 2% of PVT nuclei. Gck is a pan-PVT identity marker (251021326_f0709a5e). No set isolates either, except by circular gene labels |

---

## Process

### What was hard

- **Knowing what a dataset is before using it.**
  - GSE133911 was described as single-nucleus. It is pooled bulk per
    dissected nucleus, which changed both what it can do and how it is used.
  - Kapustina's 912 / 696 / 697 counts mean different things (AT QC cells,
    paper neurons, derived labels).
  - Bakken's GEO readme is a human-series template.
- **Labels that look like author clusters but aren't.**
  - Li's `Type` is author-deposited but is a two-gene on/off call.
  - Gao's PVT1–5 are ours.
  - Deciding what expression on each set can test took longer than computing it.
- **Denominators.** Three coverage denominators were in play: all cells,
  cells passing the level's bootstrap, and the stored rows' passing cells.
  MapMyCells cluster-level bootstrap is conditional, so passing counts are not
  nested across levels (Vis_1: 55 pass at supertype, 85 at cluster).
- **A negative answer that looks positive.** The Som_2+Mot_2 union has purity
  0.99, and its members have no DE. Both are true. Still, the nucleus-pool test
  showed the "Po" identity is the atlas's anatomy, not the cells' expression.

### What guidance should have said

- A small taxonomy's id must equal its dataset's directory. Derived and author
  labels therefore share one taxonomy, and level files are limited to the WMB
  level names (so no `joint_cluster`).
- A whole dissection cannot be a cell-set node. A driver line plus dissection
  can be, but only if the driver was the sort gate (it wasn't for Li).
- **Where panel specs live** when the data are symlinked from elsewhere.
- **Coverage.** The scoring tool's coverage uses cells passing the threshold;
  say so beside every number.
- **MERFISH region fractions need counts beside them.** IGL fractions rest on
  1–8 cells.
- **A pooled-bulk, nucleus-dissected reference** (GSE133911-like) is a strong
  independent test of a cluster's nucleus. That deserves a named method.

### What the tools lacked

- **A per-cell join.** Deposited metadata × run labels × MapMyCells
  assignments (`build_cells.py`, `landing.py`) is the starting point of every
  regrouping question and exists nowhere.
- **An AT re-score command** that writes the manifest, labels, F1, summary and
  results in one step (`make_at_run.py` does this by hand-assembling the
  manifest; migrate needs the manifest first).
- **A run type for cluster-vs-reference-pool correlation.** CorrelationRun is
  bulk-vs-atlas; the nucleus-reference results here are exploration files only.
- **A way to quote GEO metadata or protocol text** (DATABASE_RECORD is "not
  usable yet").
- **A clone-independent paper store.** Kapustina's PDF is in another clone,
  so its Methods stayed unquotable.
- **qc-content skips `kb/taxonomy/`,** so small taxonomies with quotes are not
  swept. The hook silently passes paths it doesn't classify, which a broken
  path in my own checker exposed.
- **`find-candidates` scores expression whatever the marker type.**
  - trn_spp1_core_neuron's rank-0 list includes DC NN and Astro-NT clusters
    on Spp1 alone (Spp1 is marked N/T, and is high in non-neuronal cells).
  - lgv_igl_sox14_gabaergic_neuron's only marker is a TRANSGENE_REPORTER (Sox14),
    so its ranking rests on a reporter treated as transcript.
  - dlgn_gabaergic_interneuron's ranking counts Grm5 (N/P), which is detected in
    every LGN cluster.
- **`de-local` requires every matrix cell in some metadata table,** so a label
  file covering a subset (SCP344, derived labels) needs a covering table
  added. The error says what to do.
