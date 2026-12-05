# Ventral Lateral Geniculate Nucleus / Intergeniculate Leaflet (LGv/IGL) GABAergic Neuron — WMBv1 Mapping Report
*2026-11-11 · Source: `kb/graphs/thalamus/lgv_igl_gabaergic_neuron.yaml`*

---

## Introduction

The ventral lateral geniculate nucleus [UBERON:0002480] and intergeniculate leaflet [UBERON:0035975] are retinorecipient nuclei of the lateral geniculate complex that, unlike the neighbouring dorsal geniculate, are composed almost entirely of GABAergic projection neurons [5][13][14][15]. These cells arise from Shh-responsive rostral thalamic (pTH-R) progenitors rather than the caudal lineages that build the glutamatergic relay nuclei [1][5], express the transcription factors Sox14 and Gata2 [5], and send long-range inhibitory projections to visual, circadian and affective targets including the superior colliculus, pretectum, lateral habenula and nucleus reuniens [5][6][7][10]. The populations are not uniform: transcriptionally distinct GABAergic types are stratified into laminae of the ventral geniculate [4][9][13], and in the Allen Brain Cell atlas LGv cells fall into two GABAergic classes [3]. Placing this type in WMBv1 therefore means asking which atlas populations the pooled LGv/IGL GABAergic neurons occupy, not which single cluster they equal.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments. This matters here because most of the anatomical structures recorded on this type are projection targets, not soma locations: superior colliculus [UBERON:0001945], zona incerta [MBA:797], pretectum and the circadian nuclei receive LGv/IGL axons [5]. An atlas cluster whose somata sit in the superior colliculus or zona incerta is therefore not supported by these records; only the ventral lateral geniculate nucleus and intergeniculate leaflet count as soma evidence.

| Property | Value | References |
|---|---|---|
| Soma location | ventral lateral geniculate nucleus [UBERON:0002480]; intergeniculate leaflet of the lateral geniculate complex [UBERON:0035975] | LGv [1][2][3][4]; IGL [1][5] |
| Axon targets (not soma) | superior colliculus [UBERON:0001945]; Pretectal region [MBA:1100]; Olivary pretectal nucleus [MBA:706]; Vestibular nuclei [MBA:701]; Zona incerta [MBA:797]; Suprachiasmatic nucleus [MBA:286]; Subparaventricular zone [MBA:347]; Ventrolateral preoptic nucleus [MBA:689]; Lateral habenula [MBA:186]; Parabrachial nucleus, lateral division [MBA:881]; Nucleus of reuniens [MBA:181]; Periaqueductal gray [MBA:795] | SC [5][6][7][8]; pretectum [5][8][9]; OPN, vestibular, ZI, SCN, SPZ, VLPO [5]; LHb [5][9][10][11]; LPBN [12]; Re [7]; PAG [6] |
| NT | GABAergic | [1][2][3][5][6][13][14][15] |
| Markers | Sox14, Gata2 | Sox14 [5]; Gata2 [5] |
| Negative markers | none recorded | — |
| Neuropeptides | none recorded | — |
| CL term | GABAergic neuron [CL:0000617] (BROAD) | — |

<details>
<summary>Details — source evidence for classical type properties</summary>

- **Soma location and lineage (LGv, IGL):** embryonic scRNA-seq lineage trajectories · mouse · [1]
  > Shh-responsive rTh.Pro progenitors give rise to GABAergic neurons (rTh.N) in VLG and IGL thalamic nuclei, in agreement with previous findings.
  > — Govek et al. 2022, Classification systems and naming conflicts · [1] <!-- quote_key: 254404676_a0c5ad08 -->
- **Soma location (LGv, atlas classes):** MERFISH registration of the ABC atlas to CCFv3 · adult mouse · [3]
  > class 12 HY GABA is found in the reticular thalamus, zona incerta and ventral lateral geniculate nucleus (CCFv3 annotations; RT, ZI, and LGv, respectively, see Table S1) but also in the hypothalamus; class 19 MB Glut is found in thalamic nucleus SPA but also in the midbrain; class 20 MB GABA is found in thalamic nuclei LGv and SPF and the midbrain.
  > — Turner et al. 2025, Classification systems and naming conflicts · [3] <!-- quote_key: 282311854_83c180d9 -->
- **Soma location (LGv laminar heterogeneity):** statement citing prior transcriptomic work · mouse · [4]
  > Studies previously found that vLGNe consists of transcriptionally distinct GABAergic subtypes distributed into at least four adjacent laminae.
  > — Stebbins et al. 2024 · [4] <!-- quote_key: 271906359_dab09e39 -->
- **Soma location (IGL):** introductory statement citing prior anatomy · mouse · [5]
  > GABAergic projection neurons are present at the rostroventral edges of the mouse thalamus to form the intergeniculate leaflet (IGL; Morin and Blanchard, 1999, 2001, 2005).
  > — Brock et al. 2022, Results · [5] <!-- quote_key: 247159795_806081b0 -->
