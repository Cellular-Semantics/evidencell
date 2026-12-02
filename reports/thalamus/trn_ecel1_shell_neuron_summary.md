# TRN Ecel1+ Shell (Edge) GABAergic Neuron — WMBv1 (CCN20230722) Mapping Report
*2026-11-14 · Source: `kb/graphs/thalamus/trn_ecel1_shell_neuron.yaml`*

---

## Introduction

The thalamic reticular nucleus is a thin shell of GABAergic neurons that sits between the thalamus and the cortex and inhibits thalamic relay cells [1]. Its neurons are not uniform: single-cell transcriptomics shows a continuous gradient between two negatively correlated expression programmes, whose extremes are marked by mutually exclusive expression of Spp1 and Ecel1 [2]. This report concerns the Ecel1+ pole. These neurons lie in the bordering shell of the nucleus, burst weakly, and project to higher-order thalamic nuclei, whereas the Spp1+ pole occupies the central core and projects to first-order nuclei [1]. Because the type is one end of a gradient rather than a discrete population, a one-to-many correspondence with atlas clusters is expected.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments.

For this type the location note matters in two ways. First, the defining connectivity of Ecel1+ neurons is their axonal projection to higher-order thalamic nuclei [1]; those targets are invisible to soma registration, so any atlas cells registered in dorsal thalamic nuclei are soma scatter, not evidence of the projection. Second, the Allen Mouse Brain Atlas treats the reticular nucleus of the thalamus [MBA:262] as a single structure with no core and shell parts. Soma registration can therefore place a candidate in the reticular nucleus, but it cannot say whether its cells sit in the shell or the core.

### Classical type

| Property | Value | References |
|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] ("bordering shell of the TRN") | [1], [2] |
| NT | GABAergic | [1], [3] |
| Markers | Ecel1 | [1], [2] |
| Negative markers | Spp1 | [1], [2] |
| Cell Ontology | GABAergic neuron (CL:0000617), BROAD | — |
| Definition basis | CLASSICAL_MULTIMODAL; one pole of a continuous Spp1/Ecel1 gradient, intermediate cells not covered | [1], [2] |

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Soma location (shell of the TRN):** review of the mouse single-cell study, stating that Ecel1+ neurons lie in the bordering shell of the TRN and Spp1+ neurons in the core · mouse · [1]
  > .Our recent single-cell RNA sequencing analysis of the TRN demonstrated two neuronal populations defined by a transcriptomic gradient of over 100 differentially expressed genes. SPP1 and ECEL1 are the two genes most differentially expressed by the two transcriptional poles of this gradient. SPP1-expressing (Spp1+) and ECEL1-expressing (Ecel1+) neurons have distinct anatomical localization, efferent connectivity, electrophysiological profiles, and opposing functions in regulating sleep rhythms. (Li et al., 2020) Specifically, Spp1+ neurons are located in the central core of the TRN, exhibit high bursting activity, project to first-order (FO) thalamic nuclei, and contribute to sleep spindle generation and delta rhythm power during slow-wave sleep. Conversely, Ecel1+ neurons, found in the bordering shell of the TRN, exhibit low bursting activity, project to higher-order (HO) thalamic nuclei, and antagonize sleep spindle duration. In addition to distinct outputs to thalamic nuclei, the TRN also receives abundant inputs from cortical, thalamic, and other subcortical regions.
  > — Hartley et al. 2024, Heterogeneity and characterized subtypes · [1] <!-- quote_key: 274495776_ea6ec372 -->
- **Soma location, markers and negative marker (primary study):** single-cell RNA-seq of mouse TRN integrated with recordings and connectivity; the gradient's extremes express mutually exclusive markers and have core- or shell-like anatomy · mouse · [2]
  > The thalamic reticular nucleus (TRN), the major source of thalamic inhibition, regulates thalamocortical interactions that are critical for sensory processing, attention and cognition1–5. TRN dysfunction has been linked to sensory abnormality, attention deficit and sleep disturbance across multiple neurodevelopmental disorders6–9. However, little is known about the organizational principles that underlie its divergent functions. Here we performed an integrative study linking single-cell molecular and electrophysiological features of the mouse TRN to connectivity and systems-level function. We found that cellular heterogeneity in the TRN is characterized by a transcriptomic gradient of two negatively correlated gene-expression profiles, each containing hundreds of genes. Neurons in the extremes of this transcriptomic gradient express mutually exclusive markers, exhibit core or shell-like anatomical structure and have distinct electrophysiological properties. The two TRN subpopulations make differential connections with the functionally distinct first-order and higher-order thalamic nuclei to form molecularly defined TRN–thalamus subnetworks. Selective perturbation of the two subnetworks in vivo revealed their differential role in regulating sleep. In sum, our study provides a comprehensive atlas of TRN neurons at single-cell resolution and links molecularly defined subnetworks to the functional organization of thalamocortical circuits. A study integrating single-cell RNA-sequencing and electrophysiology data shows that in mouse, the cellular repertoire of the thalamic reticular nucleus is characterized by a transcriptomic gradient defined at its extremes by mutually exclusive expression of Spp1 and Ecel1, providing insights into the organizational principles underlying the divergent functions of this brain region.
  > — Li et al. 2020, Major neuronal classes with soma in the mouse thalamic region · [2] <!-- quote_key: 220696191_0d9ab57d -->
- **NT (GABAergic):** review statement on TRN composition · mouse · [1]
  > The thalamic reticular nucleus (TRN), a thin shell of GABAergic neurons positioned between the thalamus and cortex, receives its excitatory drive from the collateral projections of both thalamocortical and corticothalamic neurons and sends its inhibitory input to the thalamus to modulate thalamic activity
  > — Hartley et al. 2024, Heterogeneity and characterized subtypes · [1] <!-- quote_key: 274495776_8970fb4f -->
