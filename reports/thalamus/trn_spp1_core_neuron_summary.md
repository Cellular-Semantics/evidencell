# TRN Spp1+ Core GABAergic Neuron — WMBv1 (CCN20230722) Mapping Report
*2026-11-14 · Source: `kb/graphs/thalamus/trn_spp1_core_neuron.yaml`*

---

## Introduction

The thalamic reticular nucleus (TRN) is a thin shell of GABAergic neurons between thalamus and cortex, and the main source of inhibition onto thalamic relay nuclei [1]. Single-cell sequencing of mouse TRN showed that its neurons lie on a continuous transcriptomic gradient whose two extremes express mutually exclusive markers, Spp1 and Ecel1. The two poles differ in position within the nucleus (core versus shell), firing, and projection target [2]. This report maps the Spp1+ pole to the Whole Mouse Brain taxonomy. Spp1+ neurons sit in the central core of the TRN, fire high bursts, project to first-order thalamic nuclei and contribute to sleep spindles [1]. The mapping question is therefore which WMBv1 type holds the Spp1-high end of a gradient, not which type matches a discrete cell class.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments.

For this type the distinction matters twice. First, its defining connectivity (projection to first-order thalamic nuclei [1]) lies outside the TRN and is invisible to soma registration. Second, the Allen Mouse Brain Atlas treats the reticular nucleus of the thalamus as a single structure, with no core or shell subdivision. Soma data can therefore place a cluster in the TRN but cannot place it in the core rather than the shell.

### Classical type

| Property | Value | References |
|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] ("central core of the TRN") | [1] [2] [3] |
| Neurotransmitter | GABAergic | [1] [3] |
| Defining marker | Spp1 | [1] [2] [3] |
| Negative marker | Ecel1 (marker of the opposite, shell pole) | [1] [2] |
| Definition basis | CLASSICAL_MULTIMODAL (marker, position, firing, projection) | [2] |

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Defining marker (Spp1), negative marker (Ecel1), soma location, firing:** single-cell transcriptomic gradient in mouse TRN, described in a later review by the same group · [1]
  > Our recent single-cell RNA sequencing analysis of the TRN demonstrated two neuronal populations defined by a transcriptomic gradient of over 100 differentially expressed genes. SPP1 and ECEL1 are the two genes most differentially expressed by the two transcriptional poles of this gradient. SPP1-expressing (Spp1+) and ECEL1-expressing (Ecel1+) neurons have distinct anatomical localization, efferent connectivity, electrophysiological profiles, and opposing functions in regulating sleep rhythms. (Li et al., 2020) Specifically, Spp1+ neurons are located in the central core of the TRN, exhibit high bursting activity, project to first-order (FO) thalamic nuclei, and contribute to sleep spindle generation and delta rhythm power during slow-wave sleep. Conversely, Ecel1+ neurons, found in the bordering shell of the TRN, exhibit low bursting activity, project to higher-order (HO) thalamic nuclei, and antagonize sleep spindle duration.
  > — Hartley et al. 2024, Heterogeneity and characterized subtypes · [1] <!-- quote_key: 274495776_ea6ec372 -->
- **Gradient structure, mutually exclusive markers at the extremes, core/shell position:** single-cell RNA-seq plus electrophysiology, connectivity and in vivo perturbation in mouse · [2]
  > We found that cellular heterogeneity in the TRN is characterized by a transcriptomic gradient of two negatively correlated gene-expression profiles, each containing hundreds of genes. Neurons in the extremes of this transcriptomic gradient express mutually exclusive markers, exhibit core or shell-like anatomical structure and have distinct electrophysiological properties. The two TRN subpopulations make differential connections with the functionally distinct first-order and higher-order thalamic nuclei to form molecularly defined TRN–thalamus subnetworks.
  > — Li et al. 2020, Abstract · [2] <!-- quote_key: 220696191_0d9ab57d -->
- **Core position and Spp1 expression (review):** · [3]
  > Core neurons are located mainly in the central region of the TRN and are distinguished by their larger somas and more extensive dendritic trees, allowing for greater integration of synaptic inputs. Additionally, these cells almost exclusively express secreted phosphoprotein 1 gene (Li et al., 2020).
  > — Flores et al. 2026, Structure and anatomical location · [3] <!-- quote_key: 285258741_478ed0bb -->