- **Axon targets:** anterograde tracing of Sox14+ neurons · mouse · [5]
  > .We observed projection overlap with reported broad viral labeling of IGL/LGv projections in superior colliculus, pretectal nuclei, olivary pretectal nucleus, vestibular nuclei, and zona incerta (Morin and Blanchard, 2001; Morin and Allen, 2006; Seabrook et al., 2017). We also observed dense fibers in the suprachiasmatic nucleus, subparaventricular zone, and ventrolateral preoptic area, and a sparse projection to the lateral habenula, all of which have not been previously reported
  > — Brock et al. 2022, Connectivity and circuit function of vLGN GABAergic neurons · [5] <!-- quote_key: 247159795_f4eefc59 -->
- **Axon target (superior colliculus):** retrograde tracing from SC with Vgat identification · mouse · [7]
  > The majority of vLGN cells that project to the SC were Vgat+ (~90%; i.e., GABAergic), which consists of both Gad2 and Gad1 cell types
  > — Salay & Huberman 2021, Divergent vLGN outputs exert opposite influences on defensive behaviors · [7] <!-- quote_key: 238410529_39b71db1 -->
- **NT (GABAergic):** statement citing prior work · mouse IGL and LGv · [5]
  > The intergeniculate leaflet (IGL) and ventral lateral geniculate nucleus (LGv) are visual nuclei within the lateral geniculate complex of the mouse thalamus that are composed almost exclusively of GABAergic projection neurons. These neurons receive direct retinal input and extend projections to numerous subcortical visual and nonvisual targets, including visual structures, vestibular nuclei, and nuclei involved in circadian behavior and eye movements (Harrington, 1997; Morin and Blanchard, 2001; Morin and Allen, 2006; Seabrook et al., 2017)
  > — Brock et al. 2022, Connectivity and circuit function of vLGN GABAergic neurons · [5] <!-- quote_key: 247159795_fb7a534b -->
- **NT (GABAergic, vLGN):** statement citing prior work · mouse vLGN · [13]
  > .While glutamatergic thalamocortical relay neurons are the predominant neuronal cell type in most thalamic nuclei including dLGN, virtually all neurons in vLGN are GABAergic, including their projection neurons (Gabbott et al., 1994)(Sabbagh et al., 2018) (218551905)(Huang et al., 2019)(Huang et al., 2020)(Salay et al., 2021). These GABAergic neurons are richly diverse and highly organized, with transcriptionally distinct cell types stratified into laminar domains across the lateral-medial axis of the nucleus (218551905)
  > — Govindaiah et al. 2023, Structure, location, and subdivision of mouse vLGN · [13] <!-- quote_key: 255502436_f64915a5 -->
- **NT (GABAergic, IGL):** review statement · rodent IGL · [15]
  > A large fraction of neurons in IGL generate GABA (Moore & Speh, 1993), few are glutamatergic, and none project axons to visual cortex (Harrington, 1997).
  > — Monavarfeshani et al. 2017, vLGN and IGL · [15] <!-- quote_key: 4601077_d5dd8daf -->
- **Sox14 (reporter-based):** Sox14 / pTH-R lineage reporter overlap · mouse LGv and IGL, pTH-R-derived cells · [5]
  > .We observed complete overlap of GFP and tdTomato expression in the LGv and IGL (Fig. 1D), and no overlap in dLGN. This demonstrates that all cells of the LGv and IGL that are derived from the pTH-R also express Sox14 and are GABAergic
  > — Brock et al. 2022, Connectivity and circuit function of vLGN GABAergic neurons · [5] <!-- quote_key: 247159795_0eefb318 -->
- **Sox14 and Gata2 (cited prior work):** statement citing prior work; assay not named · mouse IGL/LGv vs dLGN · [5]
  > .During embryogenesis, dLGN and IGL/ LGv arise from separate developmental domains, the pTH-C and pTH-R domains, respectively (Vue et al., 2007; Nakagawa and O’Leary, 2001; Suzuki-Hirano et al., 2015). In accordance with this distinct developmental origin, previous work has shown that dLGN is composed of glutamatergic relay neurons, whereas IGL/LGv are almost entirely GABAergic and express transcription factors absent in dLGN, including Sox14 and Gata2 (Borghuis et al., 2014; Seabrook et al., 2017; delogu et al., 2012; Jager et al., 2021)
  > — Brock et al. 2022, Connectivity and circuit function of vLGN GABAergic neurons · [5] <!-- quote_key: 247159795_aeeef91c -->

</details>

Cell Ontology mapping: GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] (BROAD).

---

## Results

