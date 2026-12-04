# TRN Spp1+ core GABAergic neuron — WMBv1 (CCN20230722) Mapping Report
*2026-11-14 · Source: `kb/graphs/thalamus/trn_spp1_core_neuron.yaml`*

---

## Abstract

The Spp1+ core neuron is the GABAergic population at one pole of the transcriptomic gradient that organises the mouse thalamic reticular nucleus: it sits in the central core of the nucleus, expresses Spp1 but not Ecel1, fires in high bursts and projects to first-order thalamic nuclei [1][2]. Annotation transfer of Spp1+ cells from the source single-cell dataset of Li et al. [2], together with Spp1 expression and soma position, supports a close correspondence with the WMBv1 cluster 1604 RT-ZI Gnb3 Gaba_5 at moderate confidence, and places that cluster within the broader supertype 0435 RT-ZI Gnb3 Gaba_5, which also contains Ecel1-high cells of the opposite (shell) pole (Fig. 1). The main caveat is that the source data are normalised expression rather than counts, so the transfer is indicative, and the cluster retains some Ecel1, as expected for a gradient rather than a discrete type. No differential expression comparison has yet been run for any candidate.

| Candidate | Soma location | Markers | Annotation transfer | DE | Other modalities | Confidence |
|---|---|---|---|---|---|---|
| 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] | ✅ in reticular nucleus | ⚠️ Spp1 high; residual Ecel1 | ✅ peaks at this cluster | — none | ✅ firing, projection via Spp1 | 🟡 MODERATE |
| 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | ✅ in reticular nucleus | ⚠️ Ecel1-high children dilute Spp1 | ✅ nearly all cells land here | — none | ⚠️ Spp1 bridge reaches one child | 🟡 MODERATE |

---

## Introduction

The thalamic reticular nucleus is a thin shell of GABAergic neurons between thalamus and cortex that supplies the thalamus with most of its inhibition [1][2]. Li et al. found that its neurons vary along a continuous transcriptomic gradient whose extremes express mutually exclusive markers, Spp1 in the core and Ecel1 in the shell, and that the two poles differ in electrophysiology, thalamic targets and their roles in sleep rhythms [2]. This report maps the Spp1+ (core) pole onto the Whole Mouse Brain taxonomy; because the source population is a gradient pole, an atlas cluster that collects that pole together with some intermediate cells is the expected outcome rather than a clean one-to-one type.

### Classical type

| Property | Value | Evidence quality | References |
|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] (central core) | literature (3 sources) | [1] [2] [3] |
| Neurotransmitter | GABAergic | literature (2 sources) | [1] [3] |
| Spp1 (defining marker) | expressed | TRANSCRIPT · 3 sources (2 transcript, 1 assay not stated) | [1] [2] [3] |
| Ecel1 (negative marker) | absent | TRANSCRIPT · 2 sources | [1] [2] |
| Morphology | larger somata and more extensive dendrites than edge neurons | review; scRNA-seq + anatomy | [2] [3] |
| Electrophysiology | high bursting; projects to first-order thalamic nuclei; drives spindles and delta power in slow-wave sleep | slice electrophysiology + in vivo perturbation; integrated scRNA-seq | [1] [2] |
| Cell Ontology | GABAergic neuron (CL:0000617), broad | — | — |

<details>
<summary>Details — source evidence for classical type properties</summary>

- **Soma location:** central core of the TRN · mouse · [1], [2], [3]. Quotes from [1] and [2] are pending verification against the papers.
  > Specifically, Spp1+ neurons are located in the central core of the TRN, exhibit high bursting activity, project to first-order (FO) thalamic nuclei, and contribute to sleep spindle generation and delta rhythm power during slow-wave sleep.
  > — Hartley et al. 2024, Heterogeneity and characterized subtypes · [1] <!-- quote_key: 274495776_ea6ec372 -->