- **NT (GABAergic):** review statement on TRN composition · [3]
  > At the cellular level, the TRN is composed of GABAergic inhibitory neurons
  > — Flores et al. 2026, Structure and anatomical location · [3] <!-- quote_key: 285258741_6a1a977c -->

</details>

Cell Ontology mapping: GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] (BROAD).

---

## Results

Annotation transfer of the Ecel1+ cells from the Li et al. 2020 mouse TRN single-nucleus dataset [2], together with Ecel1 expression and soma registration, places the Ecel1+ shell neuron in the subclass 093 RT-ZI Gnb3 Gaba [CS20230722_SUBC_093]: every transferred cell lands in this subclass (F1=0.48, coverage 1.00), 80% of the subclass's registered somata lie in the reticular nucleus of the thalamus [MBA:262], and the subclass is broader than the shell type because it also holds the Spp1+ core cluster and zona incerta clusters (see figure and property comparison tables). Below subclass level the Ecel1+ cells spread over several Ecel1-high, Spp1-low clusters, led by 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] at supertype level and 1601 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1601] at cluster level, as expected for one pole of a continuous gradient; differential expression within supertype 0435 shows that 1601 lies on the Ecel1 side of the core/shell split.

![Filtered AT figure for TRN Ecel1+ shell (edge) GABAergic neuron](figures/f1_for_trn_ecel1_shell_neuron.png)

*F1 across taxonomy levels for the one source group relevant to the TRN Ecel1+ shell neuron: the Li et al. 2020 cells labelled Ecel1+ in the author-deposited annotation (212 of 670 TRN neurons; binarised Ecel1-on/Spp1-off calls along the core–shell gradient) [2]. Each panel row is a source-cell group; nodes are coloured by F1 with **Purity** (Pur) and **Coverage** (Cov) shown inline. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. With multiple source groups in the figure, Purity differentiates them; with a single source group, as here, Purity is the fraction of the target's transferred TRN cells that were Ecel1+ rather than Spp1+, double-negative or double-positive. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. The header's cell count is the number retained at cluster level. In this rendering the 0435 and 0432 supertype boxes overlap; 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] takes the larger share of Ecel1+ cells (Cov=0.58) at low purity (Pur=0.21), because it also contains the Spp1+ core cluster 1604 RT-ZI Gnb3 Gaba_5 (a child of 0435 in the WMBv1 taxonomy and the reference cluster of the stored DE panel run; see Methods).*

The source dataset was published as TPM without counts and was mapped as pre-normalised log2(CPM+1) after gene-length correction, so these F1 values are indicative rather than counts-grade. The Ecel1+ label is a gradient pole, so a low F1 at any single cluster understates a one-to-many correspondence: no Ecel1-high cluster reaches F1 0.5, while the subclass captures all the cells.

### 093 RT-ZI Gnb3 Gaba · 🟡 MODERATE

**Table 1 — Property comparison**

| Property | Classical | Subclass (093) | Best cluster (AT-best, 1601) | Alignment |
|---|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | 80% in reticular nucleus of the thalamus [MBA:262], 12% within 100 µm, 8% beyond 100 µm; see soma figure (fibre tracts: 7.8% of all cells) | reticular nucleus of the thalamus [MBA:262] (60%) | CONSISTENT |
| NT type | GABAergic | GABA | GABA | CONSISTENT |
| Ecel1 expression | defining marker | 6.06 (cohort pct 0.923; all children ≥ detection) | 5.66 | CONSISTENT |
| Spp1 expression | negative marker | 0.41 (cohort pct 0.846) | 1.15 | DISCORDANT (mixture; see below) |
| Sex ratio | not documented | not available | not assessed on this edge | NOT_ASSESSED |

![Soma distribution for TRN Ecel1+ shell neuron target](figures/CS20230722_SUBC_093_anat_cell_ratio_afa2063d.png)