- **Neurotransmitter (GABAergic):** · [1] [3]
  > The thalamic reticular nucleus (TRN), a thin shell of GABAergic neurons positioned between the thalamus and cortex, receives its excitatory drive from the collateral projections of both thalamocortical and corticothalamic neurons and sends its inhibitory input to the thalamus to modulate thalamic activity
  > — Hartley et al. 2024, Heterogeneity and characterized subtypes · [1] <!-- quote_key: 274495776_8970fb4f -->

  > At the cellular level, the TRN is composed of GABAergic inhibitory neurons
  > — Flores et al. 2026, Structure and anatomical location · [3] <!-- quote_key: 285258741_6a1a977c -->

</details>

**Cell Ontology mapping:** GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] (BROAD).

---

## Results

Annotation transfer of the Li et al. 2020 Spp1+ TRN neurons, together with marker expression, soma position and within-supertype differential expression, maps the Spp1+ core pole to the single cluster 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] (F1=0.86; see figure and property comparison table). That cluster is the Spp1-high, Ecel1-low member of supertype 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435]. The supertype is the broader home of the type, and its other four clusters carry the Ecel1-high profile of the opposite pole. The F1 values come from a query mapped as gene-length-corrected log2(CPM+1) rather than counts, so they are indicative.

![Filtered AT figure for TRN Spp1+ core GABAergic neuron](figures/f1_for_trn_spp1_core_neuron.png)

*F1 across taxonomy levels for the Li et al. 2020 Spp1+ TRN neurons (264 cells; author-deposited per-cell labels, binarised on/off calls of Spp1 and Ecel1 along the core–shell gradient) [2]. Nodes are coloured by F1 with **Purity** (Pur) and **Coverage** (Cov) shown inline. Coverage = fraction of the source group's cells confidently assigned at that level that land on this target; Purity = fraction of this target's cells coming from the source group. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. F1 rises with resolution from subclass to cluster. Purity at the cluster is not 1.0 because cells called double-negative or double-positive for the two markers land there too. That is the expected picture for a pole of a continuous gradient rather than a discrete type.*

The query was published as ln(TPM+1) without counts and was mapped as gene-length-corrected log2(CPM+1). Read these F1 values as indicative, not counts-grade. Projection identity reaches the cluster only indirectly. The first-order projection bias was measured by retrograde labelling with in situ marker detection in separate animals, not on the sequenced cells.

### 1604 RT-ZI Gnb3 Gaba_5 · 🟡 MODERATE

**Table 1 — Property comparison (1604 RT-ZI Gnb3 Gaba_5 and its supertype)**

| Property | Classical | Supertype 0435 | Best cluster 1604 | Alignment |
|---|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | 83% of registered cells in Reticular nucleus of the thalamus [MBA:262], 12% within 100 µm | 89% in Reticular nucleus of the thalamus [MBA:262], 9% within 100 µm (see soma heat-map) | CONSISTENT |
| NT type | GABAergic | not asserted | GABA | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Spp1 expression | defining marker | 1.96 (child coverage 0.80) | 7.60 (cohort percentile 0.994; atlas DEFINING_SCOPED) | CONSISTENT |
| Ecel1 expression | absent (negative marker) | 4.42 | 0.88 (cohort percentile 0.40) | DISCORDANT (both levels) |
| Sex ratio | not documented | not available | not compared | NOT_ASSESSED |

*(1 of 5 child clusters, 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604], shows the Spp1-high, Ecel1-low profile of the core pole; the other four (1600, 1601, 1602, 1603) have Spp1 ≤ 1.15 (0.00 / 1.15 / 0.79 / 0.26) and Ecel1 4.2–6.1 (6.12 / 5.66 / 4.24 / 5.18 log2CPM), the profile of the Ecel1+ shell pole. Best match: CLUS_1604.)*

![Soma distribution for TRN Spp1+ core GABAergic neuron target](figures/CS20230722_CLUS_1604_anat_cell_ratio_9860c21f.png)

