# TRN Spp1+ Core GABAergic Neuron — WMBv1 (CCN20230722) Mapping Report
*2026-11-14 · Source: `/Users/do12/Documents/GitHub/evidencell_content/evidencell_6/kb/graphs/thalamus/trn_spp1_core_neuron.yaml`*

---

## Introduction

The thalamic reticular nucleus (TRN) is a thin shell of GABAergic neurons that sits between thalamus and cortex and supplies the main inhibition to thalamic relay nuclei. Its neurons are not uniform: they lie along a transcriptomic gradient whose two poles are marked by Spp1 and Ecel1, and the Spp1+ pole occupies the central core of the nucleus. Placing this core pole on an atlas matters because it is the population reported to project to first-order thalamic nuclei and to drive sleep spindles, so a defensible atlas address lets that circuit role be followed into whole-brain datasets [1][2][3].

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments. This matters here because the core pole is defined partly by where its axons go (first-order thalamic nuclei); only the position of its somata in the TRN can be compared with the atlas.

| Property | Value | References |
|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] (central core of the TRN) | [1], [2], [3] |
| NT | GABAergic | [1], [3] |
| Markers | Spp1 | [1], [2], [3] |
| Negative markers | Ecel1 | [1], [2] |
| Cell Ontology | GABAergic neuron (CL:0000617), broad match | — |

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Soma location, markers, negative markers:** review of single-cell RNA-seq heterogeneity of the TRN · mouse · [1]
  > SPP1-expressing (Spp1+) and ECEL1-expressing (Ecel1+) neurons have distinct anatomical localization, efferent connectivity, electrophysiological profiles, and opposing functions in regulating sleep rhythms.
  > — Hartley et al. 2024, Heterogeneity and characterized subtypes · [1] <!-- quote_key: 274495776_ea6ec372 -->
- **Markers, soma location, NT type:** integrative single-cell RNA-seq, electrophysiology and connectivity study of mouse TRN · [2]
  > Neurons in the extremes of this transcriptomic gradient express mutually exclusive markers, exhibit core or shell-like anatomical structure and have distinct electrophysiological properties.
  > — Li et al. 2020, Major neuronal classes with soma in the mouse thalamic region · [2] <!-- quote_key: 220696191_0d9ab57d -->
- **Markers, soma location (review):** [3]
  > Core neurons are located mainly in the central region of the TRN and are distinguished by their larger somas and more extensive dendritic trees, allowing for greater integration of synaptic inputs.
  > — Flores et al. 2026, Structure and anatomical location · [3] <!-- quote_key: 285258741_478ed0bb -->
- **NT type:** GABAergic · [1], [3]
  > At the cellular level, the TRN is composed of GABAergic inhibitory neurons
  > — Flores et al. 2026, Structure and anatomical location · [3] <!-- quote_key: 285258741_6a1a977c -->

</details>

Cell Ontology mapping: GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] (BROAD).

---

## Results

Marker expression alignment, soma-position registration and annotation transfer from the Spp1+ subset of Li et al. 2020 TRN Pvalb+ nuclei (snRNA-seq; labels are binarised Spp1/Ecel1 calls) support mapping the Spp1+ core neurons to the cluster 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] (F1=0.86; see figure and property comparison table), which sits within the supertype 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] (F1=0.67). The supertype also holds clusters that carry Ecel1-high, Spp1-low signal, so the cluster rather than the supertype is the sharper address for the core pole, and the F1 values come from a TPM-derived query mapped as pre-normalised expression and are indicative rather than counts-grade.

![Filtered AT figure for TRN Spp1+ core GABAergic neuron](figures/f1_for_trn_spp1_core_neuron.png)

*F1 across taxonomy levels for the single source group relevant to the TRN Spp1+ core neuron (Spp1+ cells of Li et al. 2020, GSE145273, n=264 labelled nuclei). Each panel row is a source-cell group; nodes show F1, **Purity** (Pur) and **Coverage** (Cov) as three cells, each coloured by its own value. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. With a single source group, Purity does not differentiate sources and Coverage together with Purity locates the best target. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution.*

F1 rises with resolution (class 0.57, subclass 0.57, supertype 0.67, cluster 0.86), the signature of a label that concentrates in one cluster. The query was mapped as log2(CPM+1) derived from ln(TPM+1) with gene-length correction, because the deposit has no counts; read the values as indicative.

### Property alignment

**Table 1 — Property comparison.**

