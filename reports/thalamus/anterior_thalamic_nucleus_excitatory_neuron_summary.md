# Anterior thalamic nuclei (ATN) excitatory projection neuron — WMBv1 Mapping Report
*2026-11-11 · Source: `kb/graphs/thalamus/anterior_thalamic_nucleus_excitatory_neuron.yaml`*

---

## Introduction

The anterior thalamic nuclei are the thalamic node of the Papez circuit: three nuclei, anterodorsal, anteroventral and anteromedial, whose glutamatergic projection neurons receive Papez-circuit input from the subicular complex, directly through the fornix or via the mammillary bodies [3], and mediate communication among the neocortex, hippocampus, amygdala and hypothalamus [4]. Single-cell and spatial transcriptomics resolve one discrete excitatory cluster per nucleus [1], so the classical ATN excitatory neuron is a grouping of three nucleus-level types rather than a single transcriptomic type. The question for the mapping is therefore which Whole Mouse Brain (WMBv1) types together make up this population, not which single type it is.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments.

For the ATN this distinction matters mainly at the borders: thalamic neurons projecting to retrosplenial cortex fall in clusters annotated as AV and AD [5], but projection targets play no part here. What matters is how cleanly each atlas type's somata sit inside the three nuclei, and how many fall in the neighbouring lateral dorsal and interanterodorsal nuclei, which the Allen anatomy places in the same "anterior group".

### Classical type

| Property | Value | References |
|---|---|---|
| Soma location | anterior nuclear group [UBERON:0002788]; anterodorsal nucleus of thalamus [UBERON:0002679]; anteroventral nucleus of thalamus [UBERON:0002685]; anteromedial nucleus of thalamus [UBERON:0002681] | [1] [2] [3] [4] [5] [6] |
| Neurotransmitter | excitatory (glutamatergic) | [1] [2] [4] [7] |
| Markers | Slc17a6 (vGluT2); Sox2; Cadm1 (Sox2 and Cadm1 are cTh.N1-lineage markers shared with VPM, VA/VL and VM, not ATN-specific) | [7]; [2]; [2] |
| Cell Ontology | thalamic excitatory neuron (CL:4023068), BROAD | — |
| Definition basis | CLASSICAL_ANATOMICAL | — |

Nucleus-specific markers (AD, AV, AM) are recorded on the three child nodes, not on this parent.

<details>
<summary>Details — source evidence for classical type properties</summary>

- **Soma location:** single-cell RNA-seq, spatial transcriptomics and multiplexed FISH of the mouse ATN · [1]
  > Understanding the cell-type composition and spatial organization of brain regions is crucial for interpreting brain computation and function. In the thalamus, the anterior thalamic nuclei (ATN) are involved in a wide variety of functions, yet the cell-type composition of the ATN remains unmapped at a single-cell and spatial resolution. Combining single-cell RNA sequencing, spatial transcriptomics, and multiplexed fluorescent in situ hybridization, we identify three discrete excitatory cell-type clusters that correspond to the known nuclei of the ATN and uncover marker genes, molecular pathways, and putative functions of these cell types. We further illustrate graded spatial variation along the dorsomedial-ventrolateral axis for all individual nuclei of the ATN and additionally demonstrate that the anteroventral nucleus exhibits spatially covarying protein products and long-range inputs. Collectively, our study reveals discrete and continuous cell-type organizational principles of the ATN, which will help to guide and interpret experiments on ATN computation and function.
  > — Kapustina et al. 2024, Abstract · [1] <!-- quote_key: 268122794_5c2e793b -->
- **Soma location:** neuroanatomical review of the anterior thalamus · [3]
  > It is separated from the rest of the thalamus by the Y-shaped anterior internal medullary lamina (Jones, 2007). Classically it can be subdivided into three subnuclei, the anteromedial (AM), anterodorsal (AD) and anteroventral (AV) nuclei (Jones, 2007;Mai and Paxinos, 2011). Adjacent to the anterior thalamic nuclei lies the laterodorsal (LD) nucleus which has been described as being closely related in terms of connectivity (Schmahmann and Pandya, 2006). The key inputs through the Papez circuit to the anterior thalamic nuclei originate from the main hippocampal output region of the subicular regions (including pre and parasubiculum), with lesser contributions from hippocampal cornu ammonis one (CA1) (Child and Benarroch, 2013). These inputs reach the anterior thalamus either directly through the fornix or indirectly via the mamillary body and mammillothalamic tract (Aggleton, 2008).
  > — Weininger et al. 2019, Introduction · [3] <!-- quote_key: 67007873_77302731 -->
- **Soma location:** projection-defined ATN cell types, mouse · [4]
  > The anterior thalamic nuclei (ATN), a Papez circuit component, encompass the anterodorsal (AD), anteroventral (AV), and anteromedial (AM) thalamic nuclei. Structurally, the ATN facilitate communication among the neocortex, hippocampus, amygdala, and hypothalamus. Functionally, they play pivotal roles in learning, memory, spatial navigation, and goal-directed behaviors
  > — Hintiryan et al. 2025 · [4] <!-- quote_key: 279797062_33751aaa -->