Marker expression alignment and annotation transfer from mouse single cells that Bakken et al. 2021 assigned anatomically to LGv and IGL (GABA3-6 clusters pooled) support mapping LGv/IGL GABAergic neurons primarily to the subclass 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba [CS20230722_SUBC_203] (F1=0.70; see figure and property comparison table), which carries both classical markers, Sox14 and Gata2. The same transfer places about a third of the source cells on 109 LGv-ZI Otx2 Gaba [CS20230722_SUBC_109] (F1=0.51), a subclass in a different WMBv1 class that lacks Sox14 and Gata2, and spreads cells thinly over supertypes and clusters inside both subclasses (see figure), so the classical type spans two atlas subclasses and has no clean supertype- or cluster-level match.

![Filtered AT figure for LGv/IGL GABAergic neuron](figures/f1_for_lgv_igl_gabaergic_neuron.png)

*F1 across taxonomy levels for the one source group relevant to the LGv/IGL GABAergic neuron: the pooled LGv/IGL GABA (GABA3-6) label, made of the published Bakken et al. 2021 clusters GABA3 (42 cells), GABA4 (19), GABA5 (126) and GABA6 (82), 269 cells in all; every other cell in the dataset is scored as not belonging to it. Each panel row traces where the source cells land from class to cluster; nodes show F1, **Purity** (Pur) and **Coverage** (Cov) as three cells, each coloured by its own value. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group, measured within the Bakken dataset only. With a single source group, Purity is 1.0 at nearly every target and Coverage carries the signal. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. The n in the panel title counts cells whose cluster-level assignment passed the 0.8 bootstrap threshold; clusters holding under 5% of those cells are not drawn. Read the two branches as two components of the classical population: the upper branch (class 20 MB GABA → subclass 203) carries the Sox14+ cells, the lower (class 12 HY GABA → subclass 109) the Sox14-negative cells; the collapse of F1 below subclass reflects the four transcriptomic clusters pooled in the source.*

The source data are counts-based SMART-seq reads mapped without gene-length correction against a UMI-based reference, and the pool omits the published GABA2 cluster, whose cells were mostly dissected from dLGN and land on a zona incerta supertype; about half of the pooled cells also came from the dLGN dissection rather than LGv, which the authors attribute to imperfect microdissection.

### 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba · 🟡 MODERATE

Annotation transfer of anatomically assigned LGv/IGL GABAergic cells, with concordant Sox14, Gata2 and GABAergic identity, supports 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba [CS20230722_SUBC_203] as the main WMBv1 home of this type at moderate confidence: 143 cells land here with Purity=1.00 and Coverage=0.54 (F1=0.70), the highest F1 at any level. The subclass is not confined to LGv/IGL, and the classical type is not confined to it, so the correspondence is a close but partial overlap.

**Table 1 — Property comparison**

| Property | Classical | Subclass 203 | Best supertype 0840 (by transfer) | Alignment |
|---|---|---|---|---|
| Soma location | ventral lateral geniculate nucleus [UBERON:0002480]; intergeniculate leaflet [UBERON:0035975] | Thalamus [MBA:549] 1704 cells within 100 µm; Midbrain [MBA:313] 932; Ventral part of the lateral geniculate complex [MBA:178] 751 | Thalamus [MBA:549] 113; Ventral part of the lateral geniculate complex [MBA:178] 109; Reticular nucleus of the thalamus [MBA:262] 34 | SUBC: APPROXIMATE; SUPT: CONSISTENT |
| NT type | GABAergic | GABA | not asserted | SUBC: CONSISTENT; SUPT: NOT_ASSESSED |
| Sox14 expression | defining marker | 2.53 (cohort percentile 0.833) | 0.16 (child-cluster coverage 0.500) | CONSISTENT (low at 0840; see Concerns) |
| Gata2 expression | defining marker | 3.01 (cohort percentile 0.833) | 2.94 | CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