- **Neurotransmitter:** GABAergic · [1], [3] (both pending verification).
  > The thalamic reticular nucleus (TRN), a thin shell of GABAergic neurons positioned between the thalamus and cortex, receives its excitatory drive from the collateral projections of both thalamocortical and corticothalamic neurons and sends its inhibitory input to the thalamus to modulate thalamic activity
  > — Hartley et al. 2024, Heterogeneity and characterized subtypes · [1] <!-- quote_key: 274495776_8970fb4f -->

  > At the cellular level, the TRN is composed of GABAergic inhibitory neurons
  > — Flores et al. 2026, Structure and anatomical location · [3] <!-- quote_key: 285258741_6a1a977c -->
- **Spp1 (defining):** scRNA-seq · adult mouse TRN · TRANSCRIPT · [2] (pending verification).
  > We found that cellular heterogeneity in the TRN is characterized by a transcriptomic gradient of two negatively correlated gene-expression profiles, each containing hundreds of genes. Neurons in the extremes of this transcriptomic gradient express mutually exclusive markers, exhibit core or shell-like anatomical structure and have distinct electrophysiological properties.
  > — Li et al. 2020, Major neuronal classes with soma in the mouse thalamic region · [2] <!-- quote_key: 220696191_0d9ab57d -->
- **Spp1 (defining):** scRNA-seq (summary of Li et al. 2020) · mouse TRN · TRANSCRIPT · [1] (pending verification).
  > SPP1 and ECEL1 are the two genes most differentially expressed by the two transcriptional poles of this gradient.
  > — Hartley et al. 2024, Heterogeneity and characterized subtypes · [1] <!-- quote_key: 274495776_ea6ec372 -->
- **Spp1 (defining):** review citing Li et al. 2020 · assay not stated · [3] (pending verification).
  > Core neurons are located mainly in the central region of the TRN and are distinguished by their larger somas and more extensive dendritic trees, allowing for greater integration of synaptic inputs. Additionally, these cells almost exclusively express secreted phosphoprotein 1 gene (Li et al., 2020).
  > — Flores et al. 2026, Structure and anatomical location · [3] <!-- quote_key: 285258741_478ed0bb -->
- **Spp1 as the gradient-pole label:** the binarised Spp1/Ecel1 calls that define the annotation-transfer source set · [2] (verified).
  > We divided the gradient into three consecutive segments marked by Spp1 single positive (Spp1+), DP/DN, and Ecel1 single positive (Ecel1+) respectively and found that cells along the gradient can be classified into one of the three segments with high accuracy (Extended Fig. 3c and d)
  > — Li et al. 2020, Results — A shell/core-like distribution · [2] <!-- quote_key: 220696191_9b59d333 -->
- **Ecel1 (negative):** scRNA-seq · adult mouse TRN · TRANSCRIPT · [2]; and the summary in [1] (both pending verification; quotes above: Ecel1 marks the opposite, shell pole).
- **Morphology:** review of core vs edge neurons · [3]; scRNA-seq + anatomy · [2] (both pending verification; quotes above). The review cites three studies for the core/edge distinction, and only Li et al. tie core identity to Spp1.
- **Electrophysiology:** summary of Li et al. 2020 (slice electrophysiology + in vivo perturbation) · [1]; integrated scRNA-seq + slice electrophysiology + in vivo subnetwork perturbation · [2] (both pending verification; quotes above).

</details>

Cell Ontology mapping: GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] (BROAD).

### Available data

| Kind | What the KB holds | References |
|---|---|---|
| Literature | soma location, NT, Spp1 and Ecel1 (5 sources: 4 transcript, 1 assay not stated), morphology, electrophysiology | [1]–[3] |
| Annotation transfer | GEO:GSE145273 / Spp1+ (exact correspondence): run `at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1` | [2] |
| Differential expression | none | — |
| Atlas soma position | MERFISH region fractions for 9 of 10 candidates | — |
| Morphology | ANATOMICAL: larger somata and dendritic trees of core neurons, described by position, not on Spp1-identified cells | [2] [3] |
| Electrophysiology and projection | MARKER_BRIDGE: high bursting and first-order projection, measured on cells identified by Spp1 transcript | [1] [2] |