- **Soma location:** epigenomic profiling of retrogradely labelled thalamic projection neurons; retrosplenial-projecting clusters annotated as AV and AD · [5]
- **Soma location:** THALMANAC spatial transcriptomic resource (WMBv1 MERFISH), mouse · [6]
  > The thalamus connects the sensory organs and major subcortical brain regions with the neocortex. The thalamus has long been divided into multiple discrete nuclei, based on cytoarchitecture, histochemical stains, and mesoscale connectivity. However, thalamic nuclei do not completely describe thalamic organization. For example, some boundaries between thalamic nuclei are disputed, whereas other nuclei are known to contain subdomains with distinct connectivity and function. Moreover, the correspondence between cellular gene expression and other properties of thalamic projection neurons remains to be established. Spatial analysis of single cell gene expression provides a basis for reevaluating thalamic organization. We present the THALMANAC, (THALamusMERFISH ANalysis and ACcess) a Findable, Accessible, Interoperable, Reusable and Reproducible (FAIRR) resource for exploring and analyzing single-cell transcriptomic variation in the thalamus. The THALMANAC provides streamlined access to thalamic gene expression data registered to the common coordinate framework and tools for quantitative analysis and visualization of these data, all encapsulated in a reproducible, cloud computing platform. Using this resource, we find that gene expression generally supports the parcellation of thalamus into distinct nuclei. Some nuclei, such as the anteromedial nucleus, are additionally composed of discrete subdomains, while other nuclei share patterns of gene expression or are arrayed on a spatial gradient of gene expression. The THALMANAC establishes spatial transcriptomic data as a foundation for delineating thalamic organization. Graphical Abstract
  > — Turner et al. 2025 · [6] <!-- quote_key: 282311854_6f08b319 -->
- **NT type:** projection-defined ATN cell types, mouse · [4]
  > . all 13 projection-defined ATN cell types are glutamatergic neurons, distinct in local morphology and topological organization
  > — Hintiryan et al. 2025 · [4] <!-- quote_key: 279797062_9833fcee -->
- **NT type / Slc17a6:** review of thalamocortical neuron diversity · [7]
  > Certain glutamatergic neurons can also express GABAergic markers such as Slc32a1, Gad1 and Gad2 in the LGN, the mediodorsal thalamic and anterior nuclei (Perrenoud et al., 2012; Jager et al., 2016; Phillips et al., 2018). In the mediodorsal thalamic and anterior nuclei, TC neurons are positive for the excitatory neurotransmitter transporter 2 (vGluT2) and often express low levels of GABAergic markers such as Gad1 and Gad2, but very low levels of the GABA-synthetic enzymes and no GABA transporter proteins. Together, these data strongly suggest that these neurons are indeed glutamatergic and establish excitatory synapses, but may have evolved to express genes involved in GABA metabolism for other physiological purposes, perhaps to modulate the excitability or synaptic transmission properties of glutamatergic TC neurons (Jager et al., 2016; Phillips et al., 2018)
  > — Clascá et al. 2012 · [7] <!-- quote_key: 23594973_a7fbdba3 -->
- **NT type / lineage:** embryonic single-cell RNA-seq of thalamic progenitor trajectories, mouse · [2]
  > Our study provides a comprehensive transcriptome-wide analysis of thalamic progenitors and their trajectories into thalamic nuclei during embryonic stages of brain development. We demonstrate that molecular signatures of thalamic neuronal subtypes can be readily distinguished as early as E12.5, prior to their aggregation into histologically distinct thalamic nuclei. 26 These data lend support to the outside-in model of thalamic neurogenesis, whereby early-born neurons contribute to lateral thalamic nuclei and later- born neurons contribute to medial thalamic nuclei. 36,58 Our work further extends this model with molecular insights into the mechanisms by which diverse thalamic nuclei acquire their identities. By following single-cell trajectories over developmental time, our data are consistent with a model in which thalamic nuclei arise from three distinct cellular lineages. In this model, Shh- responsive cTh.Pro1 progenitors give rise to glutamatergic neurons (cTh.N1) within sensory (DLG, VPM/VPL, vMG), motor (VA/VL, VM), and anterior (AD, AV, AM) nuclei that occupy predominantly ventrolateral regions of the thalamus. Shh-responsive rTh.Pro progenitors give rise to GABAergic neurons (rTh.N) in VLG and IGL thalamic nuclei, in agreement with previous findings. 12,13 In contrast, Shh-independent cTh.Pro2 progenitors give rise to neurons (cTh.N2) within nuclei (e.g., PV, MD, CM) that form at more dorsomedial positions of the thalamus. The bifurcation of transcriptomic trajectories according to thalamic progenitor identity is in general agreement with results from in vivo clonal analyses. 36,59 These studies revealed that individual thalamic progenitors give rise to many neurons that populate multiple thalamic nuclei. They also demonstrated that the clonal relationship between thalamic nuclei is determined primarily by the rostro-caudal and dorsoventral positions of thalamic progenitors.
  > — Govek et al. 2022 · [2] <!-- quote_key: 254404676_a0c5ad08 -->
- **Sox2:** embryonic single-cell RNA-seq, mouse · [2]
  > The expression of Sox2 was ubiquitous in the progenitors and was preserved throughout the cTh.N1 population, including in the differentiated ventroposterior medial (VPM), AD/AV, AM, and VA/VL/VM nuclei (Figures 3A and S5A)
  > — Govek et al. 2022 · [2] <!-- quote_key: 254404676_945613ab -->
- **Cadm1:** embryonic single-cell RNA-seq, mouse · [2]
  > .Our analysis also revealed a separation of the cTh.N1 differentiation trajectory into Cadm1 + and Cadm1 − subpopulations (Figure 3A). The expression of Cadm1 was initiated in a subset of early cTh.N1 post-mitotic cells and preserved in the thalamic nuclei that derive from this population, including the AD/AV, AM, VA/VL, and VM nuclei (Figures 3A and S5A)
  > — Govek et al. 2022 · [2] <!-- quote_key: 254404676_f2ac5044 -->

</details>

### Cell Ontology mapping

Cell Ontology mapping: thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] (BROAD).