*(Sox14 is detectable in 0.833 of the subclass's child supertypes and Gata2 in all of them. Of the four child supertypes assessed directly, 0835 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_2 [CS20230722_SUPT_0835], 0837 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 [CS20230722_SUPT_0837] and 0838 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_5 [CS20230722_SUPT_0838] carry Sox14 above 3, while 0840 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_7 [CS20230722_SUPT_0840], the supertype that receives the most transferred cells (F1 0.28) and the most LGv-restricted by location, carries Sox14 at only 0.16. Best supertype by transfer: 0840.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas location of 203 | Atlas metadata | PARTIAL | region_fraction_100um=0.348; strict region_fraction=0.201 | atlas-internal |
| Bakken 2021 LGv/IGL GABA (GABA3-6) MapMyCells transfer | Annotation transfer | SUPPORT | F1=0.70 at subclass; F1=0.34 at class (20 MB GABA) | GEO:GSE182211 |

**Supporting evidence**
- The pooled LGv/IGL cells transfer most cleanly at subclass level: 143 of them land on 203 with no other source group sharing the target (Purity=1.00). The class-level F1 is lower (0.34 for 20 MB GABA) only because that class also holds many non-LGv/IGL cells of the dataset; the subclass is the resolution at which the population separates.
- Both classical defining markers are expressed: Sox14 2.53 and Gata2 3.01, each at cohort percentile 0.833 of the five region- and GABA-matched candidates, with child-cluster coverage 0.833 and 1.000.
- The WMBv1 placement of 203 under class 20 MB GABA matches the report that class 20 MB GABA is found in LGv [3], and Sox14 marks the pTH-R-derived LGv/IGL GABAergic population [5].
- Stage A ranked this subclass first in its five-member LGv/IGL GABAergic cohort (score 6 vs next-best 3).

**Marker evidence provenance**
- **Sox14:** reporter-based. Brock et al. show complete overlap of a Sox14 reporter with pTH-R lineage labelling in LGv and IGL [5], which is cell-type-targeted (lineage-defined LGv/IGL cells) but transgene-level rather than a direct transcript measurement. The scope matters: the statement covers pTH-R-derived cells, and the same authors note a second, prethalamic-derived component in LGv and IGL whose Sox14 status is not reported [5].
- **Gata2:** supported only by a statement in Brock et al. citing earlier work (assay not named) [5]; no primary study in the knowledge base tests Gata2 in identified LGv/IGL neurons. A targeted literature search for Gata2 expression in mouse LGv/IGL (e.g. the cited Jager et al. 2021 and Delogu et al. 2012 work) would anchor this marker.
- No atlas annotation/expression discrepancy is recorded for either marker on this subclass.

**Concerns**
- Location is APPROXIMATE: region_fraction_100um: 0.348 (strict region_fraction: 0.201) (boundary scatter — `region_fraction_100um: 0.348`; could reflect registration error; weak counter-evidence). Here the off-target cells are not scatter alone: the subclass name and its location rows show that it also covers the subparafascicular nuclei (SPFp, SPFm) and midbrain (932 cells within 100 µm of Midbrain [MBA:313]), so it is broader than LGv/IGL.
- The classical population is not contained in 203: about a third of the transferred cells go to 109 LGv-ZI Otx2 Gaba and a small share (20 cells) to 101 ZI Pax6 Gaba, both in class 12 HY GABA.
- Within 203 the cells scatter over several supertypes (best 0840, F1 0.28) and clusters (best cluster F1 0.16), consistent with the four transcriptomic clusters pooled in the source and with the laminar heterogeneity reported for the ventral geniculate [4][9][13].
- The leading supertype, 0840, has low Sox14 (0.16) despite being the most LGv-restricted, which may mark a Sox14-low subset within the classical type *(note: interpretation; not resolved by current evidence)*.
- One source dataset, a derived pooled label, and SMART-seq read counts mapped against a UMI-based reference.

**What would upgrade confidence:** per-cluster transfer of GABA3, GABA4 and GABA6 separately (already scored in the published-label run of the same dataset) to show which 203 supertypes each occupies; an independent dataset with LGv and IGL labelled separately, targeting subclass-level F1 ≥ 0.75; and a primary-literature anchor for Gata2.

### 109 LGv-ZI Otx2 Gaba · 🔴 LOW

Annotation transfer places a second, Sox14-negative component of the LGv/IGL GABAergic population on 109 LGv-ZI Otx2 Gaba [CS20230722_SUBC_109] (F1=0.51; Purity=1.00, Coverage=0.34, 90 cells, all from the GABA5 cluster), but neither classical defining marker is expressed there, so the call is low confidence and depends on whether the classical type includes LGv/IGL GABAergic neurons outside the Sox14+ pTH-R lineage.

**Table 1 — Property comparison**

| Property | Classical | Subclass 109 | Best supertype | Alignment |
|---|---|---|---|---|
| Soma location | ventral lateral geniculate nucleus [UBERON:0002480]; intergeniculate leaflet [UBERON:0035975] | Thalamus [MBA:549] 1140 cells within 100 µm; Ventral part of the lateral geniculate complex [MBA:178] 772; Hypothalamus [MBA:1097] 615 | not assessed | CONSISTENT |
| NT type | GABAergic | GABA | not assessed | CONSISTENT |
| Sox14 expression | defining marker | 0.03 (below detection) | not assessed | DISCORDANT |
| Gata2 expression | defining marker | 0.02 (below detection) | not assessed | DISCORDANT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

*(Child-cluster breakdown not assessed — see proposed experiments. The figure shows how the transferred cells divide among 109's supertypes.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas location of 109 | Atlas metadata | PARTIAL | region_fraction_100um=0.556; strict region_fraction=0.291 | atlas-internal |
| Bakken 2021 LGv/IGL GABA (GABA3-6) MapMyCells transfer | Annotation transfer | PARTIAL | F1=0.51 at subclass; F1=0.48 at class (12 HY GABA) | GEO:GSE182211 |

**Supporting evidence**
- Cells that Bakken et al. placed in LGv transfer to 109 with Purity=1.00; at class level the same cells give 12 HY GABA the best class F1 (0.48), in line with the report that class 12 HY GABA occupies LGv [3].
- Location is CONSISTENT: region_fraction_100um 0.556, with Ventral part of the lateral geniculate complex [MBA:178] the leading named nucleus.
- GABAergic identity is concordant.

**Marker evidence provenance**
- Sox14 and Gata2 were defined on the pTH-R-derived LGv/IGL population [5]. Both are below the detection level here (0.03 and 0.02), and the marker literature does not establish them for the prethalamic-derived component that Brock et al. also describe in LGv and IGL [5]. The absence is therefore informative about lineage rather than a refutation of LGv/IGL membership *(note: interpretation — a Sox14-negative, Otx2-expressing class 12 HY GABA subclass fits a prethalamic rather than pTH-R origin, but no source in the knowledge base tests this directly)*.

**Concerns**
- Both defining markers DISCORDANT; the marker heterogeneity this implies is only partly documented in the gathered literature (the prethalamic component's marker status is not reported).
- The subclass also extends into zona incerta and hypothalamus (615 cells within 100 µm of Hypothalamus [MBA:1097]); zona incerta is an LGv/IGL axon target, not a soma location, so ZI-resident 109 cells are not supported by the projection records (see Location note).
- All 90 cells come from one published cluster (GABA5), and part of GABA5 also lands on 101 ZI Pax6 Gaba, so a ZI contribution to the source cells cannot be excluded.
- Single dataset; SMART-seq read counts against a UMI-based reference.

**What would upgrade confidence:** in situ hybridisation for Sox14, Gata2 and Otx2 across LGv and IGL to establish whether an Otx2+ Sox14-negative GABAergic population sits in LGv proper; a literature trawl for Sox14-negative GABAergic neurons in LGv/IGL; and per-supertype resolution of the GABA5 cells within 109.

<details>
<summary>Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba [CS20230722_SUBC_203] | — (subclass) | 6108 | 🟡 MODERATE | Subclass F1=0.70; Sox14 and Gata2 expressed | Primary |
| 109 LGv-ZI Otx2 Gaba [CS20230722_SUBC_109] | — (subclass) | 5130 | 🔴 LOW | Subclass F1=0.51; Sox14 and Gata2 absent | Secondary |
| 0835 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_2 [CS20230722_SUPT_0835] | — | 1930 | 🔴 LOW | Supertype F1=0.12; few source cells | Eliminated (minor share within 203) |
| 0837 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 [CS20230722_SUPT_0837] | — | 887 | 🔴 LOW | Supertype F1=0.23; markers concordant | Eliminated (minor share within 203) |
| 0838 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_5 [CS20230722_SUPT_0838] | — | 763 | 🔴 LOW | Supertype F1=0.18; markers concordant | Eliminated (minor share within 203) |
| 0840 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_7 [CS20230722_SUPT_0840] | — | 763 | 🔴 LOW | Best supertype F1=0.28; Sox14 low | Eliminated (minority of source cells) |
| 3644 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_2 [CS20230722_CLUS_3644] | 0835 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_2 | 209 | 🔴 LOW | 2 source cells | Eliminated (almost no source cells) |
| 3649 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_3 [CS20230722_CLUS_3649] | 0836 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_3 | 158 | 🔴 LOW | 7 source cells | Eliminated (almost no source cells) |
| 3652 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_3 [CS20230722_CLUS_3652] | 0836 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_3 | 40 | 🔴 LOW | 1 source cell; IGL-located | Eliminated (almost no source cells) |
| 3654 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 [CS20230722_CLUS_3654] | 0837 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 | 195 | 🔴 LOW | 4 source cells | Eliminated (almost no source cells) |
| 3655 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 [CS20230722_CLUS_3655] | 0837 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 | 160 | 🔴 LOW | 8 source cells | Eliminated (almost no source cells) |
| 0872 SCsg Gabrr2 Gaba_1 [CS20230722_SUPT_0872] | — | 5355 | 🔴 REFUTED | Superior colliculus soma; 1 source cell | Eliminated (collicular, an axon target) |

Total: 12 candidate edges; the two subclass edges carry a committed relationship, all others remain uncertain.

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The LGv/IGL GABAergic neuron (definition basis: CLASSICAL_ANATOMICAL) is a GABAergic neuron [1][2][3][5][6][13][14][15] with soma in the ventral lateral geniculate nucleus [UBERON:0002480] [1][2][3][4] and intergeniculate leaflet [UBERON:0035975] [1][5], defined by Sox14 and Gata2 [5]. Its recorded projection targets (superior colliculus, pretectum, circadian nuclei, lateral habenula, parabrachial nucleus, nucleus reuniens, periaqueductal gray) are listed as axon targets [5][6][7][8][9][10][11][12]. No negative markers or neuropeptides are recorded. LGv and IGL are pooled in this node.

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE182211 (LGv/IGL GABA (GABA3-6): the GABA3, GABA4, GABA5 and GABA6 clusters of Bakken et al. 2021 pooled, 269 cells; GABA2 kept as its own excluded label; all other non-low-quality cells labelled other) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells output of the published-label run, relabelled and scored with `annotation-transfer score` |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 2187 (2114 after quality control) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1/manifest.yaml) |
| Script (external) | README.md (371bab9, branch base; first scored 2026-11-26 as GABA2-6, re-scored 2026-12-01 as GABA3-6) |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1/f1_matrix.csv) |
| Query normalisation | raw (counts) |
| Source pooling | The four clusters are pooled on the authors' anatomical assignment (Figure 4C: G3 and G5 in LGv, G6 in IGL, G4 in both; locations from marker genes checked against Allen Brain Atlas ISH), not on the WMBv1 result. GABA2 is excluded as likely zona incerta contamination: only 3 of its 26 cells came from the LGv dissection and 24 land on a ZI Pax6 supertype. The pool is anatomically coherent but transcriptomically heterogeneous. |
| Caveats | Pool spans three WMBv1 subclasses (203: 143 cells; 109: 90; 101 ZI Pax6 Gaba: 20) in two classes, so best class F1 is low and best subclass F1 is 0.70. Of the 269 cells, 123 came from the LGv dissection, 143 from dLGN core/shell and 3 from LP; IGL has no separate dissection. The pool is a subset of LGv/IGL GABAergic neurons (a Sox14+ Chrna2 cluster that the authors also place in LGv stays in the dLGN interneuron pool). SMART-seq v4 read counts against a UMI-based reference without gene-length correction; cells not in WMBv1 training. |

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

*Generated by evidencell `58730a2` at 2026-12-01T17:49:06+00:00 from [kb/graphs/thalamus/lgv_igl_gabaergic_neuron.yaml](kb/graphs/thalamus/lgv_igl_gabaergic_neuron.yaml).*

**Evidence base table**

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| Subclass 203 edge | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal, GEO:GSE182211 |
| Subclass 109 edge | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal, GEO:GSE182211 |
| Supertypes 0835, 0837, 0838, 0840 edges | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal, GEO:GSE182211 |
| Clusters 3644, 3649, 3652, 3654, 3655 edges | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal, GEO:GSE182211 |
| Supertype 0872 edge | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL (class level only) | atlas-internal, GEO:GSE182211 |

</details>

---

## Discussion

**Primary mapping:** Ventral lateral geniculate nucleus / intergeniculate leaflet (LGv/IGL) GABAergic neuron → 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba [CS20230722_SUBC_203] at MODERATE confidence. Key support: annotation transfer from anatomically assigned LGv/IGL single cells and concordant Sox14, Gata2 and GABAergic identity. Key caveats: the population is distributed across subclasses and clusters, and the subclass extends beyond LGv/IGL into the subparafascicular nuclei and midbrain.

The Cell Ontology has no specific term for this population; GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] is the closest ancestor. Searched CL for thalamic / geniculate / GABAergic terms (labels containing "thalamic", "geniculate", "GABAergic", "interneuron", "projecting"). No CL term describes a ventral lateral geniculate / intergeniculate leaflet GABAergic neuron; CL:4023068 (thalamic excitatory neuron) is glutamatergic and CL:0011005 (GABAergic interneuron) would wrongly exclude the projection neurons that dominate this population. CL:0000617 (A neuron that uses GABA as a vesicular neurotransmitter) is the most specific term the node satisfies in full. A new CL term would need a nucleus-restricted definition (LGv/IGL, prethalamic/pTH-R-derived) to reach EXACT.