*Soma distribution of 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] across the brain anatomy ontology (regions ≥ 2% of cluster cells; colour = cell fraction). The cells concentrate in the reticular nucleus of the thalamus (89%), consistent with the classical type's position. The Allen atlas does not subdivide this nucleus into core and shell, so the figure cannot show where in the TRN the cells sit.*

Of the registered 1604 cells, 89% lie in the reticular nucleus, 9% within 100 µm of it and 2% beyond 100 µm. The summary does not say where the beyond-100 µm cells are. Among the regions in the figure, fibre tracts hold 6.6% of cells (lateral forebrain bundle system 6.5%, internal capsule 3.8%). *(note: these tracts run along the lateral face of the TRN, so cells registered there are likely boundary scatter or registration error.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Li 2020 Spp1+ neurons, MapMyCells | Annotation transfer | SUPPORT | F1=0.86 at cluster (Cov 0.98, Pur 0.76); log2CPM query | [2] |
| Atlas soma registration | Atlas metadata | PARTIAL | region_fraction_100um 0.976; strict 0.904 | atlas-internal |
| Within-supertype differential expression (CAP, WMB hypothalamic neurons) | Differential expression | SUPPORT | Spp1 rank 1–2 by log fold change, 1604 vs each sibling; Ecel1 up in every sibling vs 1604 | atlas-internal |

Annotation transfer from Li et al. 2020 Spp1+ TRN neurons [2], with matching Spp1 and soma data, supports a close match of the core pole to 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] at moderate confidence. Of the Spp1+ cells confidently assigned at cluster level, 98% land on this cluster (240 cells; Coverage 0.98, Purity 0.76, F1=0.86), and almost none land on its four siblings (see figure). On the atlas side, 1604 is the only cluster of the supertype where Spp1 is high (7.60 log2CPM, cohort percentile 0.994) and Ecel1 is low (0.88). It is also the smallest (162 cells in the 10x data), which fits a pole of a gradient that most TRN neurons do not reach.

**Differential expression settles which side of the gradient each sibling falls on.** In the stored panel of pairwise comparisons inside supertype 0435, both classical markers fall on the side the literature predicts in every direction:

- *1604 against each sibling (1600, 1601, 1602, 1603):* Spp1 is the first or second gene by LOG_FOLD_CHANGE in all four comparisons (log fold change 4.7–7.1). By SCORE it ranks 8–22.
- *Each sibling against 1604:* Ecel1 is enriched in all four siblings, ranking 17–31 by LOG_FOLD_CHANGE (log fold change 3.4–3.8) and 28–61 by SCORE.
- *1604 against the rest of the WMB hypothalamic-neuron partition:* Spp1 ranks 2nd by LOG_FOLD_CHANGE (log fold change 8.7) but only 97th by SCORE. This comparison is lineage-level and places Spp1 at the top of the cluster's specific genes rather than its broadly shared ones.

Ecel1 does not appear in any 1604-up list. Measured expression confirms that this means low expression, not missing data: 0.88 log2CPM in 1604 against 4.2–6.1 in the four siblings (WMBv1 precomputed statistics). The gene that splits the supertype in the atlas is the gene that splits the TRN gradient in the source paper. *(note: the 1604-versus-sibling lists are also led by Syt2, Kcnc3, Nefh, Scn4b and Maf, consistent with a fast-spiking, strongly bursting profile. None of these genes has a TRN-core literature quote in this KB, so they describe the atlas cluster only and are not markers of the classical node.)* *(note: Pvalb is high in all five clusters of the supertype, 10.8–11.2 log2CPM, so it does not separate core from shell inside this supertype. It enters only the 1604-versus-rest list, as a lineage gene.)*

**Marker evidence provenance**