---

## Results

Annotation transfer of single cells hand-picked from microdissected ATN of wild-type mice (Kapustina et al. 2024 [1]), together with MERFISH soma registration, places the ATN excitatory population in the thalamic glutamatergic class (F1=0.98) and divides it between nucleus-level supertypes: most cells go to 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] (F1=0.68) and the next largest share to 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662] (F1=0.38), whose somata sit mainly in the anteroventral and anteromedial nuclei respectively (see figure and soma heat-maps). No single WMBv1 type covers the ATN, so each supertype is a narrower part of the classical population; in the AT figure, the anterodorsal supertype, 0641 AD Serpinb7 Glut_1, receives only a small share of the source cells, and it is not yet a candidate in this graph.

![Filtered AT figure for Anterior thalamic nuclei (ATN) excitatory projection neuron](figures/f1_for_anterior_thalamic_nucleus_excitatory_neuron.png)

*F1 across taxonomy levels for the single Kapustina et al. 2024 source group, "ATN": every cell was picked from microdissected anterior thalamus, so the label spans the AD, AV and AM nuclei together. Each panel row is a source-cell group; nodes are coloured by F1 with **Purity** (Pur) and **Coverage** (Cov) shown inline. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. With a single source group, Purity is 1.0 at every target and only Coverage discriminates, so below class level F1 measures each supertype's share of a mixed population, not the purity of a match. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. The header count is cells assigned at cluster level; targets below 5% of cells are hidden. The renderer draws 0641 AD Serpinb7 Glut_1 under subclass 151 because its own subclass (147 AD Serpinb7 Glut, per the AT metrics sidecar) falls below the 5% display cutoff; it is not a member of subclass 151.*

Below class level the three-way split is the expected result for a dissection that spans three nuclei with one transcriptomic type each [1], not a failure to map. The source dataset was mapped from UMI counts (`raw`); its main caveats are that the AD nucleus is under-represented (few cells reach 0641 AD Serpinb7 Glut_1) and that a minority of cells map to neighbouring nuclei that were probably caught at the dissection edge (mediodorsal/interanterodorsal, lateral dorsal, reuniens).

### Differential expression between the candidate supertypes

There is no pooled ATN cell set in the atlas, so differential expression cannot test the parent node as a whole. What it can do is compare the three anterior-nucleus supertypes (0641 AD Serpinb7 Glut_1, 0642 AV Col27a1 Glut_1 and 0662 TH Prkcd Grin2c Glut_9) with each other and with the rest of the thalamic glutamatergic class, and so show where the parent's published markers point. A stored CAP DE panel (pairwise in both directions and each against the other 34 thalamic glutamatergic supertypes, top 200 genes by SCORE and by LOG_FOLD_CHANGE) was read for the three parent markers, and each call was checked against atlas mean expression:

| Gene | Mean expression AD / AV / AM supertype | DE result (ranking) | Reading |
|---|---|---|---|
| Slc17a6 | 9.34 / 9.23 / 9.57 | only rank 186 (0662 vs 0642) and rank 65 (0662 vs rest), by SCORE; in no LOG_FOLD_CHANGE list | High in all three; does not discriminate. Consistent with the parent's glutamatergic identity |
| Sox2 | 1.53 / 5.36 / 5.15 | only rank 194 (0642 vs rest), by SCORE; in no LOG_FOLD_CHANGE list | Present in the AV and AM supertypes but low in the AD supertype (34th of 35 thalamic glutamatergic supertypes by mean). The marker does not hold for the AD part of the ATN |
| Cadm1 | 6.33 / 7.69 / 8.23 | only rank 122 (0662 vs 0641), by SCORE; in no LOG_FOLD_CHANGE list | Broad across thalamic glutamatergic supertypes; does not discriminate |

The parent's markers therefore do not favour any one supertype, which is what a grouping of several nucleus-level types should look like. Absence from a top-200 list is not absence of expression: the expression column, not DE, shows the Sox2 gap in AD. The same panel shows that the two candidate supertypes are distinct atlas types and not one population split arbitrarily: their own atlas marker genes separate them strongly, for example Npsr1 (0642 vs 0662: rank 1 by LOG_FOLD_CHANGE, rank 3 by SCORE; mean 8.67 in 0642 vs 0.54 in 0662) and Calca (0662 vs rest: rank 2 by LOG_FOLD_CHANGE, rank 9 by SCORE; mean 6.17 in 0662 vs 0.96 in 0642). *(note: these are atlas-side genes used here only to show the two supertypes are separate types; no ATN marker is inferred from them.)*

### 0642 AV Col27a1 Glut_1 · 🟡 MODERATE

**Table 1 — Property comparison**

| Property | Classical | Supertype (CS20230722_SUPT_0642) | Best cluster (2615 AV Col27a1 Glut_1, CS20230722_CLUS_2615) | Alignment |
|---|---|---|---|---|
| Soma location | anterior nuclear group [UBERON:0002788] (AD, AV, AM) | 94% in the anterior group of the dorsal thalamus [MBA:239], 6% within 100 µm, 0% beyond; 70% in Anteroventral nucleus of thalamus [MBA:255] (see heat-map) | Anteroventral nucleus of thalamus [MBA:255] main region; region_fraction_100um 1.000 | CONSISTENT |
| NT type | excitatory (glutamatergic) | not asserted at supertype level | Glut | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Slc17a6 expression | defining marker | 9.23 (cohort pct 0.833) | 9.22 | CONSISTENT |
| Sox2 expression | defining marker | 5.36 (cohort pct 0.417) | 4.63 | SUPT: APPROXIMATE; CLUS: CONSISTENT |
| Cadm1 expression | defining marker | 7.69 (cohort pct 0.500) | 7.93 | CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