| Property | Classical | Supertype (0435) | Best cluster (1604) | Alignment |
|---|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | Reticular nucleus of the thalamus [MBA:262]: 5205 cells within 100 µm of region (proximity fraction 0.948) | Reticular nucleus of the thalamus [MBA:262]: 3517 cells within 100 µm (proximity fraction 0.976) | CONSISTENT (both) |
| NT type | GABAergic | not asserted | GABA | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Spp1 expression | defining marker | 1.96 (child-cluster coverage 0.80) | 7.60 (cohort percentile 0.994) | CONSISTENT (both) |
| Ecel1 expression | negative marker | 4.42 | 0.88 (cohort percentile 0.40) | DISCORDANT (both) |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

**Table 2 — Evidence support (cluster 1604 edge).**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas node location | Atlas metadata | PARTIAL | proximity fraction 0.976; strict 0.904 | atlas-internal |
| Li 2020 Spp1+ → WMBv1 (MapMyCells) | Annotation transfer | SUPPORT | F1=0.86 at cluster level | [2] |

**Table 2 — Evidence support (supertype 0435 edge).**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas node location | Atlas metadata | PARTIAL | proximity fraction 0.948; strict 0.854 | atlas-internal |
| Li 2020 Spp1+ → WMBv1 (MapMyCells) | Annotation transfer | SUPPORT | F1=0.67 at supertype level | [2] |

*(Of the clusters of the supertype that were assessed, only 1604 RT-ZI Gnb3 Gaba_5 combines high Spp1 with low Ecel1; the other assessed children carry Ecel1 at 4.24 to 5.66 log2CPM, and supertype-level Spp1 child-cluster coverage is 0.80. Best match: CS20230722_CLUS_1604.)*

### 1604 RT-ZI Gnb3 Gaba_5 · 🟡 MODERATE

Cluster 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] is the best atlas address for the Spp1+ core neurons of the TRN at moderate confidence: nearly every Spp1+ nucleus of Li et al. 2020 that mapped confidently lands there (F1=0.86, Coverage 0.98, Purity 0.76), its cells lie in the reticular nucleus of the thalamus (proximity fraction 0.976), and it is the only cluster of its supertype with high Spp1 and little Ecel1 (see Table 1 and figure). The remaining Purity gap reflects that most other cells in 1604 carry the double-negative or double-positive labels of the same gradient rather than a different population, consistent with the gradient description of Li et al. [2].

**Supporting evidence**
- Annotation transfer of the Spp1+ nuclei (GSE145273) to the cluster: F1=0.86 in `at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1` [2].
- Atlas location: soma positions concentrate in the reticular nucleus (strict fraction 0.904; proximity fraction 0.976), against the classical position in the central core of the TRN [1][2][3].
- Spp1 is at 7.60 log2CPM, in the top percentile of its five-member TRN-region GABAergic cohort (0.994).
- GABA neurotransmitter annotation agrees with the classical GABAergic assignment [1][3].

**Marker evidence provenance**
- **Spp1:** transcript-level (single-cell RNA-seq) evidence from Li et al. 2020, with core localisation confirmed in the same study; the 2024 and 2026 reviews restate it. The review of Flores et al. [3] is not a primary study, but the primary support comes from [2]. Atlas category is DEFINING_SCOPED for this cluster: discriminating within the subclass, not across the whole atlas. Note that Spp1 is also high in several non-neuronal clusters of the assessed set (for example Spp1 3.29 in the 1190 VLMC NN_4 supertype), so the marker is informative only after region and neurotransmitter are fixed.
- **Ecel1 (negative marker):** the classical negative marker is a pole-defining gene from the same single-cell study. The atlas value in 1604 is 0.88 log2CPM, low compared with other children of the supertype (4.24 to 5.66) but not zero, so the comparison is graded discordant. The Li et al. labels are binarised calls of a continuous gradient, so a low residual Ecel1 signal in the core pole is expected rather than surprising.
- No atlas-metadata marker discrepancy (listed-not-expressed) is recorded on this edge.
- Gad1 and Pvalb are not asserted for this pole on the classical node, so no mismatch with the atlas can be drawn for them.

**Concerns**
- Ecel1 expression 0.88 versus the classical absence is a DISCORDANT comparison; at this magnitude (cohort percentile 0.40) it is interpreted as low residual signal at the gradient pole, not as evidence for the opposite population.
- The AT query was mapped as pre-normalised log2CPM rather than counts, with a gene-length correction; F1 values are indicative rather than counts-grade.
- The source labels are binarised calls on a continuous gradient and were assigned in nuclei, not by morphology- or projection-confirmed identification; the link from cluster 1604 to "projects to first-order nuclei" runs through marker calls and retrograde labelling in separate animals.
- The WMBv1 093 RT-ZI Gnb3 Gaba subclass also contains zona incerta neurons; mixing in 1604 is possible, as the Purity of 0.76 allows.