WMBv1 location data are MERFISH soma positions; projection targets are not in them.

**Gaps:** no differential expression comparison has been stored with any candidate as foreground.

---

## Results

Annotation transfer from Li et al.'s single-cell transcriptomes of Spp1+ reticular neurons [2], with Spp1 expression and soma position in the reticular nucleus, supports a close correspondence with 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604], where the transfer peaks, inside the broader supertype 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] (Fig. 1; marker table). The transfer sharpens with resolution rather than scattering, but the source data are normalised expression rather than counts, and the cluster also collects intermediate cells of the gradient.

### Annotation transfer

![Fig. 1 — Annotation transfer of the Spp1+ TRN pole](figures/f1_for_trn_spp1_core_neuron.png)

*Fig. 1. F1 across taxonomy levels for the Spp1+ source group of Li et al. 2020 (single-cell transcriptomes of mouse TRN, labelled by binarised Spp1/Ecel1 calls) [2]. Each box is the best target at that level; colour is F1, with **Purity** (Pur) and **Coverage** (Cov) shown inline. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. With a single source group shown, only Coverage is about the Spp1+ cells alone; Purity falls where the target also takes DN, DP or Ecel1+ cells of the same dataset. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. Read the F1 values as indicative: the source dataset was deposited as TPM without counts and was mapped as log2CPM after gene-length correction.*

F1 rises from subclass to cluster as purity rises, the signature of a pole that the atlas resolves as one cluster rather than a population spread across several. The Ecel1+ pole of the same dataset does not concentrate in any one cluster but spreads over the Ecel1-high clusters of the same subclass (run record caveats).

### Marker evidence

| Marker | Role | Literature | 1604 RT-ZI Gnb3 Gaba_5 | 0435 RT-ZI Gnb3 Gaba_5 | DE | Reading |
|---|---|---|---|---|---|---|
| Spp1 | defining | transcript (3) [1]–[3] | 7.60 | 1.96 | — | high in cluster; diluted in supertype |
| Ecel1 | negative | transcript (2) [1] [2] | 0.88 | 4.42 | — | low in cluster, not absent; high in supertype |

*Atlas values are mean log2 expression from the WMBv1 precomputed statistics. No differential expression run has been stored for either candidate; DE support is absent, not negative.*

Spp1 is the atlas's own within-subclass discriminator for 1604 (it is listed there as a scoped defining marker), and the run record notes that 1604 is the only cluster of the 093 RT-ZI Gnb3 Gaba subclass combining high Spp1 with low Ecel1. The residual Ecel1 in 1604 is the one marker contradiction. Both Ecel1 sources are transcript-level, but Li et al. describe the two marker sets as mutually exclusive only at the extremes of a continuous gradient [2]; a cluster that also takes intermediate cells (see purity in Fig. 1) should carry low Ecel1, so we read the contradiction as gradient structure rather than evidence against the mapping. In the supertype, Ecel1 is high because its other children belong to the shell pole.

### Other modalities

**Electrophysiology.** Li et al. measured firing on TRN neurons along the transcriptomic gradient and found that the Spp1+ extreme fires in high bursts and contributes to spindle generation and delta power in slow-wave sleep [1][2]. The link to the atlas is the Spp1 marker, which in WMBv1 is specific to 1604 within its subclass (marker table). *(note: how the recorded cells were assigned to the Spp1+ pole is not recorded in the KB; the bridge assumes a transcript-level Spp1 call.)*

**Projection.** Retrograde tracer injections into first-order thalamic nuclei labelled mostly Spp1+ core neurons [2]:

> Strikingly, we found that the majority of TRN neurons retrogradely labeled by injection in FO nuclei were Spp1+ (85.7±3.8%) located in the core region of the TRN.
> — Li et al. 2020, Results — Topographical map of TRN–thalamus projections · [2] <!-- quote_key: 220696191_6604c52c -->