The atlas result sharpens the heterogeneity already noted for this node. LGv/IGL GABAergic neurons divide between a Sox14+ Gata2+ subclass in the midbrain-like GABA class (203) and a Sox14-negative Otx2 subclass in the hypothalamic/prethalamic GABA class (109), matching both the two-class picture of LGv in the ABC atlas [3] and the two developmental components (pTH-R thalamic and prethalamic) described by Brock et al. [5] *(note: the correspondence of 203 to the pTH-R component and 109 to the prethalamic component is an interpretation; it has not been tested directly)*. If that reading holds, Sox14 and Gata2 define only the 203 component, and the node either needs a broader marker definition or a split into two lineage-defined types, alongside the LGv vs IGL question already open on it.

### Proposed experiments and follow-ups

- **Per-cluster annotation transfer (refinement of the completed run).** Annotation transfer is done for the pooled label (Bakken et al. 2021, GEO:GSE182211, MapMyCells to WMBv1; F1=0.70 at subclass 203, F1=0.51 at subclass 109). The published-label run of the same dataset already scores GABA3, GABA4, GABA5 and GABA6 separately; attach those per-cluster results to the 203 and 109 supertype edges. Target: any source cluster reaching supertype-level F1 ≥ 0.75. Expected output: AnnotationTransferEvidence on supertype edges. Resolves: which supertypes each published cluster occupies (questions 2 and 4).
- **Independent dataset with LGv and IGL separated.** Annotation transfer from a dataset with LGv and IGL labelled separately (the snRNA-seq atlas of vLGN [14] is a candidate source if its data are deposited), scored against WMBv1 (CCN20230722). Target: F1 ≥ 0.75 at subclass level for each nucleus. Expected output: AnnotationTransferEvidence. Resolves: questions 1 and 2.
- **In situ hybridisation for lineage markers.** Sox14, Gata2 and Otx2 across LGv and IGL, or a check of 203 and 109 cells in the MERFISH registration for nucleus and lamina. Expected output: LiteratureEvidence or atlas-location evidence. Resolves: whether 109 is an LGv-resident population and how the two components are arranged (question 3).
- **Targeted literature searches.** (a) Primary evidence for Gata2 in identified LGv/IGL neurons; (b) Sox14-negative GABAergic neurons of LGv/IGL and their markers. Expected output: LiteratureEvidence with quote keys. Resolves: questions 3 and 5.