- **Spp1 (defining):** transcript-level. It comes from single-cell sequencing of TRN neurons [2], supported by in situ marker detection in the same study and restated in two reviews [1] [3]. The study sampled TRN neurons directly, so the marker was established on the right cells. It is a gradient marker, not a binary one: the source labels are on/off calls along a continuum. Spp1 is the atlas team's DEFINING_SCOPED marker on 1604. *(note: "SPP1" in the Hartley et al. quote and "secreted phosphoprotein 1" in the Flores et al. quote name the same gene as Spp1.)*
- **Ecel1 (negative):** transcript-level, same source. Its negative status means "marker of the opposite pole", not "never expressed". Li et al. 2020 [2] report mutually exclusive expression only at the extremes of the gradient. Residual Ecel1 in 1604 (0.88) is therefore what a cluster that spans the core end of a gradient should show. Whether that signal sits in a minority of cells or is graded across all cells is not resolved.
- **Weak link to projection identity:** the core pole's first-order projection [1] is tied to Spp1 by retrograde labelling plus in situ detection in separate animals, not on sequenced cells. The chain from 1604 to "projects to first-order nuclei" therefore runs through the marker, not through a direct measurement.

**Concerns**

- Ecel1 at 0.88 in 1604 against classical absence (DISCORDANT). The gradient structure reported in [2] predicts this residual signal. It is documented, not unexplained.
- About a quarter of the cells that land on 1604 are double-negative or double-positive for the two markers in the source (Purity 0.76). The cluster takes in some intermediate-gradient cells as well as the Spp1 pole.
- The AT query was log2CPM from TPM, not counts, so the F1 values are indicative.
- Soma: 89% in the reticular nucleus, 9% within 100 µm (boundary scatter — could reflect registration error; weak counter-evidence), 2% beyond 100 µm (location of that fraction not resolved by the summary; a small share, weak counter-evidence at most). Soma data cannot test the core/shell position.

**What would upgrade confidence:**

- Counts-based annotation transfer of an independent TRN single-cell dataset, with F1 ≥ 0.75 at cluster 1604 (AnnotationTransferEvidence).
- In situ co-detection of Spp1 and Ecel1 in TRN sections, together with a 1604-specific probe from the differential-expression lists (for example Syt2 or Maf). This would test whether 1604 cells occupy the core and whether their Ecel1 signal is graded or held by a subset.
- Retrograde labelling from a first-order nucleus combined with transcriptomic profiling of the labelled cells, to tie projection to the cluster directly.

### 0435 RT-ZI Gnb3 Gaba_5 · 🟡 MODERATE

Supertype 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] contains essentially all of the Spp1+ TRN neurons (Coverage 1.00, F1=0.67; see figure) but is broader than the classical type. It holds both ends of the TRN gradient: the Spp1-high cluster 1604 and four Ecel1-high clusters that the source's Ecel1+ shell neurons favour. Half of the cells landing on it come from the other source groups (Purity 0.50). The supertype is therefore the broader home of the core type, with the specific match at cluster 1604 (Table 1 above gives the supertype values alongside the cluster).

![Soma distribution for TRN Spp1+ core GABAergic neuron target, supertype level](figures/CS20230722_SUPT_0435_anat_cell_ratio_fbcbc688.png)

*Soma distribution of 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] (regions ≥ 2% of supertype cells). The cells concentrate in the reticular nucleus of the thalamus (83%). No zona incerta region reaches 2%.*

The parent subclass 093 RT-ZI Gnb3 Gaba spans both the reticular nucleus and the zona incerta. The heat-map places this supertype on the reticular side: 83% in the nucleus, 12% within 100 µm, and no zona incerta region at or above the 2% cut-off. *(note: the zona incerta component of subclass 093 must therefore lie in its other supertypes; the AT run caveats name several Ecel1-high, Pvalb-low 093 clusters that received few or no TRN cells as probable zona incerta.)* 5% of the supertype's cells lie beyond 100 µm; the summary does not say where. Among the regions in the figure, fibre tracts hold 8.3% of cells (internal capsule 4.1%, external medullary lamina 2.7%). *(note: both tracts border the TRN, so cells registered there are likely boundary scatter.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Li 2020 Spp1+ neurons, MapMyCells | Annotation transfer | SUPPORT | F1=0.67 at supertype (Cov 1.00, Pur 0.50); log2CPM query | [2] |
| Atlas soma registration | Atlas metadata | PARTIAL | region_fraction_100um 0.948; strict 0.854 | atlas-internal |

**Supporting evidence**