The projection was read with RNA in situ labelling of Spp1 in separate animals, not on the sequenced cells, so it reaches 1604 only through Spp1: retrograde label → Spp1 in situ → Spp1 call in the single-cell data → annotation transfer → 1604. It supports reading 1604 as the first-order-projecting core population, but only indirectly.

### 1604 RT-ZI Gnb3 Gaba_5 · 🟡 MODERATE

**Table 1 — Property comparison** (supertype 0435 and its child 1604)

| Property | Classical | Supertype 0435 RT-ZI Gnb3 Gaba_5 | Best cluster 1604 RT-ZI Gnb3 Gaba_5 | Alignment |
|---|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | share in Reticular nucleus of the thalamus [MBA:262]: Fig. 3; a further 12% within 100 µm, 5% beyond | share in Reticular nucleus of the thalamus [MBA:262]: Fig. 2; a further 9% within 100 µm, 2% beyond | CONSISTENT (both) |
| NT type | GABAergic | not asserted | GABA | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Spp1 expression | defining marker | see marker table | see marker table | CONSISTENT (both) |
| Ecel1 expression | negative marker | see marker table | see marker table | DISCORDANT (both) |
| Sex ratio | not documented | not available | not available | NOT_ASSESSED |

*(Of the three children of the supertype assessed here, one (1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604]) shows the Spp1-high, Ecel1-low profile of the core pole; the other two, 1601 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1601] and 1602 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1602], are Ecel1-high.)*

![Fig. 2 — Soma distribution of 1604 RT-ZI Gnb3 Gaba_5](figures/CS20230722_CLUS_1604_anat_cell_ratio_9860c21f.png)

*Fig. 2. Soma distribution of 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] across the brain anatomy ontology (MERFISH-registered cells, dataset doi:10.1038/s41586-023-06812-z; regions holding ≥ 2% of the cluster's cells; bar length and colour = cell fraction). The cells concentrate in the Reticular nucleus of the thalamus [MBA:262], consistent with the classical type's soma location; the second branch is the adjoining fibre tracts.*

The few cells registered outside the nucleus lie mostly in the lateral forebrain bundle system and internal capsule, which border the reticular nucleus *(note: adjacency is a neuroanatomical judgement, not a measured value)*, so they read as boundary scatter rather than an off-target population.

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas MERFISH soma position | Atlas metadata | PARTIAL | soma in reticular nucleus (Table 1, Fig. 2) | atlas-internal |
| MapMyCells transfer of Li 2020 Spp1+ cells | Annotation transfer | SUPPORT | peak at cluster level (Fig. 1) | — (dataset of [2]) |

1604 RT-ZI Gnb3 Gaba_5 is the atlas counterpart of the Spp1+ core pole at moderate confidence: annotation transfer from Li et al.'s single-cell transcriptomes [2] reaches its highest F1 at this cluster (Fig. 1), Spp1 is high and specific to it within the subclass, and its soma lie in the reticular nucleus (Table 1). The correspondence is close rather than exact. The cluster also collects intermediate cells of the gradient and keeps a little Ecel1, as a gradient pole should, and the transfer was run on normalised expression rather than counts.

**Marker evidence provenance**
- No atlas annotation/expression discrepancy is recorded for this cluster: Spp1, its atlas-listed scoped defining marker, is highly expressed. The supertype name (RT-ZI Gnb3) contains no classical marker, so the marker concordance is not nominal.

**Concerns**
- Ecel1 is present at low level against the classical negative marker (marker table); Li et al. document mutual exclusivity only at the gradient extremes [2], so this is read as expected residual signal.
- The source dataset was deposited as TPM without counts; the transfer used log2CPM with gene-length correction, so its F1 values are indicative rather than counts-grade.
- All annotation-transfer and marker evidence comes from one study [2]; independent replication is absent.
- The first-order projection identity reaches this cluster only through Spp1 (see Other modalities).

**What would upgrade confidence**
- A counts-based single-cell dataset of the TRN mapped to this cluster at cluster-level F1 ≥ 0.75 (AnnotationTransferEvidence).
- Differential expression of 1604 against its sibling clusters, placing Spp1 and Ecel1 on either side (DE run, cited from the markers).
- Retrograde-labelled, sequenced first-order-projecting TRN cells transferred to the atlas (a DIRECT projection bridge).

### 0435 RT-ZI Gnb3 Gaba_5 · 🟡 MODERATE

Supertype 0435 RT-ZI Gnb3 Gaba_5 contains the Spp1+ core pole: almost every Spp1+ source cell transfers to it (Fig. 1), and its soma lie in the reticular nucleus (Table 1 above; Fig. 3), but it is broader than the classical type because it also holds the Ecel1-high children that receive the shell pole. Its property comparisons are in Table 1 above; its supertype-level Ecel1 and diluted Spp1 (marker table) reflect that mixture, not the Spp1+ cells. This is the supertype-level counterpart of the cluster mapping above, recorded so that the core pole has a home in the atlas hierarchy even if cluster-level boundaries change.

![Fig. 3 — Soma distribution of 0435 RT-ZI Gnb3 Gaba_5](figures/CS20230722_SUPT_0435_anat_cell_ratio_57e95ef8.png)

*Fig. 3. Soma distribution of 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435], drawn as in Fig. 2. The supertype is nearly as focal on the Reticular nucleus of the thalamus [MBA:262] as its child 1604, so soma position does not separate the core pole from the Ecel1-high children; it supports the broader mapping, not the choice of child.*