### Open questions

1. Should LGv and IGL be separate nodes, given that the pooled source group spans several atlas subclasses? (raised on the 203 edge)
2. Which published source clusters (GABA3, GABA4, GABA6) correspond to which supertypes of 203, and does any reach a clean supertype-level match?
3. Is 109 LGv-ZI Otx2 Gaba the prethalamic-derived, Sox14-negative component of LGv/IGL, and should the node be split by lineage? (raised on the 109 edge)
4. Why does 0840, the supertype receiving the most transferred cells and the most LGv-restricted by location, show low Sox14?
5. What primary evidence supports Gata2 as a marker of LGv/IGL GABAergic neurons?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Govek et al. 2022 | [36476860](https://pubmed.ncbi.nlm.nih.gov/36476860/) | soma location; lineage; NT |
| [2] | https://doi.org/10.1101/2023.05.01.538832 | — | soma location; NT |
| [3] | Turner et al. 2025, https://doi.org/10.1101/2025.09.30.679413 | — | soma location; atlas classes in LGv; NT |
| [4] | Stebbins et al. 2024 | [39160068](https://pubmed.ncbi.nlm.nih.gov/39160068/) | soma location; laminar heterogeneity |
| [5] | Brock et al. 2022 | [36280260](https://pubmed.ncbi.nlm.nih.gov/36280260/) | soma location; axon targets; NT; Sox14 and Gata2 |
| [6] | Li et al. 2023 | [37949869](https://pubmed.ncbi.nlm.nih.gov/37949869/) | axon targets; NT |
| [7] | Salay & Huberman 2021 | [34610302](https://pubmed.ncbi.nlm.nih.gov/34610302/) | axon targets |
| [8] | Ribak & Peters 1975 | [1174957](https://pubmed.ncbi.nlm.nih.gov/1174957/) | axon targets |
| [9] | Sabbagh et al. 2020 | [32497303](https://pubmed.ncbi.nlm.nih.gov/32497303/) | axon targets; subtype heterogeneity |
| [10] | Huang et al. 2019 | [30795900](https://pubmed.ncbi.nlm.nih.gov/30795900/) | axon targets |
| [11] | Kerschensteiner 2022 | [35385673](https://pubmed.ncbi.nlm.nih.gov/35385673/) | axon targets |
| [12] | Hu et al. 2024 | [38865246](https://pubmed.ncbi.nlm.nih.gov/38865246/) | axon targets |
| [13] | Govindaiah et al. 2023 | [36609305](https://pubmed.ncbi.nlm.nih.gov/36609305/) | NT; laminar organisation |
| [14] | Stebbins et al. 2026 | [41814933](https://pubmed.ncbi.nlm.nih.gov/41814933/) | NT |
| [15] | Monavarfeshani et al. 2017 | [28965517](https://pubmed.ncbi.nlm.nih.gov/28965517/) | NT |

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUBC_203 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.6
  relationship: skos:closeMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Annotation transfer of the pooled LGv/IGL GABA (GABA3-6) source
    group (at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1) gives its best F1 at any
    level on CS20230722_SUBC_203 (F1=0.70, Purity 1.00, Coverage 0.54; F1=0.34 at class
    CS20230722_CLAS_20), with 2 of 2 markers CONSISTENT (Sox14 and Gata2 expressed) and
    GABAergic identity concordant. The overlap is partial in both directions: the
    subclass also covers subparafascicular and midbrain cells (region_fraction_100um:
    0.348), and about a third of the source cells go to the LGv-ZI Otx2 subclass instead.
  reconciliation_note: >
    Partial overlap in both directions, recorded as closeMatch (the rubric home for the
    deprecated partial-overlap relationship) with 1:n cardinality because the classical
    type also maps to the 109 LGv-ZI Otx2 Gaba subclass edge (Sox14-negative component).
    Within this subclass the cells scatter over supertypes and clusters, so no finer
    target is supported.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: The source group pools four published transcriptomic clusters (GABA3, GABA4, GABA5, GABA6) from LGv and IGL; transfer peaks at subclass level and splits across subclasses, and within this subclass the cells scatter over several supertypes and clusters.
    - caveat_type: DISCORDANT_ANATOMY
      description: region_fraction_100um is 0.348 (strict 0.201); the subclass also covers the subparafascicular nuclei and midbrain, so it is broader than LGv/IGL.
    - caveat_type: SINGLE_DATASET
      description: Annotation transfer rests on one dataset with a derived pooled label; about half of the pooled cells came from the dLGN dissection and the reads are SMART-seq counts against a UMI-based reference.
  proposed_experiments:
    - Attach the per-cluster scores of GABA3, GABA4 and GABA6 from the published-label run of the same dataset to the supertype edges of this subclass; target supertype-level F1 of at least 0.75 for any source cluster.
    - Annotation transfer from a dataset with LGv and IGL labelled separately, scored against WMBv1, targeting F1 of at least 0.75 at subclass level.
    - Targeted literature search for primary evidence of Gata2 expression in identified LGv/IGL neurons.
  unresolved_questions:
    - Which published source clusters (GABA3, GABA4, GABA6) correspond to which supertypes of this subclass?
    - Why does the supertype receiving the most transferred cells (0840) show low Sox14 despite being the most LGv-restricted?
    - What primary evidence supports Gata2 as a marker of LGv/IGL GABAergic neurons?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUBC_109 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.35
  relationship: evidencell:UncertainRelationship
  rationale: >
    [tier:NEXT] Annotation transfer (at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1)
    places 90 cells of the pooled LGv/IGL GABA source group on CS20230722_SUBC_109
    (F1=0.51, Purity 1.00, Coverage 0.34; F1=0.48 at class CS20230722_CLAS_12) with
    location CONSISTENT (region_fraction_100um: 0.556), but 0 of 2 markers CONSISTENT:
    Sox14 and Gata2 are both below detection. The gathered literature defines both
    markers only on the pTH-R-derived component and notes a prethalamic component of
    LGv/IGL whose marker status is unreported, so the absence is a lineage signal
    rather than a refutation.
  reconciliation_note: >
    Uncertain between narrowMatch (if the classical type is read as all LGv/IGL
    GABAergic neurons, this subclass holds its Sox14-negative component) and no
    correspondence (if it is read as the Sox14+ pTH-R population its defining markers
    describe). Paired with the 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba subclass edge,
    which carries the Sox14+ component.
  caveats:
    - caveat_type: MARKER_NOT_SPECIFIC
      description: Sox14 and Gata2 are both below the minimum detectable level on this subclass; the classical markers were established on the pTH-R-derived population only.
    - caveat_type: DISCORDANT_ANATOMY
      description: The subclass also extends into zona incerta and hypothalamus; zona incerta is an LGv/IGL axon target, not a soma location.
    - caveat_type: SINGLE_DATASET
      description: All transferred cells come from one published cluster (GABA5) of one dataset, part of which also lands on a zona incerta subclass.
  proposed_experiments:
    - Test Sox14, Gata2 and Otx2 status of GABAergic LGv and IGL cells by in situ hybridisation to establish whether an Otx2-positive Sox14-negative population sits in LGv proper.
    - Literature trawl for Sox14-negative (prethalamic-derived) GABAergic neurons in LGv and IGL and their markers.
  unresolved_questions:
    - Is this subclass the prethalamic-derived, Sox14-negative component of LGv/IGL, and should the node be split by lineage?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0840 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] Leading supertype within CS20230722_SUBC_203 by annotation transfer but holds only a minority of source cells (F1=0.28, Coverage 0.16), and Sox14 is low despite an LGv-restricted location.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0837 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Minor share of source cells within CS20230722_SUBC_203 (F1=0.23, Coverage 0.13); markers concordant but no distinguishing support at supertype level.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0838 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Minor share of source cells within CS20230722_SUBC_203 (F1=0.18, Coverage 0.10); markers concordant but no distinguishing support at supertype level.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0835 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Minor share of source cells within CS20230722_SUBC_203 (F1=0.12, Coverage 0.06).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3652 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.05
  rationale: >
    [tier:CUT] A single source cell lands on this cluster (F1=0.01); IGL-located with high Sox14 and Gata2, but no transfer support.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3649 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Almost no source cells land on this cluster (F1=0.06, Coverage 0.03).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3655 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Almost no source cells land on this cluster (F1=0.07, Coverage 0.04).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3654 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Almost no source cells land on this cluster (4 cells, Coverage 0.02).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3644 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Almost no source cells land on this cluster (F1=0.02, Coverage 0.01).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0872 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Superior colliculus GABAergic supertype: location DISCORDANT (region_fraction_100um: 0.032) and a single source cell lands here; the superior colliculus is an LGv/IGL axon target, not a soma location.
```
<!-- verdict-block-end -->