**What would upgrade confidence:**
- A counts-based dataset of TRN neurons with confirmed core position (for example spatial transcriptomics or patch-seq with morphology and projection recovery) mapped to the cluster, with F1 ≥ 0.75 under raw-count input.
- A direct test of Spp1 and Ecel1 co-expression in cluster 1604 cells in situ (MERFISH or smFISH), to resolve whether the 0.88 Ecel1 signal sits in a minority subpopulation.

### 0435 RT-ZI Gnb3 Gaba_5 · 🟡 MODERATE

The supertype 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] is the broader atlas grouping that contains the best cluster for the Spp1+ core neurons and supports a broader mapping at moderate confidence (F1=0.67; Coverage 1.00, Purity 0.50; see figure). The supertype carries the TRN location (proximity fraction 0.948) and Spp1 above background (1.96 log2CPM), but the mean is carried by only a fraction of children (child-cluster coverage 0.80) and Ecel1 is at 4.42 log2CPM across the supertype, so the supertype describes the broader TRN-region population rather than the core pole alone.

**Supporting evidence**
- Annotation transfer of the Spp1+ nuclei to the supertype: F1=0.67 in `at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1` [2].
- Atlas location: strict fraction 0.854, proximity fraction 0.948 in the reticular nucleus of the thalamus.
- Spp1 percentile 0.974 within the cohort, with child-cluster coverage 0.80.

**Marker evidence provenance**
- **Spp1:** see the cluster section; at supertype level the value is a mean of children and is damped by the coverage fraction (hidden-1:1 signal: the signal is concentrated in the best child).
- **Ecel1:** 4.42 log2CPM against the classical negative marker; the supertype mean is dominated by Ecel1-high children, which are the TRN shell-like population. This is a DISCORDANT comparison that reflects mixing of the two poles in one supertype.
- The supertype does not carry a neurotransmitter annotation (NOT_ASSESSED).

**Concerns**
- Ecel1 DISCORDANT at supertype level: the supertype includes the Ecel1-high shell-like children as well as the Spp1-high core child.
- Purity of 0.50 means about half of the supertype's cells come from other source labels in the same gradient (DN, DP and Ecel1+).
- The same AT normalisation caveat applies as for the cluster.

**What would upgrade confidence:**
- Resolving which child clusters of the supertype are TRN versus zona incerta, so the supertype can be described cleanly.
- A counts-based confirmation of the supertype-level transfer (F1 ≥ 0.75).

<details>
<summary>### Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] | 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | 162 | 🟡 MODERATE | Spp1+ AT F1=0.86; TRN location | Primary |
| (supertype) | 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | 3161 | 🟡 MODERATE | Spp1+ AT F1=0.67 to supertype | Supports broader mapping |
| 1601 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1601] | 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | 1007 | 🔴 LOW | Ecel1 high (5.66); Spp1 1.15 | Eliminated (Ecel1-high shell-like) |
| 1602 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1602] | 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | 727 | 🔴 LOW | Ecel1 4.24; near-zero Spp1+ transfer | Eliminated (Ecel1-high, no transfer) |
| (supertype) | 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] | 2195 | 🔴 LOW | Ecel1 5.92; Spp1 0.11 | Eliminated (Ecel1-high, no transfer) |
| 5316 DC NN_1 [CS20230722_CLUS_5316] | 1197 DC NN_1 [CS20230722_SUPT_1197] | 30 | 🔴 REFUTED | Non-neuronal; no TRN cells | Eliminated (non-neuronal, wrong region) |
| 5212 Astro-NT NN_1 [CS20230722_CLUS_5212] | 1159 Astro-NT NN_1 | 307 | 🔴 REFUTED | Astrocyte; pons and medulla | Eliminated (non-neuronal, wrong region) |
| (supertype) | 1169 Astroependymal NN_1 [CS20230722_SUPT_1169] | 654 | 🔴 REFUTED | Astroependymal; location distant | Eliminated (non-neuronal, wrong region) |
| (supertype) | 1197 DC NN_1 [CS20230722_SUPT_1197] | 285 | 🔴 REFUTED | Non-neuronal; cortical location | Eliminated (non-neuronal) |
| (supertype) | 1190 VLMC NN_4 [CS20230722_SUPT_1190] | 76 | 🔴 REFUTED | Non-neuronal; hypothalamic location | Eliminated (non-neuronal, wrong region) |