**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas MERFISH soma position | Atlas metadata | PARTIAL | soma in reticular nucleus (Table 1, Fig. 3) | atlas-internal |
| MapMyCells transfer of Li 2020 Spp1+ cells | Annotation transfer | SUPPORT | near-complete coverage at supertype level (Fig. 1) | — (dataset of [2]) |

**Concerns**
- Ecel1 is high at supertype level (marker table) because the supertype includes Ecel1-high, shell-pole children; the supertype mean does not describe the Spp1+ cells.
- The parent subclass is named for both reticular nucleus and zona incerta (RT-ZI), and the run record notes that some Ecel1-high clusters of the subclass received few or no TRN cells and are probably zona incerta; which children of this supertype are reticular is unresolved. *(note: the zona incerta lies ventral to the reticular nucleus, so these would be an adjacent rather than distant population.)*
- The transfer is from normalised expression, not counts (as above).

**What would upgrade confidence**
- Child-by-child soma positions from the atlas MERFISH data, separating reticular from zona incerta children of the supertype.

<details>
<summary>Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] | 0435 RT-ZI Gnb3 Gaba_5 | 162 | 🟡 MODERATE | Transfer peaks here; Spp1 high | Primary |
| 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | — | 3161 | 🟡 MODERATE | Contains nearly all transferred Spp1+ cells | Supports broader mapping |
| 1601 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1601] | 0435 RT-ZI Gnb3 Gaba_5 | 1007 | 🔴 REFUTED | Ecel1-high; no Spp1+ cells transfer | Eliminated (shell-pole, Ecel1-high cluster) |
| 1602 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1602] | 0435 RT-ZI Gnb3 Gaba_5 | 727 | 🔴 REFUTED | Ecel1-high; one Spp1+ cell transfers | Eliminated (shell-pole, Ecel1-high cluster) |
| 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] | — | 2195 | 🔴 REFUTED | Ecel1-high, Spp1 near absent | Eliminated (shell-pole, Spp1 absent) |
| 1169 Astroependymal NN_1 [CS20230722_SUPT_1169] | — | 654 | 🔴 REFUTED | Non-neuronal; soma outside TRN | Eliminated (non-neuronal) |
| 1190 VLMC NN_4 [CS20230722_SUPT_1190] | — | 76 | 🔴 REFUTED | Non-neuronal; soma in hypothalamus | Eliminated (non-neuronal) |
| 1197 DC NN_1 [CS20230722_SUPT_1197] | — | 285 | 🔴 REFUTED | Non-neuronal; reaches TRN only via children | Eliminated (non-neuronal) |
| 5212 Astro-NT NN_1 [CS20230722_CLUS_5212] | 1159 Astro-NT NN_1 | 307 | 🔴 REFUTED | Non-neuronal; soma in pons and medulla | Eliminated (non-neuronal) |
| 5316 DC NN_1 [CS20230722_CLUS_5316] | 1197 DC NN_1 | 30 | 🔴 REFUTED | Non-neuronal; soma outside TRN | Eliminated (non-neuronal) |