- Annotation transfer: of the Spp1+ cells confidently assigned at supertype level, nearly all land on this supertype (260 cells; Coverage 1.00). Coverage stays at 1.00 from class to supertype and drops only at cluster level, where the cells concentrate on 1604.
- Spp1 mean 1.96 is high in the survival cohort (percentile 0.974) only because one child, 1604, carries it at a high level (7.60; the other four are 0.00–1.15). The child coverage of 0.80 counts children above a low detection threshold, not children with a core-like Spp1 level. A supertype mean of this kind hides a cluster-level match.
- Soma: concentrated in the reticular nucleus (see heat-map). In this supertype the subclass's zona incerta share does not dilute the TRN signal.

**Concerns**

- Ecel1 mean 4.42 (DISCORDANT): four of the five children are Ecel1-high. This is the shell pole sharing the supertype, not a contradiction of the core identity.
- Purity 0.50 at supertype level: the supertype also receives the source's Ecel1+, double-negative and double-positive cells.
- AT query log2CPM, not counts (indicative F1).

**What would upgrade confidence:** a whole-TRN mapping that assigns each of the five clusters to a position on the core–shell gradient in situ (spatial transcriptomics with Spp1 and Ecel1 probes) would show whether the supertype is exactly the TRN gradient or includes other neurons.

<details>
<summary>### Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] | 0435 RT-ZI Gnb3 Gaba_5 | 162 | 🟡 MODERATE | AT F1=0.86; Spp1 high, Ecel1 low | Primary |
| 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | — | 3161 | 🟡 MODERATE | AT coverage 1.00; holds both gradient poles | Supports broader mapping |
| 1601 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1601] | 0435 RT-ZI Gnb3 Gaba_5 | 1007 | 🔴 REFUTED | Ecel1-high; no Spp1+ cells land | Eliminated (shell-pole Ecel1 profile) |
| 1602 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1602] | 0435 RT-ZI Gnb3 Gaba_5 | 727 | 🔴 REFUTED | Ecel1-high; 1 Spp1+ cell lands | Eliminated (shell-pole Ecel1 profile) |
| 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] | — | 2195 | 🔴 REFUTED | Spp1 near zero, Ecel1 high | Eliminated (shell-pole Ecel1 profile) |
| 1169 Astroependymal NN_1 [CS20230722_SUPT_1169] | — | 654 | 🔴 REFUTED | Non-neuronal; outside the TRN | Eliminated (non-neuronal, not TRN) |
| 1190 VLMC NN_4 [CS20230722_SUPT_1190] | — | 76 | 🔴 REFUTED | Non-neuronal; hypothalamic location | Eliminated (non-neuronal, not TRN) |
| 1197 DC NN_1 [CS20230722_SUPT_1197] | — | 285 | 🔴 REFUTED | Non-neuronal; no Spp1+ source cells | Eliminated (non-neuronal, not TRN) |
| 5212 Astro-NT NN_1 [CS20230722_CLUS_5212] | 1159 Astro-NT NN_1 | 307 | 🔴 REFUTED | Astrocyte; hindbrain location | Eliminated (non-neuronal, not TRN) |
| 5316 DC NN_1 [CS20230722_CLUS_5316] | 1197 DC NN_1 | 30 | 🔴 REFUTED | Non-neuronal; no Spp1+ source cells | Eliminated (non-neuronal, not TRN) |

Ten edges in total. The two retained relationships are a close match to cluster 1604 and a broad match to supertype 0435. The five non-neuronal candidates entered the list on Spp1 expression alone. Spp1 (osteopontin) is also expressed by non-neuronal cells, and none of these candidates received any Spp1+ TRN neurons in annotation transfer.

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The TRN Spp1+ core GABAergic neuron is defined as the Spp1-expressing pole of the TRN core–shell transcriptomic gradient: GABAergic [1] [3], soma in the central core of the thalamic reticular nucleus [UBERON:0001903] [1] [2] [3], Spp1 as defining marker [1] [2] [3] and Ecel1 (the shell-pole marker) as negative marker [1] [2]. Definition basis: CLASSICAL_MULTIMODAL.

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Soma heat-maps.** Soma distributions were drawn with `evidencell.anat_heatmap` (root: brain, cell-ratio metric, cut-off 2%) from the MERFISH dataset with the larger registered cell count (doi:10.1038/s41586-023-06812-z; 3,604 cells for cluster 1604, 5,490 for supertype 0435). In-region, within-100 µm and beyond-100 µm shares are against the reticular nucleus of the thalamus [MBA:262], the region Stage A queried.