*Soma distribution of CS20230722_SUBC_093 across the brain anatomy ontology (regions holding ≥ 2% of the subclass's registered cells; colour = cell fraction). The cells concentrate in the reticular nucleus of the thalamus (80%), consistent with the classical type's reported soma location; of the remainder, fibre tracts hold the largest share (7.8% of all cells; lateral forebrain bundle 7.3%, internal capsule 4.7%), with a few percent in hypothalamus (3.0%) and pallidum (2.1%). The atlas anatomy has no core/shell subdivision of the reticular nucleus, so this figure cannot separate shell from core cells.*

*(Of the 25 child clusters of 093, all except 1604 RT-ZI Gnb3 Gaba_5 are Ecel1-high and Spp1-low; 1604 is the only Spp1-high, Ecel1-low cluster, and it carries the subclass's Spp1 signal. Best match for Ecel1+ cells: 1601 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1601].)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma registration and metadata | Atlas metadata | PARTIAL | region_fraction_100um 0.923; strict 0.820 | atlas-internal |
| MapMyCells AT, Li 2020 Ecel1+ cells | Annotation transfer | PARTIAL | F1=0.48 at subclass (coverage 1.00, purity 0.32); log2CPM query | [2] |

Annotation transfer of Li 2020 Ecel1+ TRN neurons and soma registration together support 093 RT-ZI Gnb3 Gaba [CS20230722_SUBC_093] as the atlas subclass containing the Ecel1+ shell neuron, at moderate confidence. All 212 Ecel1+ cells transfer to this subclass; its purity of 0.32 reflects the subclass sharing those cells' destination with the Spp1+ core cells and the gradient's intermediate cells from the same dataset, which is the expected behaviour of a subclass that spans the whole nucleus rather than a sign of a wrong match.

**Supporting evidence**
- All Ecel1+ source cells land in 093 at subclass level (coverage 1.00; F1=0.48); the class-level result is the same (class 12 HY GABA in the AT run's class-level metrics, F1=0.48) [2].
- Soma registration: 80% of 8,535 registered cells in the reticular nucleus [MBA:262], with another 12% within 100 µm; Stage A ranked the subclass first of 22 GABAergic reticular-nucleus candidates at its rank (score 5 against next-best 3).
- Ecel1 is high across the subclass (6.06) and present in every child cluster (child coverage 1.00).

**Marker evidence provenance**
- **Ecel1 (defining).** Transcript-level: the marker comes from single-cell RNA-seq of microdissected mouse TRN, where Ecel1 is one of the two genes most differentially expressed between the gradient's poles [1], [2]. The shell location rests on RNA-FISH in the same study, and the higher-order projection bias (86.0% of TRN neurons retrogradely labelled from higher-order nuclei were Ecel1+) on retrograde labelling plus FISH in separate animals, not on the sequenced cells [2]. Specificity to the shell type is good at the extremes of the gradient but, by the study's own account, Ecel1 is graded rather than binary between them.
- **Spp1 (negative).** Same provenance as Ecel1 [1], [2]. Atlas-side, the Spp1 comparison carries a metadata note: Spp1 is highly expressed among the subclass's siblings but is not on the atlas metadata marker lists for 093 (EXPRESSED_NOT_LISTED). That is a gap in the atlas annotation, not a contradiction of the mapping.
- Ecel1 is not on the atlas metadata marker list for 093 either; marker concordance here rests on measured expression, not on the atlas team's curation.

**Concerns**
- Spp1 is DISCORDANT at subclass level (0.41). The subclass contains the Spp1-high core cluster 1604 RT-ZI Gnb3 Gaba_5 (Spp1 7.60, Ecel1 0.88), and the stored differential-expression panel shows Spp1 as the top or second-ranked gene by log fold change for 1604 against each of its four supertype siblings and against the rest of the hypothalamic-neuron partition. The discordance is a mixture effect of averaging one core cluster into the subclass mean.
- The subclass also contains zona incerta neurons (e.g. clusters 1580 and 1581 have most registered somata in the zona incerta [MBA:797]); it is broader than the shell type on two axes, core versus shell and reticular nucleus versus zona incerta.
- 8% of cells lie beyond 100 µm of the reticular nucleus. The soma render's largest row outside the nucleus is fibre tracts, at 7.8% of all cells (lateral forebrain bundle 7.3%, internal capsule 4.7%); that row counts cells both within and beyond 100 µm (adjacent region — fibre tracts; weak counter-evidence). *(note: the reticular nucleus is embedded between the internal capsule and the external medullary lamina, so fibre-tract registration is expected boundary scatter for this nucleus.)*
- The only annotation transfer comes from a TPM-only dataset mapped as log2CPM; F1 values are indicative.

**What would upgrade confidence**
- AnnotationTransferEvidence from a counts-based TRN dataset, ideally one with core/shell spatial labels, reaching F1 of at least 0.5 at supertype level for the Ecel1+ pole.
- Spatial assignment of 093 clusters to core versus shell within the reticular nucleus (MERFISH re-registration against a reference that subdivides the nucleus), which the current atlas anatomy cannot provide.

### 0433 RT-ZI Gnb3 Gaba_3 · 🔴 LOW

**Table 1 — Property comparison**

| Property | Classical | Supertype (0433) | Best cluster (1593) | Alignment |
|---|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | 86% in reticular nucleus of the thalamus [MBA:262], 9% within 100 µm, 5% beyond 100 µm; see soma figure (fibre tracts: 5.2% of all cells) | reticular nucleus of the thalamus [MBA:262]; region_fraction_100um 0.986 | CONSISTENT |
| NT type | GABAergic | not asserted at supertype | GABA | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Ecel1 expression | defining marker | 5.92 (cohort pct 0.818; child coverage 1.00) | 5.21 | CONSISTENT |
| Spp1 expression | negative marker | 0.11 (just above the 0.1 detection floor) | 0.14 | DISCORDANT (marginal) |
| Sex ratio | not documented | not available | not assessed on this edge | NOT_ASSESSED |

![Soma distribution for TRN Ecel1+ shell neuron target](figures/CS20230722_SUPT_0433_anat_cell_ratio_118d49bc.png)

*Soma distribution of CS20230722_SUPT_0433 across the brain anatomy ontology (regions holding ≥ 2% of the supertype's registered cells; colour = cell fraction). The cells concentrate in the reticular nucleus of the thalamus (86%), consistent with the classical type's reported soma location, and essentially none sit in the zona incerta. As with the subclass, the figure cannot say whether these are shell or core reticular cells.*

*(4 of 4 child clusters of 0433 in the WMBv1 taxonomy (1591, 1592, 1593, 1594; expression read through the taxonomy DB) are Ecel1-high (5.2–7.1); 3 of 4 show Spp1 only just above the detection floor (0.12–0.17), and the fourth none. Best match: 1593 RT-ZI Gnb3 Gaba_3 [CS20230722_CLUS_1593].)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma registration and metadata | Atlas metadata | PARTIAL | region_fraction_100um 0.947; strict 0.877 | atlas-internal |
| MapMyCells AT, Li 2020 Ecel1+ cells | Annotation transfer | PARTIAL | F1=0.36 at supertype (coverage 0.24, purity 0.72); log2CPM query | [2] |

0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] is the cleanest supertype-level home for part of the Ecel1+ population, at low confidence: it is the best-scoring supertype for the Ecel1+ cells (F1=0.36), most of what it receives from the TRN dataset is Ecel1+ (purity 0.72), and 86% of its somata register in the reticular nucleus. It holds only about a quarter of the Ecel1+ cells, so it is one narrower part of the shell type rather than its equivalent.

**Supporting evidence**
- Highest supertype-level F1 for the Ecel1+ group, with high purity: the TRN cells that land here are mostly Ecel1+ [2].
- Soma registration places 86% of 1,507 registered cells in the reticular nucleus [MBA:262] and almost none in the zona incerta; its main child 1593 RT-ZI Gnb3 Gaba_3 [CS20230722_CLUS_1593] is 87% in the reticular nucleus.
- Ecel1 is high on the supertype (5.92) and on every child cluster.

**Marker evidence provenance**
- Ecel1 and Spp1: as for the subclass above [1], [2]. The Spp1 values on 0433 and its children (0.11–0.17) sit at the detection floor, more than seven log2 units below the core cluster 1604 (7.60).

**Concerns**
- Spp1 marginally DISCORDANT (0.11). Li 2020 reports that markers are mutually exclusive only at the extremes of the gradient [2], so low Spp1 in a shell-leaning supertype is consistent with gradient intermediates; it could also be ambient signal. This heterogeneity is documented, so it does not by itself argue against the match.
- Coverage is 0.24: the Ecel1+ population also lands in 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] and 0432 RT-ZI Gnb3 Gaba_2 [CS20230722_SUPT_0432], so this supertype captures only part of it.
- 5% of cells lie beyond 100 µm of the reticular nucleus. The soma render's fibre-tract row holds 5.2% of all cells, counting cells both within and beyond 100 µm (adjacent region — fibre tracts; weak counter-evidence).
- Indicative (log2CPM) annotation transfer only.

**What would upgrade confidence**
- Differential expression of 0433 against the Ecel1-high clusters of 0435 (1600–1603: the 0435 children in the WMBv1 taxonomy other than 1604; 1600, 1602 and 1603 appear in the stored DE panel run and the AT figure), both directions, to ask whether the two supertypes differ along the core–shell axis or along an unrelated axis.
- Counts-based annotation transfer reaching F1 of at least 0.5 at supertype level, or spatial evidence that 0433 cells sit in the shell.

### 1601 RT-ZI Gnb3 Gaba_5 · 🔴 LOW

**Table 1 — Property comparison**

| Property | Classical | Supertype (0435) | Cluster 1601 | Alignment |
|---|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | region_fraction_100um 0.948 (supertype) | 60% in reticular nucleus of the thalamus [MBA:262], 27% within 100 µm, 12% beyond 100 µm; see soma figure (fibre tracts 18.5%, ventral posterior complex of the thalamus 6.5% of all cells) | CONSISTENT |
| NT type | GABAergic | not asserted at supertype | GABA | CLUS: CONSISTENT |
| Ecel1 expression | defining marker | 4.42 | 5.66 | CONSISTENT |
| Spp1 expression | negative marker | 1.96 | 1.15 | DISCORDANT |
| Sex ratio | not documented | not available | not assessed on this edge | NOT_ASSESSED |

![Soma distribution for TRN Ecel1+ shell neuron target](figures/CS20230722_CLUS_1601_anat_cell_ratio_a6c1b1e8.png)

*Soma distribution of CS20230722_CLUS_1601 across the brain anatomy ontology (regions holding ≥ 2% of the cluster's registered cells; colour = cell fraction). The cells concentrate in the reticular nucleus of the thalamus (60%), consistent with the classical type's reported soma location; the render's other rows include fibre tracts (18.5% of all cells; external medullary lamina 8.5%, internal capsule 7.8%) and the ventral posterior complex of the thalamus (6.5%), and almost none sit in the zona incerta.* *(note: the ventral posterior complex lies just medial to the reticular nucleus; this is a neuroanatomical judgement, not a measured value.)*

Per-property facts for this cluster rather than a supertype inventory: Ecel1 is high on 1601 (5.66) and low on its sibling 1604 (0.88); Spp1 is 1.15 on 1601 against 7.60 on 1604.

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma registration and metadata | Atlas metadata | PARTIAL | region_fraction_100um 0.877; strict 0.647 | atlas-internal |
| MapMyCells AT, Li 2020 Ecel1+ cells | Annotation transfer | PARTIAL | F1=0.34 at cluster (coverage 0.22, purity 0.78); supertype 0435 F1=0.31; log2CPM query | [2] |

**Differential expression within 0435 RT-ZI Gnb3 Gaba_5** (stored panel run; WMBv1 10x cells, CAP hypothalamic-neurons partition; see Methods)

| Comparison | Gene | log fold change | Rank by LOG_FOLD_CHANGE | Rank by SCORE |
|---|---|---:|---:|---:|
| 1601 vs 1604 | Ecel1 (up in 1601) | 3.77 | 21 | 28 |
| 1600 / 1602 / 1603 vs 1604 | Ecel1 (up in sibling) | 3.82 / 3.37 / 3.61 | 26 / 17 / 31 | 51 / 61 / 38 |
| 1604 vs 1601 | Spp1 (up in 1604) | 4.69 | 2 | 12 |
| 1604 vs 1600 / 1602 / 1603 | Spp1 (up in 1604) | 7.10 / 4.71 / 6.57 | 1 / 2 / 1 | 22 / 9 / 8 |
| 1604 vs rest of partition | Spp1 (up in 1604) | 8.66 | 2 | 97 |

1601 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1601] is the single cluster that receives the most Ecel1+ cells, and differential expression places it on the shell side of supertype 0435, at low confidence. It is the top cluster for the Ecel1+ group (F1=0.34, purity 0.78), and against its sibling 1604, the Spp1+ core cluster, Ecel1 is enriched in 1601 while Spp1 is enriched in 1604. The same holds for every other sibling, so supertype 0435 splits cleanly into four Ecel1-side clusters and one Spp1-side cluster.

**Supporting evidence**
- Top cluster-level transfer target for Ecel1+ cells, with most of its transferred TRN cells Ecel1+ (purity 0.78) [2].
- Differential expression, by log fold change, puts Ecel1 among the top ~30 genes up in 1601 against 1604 and Spp1 second among genes up in 1604 against 1601; the SCORE ranking agrees in direction (Ecel1 rank 28; Spp1 rank 12). Ecel1 does not appear among the genes up in 1604 against the rest of the partition, and atlas expression confirms it is low there (0.88) rather than merely unlisted.
- Soma registration: 60% of 872 registered cells in the reticular nucleus, 27% within 100 µm, and essentially none in the zona incerta.

**Marker evidence provenance**
- Ecel1 and Spp1: as for the subclass above [1], [2]. The differential expression is about atlas clusters only; it shows where the published markers fall within 0435, and adds no marker of its own to the classical type.

**Concerns**
- Spp1 DISCORDANT (1.15). The level is well below 1604 (log fold change 4.69 in 1604's favour) but above the detection floor. Li 2020 documents a graded transition with mutually exclusive markers only at the extremes [2], so 1601 may hold cells that lie towards the middle of the gradient; this is a known feature of the type rather than an unexplained contradiction.
- 12% of cells lie beyond 100 µm of the reticular nucleus. Among the soma render's rows, fibre tracts hold 18.5% of all cells (external medullary lamina 8.5%, internal capsule 7.8%) and the ventral posterior complex 6.5%; these rows count cells both within and beyond 100 µm (adjacent regions; weak counter-evidence). *(note: adjacency of the fibre tracts and the ventral posterior complex to the reticular nucleus is a neuroanatomical judgement, not a measured value.)* *(note: most of the gap between 1601's in-region share (60%) and 0433's (86%) is cells within 100 µm (27%), which reads as boundary scatter; the 12% beyond 100 µm is not accounted for by the soma data alone.)*
- Coverage is 0.22: 1601 is one of several destinations for the Ecel1+ population.
- Indicative (log2CPM) annotation transfer only.

**What would upgrade confidence**
- Differential expression of 1601 against 1593 RT-ZI Gnb3 Gaba_3 [CS20230722_CLUS_1593], both directions, to see whether the two largest Ecel1+ destinations differ along a recognisable axis (e.g. the core–shell gradient genes of Li 2020).
- Spatial evidence placing 1601 cells in the shell of the nucleus.

<details>
<summary>### Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 093 RT-ZI Gnb3 Gaba [CS20230722_SUBC_093] | — (subclass) | 9558 | 🟡 MODERATE | All Ecel1+ cells transfer here; 80% RT | Primary |
| 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] | — | 2195 | 🔴 LOW | Best supertype F1, purity 0.72; 86% RT | Secondary |
| 1601 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1601] | 0435 RT-ZI Gnb3 Gaba_5 | 1007 | 🔴 LOW | Top cluster; Ecel1 side of 0435 by DE | Secondary |
| 1580 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1580] | 0431 RT-ZI Gnb3 Gaba_1 | 297 | ⚪ UNCERTAIN | Somata mainly zona incerta; no transferred cells | Eliminated (zona incerta population) |
| 1581 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1581] | 0431 RT-ZI Gnb3 Gaba_1 | 219 | ⚪ UNCERTAIN | Somata mainly zona incerta; no transferred cells | Eliminated (zona incerta population) |
| 1582 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1582] | 0431 RT-ZI Gnb3 Gaba_1 | 535 | ⚪ UNCERTAIN | 3 Ecel1+ cells transferred | Eliminated (negligible Ecel1+ transfer) |
| 1583 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1583] | 0431 RT-ZI Gnb3 Gaba_1 | 194 | ⚪ UNCERTAIN | 1 Ecel1+ cell transferred | Eliminated (negligible Ecel1+ transfer) |
| 1584 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1584] | 0431 RT-ZI Gnb3 Gaba_1 | 150 | ⚪ UNCERTAIN | Split RT / zona incerta; no transfer | Eliminated (mixed RT–ZI, no transfer) |
| 1593 RT-ZI Gnb3 Gaba_3 [CS20230722_CLUS_1593] | 0433 RT-ZI Gnb3 Gaba_3 | 1330 | 🔴 LOW | Main Ecel1+ child of 0433 | Eliminated (represented by parent 0433) |
| 0431 RT-ZI Gnb3 Gaba_1 [CS20230722_SUPT_0431] | — | 1597 | ⚪ UNCERTAIN | 4% of Ecel1+ cells; ZI-leaning children | Eliminated (few Ecel1+ cells) |
| 0432 RT-ZI Gnb3 Gaba_2 [CS20230722_SUPT_0432] | — | 2036 | 🔴 LOW | 11% of Ecel1+ cells | Eliminated (minor Ecel1+ share) |
| 0434 RT-ZI Gnb3 Gaba_4 [CS20230722_SUPT_0434] | — | 569 | ⚪ UNCERTAIN | 23% of somata in RT | Eliminated (mostly outside RT) |
| 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | — | 3161 | 🔴 LOW | Contains Spp1+ core cluster 1604 | Eliminated (mixes core and shell) |
| 0467 ZI Pax6 Gaba_9 [CS20230722_SUPT_0467] | — | 815 | 🔴 REFUTED | Other subclass; no Ecel1+ cells | Eliminated (zona incerta subclass) |