![Soma distribution for Anterior thalamic nuclei (ATN) excitatory projection neuron target](figures/CS20230722_SUPT_0642_anat_cell_ratio_eae6bcf8.png)

*Soma distribution of CS20230722_SUPT_0642 across the brain anatomy ontology (regions ≥ 2% of the supertype's registered cells; colour = cell fraction). The cells concentrate in the Anteroventral nucleus of thalamus [MBA:255] (70%), consistent with the classical type's reported soma location; the remainder of the anterior-group cells sit in the Lateral dorsal nucleus of thalamus [MBA:155] (18%) and a few in the Anterodorsal nucleus [MBA:64].*

For a classical type that is itself a grouping of three nuclei, a supertype lying almost entirely inside one of them is the expected pattern for a narrower part. The lateral dorsal share is the one real qualification *(note: the Allen anatomy counts the lateral dorsal nucleus within its anterior group, but classically LD is a separate nucleus adjacent to the ATN [3]; these cells are adjacent, not distant, and are weak counter-evidence)*.

*(2 of 2 child clusters show Slc17a6, Sox2 and Cadm1 expressed and AV-centred soma location; neither leads the annotation transfer — 2615 AV Col27a1 Glut_1 [CS20230722_CLUS_2615] F1=0.46 and 2616 AV Col27a1 Glut_1 [CS20230722_CLUS_2616] F1=0.42 — so the supportable mapping is at supertype level.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma registration | Atlas metadata | PARTIAL | region_fraction_100um 1.000; strict 0.956 | atlas-internal |
| Kapustina 2024 ATN cells → WMBv1 (MapMyCells) | Annotation transfer | SUPPORT | F1=0.68 at supertype (439 cells); F1=0.98 at class | [1] |

Annotation transfer of ATN-dissected single cells and soma position both place 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] inside the ATN, as its anteroventral component, at moderate confidence. It takes the largest share of the dissected cells (F1=0.68, about half the source population; see figure), as expected for the largest of the three nuclei, and its somata are 70% in the anteroventral nucleus with none beyond 100 µm of the anterior group (see heat-map). The confidence ceiling is set by the evidence type: the source cells are identified by dissection only, with no per-cell nucleus label, so the transfer confirms membership of the ATN but cannot by itself show that the AV-assigned cells are AV neurons.

**Supporting evidence**
- Annotation transfer from Kapustina et al. 2024 [1]: 439 of the dissected ATN cells map to this supertype with median bootstrap 1.0; at class level 850 cells reach the thalamic glutamatergic class (F1=0.98), confirming the excitatory thalamic identity.
- Soma registration: region_fraction_100um 1.000 and strict region_fraction 0.956 for the queried ATN terms; the soma split gives 94% in the anterior group, 6% within 100 µm, none beyond.
- Slc17a6 and Cadm1 are well expressed (Table 1); Sox2 is expressed at a mid-cohort level.

**Marker evidence provenance**
- **Slc17a6:** the only citation is a review [7], which reports vGluT2 positivity of anterior-nucleus thalamocortical neurons at protein/transporter level. There is no primary transcript-level citation on the node for adult ATN neurons. The atlas confirms high transcript expression in all three anterior-nucleus supertypes (see the DE table), but it does not discriminate the ATN from other thalamic glutamatergic types.
- **Sox2 and Cadm1:** both rest on embryonic single-cell RNA-seq of the cTh.N1 lineage [2], which the source itself reports as shared with VPM, VA/VL and VM nuclei; they mark lineage, not the adult ATN. Adult atlas expression shows Sox2 high in the AV and AM supertypes but low in the AD supertype, so it is not a marker of the whole ATN in adult mouse. A targeted literature check for adult Sox2 in the anterodorsal nucleus would resolve this.
- **Supertype-name circularity:** none (no parent marker appears in the supertype name).

**Concerns**
- The source label is mixed by design (AD + AV + AM plus edge catches), so the supertype-level F1 measures a share, not match quality.
- 18% of registered somata are in the lateral dorsal nucleus (adjacent region — Lateral dorsal nucleus of thalamus [MBA:155]; weak counter-evidence).
- NT type is not asserted at supertype level in the atlas; both child clusters are glutamatergic.

**What would upgrade confidence**
- Annotation transfer from a source labelled by nucleus (Kapustina's per-cell AD/AV/AM cluster labels, not deposited in GEO), so that AV-labelled cells can be scored against this supertype directly (AnnotationTransferEvidence; target F1 ≥ 0.75 at supertype level for an AV source group).
- A primary adult transcript-level citation for Slc17a6 in ATN neurons.

### 0662 TH Prkcd Grin2c Glut_9 · 🟡 MODERATE

**Table 1 — Property comparison**

| Property | Classical | Supertype (CS20230722_SUPT_0662) | Best cluster | Alignment |
|---|---|---|---|---|
| Soma location | anterior nuclear group [UBERON:0002788] (AD, AV, AM) | 88% in the anterior group of the dorsal thalamus [MBA:239], 9% within 100 µm, 3% beyond; 63% in Anteromedial nucleus [MBA:127] (see heat-map) | not assessed | CONSISTENT |
| NT type | excitatory (glutamatergic) | not asserted at supertype level | not assessed | NOT_ASSESSED |
| Slc17a6 expression | defining marker | 9.57 (cohort pct 0.917) | not assessed | CONSISTENT |
| Sox2 expression | defining marker | 5.15 (cohort pct 0.333) | not assessed | APPROXIMATE |
| Cadm1 expression | defining marker | 8.23 (cohort pct 0.667) | not assessed | CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

![Soma distribution for Anterior thalamic nuclei (ATN) excitatory projection neuron target](figures/CS20230722_SUPT_0662_anat_cell_ratio_55a0c470.png)

*Soma distribution of CS20230722_SUPT_0662 across the brain anatomy ontology (regions ≥ 2% of the supertype's registered cells; colour = cell fraction). The cells concentrate in the Anteromedial nucleus [MBA:127] (63%), dorsal part more than ventral, consistent with the classical type's reported soma location; in the heat-map, most of the rest lie in the Interanterodorsal nucleus of the thalamus [MBA:1113] (17%) and the Anteroventral nucleus of thalamus [MBA:255] (7%).*

Again the supertype sits inside one ATN nucleus, as a narrower part should. The interanterodorsal share is the main qualification *(note: the Allen anatomy places IAD in its anterior group, but IAD is a midline cell group lying between the anterodorsal nuclei and is not one of the three classical ATN nuclei; it adjoins AM, so this is weak counter-evidence)*. 3% of cells lie beyond 100 µm; the summary does not say where. The one region outside the anterior group that the heat-map summary lists is the Medial group of the dorsal thalamus [MBA:444], with 5.7% of all cells, including some within 100 µm; in the rendered heat-map most of these are in the Mediodorsal nucleus of thalamus [MBA:362] (4.0%) *(note: the mediodorsal nucleus adjoins AM caudally; adjacent region, weak counter-evidence)*.

*(Child-cluster property comparisons were not assessed for this supertype. In the AT figure, the cells assigned to 0662 spread over two of its three clusters, 2676 and 2674 TH Prkcd Grin2c Glut_9, with no clear lead.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma registration | Atlas metadata | PARTIAL | region_fraction_100um 0.967; strict 0.877 | atlas-internal |
| Kapustina 2024 ATN cells → WMBv1 (MapMyCells) | Annotation transfer | PARTIAL | F1=0.38 at supertype (202 cells); F1=0.98 at class | [1] |

Soma position and annotation transfer of ATN-dissected cells place 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662] inside the ATN as its anteromedial component, at moderate confidence. The supertype's somata are 63% in the anteromedial nucleus and 88% inside the Allen anterior group (see heat-map), and it receives the second-largest share of dissected ATN cells (F1=0.38; see figure). THALMANAC [6] reports that WMBv1 supertypes often define individual thalamic nuclei, naming AM as an example, which fits this supertype's tight AM localisation. Its atlas name does not place it in the ATN: it is one of many supertypes of the broad subclass 151 TH Prkcd Grin2c Glut, so its assignment to AM rests on soma position and on the transfer, not on the name.

**Supporting evidence**
- Annotation transfer from Kapustina et al. 2024 [1]: 202 dissected ATN cells map to this supertype (median bootstrap 0.99); the parent subclass 151 receives 240.
- Soma registration: region_fraction_100um 0.967 and strict region_fraction 0.877; soma split 88% in the anterior group, 9% within 100 µm, 3% beyond.
- Slc17a6 and Cadm1 are well expressed; Sox2 at mid-cohort level (Table 1).

**Marker evidence provenance**
- As for 0642: Slc17a6 rests on a review only [7]; Sox2 and Cadm1 are embryonic lineage markers [2] that the source reports as shared with other cTh.N1-derived nuclei. All three are expressed in this supertype and none discriminates it from the other anterior-nucleus supertypes (see the DE table).
- The atlas lists neither Slc17a6 nor Sox2 among this supertype's metadata markers although both are highly expressed relative to its siblings (sibling percentile 0.964 each; metadata discrepancy EXPRESSED_NOT_LISTED). This is informational: both are broad thalamic genes, not ones the atlas would use to name a supertype.

**Concerns**
- The source label is mixed by design; F1=0.38 reflects AM's share of a three-nucleus dissection, not a weak match.
- 17% of registered somata are in the interanterodorsal nucleus; 3% lie beyond 100 µm, location not resolved by the summary, and the medial group holds 5.7% of all cells (adjacent regions; weak counter-evidence).
- NT type not asserted at supertype level in the atlas.

**What would upgrade confidence**
- Annotation transfer from an AM-labelled source group (Kapustina per-cell labels), target F1 ≥ 0.75 at supertype level.
- Stage B comparisons for the three child clusters of 0662, to show whether the IAD-located somata belong to a separate child cluster.

<details>
<summary>Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] | — | 7531 | 🟡 MODERATE | Largest ATN AT share; 70% somata in AV | Primary (AV component) |
| 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662] | — | 2900 | 🟡 MODERATE | 63% somata in AM; second AT share | Primary (AM component) |
| 2615 AV Col27a1 Glut_1 [CS20230722_CLUS_2615] | 0642 AV Col27a1 Glut_1 | 3666 | 🔴 LOW | AT split evenly with sibling cluster | Supports broader mapping (no lead over sibling) |
| 2616 AV Col27a1 Glut_1 [CS20230722_CLUS_2616] | 0642 AV Col27a1 Glut_1 | 3865 | 🔴 LOW | AT split evenly with sibling cluster | Supports broader mapping (no lead over sibling) |
| 5237 Astroependymal NN_1 [CS20230722_CLUS_5237] | Astroependymal NN_1 | 329 | 🔴 REFUTED | Non-neuronal; Slc17a6 near absent | Eliminated (non-neuronal) |
| 5238 Astroependymal NN_1 [CS20230722_CLUS_5238] | Astroependymal NN_1 | 57 | 🔴 REFUTED | Non-neuronal; somata periventricular | Eliminated (non-neuronal) |
| 5257 Ependymal NN_1 [CS20230722_CLUS_5257] | Ependymal NN_1 | 402 | 🔴 REFUTED | Ventricle lining; no ATN somata | Eliminated (non-neuronal, ventricular) |
| 1160 Astro-NT NN_2 [CS20230722_SUPT_1160] | — | 139205 | 🔴 REFUTED | Brain-wide astrocytes; 2% near ATN | Eliminated (non-neuronal) |
| 1175 Ependymal NN_1 [CS20230722_SUPT_1175] | — | 2981 | 🔴 REFUTED | Ventricle lining; no ATN somata | Eliminated (non-neuronal, ventricular) |
| 1176 Ependymal NN_2 [CS20230722_SUPT_1176] | — | 278 | 🔴 REFUTED | Ventricle and choroid plexus | Eliminated (non-neuronal, ventricular) |

Ten candidate edges in total; the two primary candidates are narrower parts of the classical type (each one nucleus of the ATN). The anterodorsal supertype, 0641 AD Serpinb7 Glut_1, is not among the candidate edges of this graph.

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The ATN excitatory projection neuron is defined anatomically (`definition_basis`: CLASSICAL_ANATOMICAL) as the glutamatergic projection neurons of the anterodorsal, anteroventral and anteromedial nuclei [1][3][4][5][6]. Glutamatergic identity rests on single-cell transcriptomics [1], developmental lineage [2], projection-type profiling [4] and vGluT2 expression [7]. Defining markers are Slc17a6 [7], Sox2 [2] and Cadm1 [2]; nucleus-specific markers are on the three child nodes.

**Atlas mapping query.**
Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.**
Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Soma heat-maps.** Soma distributions are the share of each supertype's MERFISH-registered cells per Allen brain region (dataset https://doi.org/10.1038/s41586-023-06812-z; 1,722 cells for 0642 and 1,348 for 0662), rendered at a 2% cutoff. The in-region / within-100 µm / beyond-100 µm split is computed against the four anterior-group terms queried in candidate search (MBA:239, MBA:64, MBA:255, MBA:127).

**Differential expression.** Stored run `kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/`: CAP dataset "Whole Mouse Brain Taxonomy, Thalamic excitatory neurons" (https://celltype.info/project/803/dataset/2365; 115,401 cells, the whole thalamic glutamatergic class), labelset `supertype`, cell sets 0641 AD Serpinb7 Glut_1 (720 cells), 0642 AV Col27a1 Glut_1 (7,531) and 0662 TH Prkcd Grin2c Glut_9 (2,900), each compared with the other two and with the other 34 supertypes of the class. `cap degs` (cap-client 0.4.0), top 200 genes per ranking, p ≤ 0.01, seed 42, fetched by SCORE and by LOG_FOLD_CHANGE. All comparisons are on-demand except 0642 vs rest (CAP precomputed); 0641 vs rest and 0662 vs rest fell back to on-demand. Log fold changes are not compared across methods. Every DE call cited here was checked against atlas mean expression (`TaxonomyDB.expression()`).

**Annotation transfer**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE227627 (Kapustina et al. 2024; single label "ATN": all cells hand-picked from microdissected anterior thalamic nuclei of 3 adult wild-type mice; no per-cell nucleus label deposited) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells local (cell_type_mapper, hierarchical, default parameters), UMI counts, normalisation `raw`; 1,216 ATN wells kept, then cells with ≥ 1,000 detected genes |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 1216 (filtered to 912) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_kapustina2024_atn_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_kapustina2024_atn_mmc_wmbv1/manifest.yaml) |
| Script (external) | README.md (86bfcc0, branch base; run 2026-11-17) |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_kapustina2024_atn_mmc_wmbv1/f1_matrix.csv) |
| Caveats | Single-label run: purity is 1.0 by construction and F1 reduces to coverage, so class level is the robust read-out. Below class the label is a mixture of AD, AV and AM plus dissection-edge catches (IAD, LD, PT/PVT/RE border) and a few contaminated wells. AD is under-represented. The ≥ 1,000-gene QC cut is the curators', not the authors'. Hand-picked cells after dissociation; stress genes likely. |