Ten candidate mappings were assessed in total; the two retained mappings are a close match to the cluster and a broad match to its supertype.

</details>

---

## Discussion

**Primary mapping:** TRN Spp1+ core GABAergic neuron → 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] at moderate confidence, within 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435]. Key support: annotation transfer from the source single-cell data and Spp1 expression. Key caveats: a single study mapped from normalised expression, and residual Ecel1 expected of a gradient pole.

The Cell Ontology has no specific term for this population; GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] is the closest ancestor. The Cell Ontology mapping carries its own curator note, which grades that CL placement (not the atlas mapping above): "Confidence LOW. BROAD to the generic GABAergic neuron only. No CL term exists for thalamic reticular nucleus neurons or their subtypes (searched: thalamic reticular nucleus, reticular thalamic, perigeniculate, prethalamus, GABAergic neuron thalamus, Spp1, Ecel1). Potential CL new-term contribution. CL:0000617 definition carries no PMID/DOI refs."

The result fits the classical description well. The Spp1+ pole is defined by a binarised call on a continuous gradient [2], so the best one can expect is an atlas cluster that collects that pole together with some intermediate cells, and that is what 1604 does: the transfer sharpens towards it, and Spp1 picks it out from its siblings, while low Ecel1 and the incomplete purity mark the intermediate cells. The opposite pole spreads over several Ecel1-high clusters of the same subclass, so the atlas resolves the core more sharply than the shell. Because the cluster and its supertype both carry the core pole, the supertype mapping is the safer statement if cluster boundaries change in a later atlas release.

### Proposed experiments and follow-ups

1. **Counts-based annotation transfer.** The completed transfer (Li et al. dataset GEO:GSE145273, Spp1+ label) placed the pole on 1604 but from TPM-derived log2CPM. *Target:* a counts-based TRN single-cell dataset mapped with MapMyCells to WMBv1, F1 ≥ 0.75 at cluster level for the Spp1+ pole. *Output:* AnnotationTransferEvidence on the 1604 edge. *Resolves:* the normalisation caveat on both edges.
2. **Differential expression between siblings.** *What:* DE for 1604 against its sibling clusters in 0435, both directions, ranked by score and by log fold change (CAP `cap-degs`), stored as a DE run. *Target:* Spp1 among the top-ranked genes for 1604 and Ecel1 among the top for its siblings. *Output:* DE marker sources on Spp1 and Ecel1. *Resolves:* the gap "no stored DE run has any candidate as foreground".
3. **Per-cell Spp1/Ecel1 co-expression in situ.** *What:* multiplexed in situ hybridization for Spp1 and Ecel1 in the reticular nucleus core. *Target:* the fraction of Spp1+ cells carrying Ecel1. *Output:* literature-grade marker evidence on the node. *Resolves:* open question 1.
4. **Projection-identified transcriptomes.** *What:* retrograde labelling from first-order thalamic nuclei followed by single-cell sequencing of labelled TRN cells and annotation transfer. *Target:* labelled cells landing on 1604 at F1 ≥ 0.75. *Output:* AnnotationTransferEvidence with a DIRECT projection bridge. *Resolves:* open question 2.
5. **Reticular versus zona incerta children.** *What:* child-by-child MERFISH soma positions in 0435. *Output:* soma-location comparisons per child. *Resolves:* open question 3.