</details>

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The TRN Ecel1+ shell neuron is defined as the Ecel1-expressing, Spp1-negative pole of the transcriptomic gradient of mouse TRN neurons, with somata in the bordering shell of the thalamic reticular nucleus [UBERON:0001903] [1], [2] and GABAergic transmission [1], [3]. The definition basis is CLASSICAL_MULTIMODAL. Intermediate cells along the gradient are not part of this node.

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`. The subclass candidate (rank 2) was scored the same way, with the reticular nucleus of the thalamus [MBA:262] as the region term and GABAergic NT.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

Soma splits quoted in the property tables and figures come from one MERFISH dataset per node (named in each figure's header). Expression values for sibling clusters not on an edge (1591, 1592, 1594, 1600, 1602–1604) were read through the same accessor from the same stats file.

**Annotation transfer**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE145273 (Li et al. 2020 TRN Pvalb+ neurons; Ecel1+ label, 212 cells, from the SCP344 per-cell Type annotation) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells local (cell_type_mapper, hierarchical, default parameters); query ln(TPM+1) converted to log2(CPM+1) with gene-length correction; F1 scored with `annotation-transfer score` |
| Query normalisation | log2CPM (no counts published; F1 indicative) |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 670 (670 after QC) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/manifest.yaml) |
| Script (external) | [`research/thalamus/annotation_transfer/li2020_trn/README.md`](../../research/thalamus/annotation_transfer/li2020_trn/README.md) |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/f1_matrix.csv) |
| Caveats | Log2CPM query (indicative F1); SCP344 cell names are offset one row against the Type annotation and were re-paired before use; Ecel1+ is a gradient label, so read purity alongside F1; projection identity (higher-order targets) is linked to the Ecel1 marker by retrograde labelling and FISH in separate animals, not measured on the sequenced cells; 093 also contains zona incerta neurons, so the result supports TRN shell → those clusters, not the reverse. |

**Differential expression.** Stored panel run `kb/de_runs/de_run_20261202_wmb_hy_rt_0435_cluster_panel/` (cap-client 0.4.0, `cap degs`), on CAP dataset https://celltype.info/project/803/dataset/2372 (WMBv1 hypothalamic neurons, 10x). Comparisons: cluster 1604 RT-ZI Gnb3 Gaba_5 against each of its supertype siblings 1600–1603 in both directions, and 1604 against every other cell of the partition (classes 12–16; not the whole brain). Each comparison was fetched ranked by SCORE and by LOG_FOLD_CHANGE (top 200, p < 0.01). Ranks quoted in Results name the ranking they come from. A gene absent from a list was checked against atlas mean expression before being read as low. No new DE was fetched for this report.

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

<details>
<summary>Evidence base table</summary>

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_trn_ecel1_shell_neuron_to_CS20230722_SUBC_093 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0433 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1601 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1580 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1581 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1582 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1583 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1584 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1593 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0431 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0432 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0434 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0435 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0467 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |

</details>

*Generated by evidencell `d67c096` at 2026-12-02T17:11:23+00:00 from [kb/graphs/thalamus/trn_ecel1_shell_neuron.yaml](../../kb/graphs/thalamus/trn_ecel1_shell_neuron.yaml).*

</details>

---

## Discussion

### Best candidate and caveats

**Primary mapping:** TRN Ecel1+ shell (edge) GABAergic neuron → 093 RT-ZI Gnb3 Gaba [CS20230722_SUBC_093] at MODERATE confidence. Key support: annotation transfer of all Ecel1+ TRN cells to the subclass, and 80% of the subclass's somata in the reticular nucleus. Key caveats: AMBIGUOUS_MAPPING (Spp1 enters the subclass mean through the single core cluster 1604) and DISTRIBUTED_ACROSS_CLUSTERS (the Ecel1+ cells spread over several Ecel1-high clusters, led by 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] and 1601 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1601], with none reaching F1 0.5).

The picture is consistent with the biology. Li 2020 describes the TRN as a gradient whose extremes carry mutually exclusive markers [2]. In WMBv1 the Spp1 extreme condenses into a single small cluster, 1604, while the Ecel1 side is spread across most of the remaining reticular-nucleus clusters of 093. The stored differential expression shows that the split runs through supertype 0435 itself: its four other clusters sit on the Ecel1 side and 1604 on the Spp1 side, so 0435 as a whole is not a target for either pole. The shell type is therefore best described as "093 minus 1604 and minus the zona incerta clusters". The atlas cannot yet test the shell location directly, because the Allen anatomy does not subdivide the reticular nucleus.

The Cell Ontology has no specific term for this population; GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] is the closest ancestor. Confidence LOW. BROAD to the generic GABAergic neuron only. No CL term exists for thalamic reticular nucleus neurons or their subtypes (searched: thalamic reticular nucleus, reticular thalamic, perigeniculate, prethalamus, GABAergic neuron thalamus, Spp1, Ecel1). Potential CL new-term contribution. CL:0000617 definition carries no PMID/DOI refs.

### Proposed experiments and follow-ups

Already done: annotation transfer of the Li 2020 TRN dataset (GEO:GSE145273) to WMBv1, which resolved the subclass-level placement (all Ecel1+ cells in 093) and showed that the Ecel1+ pole spreads over several clusters; and differential expression of 1604 against its 0435 siblings, which resolved that 0435 is split between the poles. What remains is below.

1. **Counts-based annotation transfer.**
   - *What:* MapMyCells transfer of a counts-based mouse TRN dataset (ideally with spatial core/shell labels) to WMBv1.
   - *Target:* F1 of at least 0.5 at supertype level for the Ecel1+ pole, or a stable, reproducible set of destination clusters.
   - *Expected output:* AnnotationTransferEvidence on the 093, 0433 and 1601 edges.
   - *Resolves:* the indicative status of the current log2CPM run (all edges); open questions 1 and 2.
2. **Spatial core/shell assignment.**
   - *What:* MERFISH re-registration, or multiplexed FISH for Ecel1 and Spp1 alongside the top cluster-discriminating genes, against a reference that subdivides the reticular nucleus into core and shell.
   - *Target:* fraction of 0433, 1593 and 1601 cells in the shell versus core.
   - *Expected output:* soma-location property comparison at core/shell resolution.
   - *Resolves:* open questions 1 and 3.
3. **Further differential expression (not fetched for this report).**
   - *What:* 0433 RT-ZI Gnb3 Gaba_3 against the Ecel1-high clusters of 0435 (1600–1603), and 1601 against 1593, both directions, by SCORE and LOG_FOLD_CHANGE; plus the Ecel1-high reticular clusters against the zona incerta clusters 1580 and 1581.
   - *Target:* whether the Ecel1+ destinations differ along the core–shell gradient genes or along another axis, and which 093 clusters are zona incerta rather than reticular.
   - *Expected output:* stored DE runs cited as MarkerSource comparators on the atlas side.
   - *Resolves:* open questions 2 and 4.

### Open questions

1. Which Ecel1-high, Spp1-low clusters of 093 beyond 1593 belong to the TRN shell rather than the zona incerta? (093 edge)
2. Does Ecel1 gradient substructure within shell neurons explain the scatter of Ecel1+ cells across 093 clusters? (1593 edge; applies to 0433 and 1601)
3. Is the marginal Spp1 detection in 0433 and 1601 shell-neuron heterogeneity along the gradient, or ambient signal from adjacent Spp1-high cells? (0433 edge; same question for 1601)
4. Do 0433 and the Ecel1-high clusters of 0435 differ along the core–shell axis, or along an axis unrelated to the gradient?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Hartley et al. 2024 | [39630580](https://pubmed.ncbi.nlm.nih.gov/39630580/) | soma location (shell), markers, NT type |
| [2] | Li et al. 2020 | [32699411](https://pubmed.ncbi.nlm.nih.gov/32699411/) | soma location, markers, gradient; annotation transfer source dataset |
| [3] | Flores et al. 2026 | [41622438](https://pubmed.ncbi.nlm.nih.gov/41622438/) | neurotransmitter type |

---

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUBC_093 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.6
  relationship: skos:broadMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Every Ecel1+ source cell transfers to CS20230722_SUBC_093
    (coverage 1.0, F1=0.48 in at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1;
    log2CPM query, indicative), 80% of its registered somata sit in the
    reticular nucleus of the thalamus, and Ecel1 is high (6.06) on every child
    cluster. The subclass is broader than the shell type: it also holds the
    Spp1-high core cluster 1604 and zona incerta clusters, which explains the
    purity of 0.32 and the Spp1 DISCORDANT value (0.41) as a mixture effect;
    the stored differential-expression panel ranks Spp1 first or second by log
    fold change for 1604 against each sibling.
  reconciliation_note: >
    Primary placement for the Ecel1+ pole. Below subclass the population is
    one-to-many (best supertype CS20230722_SUPT_0433, best cluster
    CS20230722_CLUS_1601, both LOW); see those edges. Cardinality 1:n is used
    for the one shell type spanning many 093 clusters.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Spp1 negative marker is DISCORDANT at subclass level (0.41) because the
        subclass contains the Spp1-high, Ecel1-low core cluster 1604 (Spp1 7.60,
        Ecel1 0.88); a mixture effect, confirmed by differential expression of
        1604 against its supertype siblings.
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: >
        Ecel1+ cells spread over several Ecel1-high supertypes and clusters
        (0433, 0435 excluding 1604, 0432); no target below subclass reaches F1
        of 0.5, as expected for one pole of a continuous gradient.
    - caveat_type: SINGLE_DATASET
      description: >
        The only annotation transfer is from GSE145273, a TPM-only dataset
        mapped as log2CPM with gene-length correction; F1 values are indicative,
        not counts-grade.
    - caveat_type: OTHER
      description: >
        The subclass also contains zona incerta neurons, and the Allen anatomy
        treats the reticular nucleus as one structure, so soma registration
        cannot separate shell from core cells.
  proposed_experiments:
    - >
      Annotation transfer of a counts-based mouse TRN dataset, ideally with
      core/shell spatial labels, to WMBv1, aiming for F1 of at least 0.5 at
      supertype level for the Ecel1+ pole.
    - >
      Spatial core/shell assignment of 093 clusters by MERFISH re-registration
      against a reference that subdivides the reticular nucleus.
  unresolved_questions:
    - >
      Which Ecel1-high 093 clusters are zona incerta rather than TRN shell?
      Differential expression of the Ecel1-high reticular clusters against
      clusters 1580 and 1581 (mostly zona incerta somata) would help.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0433 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.35
  relationship: skos:narrowMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] CS20230722_SUPT_0433 is the best supertype for the Ecel1+ cells
    (F1=0.36, purity 0.72, coverage 0.24 in
    at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1; log2CPM query, indicative),
    86% of its registered somata sit in the reticular nucleus with almost none
    in the zona incerta, and Ecel1 is high (5.92). It holds about a quarter of
    the Ecel1+ cells, so it is a narrower part of the shell type. Spp1 at 0.11
    is marginal; Li 2020 reports mutually exclusive markers only at the
    extremes of the gradient, so low Spp1 here is consistent with documented
    gradient heterogeneity.
  reconciliation_note: >
    Narrower part of the shell population whose broader placement is
    CS20230722_SUBC_093 (MODERATE). The other main Ecel1+ destination is
    CS20230722_CLUS_1601 in supertype 0435; the two have not been compared
    directly by differential expression.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Spp1 negative marker marginally DISCORDANT at 0.11, just above the 0.1
        detection floor; 3 of the 4 child clusters show Spp1 at 0.12 to 0.17.
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: >
        Ecel1+ cells also fall on CS20230722_SUPT_0435 (its Ecel1-high clusters)
        and CS20230722_SUPT_0432, so this supertype captures only part of the
        population (coverage 0.24).
    - caveat_type: SINGLE_DATASET
      description: >
        Indicative log2CPM annotation transfer from one TPM-only dataset.
  proposed_experiments:
    - >
      Differential expression of 0433 against the Ecel1-high clusters of 0435
      (1600 to 1603), both directions, by SCORE and LOG_FOLD_CHANGE, to test
      whether the two supertypes differ along the core-shell gradient.
    - >
      Counts-based annotation transfer of the Ecel1+ population to WMBv1,
      aiming for F1 of at least 0.5 at supertype level, and spatial
      confirmation that 0433 cells lie in the TRN shell.
  unresolved_questions:
    - >
      Do 0433 and the Ecel1-high clusters of 0435 differ along the core-shell
      axis, or along an axis unrelated to the Spp1/Ecel1 gradient?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1601 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  relationship: skos:narrowMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:WEAKEST] CS20230722_CLUS_1601 is the top cluster for Ecel1+ cells
    (F1=0.34, purity 0.78, coverage 0.22 in
    at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1; log2CPM query, indicative)
    and Ecel1 is high (5.66). Within CS20230722_SUPT_0435 (F1=0.31, purity
    0.21), differential expression puts Ecel1 on the 1601 side against the
    Spp1-high core cluster 1604 (log fold change 3.77) and Spp1 on the 1604
    side (log fold change 4.69), so 1601 is a shell-side cluster; its residual
    Spp1 (1.15) fits the graded transition Li 2020 describes. 60% of somata in
    the reticular nucleus and 27% within 100 um.
  reconciliation_note: >
    Narrower part of the shell population whose broader placement is
    CS20230722_SUBC_093 (MODERATE). Supertype CS20230722_SUPT_0435 itself is
    not a target: differential expression splits it into four Ecel1-side
    clusters (1600 to 1603) and the Spp1-side core cluster 1604.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Spp1 negative marker DISCORDANT at 1.15, well below the core cluster
        1604 (7.60) but above the detection floor; consistent with gradient
        intermediates rather than core cells.
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: >
        Coverage 0.22: 1601 is one of several destinations for the Ecel1+
        population (also 1593, 1602, 1588, 1603), and the cluster-level F1 is
        below 0.5.
    - caveat_type: SINGLE_DATASET
      description: >
        Indicative log2CPM annotation transfer from one TPM-only dataset.
  proposed_experiments:
    - >
      Differential expression of 1601 against 1593, both directions, by SCORE
      and LOG_FOLD_CHANGE, to see whether the two largest Ecel1+ destinations
      differ along the core-shell gradient genes.
    - >
      Spatial evidence (MERFISH re-registration against a reference with a
      core/shell subdivision) placing 1601 cells in the TRN shell.
  unresolved_questions:
    - >
      Is the Spp1 signal in 1601 (1.15) gradient-intermediate shell cells or
      ambient signal from adjacent Spp1-high core cells?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0435 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] CS20230722_SUPT_0435 takes the largest share of Ecel1+ cells
    (coverage 0.58) but at purity 0.21 (F1=0.31), because it also contains the
    Spp1-high core cluster 1604; differential expression splits it into
    Ecel1-side and Spp1-side clusters, so the supertype mixes the two poles and
    its shell-side cluster CS20230722_CLUS_1601 carries the mapping instead.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1593 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  rationale: >
    [tier:CUT] CS20230722_CLUS_1593 is the main Ecel1+ child of
    CS20230722_SUPT_0433 (F1=0.31, purity 0.81; 87% of somata in the reticular
    nucleus) and is represented by its parent supertype edge; its marginal
    Spp1 (0.14) matches the parent.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0432 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] CS20230722_SUPT_0432 receives only 11% of the Ecel1+ cells
    (F1=0.19, purity 0.91); it is a minor Ecel1+ destination within the
    subclass placement and does not warrant its own mapping.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0431 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.1
  rationale: >
    [tier:CUT] CS20230722_SUPT_0431 receives 8 Ecel1+ cells (coverage 0.04)
    and several of its child clusters have most somata in the zona incerta;
    too few transferred cells to support a mapping.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0434 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.1
  rationale: >
    [tier:CUT] CS20230722_SUPT_0434 receives 6 Ecel1+ cells (coverage 0.03)
    and only about a quarter of its registered somata lie in the reticular
    nucleus (strict region_fraction 0.240), despite high Ecel1.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1580 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.05
  rationale: >
    [tier:CUT] CS20230722_CLUS_1580 has most registered somata in the zona
    incerta (strict reticular-nucleus region_fraction 0.280) and no Ecel1+
    cells transfer to it at cluster level; Ecel1 expression alone does not
    make it a TRN shell population.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1581 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.05
  rationale: >
    [tier:CUT] CS20230722_CLUS_1581 has more registered somata in the zona
    incerta than in the reticular nucleus and no Ecel1+ cells transfer to it at
    cluster level.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1582 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.1
  rationale: >
    [tier:CUT] CS20230722_CLUS_1582 receives only 3 Ecel1+ cells (coverage
    0.02); the location and markers fit, but the transfer gives no support.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1583 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.1
  rationale: >
    [tier:CUT] CS20230722_CLUS_1583 receives a single Ecel1+ cell; the
    reticular-nucleus location and markers fit, but the transfer gives no
    support.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1584 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.05
  rationale: >
    [tier:CUT] CS20230722_CLUS_1584 is split between reticular nucleus and
    zona incerta (strict region_fraction 0.480) and no Ecel1+ cells transfer
    to it at cluster level.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0467 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] CS20230722_SUPT_0467 belongs to the ZI Pax6 Gaba subclass,
    while every Ecel1+ cell transfers to CS20230722_SUBC_093 (F1=0.48 at
    subclass); only 7% of its registered somata lie in the reticular nucleus
    (strict region_fraction 0.073).
```
<!-- verdict-block-end -->