</details>

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The TRN Spp1+ core GABAergic neuron (definition basis CLASSICAL_MULTIMODAL) is a GABAergic neuron [1][3] with soma in the central core of the thalamic reticular nucleus [UBERON:0001903] [1][2][3], defined by Spp1 [1][2][3] and lacking Ecel1 [1][2]. It is one pole of a continuous Spp1/Ecel1 gradient within the TRN, not a discrete cluster.

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 (CCN20230722) taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE145273 (Li et al. 2020 TRN Pvalb+ nuclei, Spp1+ subtype label, SCP344 Type annotation; n=264 of 670) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells local (cell_type_mapper v1.7.5, hierarchical, default parameters, log2CPM query normalisation) |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 670 (filtered to 670) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/manifest.yaml) |
| Script (external) | ../../../research/thalamus/annotation_transfer/li2020_trn/README.md |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/f1_matrix.csv) |
| Caveats | Query mapped as pre-normalised log2(CPM+1) from ln(TPM+1) with gene-length correction (no counts in deposit); F1 values indicative. Labels are binarised Spp1/Ecel1 calls along a gradient. Projection identity is indirect. Some 093 RT-ZI clusters include zona incerta neurons. |

**Atlas data sources.** WMBv1 (CCN20230722); expression from precomputed_stats_ABC_revision_230821.h5.

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

*Generated by evidencell `53ba5ed` at 2026-11-29T19:44:53+00:00 from [kb/graphs/thalamus/trn_spp1_core_neuron.yaml](kb/graphs/thalamus/trn_spp1_core_neuron.yaml).*