### Open questions

1. Is the Ecel1 signal in 1604 RT-ZI Gnb3 Gaba_5 carried by a minority of cells or graded across all cells?
2. Do first-order-projecting TRN neurons, identified by projection, land on 1604 RT-ZI Gnb3 Gaba_5?
3. Which children of 0435 RT-ZI Gnb3 Gaba_5 are thalamic reticular and which are zona incerta?

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The Spp1+ core neuron is defined (definition basis: CLASSICAL_MULTIMODAL) as the GABAergic [1][3] population of the central core of the thalamic reticular nucleus [UBERON:0001903] [1][2][3] that expresses Spp1 [1][2][3] and lacks Ecel1 [1][2], with core-like morphology [2][3] and high-bursting firing and first-order thalamic projections [1][2]. It is one pole of a continuous Spp1/Ecel1 gradient within TRN GABAergic neurons, not a discrete cluster.

**Atlas mapping query.**
Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.**
Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (`precomputed_stats_ABC_revision_230821.h5`; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE145273 (Li et al. 2020 TRN subtype labels from Broad Single Cell Portal SCP344: Spp1+, Ecel1+, DN, DP; 670 cells) [2] |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells local (cell_type_mapper v1.7.5, hierarchical, default parameters), log2CPM query built from the deposited ln(TPM+1) table with gene-length correction; F1 scoring with `annotation-transfer score` |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 670 (filtered to 670) |
| Query normalisation | log2CPM (no counts deposited) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/manifest.yaml) |
| Script (external) | `research/thalamus/annotation_transfer/li2020_trn/README.md` |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/f1_matrix.csv) |
| Caveats | Mapped as log2CPM, not counts; without gene-length correction, assignments agreed cell-for-cell at 98.7% (supertype) and 95.4% (cluster). SCP344 cell names are offset one row against the Type annotation as returned by the API; the shift is applied and asserted in preparation. Ecel1+ spreads over several Ecel1-high clusters of the subclass. DP and DN are scored but not attached to any KB node. Projection identity is indirect (retrograde labelling + RNA-FISH in separate animals). Subclass 093 also contains zona incerta neurons. |

Fig. 1 was rendered with `just gen-at-figure at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1 --source 'Spp1+'`; its caption values come from the sidecar `figures/f1_for_trn_spp1_core_neuron_metrics.json`.

**Soma distribution.** Figs. 2–3 were rendered with `just anat-heatmap {accession} CCN20230722 --root MBA:567 --cutoff 0.02 --figure-dir reports/thalamus/figures` (sidecar: the `.meta.yaml` beside each PNG). The in-region / within-100 µm / beyond-100 µm splits in Table 1 come from `just anat-heatmap {accession} CCN20230722 --root MBA:567 --summary --target MBA:262`, on the same MERFISH dataset as the figures.

**Anti-hallucination.**
All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

*Generated by evidencell `001df29` at 2026-12-03T15:36:22+00:00 from [kb/graphs/thalamus/trn_spp1_core_neuron.yaml](../../kb/graphs/thalamus/trn_spp1_core_neuron.yaml).*

<details>
<summary>Evidence base table</summary>

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1604 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_0435 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1601 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1602 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_0433 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_5316 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_5212 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1169 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1197 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1190 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [2] |

</details>

</details>

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Hartley et al. 2024 | [39630580](https://pubmed.ncbi.nlm.nih.gov/39630580/) | soma location, NT, Spp1, Ecel1, electrophysiology |
| [2] | Li et al. 2020 | [32699411](https://pubmed.ncbi.nlm.nih.gov/32699411/) | soma location, Spp1, Ecel1, morphology, electrophysiology, projection, annotation-transfer source data |
| [3] | Flores et al. 2026 | [41622438](https://pubmed.ncbi.nlm.nih.gov/41622438/) | soma location, NT, Spp1, morphology |