**Annotation transfer**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE145273 (Li et al. 2020 TRN subtype labels, Broad Single Cell Portal SCP344: Spp1+ 264, Ecel1+ 212, DN 160, DP 34) [2] |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells local, hierarchical, default parameters; query ln(TPM+1) converted to gene-length-corrected log2(CPM+1); F1 scoring with bootstrap threshold 0.8 |
| Query normalisation | log2CPM (source published without counts) |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 670 (filtered to 670) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/manifest.yaml) |
| Script (external) | [`research/thalamus/annotation_transfer/li2020_trn/README.md`](../../research/thalamus/annotation_transfer/li2020_trn/README.md) |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/f1_matrix.csv) |
| Caveats | Gene-length-corrected log2CPM query, so F1 values are indicative. SCP344 cell names are offset one row from the Type annotation; the shift is applied and checked (99.9% agreement with the paper's binarised calls). Labels are on/off calls along a gradient. Projection identity comes from separate retrograde-labelling experiments. Subclass 093 also contains zona incerta neurons. |

**Differential expression.** A stored panel run, [`kb/de_runs/de_run_20261202_wmb_hy_rt_0435_cluster_panel/`](../../kb/de_runs/de_run_20261202_wmb_hy_rt_0435_cluster_panel/manifest.yaml), compared cluster 1604 with each of the other four clusters of supertype 0435 in both directions, and with the rest of the WMB hypothalamic-neuron partition. It used CAP (celltype.info) dataset 2372, cap-client 0.4.0, on-demand DE, p ≤ 0.01, the top 200 genes per ranking, fetched by both SCORE and LOG_FOLD_CHANGE. CAP has no pooled-sibling comparator, so siblings were compared one by one. The rest comparison covers the hypothalamic-neuron partition only, not the whole brain. Rankings are named wherever a rank is cited. Absence of a gene from a list was checked against WMBv1 precomputed expression before it was read as low expression. DE is used here to locate the classical markers on the atlas types, not as marker evidence for the classical node.

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

<details>
<summary>Evidence base</summary>

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1604 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_0435 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1601 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1602 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_0433 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_5316 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_5212 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1169 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1197 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1190 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal |

</details>

*Generated by evidencell `d67c096` at 2026-12-02T17:11:20+00:00 from [kb/graphs/thalamus/trn_spp1_core_neuron.yaml](../../kb/graphs/thalamus/trn_spp1_core_neuron.yaml).*

</details>

---

## Discussion

### Best candidate and caveats

**Primary mapping:** TRN Spp1+ core GABAergic neuron → 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] at MODERATE confidence, within the broader supertype 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435]. Key support: annotation transfer of the Spp1+ TRN neurons (F1=0.86 at cluster level), and within-supertype differential expression that places Spp1 on 1604 and Ecel1 on all four siblings. Key caveats: residual Ecel1 in 1604, as expected for one pole of a continuous gradient, and an AT query that was normalised TPM rather than counts.

The cluster structure of supertype 0435 reproduces the TRN gradient. One small cluster carries the Spp1 core pole, and four larger clusters carry the Ecel1 shell profile. Neither mapping assumes a discrete core type. The supertype is the broader home of the gradient, and cluster 1604 is the specific home of its Spp1 end. The core/shell position that defines the type in the literature cannot be checked against atlas soma data, because the Allen atlas does not subdivide the reticular nucleus. The atlas supports "in the TRN", and the marker and AT evidence carry "core".

The Cell Ontology has no specific term for this population; GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] is the closest ancestor. Confidence LOW. BROAD to the generic GABAergic neuron only. No CL term exists for thalamic reticular nucleus neurons or their subtypes (searched: thalamic reticular nucleus, reticular thalamic, perigeniculate, prethalamus, GABAergic neuron thalamus, Spp1, Ecel1). Potential CL new-term contribution. CL:0000617 definition carries no PMID/DOI refs.