**Evidence base**

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1604 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal, [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_0435 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal, [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1601 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal, [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1602 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal, [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_0433 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal, [2] |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_5316 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal |
| edge_trn_spp1_core_neuron_to_CS20230722_CLUS_5212 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1169 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1197 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal |
| edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1190 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal |

</details>

---

## Discussion

### Best candidate and caveats

**Primary mapping:** TRN Spp1+ core GABAergic neuron → 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] at MODERATE confidence. Key support: annotation transfer (F1=0.86) and atlas location in the reticular nucleus. Key caveats: a discordant Ecel1 negative marker (low residual signal) and indicative-only log2CPM-normalised transfer.

The Cell Ontology has no specific term for this population; GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] is the closest ancestor. Confidence LOW. BROAD to the generic GABAergic neuron only. No CL term exists for thalamic reticular nucleus neurons or their subtypes (searched: thalamic reticular nucleus, reticular thalamic, perigeniculate, prethalamus, GABAergic neuron thalamus, Spp1, Ecel1). Potential CL new-term contribution. CL:0000617 definition carries no PMID/DOI refs.

### Proposed experiments and follow-ups

1. **Counts-based or spatial confirmation of the core pole.**
   - What: map TRN neurons with a counts-based method or MERFISH/smFISH with Spp1 and Ecel1 probes against cluster 1604 and its siblings.
   - Target: F1 ≥ 0.75 at cluster level on raw-count input; co-expression of Spp1 and Ecel1 quantified in 1604 cells.
   - Expected output: AnnotationTransferEvidence (raw counts) on the 1604 edge.
   - Resolves: open questions 1 and 2.
2. **Projection-confirmed identity.**
   - What: patch-seq or retro-seq of first-order-projecting TRN neurons followed by transfer to WMBv1.
   - Target: the core-projecting cells land on 1604.
   - Expected output: AnnotationTransferEvidence linking projection to the cluster.
   - Resolves: open question 3.

The existing Li et al. 2020 transfer (run `at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1`) already resolved which cluster the Spp1+ nuclei concentrate in; it did not resolve identity beyond marker calls or normalisation grade.

### Open questions

1. Is the Ecel1 signal at 0.88 log2CPM in 1604 a minority of cells or a graded residual in all cells?
2. Does the same mapping hold under counts-grade input?
3. Do first-order-projecting TRN neurons, defined by projection, land on 1604?
4. Which children of the 0435 supertype are TRN and which are zona incerta?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Hartley et al. 2024 | [39630580](https://pubmed.ncbi.nlm.nih.gov/39630580/) | soma location |
| [2] | Li et al. 2020 | [32699411](https://pubmed.ncbi.nlm.nih.gov/32699411/) | soma location; annotation transfer source |
| [3] | Flores et al. 2026 | [41622438](https://pubmed.ncbi.nlm.nih.gov/41622438/) | soma location |

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1604 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.65
  relationship: skos:closeMatch
  mapping_cardinality: "1:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Spp1+ nuclei transfer to CS20230722_CLUS_1604 with F1=0.86 in at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1; Spp1 is CONSISTENT and soma position is CONSISTENT (region_fraction_100um 0.976), while negative_marker_Ecel1 is DISCORDANT at low magnitude; 3 of 4 property comparisons CONSISTENT.
  reconciliation_note: >
    Paired with edge_trn_spp1_core_neuron_to_CS20230722_SUPT_0435 (broad supertype CS20230722_SUPT_0435); the cluster is the best child within it, and the supertype F1=0.67 is the broader view. Close rather than exact because Ecel1 is DISCORDANT and the transfer is indicative.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: Ecel1 expression 0.88 versus classical absence (DISCORDANT, cohort percentile 0.40); read as residual signal at a gradient pole.
    - caveat_type: AMBIGUOUS_MAPPING
      description: AT query was mapped as pre-normalised log2CPM with gene-length correction rather than counts; F1=0.86 is indicative, not counts-grade.
  proposed_experiments:
    - Map TRN neurons by a counts-based method against CS20230722_CLUS_1604 with F1 target at least 0.75, attaching AnnotationTransferEvidence.
    - Quantify Spp1 and Ecel1 co-expression in cells of CS20230722_CLUS_1604 in situ.
  unresolved_questions:
    - Is the Ecel1 signal in CS20230722_CLUS_1604 carried by a minority of cells or graded across all cells?
    - Do first-order-projecting TRN neurons defined by projection land on CS20230722_CLUS_1604?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_SUPT_0435 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.55
  relationship: skos:broadMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] Spp1+ nuclei transfer to CS20230722_SUPT_0435 with F1=0.67 in at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1; soma position is CONSISTENT (region_fraction_100um 0.948) and Spp1 is CONSISTENT, but negative_marker_Ecel1 is DISCORDANT because the supertype mixes Ecel1-high children with the Spp1-high child.
  reconciliation_note: >
    Paired with edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1604, the best child cluster 1604 RT-ZI Gnb3 Gaba_5; the supertype is the broader grouping and the cluster is the sharper address for the core pole.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: Ecel1 mean 4.42 versus classical absence (DISCORDANT); the supertype includes Ecel1-high children.
    - caveat_type: AMBIGUOUS_MAPPING
      description: AT query was mapped as pre-normalised log2CPM with gene-length correction rather than counts; F1=0.67 is indicative, not counts-grade.
  proposed_experiments:
    - Resolve which children of CS20230722_SUPT_0435 are TRN versus zona incerta using spatial transcriptomics.
  unresolved_questions:
    - Which children of CS20230722_SUPT_0435 are thalamic reticular and which are zona incerta?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1601 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] CS20230722_CLUS_1601 carries Ecel1 at 5.66 with Spp1 near background, an Ecel1-high shell-like profile rather than the Spp1 core pole.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_CLUS_1602 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] CS20230722_CLUS_1602 carries Ecel1 at 4.24 and received almost no Spp1+ nuclei in transfer (F1=0.01).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_SUPT_0433 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] CS20230722_SUPT_0433 is an Ecel1-high supertype (5.92) with Spp1 near background and no Spp1+ nuclei transferring to it (F1=0.01).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_CLUS_5316 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] CS20230722_CLUS_5316 is a non-neuronal cluster with location DISCORDANT (region_fraction_100um 0.018) and no transfer from Spp1+ nuclei.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_CLUS_5212 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] CS20230722_CLUS_5212 is an astrocyte cluster in pons and medulla with location DISCORDANT (region_fraction_100um 0.033) and no transfer from Spp1+ nuclei.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1169 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] CS20230722_SUPT_1169 is an astroependymal non-neuronal supertype with location DISCORDANT (region_fraction_100um 0.027) and no transfer from Spp1+ nuclei.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1197 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] CS20230722_SUPT_1197 is a non-neuronal supertype with a cortical, olfactory and hippocampal location and no transfer from Spp1+ nuclei.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_spp1_core_neuron_to_CS20230722_SUPT_1190 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] CS20230722_SUPT_1190 is a non-neuronal VLMC supertype in hypothalamus with location DISCORDANT (region_fraction_100um 0.006) and no transfer from Spp1+ nuclei.
```
<!-- verdict-block-end -->