**Atlas data sources.** WMBv1 (CCN20230722) MapMyCells precomputed statistics, precomputed_stats_ABC_revision_230821.h5.

**Anti-hallucination.**
All citations, atlas accessions, ontology CURIEs, and verbatim literature
quotes in this report are validated against the evidencell knowledge base
at write time. Authored-prose evidence narratives are validated against
their source `evidence_items[*].explanation` fields. The pre-write hook
rejects any unresolvable identifier or unattributed blockquote. Specific
mapping limitations and caveats are documented per-candidate in the
Discussion section.

<details>
<summary>Evidence base</summary>

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0642 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal; [1] |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0662 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [1] |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2615 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [1] |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2616 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [1] |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5237 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [1] |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5238 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [1] |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5257 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [1] |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_1160 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [1] |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_1175 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [1] |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_1176 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [1] |

</details>

*Generated by evidencell `d67c096` at
2026-12-02T17:11:00+00:00 from
[kb/graphs/thalamus/anterior_thalamic_nucleus_excitatory_neuron.yaml](../../kb/graphs/thalamus/anterior_thalamic_nucleus_excitatory_neuron.yaml).*

</details>

---

## Discussion

### Best candidate and caveats

**Primary mapping:** Anterior thalamic nuclei (ATN) excitatory projection neuron → 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] at MODERATE confidence, with 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662] as a second, equally supported narrower part (also MODERATE). Key support: annotation transfer of ATN-dissected single cells, and soma position concentrated in the anteroventral and anteromedial nuclei respectively. Key caveats: the source label mixes three nuclei, so supertype-level F1 values are shares rather than match scores; and the third nucleus, AD (0641 AD Serpinb7 Glut_1), is thinly sampled by the source and is not yet a candidate in this graph.