### Proposed experiments and follow-ups

Annotation transfer has already been run (Li et al. 2020 TRN neurons against WMBv1). It settled the supertype and the cluster, but only on a TPM-derived query. Within-supertype DE has also been run and settled which clusters carry each marker. The remaining experiments:

1. **Counts-based annotation transfer**
   - *What:* MapMyCells on an independent TRN single-cell dataset with raw counts.
   - *Target:* F1 ≥ 0.75 for Spp1-high cells at cluster 1604.
   - *Output:* AnnotationTransferEvidence on the cluster edge.
   - *Resolves:* the indicative-F1 caveat; questions 1–2.
2. **In situ co-detection of Spp1, Ecel1 and a 1604-specific DE gene**
   - *What:* spatial transcriptomics or multiplexed in situ hybridisation across TRN sections, using Spp1, Ecel1, and Syt2 or Maf (genes from the 1604-versus-sibling lists).
   - *Target:* whether 1604-profile cells sit in the TRN core, and whether their Ecel1 signal is graded or held by a subset.
   - *Output:* soma-position and marker evidence at sub-nucleus resolution, which the atlas registration cannot give.
   - *Resolves:* questions 1 and 3; the core/shell blind spot of the heat-maps.
3. **Projection-tagged transcriptomics**
   - *What:* retrograde labelling from a first-order thalamic nucleus, followed by single-cell profiling and mapping of the labelled TRN cells.
   - *Target:* labelled cells land on 1604.
   - *Output:* AnnotationTransferEvidence with projection-defined source cells.
   - *Resolves:* question 2.
4. **Pooled-sibling DE (if CAP adds a pooled comparator)**
   - *What:* 1604 against the union of 1600–1603, by SCORE and LOG_FOLD_CHANGE.
   - *Output:* a single core-versus-shell DE list for the atlas, in place of four pairwise lists.
   - *Resolves:* robustness of the one-by-one sibling comparisons.

### Open questions