The classical ATN neuron is a grouping of three nucleus-level types, and WMBv1 resolves those nuclei as separate supertypes. The parent therefore maps as a union: each anterior-nucleus supertype is a narrower part of it, and no single atlas node is equivalent to it. The parent's own markers cannot do the separating. Slc17a6 and Cadm1 are broad thalamic glutamatergic genes, and differential expression between the three supertypes ranks none of the three parent markers as a discriminator. Atlas expression adds one correction: Sox2 is low in the AD supertype, so it is not a marker of the whole adult ATN.

The Cell Ontology has no specific term for this population; thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] is the closest ancestor. Nucleus-specific subset of CL thalamic excitatory neuron; no ATN-specific CL term found. Mapping confidence MEDIUM.

### Proposed experiments and follow-ups

1. **Annotation transfer with nucleus-resolved source labels.**
   - *Already done:* MapMyCells transfer of all 912 QC-passing Kapustina ATN cells as one label. It settled class identity (F1=0.98 to the thalamic glutamatergic class) and the nucleus split, but cannot score AD, AV or AM separately because GEO carries no per-cell cluster labels.
   - *What:* obtain Kapustina et al.'s per-cell AD/AV/AM cluster assignments (from the authors), or score the companion re-derived three-group run (`at_run_20261117_kapustina2024_atn_derivedk3_mmc_wmbv1`) against the same atlas.
   - *Target:* F1 ≥ 0.75 at supertype level for each nucleus group on its supertype.
   - *Expected output:* AnnotationTransferEvidence per child node; resolves the AV and AM edges here and the missing AD edge.
2. **Add the AD supertype as a candidate.** Emit a Stage B edge from this node to 0641 AD Serpinb7 Glut_1 so the union mapping covers all three nuclei; the transfer currently assigns only a small share of source cells to it, and an AD-enriched source would be needed to support it beyond soma position.
3. **Child-cluster comparisons for 0662.** Stage B comparisons for the three child clusters of 0662 TH Prkcd Grin2c Glut_9, to test whether the interanterodorsal somata form a separate child cluster that should be excluded from the ATN.
4. **Differential expression of a pooled ATN set.** A pooled cell set (0641 + 0642 + 0662) against the rest of the thalamic glutamatergic class would test the parent directly; the current CAP importer supports only single labels and "rest" (open item). Not fetched here.
5. **Literature.** A primary adult transcript-level citation for Slc17a6 in ATN neurons (current support is a review [7]); and a check of adult Sox2 in the anterodorsal nucleus, where atlas expression is low.

### Open questions

1. Is Sox2 a marker of the whole adult ATN? It is low in the AD supertype (34th of 35 thalamic glutamatergic supertypes by mean expression); the embryonic source [2] reports it throughout the cTh.N1 lineage.
2. Should the node's union mapping include 0641 AD Serpinb7 Glut_1? It is the anterodorsal supertype, but it is absent from this graph's candidates and thinly sampled by the only source dataset.
3. Do the interanterodorsal somata of 0662 (17%) and the lateral dorsal somata of 0642 (18%) represent real extension of these types beyond the classical ATN, or registration at shared borders?
4. The six non-neuronal candidates (astrocyte and ependymal types) passed the glutamatergic candidate filter and some record Slc17a6 near 0.4–0.9 as CONSISTENT. Should candidate search exclude non-neuronal classes for a neuronal classical type?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Kapustina et al. 2024 | [38427564](https://pubmed.ncbi.nlm.nih.gov/38427564/) | soma location; NT type; annotation transfer source |
| [2] | Govek et al. 2022 | [36476860](https://pubmed.ncbi.nlm.nih.gov/36476860/) | soma location; NT type; Sox2, Cadm1 |
| [3] | Weininger et al. 2019 | [30833890](https://pubmed.ncbi.nlm.nih.gov/30833890/) | soma location; LD adjacency |
| [4] | Hintiryan et al. 2025 | [40593635](https://pubmed.ncbi.nlm.nih.gov/40593635/) | soma location; NT type |
| [5] | Zhou et al. 2023 · [doi:10.1101/2023.05.01.538832](https://doi.org/10.1101/2023.05.01.538832) | — | soma location |
| [6] | Turner et al. 2025 · [doi:10.1101/2025.09.30.679413](https://doi.org/10.1101/2025.09.30.679413) | — | soma location; supertype–nucleus correspondence |
| [7] | Clascá et al. 2012 | [22606998](https://pubmed.ncbi.nlm.nih.gov/22606998/) | NT type; Slc17a6 |

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0642 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.65
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] CS20230722_SUPT_0642 is the anteroventral part of the
    classical ATN population: annotation transfer of ATN-dissected cells in
    at_run_20261117_kapustina2024_atn_mmc_wmbv1 gives F1=0.98 to the thalamic
    glutamatergic class and its largest supertype share here (F1=0.68, 439
    cells), and soma registration puts the supertype inside the queried ATN
    terms (region_fraction_100um 1.000, strict 0.956; 70% of registered somata
    in AV). 2 of 3 markers CONSISTENT (Sox2 APPROXIMATE); the parent markers
    are pan-thalamic and do not discriminate. The source label mixes AD, AV
    and AM, so the supertype F1 is a share, which caps confidence.
  reconciliation_note: >
    Paired with edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0662
    (AM component); the parent maps as a union of nucleus-level supertypes.
    The AD component (0641 AD Serpinb7 Glut_1) has no edge in this graph.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: >
        The source label is one mixed ATN dissection, so ATN cells divide
        between several supertypes by design; F1=0.68 measures this
        supertype's share, not the purity of a match.
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        About 18% of registered somata lie in the lateral dorsal nucleus,
        which the Allen anatomy counts in its anterior group but which is
        classically a separate nucleus adjacent to the ATN.
  proposed_experiments:
    - >
      Annotation transfer with nucleus-resolved source labels (Kapustina
      per-cell AD/AV/AM assignments, or the companion re-derived three-group
      annotation-transfer run on the same dataset) to score an
      AV group against this supertype; target F1 above 0.75 at supertype level.
    - >
      Differential expression of a pooled ATN set (the three anterior-nucleus
      supertypes together) against the rest of the thalamic glutamatergic
      class, once the importer supports pooled cell sets, to test the parent
      markers directly.
  unresolved_questions:
    - "Is Sox2 a marker of the whole adult ATN? Atlas mean expression is low in 0641 AD Serpinb7 Glut_1 (1.53; 34th of 35 TH-Glut supertypes) versus 5.36 in 0642 and 5.15 in 0662; DE panel de_run_20261201_wmb_th_atn_supertype_panel ranks it only at SCORE 194 (0642 vs rest). Trawl literature for adult Sox2 in AD."
    - "Emit a Stage B edge from this node to 0641 AD Serpinb7 Glut_1 so the union mapping covers all three ATN nuclei."
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0662 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.55
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] CS20230722_SUPT_0662 is the anteromedial part of the classical
    ATN population: soma registration puts the supertype inside the queried ATN
    terms (region_fraction_100um 0.967, strict 0.877; 63% of registered somata
    in AM), and annotation transfer of ATN-dissected cells in
    at_run_20261117_kapustina2024_atn_mmc_wmbv1 gives its second-largest
    supertype share here (F1=0.38, 202 cells) under the thalamic glutamatergic
    class (F1=0.98). 2 of 3 markers CONSISTENT (Sox2 APPROXIMATE). The atlas
    name does not mark it as AM (one of many supertypes of subclass 151), so
    the call rests on soma position and the transfer.
  reconciliation_note: >
    Paired with edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0642
    (AV component); the parent maps as a union of nucleus-level supertypes.
    DE panel de_run_20261201_wmb_th_atn_supertype_panel separates 0662 from
    0642 strongly on atlas genes, so the two are distinct parts, not one type.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: >
        The source label is one mixed ATN dissection; F1=0.38 measures the
        anteromedial share of that population, not the purity of a match.
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        About 17% of registered somata lie in the interanterodorsal nucleus
        and about 6% in the medial group of the dorsal thalamus (mostly the
        mediodorsal nucleus); about 3% lie beyond 100 um of the anterior group.
        Both regions adjoin AM but neither is a classical ATN nucleus.
  proposed_experiments:
    - >
      Annotation transfer with nucleus-resolved source labels (Kapustina
      per-cell assignments, or the companion re-derived three-group
      annotation-transfer run on the same dataset) to score an AM
      group against this supertype; target F1 above 0.75 at supertype level.
    - >
      Stage B comparisons for the three child clusters of this supertype, to
      test whether the interanterodorsal somata form a separate child cluster.
  unresolved_questions:
    - "Do the interanterodorsal somata (about 17%) of 0662 TH Prkcd Grin2c Glut_9 belong to a separate child cluster that should be excluded from the ATN?"
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2615 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  rationale: >
    [tier:CUT] Child of CS20230722_SUPT_0642 that does not lead its sibling in
    the annotation transfer (F1=0.46, against about 0.42 for the other AV
    cluster); the mapping is supported at supertype level, not at this cluster.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2616 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  rationale: >
    [tier:CUT] Child of CS20230722_SUPT_0642 that does not lead its sibling in
    the annotation transfer (F1=0.42); the ATN-dissected cells split about
    evenly between the two AV clusters, so the mapping is supported at
    supertype level, not at this cluster.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5237 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] Non-neuronal astroependymal cluster; Slc17a6 mean 0.85 against
    about 9 in the ATN supertypes, only a small fraction of somata near the
    ATN, and essentially no ATN-dissected cells transfer to its class.
  unresolved_questions:
    - "Non-neuronal (astrocyte and ependymal) candidates passed the glutamatergic candidate filter for this node, and some record Slc17a6 at 0.4-0.9 as CONSISTENT; should candidate search exclude non-neuronal classes for a neuronal classical type?"
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5238 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] Non-neuronal astroependymal cluster with periventricular somata
    (third ventricle, fibre tracts); Slc17a6 essentially absent and no
    ATN-dissected cells transfer to its class.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5257 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] Ependymal cluster lining the ventricles; location DISCORDANT
    with the ATN, Slc17a6 essentially absent, and no ATN-dissected cells
    transfer to its class.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_1160 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.01
  rationale: >
    [tier:CUT] Brain-wide non-telencephalic astrocyte supertype; location
    DISCORDANT (very few somata in or near the ATN), Slc17a6 essentially
    absent, and no ATN-dissected cells transfer to it in practice.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_1175 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.01
  rationale: >
    [tier:CUT] Ependymal supertype lining the lateral and third ventricles;
    location DISCORDANT with the ATN and Slc17a6 essentially absent.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_1176 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.01
  rationale: >
    [tier:CUT] Ependymal supertype of the lateral ventricle and choroid plexus;
    location DISCORDANT with the ATN and Slc17a6 essentially absent.
```
<!-- verdict-block-end -->