1. Is the Ecel1 signal in cluster 1604 carried by a minority of cells or graded across all cells?
2. Do first-order-projecting TRN neurons, defined by projection, land on cluster 1604?
3. Which children of supertype 0435 lie in the TRN core and which in the shell? (The atlas places all five in the TRN rather than the zona incerta, but cannot subdivide it.)
4. Does the PV+ rhythmogenic, first-order-projecting TRN population of other studies correspond to cluster 1604? Pvalb is uniformly high across the supertype, so Pvalb alone cannot decide this.

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Hartley et al. 2024 | [39630580](https://pubmed.ncbi.nlm.nih.gov/39630580/) | soma location, NT, markers, firing, projection |
| [2] | Li et al. 2020 | [32699411](https://pubmed.ncbi.nlm.nih.gov/32699411/) | transcriptomic gradient, markers, core/shell position; annotation-transfer source |
| [3] | Flores et al. 2026 | [41622438](https://pubmed.ncbi.nlm.nih.gov/41622438/) | core position, Spp1, NT |

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1604 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.7
  relationship: skos:closeMatch
  mapping_cardinality: "1:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Spp1+ TRN source cells land on CS20230722_CLUS_1604 at
    F1=0.86 (coverage 0.98, purity 0.76) in at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1,
    rising from F1=0.67 at CS20230722_SUPT_0435; marker_Spp1 CONSISTENT (7.60, cohort
    percentile 0.994) and soma region_fraction_100um 0.976. Within-supertype DE
    (de_run_20261202_wmb_hy_rt_0435_cluster_panel) puts Spp1 at rank 1-2 by
    LOG_FOLD_CHANGE for this cluster against each sibling, and Ecel1 up in every
    sibling against it. Close rather than exact because negative_marker_Ecel1 is
    DISCORDANT (0.88), a residual the source paper's gradient model predicts, and the
    AT query was log2CPM, not counts.
  reconciliation_note: >
    Paired with the supertype edge to 0435 RT-ZI Gnb3 Gaba_5 (broad match, 1:n): the
    supertype holds both gradient poles, this cluster holds the Spp1 core pole.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Ecel1 expression 0.88 versus classical absence (DISCORDANT, cohort percentile
        0.40); read as residual signal at one pole of a continuous gradient, in which
        the source paper reports mutually exclusive markers only at the extremes.
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        AT query was mapped as pre-normalised log2CPM with gene-length correction
        rather than counts; F1=0.86 is indicative, not counts-grade. Purity 0.76: the
        cluster also receives double-negative and double-positive source cells.
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Allen atlas does not subdivide the reticular nucleus into core and shell, so
        soma position supports TRN membership but cannot test core position.
  proposed_experiments:
    - Map TRN neurons by a counts-based method against CS20230722_CLUS_1604 with F1 target at least 0.75, attaching AnnotationTransferEvidence.
    - Quantify Spp1, Ecel1 and a cluster-specific DE gene (Syt2 or Maf) together in TRN sections to test core position and whether Ecel1 in this cluster is graded or held by a subset.
    - Retrograde-label from a first-order thalamic nucleus, profile the labelled TRN cells and map them to WMBv1.
  unresolved_questions:
    - Does the PV+ rhythmogenic first-order-projecting TRN population correspond to this cluster, given that Pvalb is uniformly high across supertype 0435?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_SUPT_0435 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.6
  relationship: skos:broadMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] Spp1+ TRN source cells land almost entirely on CS20230722_SUPT_0435
    (coverage 1.00, F1=0.67, purity 0.50) in at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1;
    soma region_fraction_100um 0.948. The supertype is broader than the core type:
    negative_marker_Ecel1 is DISCORDANT (4.42) because four of its five clusters
    carry the Ecel1-high shell profile, and only the cluster 1604 child carries
    the Spp1-high core profile (marker_Spp1 1.96 at supertype level, child coverage 0.80).
  reconciliation_note: >
    Paired with the cluster edge to 1604 RT-ZI Gnb3 Gaba_5 (close match, 1:1), the
    specific home of the core pole within this supertype.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Ecel1 mean 4.42 versus classical absence (DISCORDANT); the supertype includes
        the Ecel1-high children that the source's shell-pole cells favour.
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        AT query was mapped as pre-normalised log2CPM with gene-length correction
        rather than counts; F1=0.67 is indicative, not counts-grade.
  proposed_experiments:
    - Resolve which children of CS20230722_SUPT_0435 lie in the TRN core and which in the shell using spatial transcriptomics with Spp1 and Ecel1 probes.
  unresolved_questions:
    - Soma heat-map places supertype 0435 in the reticular nucleus (no zona incerta region at or above 2% of cells); which other supertypes of subclass 093 carry its zona incerta component?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1601 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Ecel1-high, Spp1-low shell-pole cluster (negative_marker_Ecel1 DISCORDANT,
    5.66; Spp1 1.15); no Spp1+ source cells reach it at cluster level, and Ecel1 is
    enriched in it against cluster 1604 in the within-supertype DE run.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1602 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Ecel1-high, Spp1-low shell-pole cluster (negative_marker_Ecel1 DISCORDANT,
    4.24; Spp1 0.79); a single Spp1+ source cell lands on it (F1=0.01), and Ecel1 is
    enriched in it against cluster 1604 in the within-supertype DE run.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_SUPT_0433 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Spp1 near zero (0.11) and Ecel1 high (5.92, DISCORDANT); a single Spp1+
    source cell lands on this supertype (F1=0.01).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_CLUS_5316 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Non-neuronal cluster outside the TRN (region_fraction_100um 0.018); no
    Spp1+ TRN source cells transfer to its lineage; Spp1 signal is not neuronal.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_CLUS_5212 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Astrocyte cluster located mainly in pons and medulla (region_fraction_100um
    0.033); no Spp1+ TRN source cells transfer to its lineage.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1169 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Non-neuronal astroependymal supertype (region_fraction_100um 0.027); no
    Spp1+ TRN source cells transfer to its lineage.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1197 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Non-neuronal supertype reaching the TRN only through descendant anatomy
    rows; no Spp1+ TRN source cells transfer to its lineage.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1190 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Non-neuronal VLMC supertype located in hypothalamus and median eminence
    (region_fraction_100um 0.006); no Spp1+ TRN source cells transfer to its lineage.
```
<!-- verdict-block-end -->
