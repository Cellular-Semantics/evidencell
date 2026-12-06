# Dorsal Lateral Geniculate Nucleus (dLGN) Principal Thalamocortical Relay Neuron — WMBv1 Mapping Report
*2026-11-11 · Source: `kb/graphs/thalamus/dlgn_relay_neuron.yaml`*

---

## Introduction

Principal thalamocortical relay neurons of the dorsal lateral geniculate nucleus carry retinal input to primary visual cortex, and they make up the large majority of dLGN neurons [2][4]. In mouse these neurons form a transcriptomically uniform population whose main axis of variation is a graded core-to-shell difference rather than discrete types [1]. Mapping them onto WMBv1 therefore tests whether the atlas resolves this population as one unit.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments.

This matters here because the classical type is defined partly by its projections to primary visual cortex [UBERON:0002436] and collaterals to the thalamic reticular nucleus [UBERON:0001903]; those targets say nothing about where the somata sit, and only the dLGN [UBERON:0002479] soma position is compared with the atlas.

| Property | Value | References |
|---|---|---|
| Soma location | dorsal lateral geniculate nucleus [UBERON:0002479] | [1][2][3][4][5][6][7][8][9][10] |
| Projection targets (axonal) | primary visual cortex [UBERON:0002436] (L4 densely, also L1 and L5b/6); thalamic reticular nucleus [UBERON:0001903] (thalamocortical axon collaterals) | [3][5][7][10] |
| NT | glutamatergic | [11][12][13][6] |
| Markers | Pvalb (core-enriched), Calb1 and Necab1 (shell-enriched) | [1] |
| Negative markers | none recorded | |
| Neuropeptides | none recorded | |
| Cell Ontology | thalamic excitatory neuron [CL:4023068] (BROAD) | |

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Soma location:** dLGN relay neurons, mouse · [1][2][3][4][5][6][7][8][9][10]
  > Principal retinorecipient neurons of mouse dLGN are thalamocortical relay cells (TRCs) (Guido, 2018). These excitatory neurons make up the majority (80%-90%) of neurons in dLGN and can be divided into three morphologically distinct types: W-like TRCs which are hemispheric in shape, X-like TRCs which are biconical in shape, and Y-like TRCs which are radially symmetrical in shape (Krahe et al., 2011). While axons from distinct types of RGCs appear to project into a "hidden" laminar organization within mouse dLGN (Martin, 2004)(Reese, 1988)(Hong et al., 2011), the three types of TRCs do not demonstrate clear laminar distribution. Instead, W- like cells occupy the shell region of dLGN, while X-and Y-like cells occupy the core of the mouse dLGN (Krahe et al., 2011).
  > — Stebbins et al. 2026, Structure, abundance, and anatomical location · [2] <!-- quote_key: 286491924_f2e9799b -->
- **NT type:** glutamatergic thalamocortical relay neurons · [11][12][13][6]
- **Markers:** Pvalb enriched in the core, Calb1 and Necab1 enriched in the shell; opposing gradients across mouse dLGN · [1]
  > We used unsupervised clustering to define transcriptomic cell types in a well-studied part of the mammalian thalamus, dLGN, for human, macaque, and mouse. We examined the correspondence of excitatory TC neurons to previously described morphological, connectional, and physiological differences (Hendry and Reid, 2000;Krahe et al., 2011;Cruz-Martı ´n et al., 2014) and identified celltype homologies across species. We find that primate K neurons are transcriptomically clearly distinguishable from their M and P counterparts, consistent with previous results (reviewed in Hendry and Reid, 2000). Moreover, we identify two transcriptomic types of K neurons that may correspond to two populations reported in macaque that have distinct laminar distributions in dLGN and projection patterns in V1 (Casagrande et al., 2007). We also find that K neurons are more transcriptomically similar to inferior pulvinar neurons than to M or P neurons. This is consistent with their shared inputs from retina and superior colliculus and cortical projection targets (Huo et al., 2019) and supports a close functional relationship between K neurons and inferior pulvinar. M and P neurons are transcriptomically similar to each other in both macaque and human. In contrast to primate, TC neurons in mouse dLGN cannot be grouped into discrete types based on gene expression, although many genes show graded expression differences between core and shell regions. Similar graded expression heterogeneity has been reported within and across many first-and higher-order thalamic nuclei (Phillips et al., 2019). Alignment of primate and mouse TC neurons revealed cell-type homologies between pulvinar and LP neurons, as expected. Mouse shell neurons aligned more with primate K neurons and core neurons aligned with M and P neurons, and some marker genes were conserved across species. Genes for calcium binding proteins were expressed in opposing gradients in TC neurons across mouse dLGN: Pvalb-expressing neurons were enriched in the core (and primate M and P neurons), Calb1-and Necab1-expressing neurons were enriched in the shell (and K neurons).
  > — Bakken et al. 2021, dLGN principal neurons and local inhibitory cells · [1] <!-- quote_key: 237389962_1dd0f6d1 -->

</details>

Cell Ontology mapping: thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] (BROAD).

---

## Results

Annotation transfer of dLGN-microdissected mouse cells [1] and atlas metadata converge on the 0655 TH Prkcd Grin2c Glut_2 supertype [CS20230722_SUPT_0655] (F1=1.00), which in these data is effectively one cluster, 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650] (F1=1.00); see the property comparison tables below. Calb1 and Necab1 sit at only modest percentiles among thalamic excitatory cohorts, consistent with these being graded shell-enriched markers rather than presence/absence markers [1].

![Filtered AT figure for dLGN relay neuron](figures/f1_for_dlgn_relay_neuron.png)

*F1 across taxonomy levels for the Bakken et al. 2021 glutamatergic dLGN cluster ("LGd"), scored against all other cells in the dataset. Nodes show F1, **Purity** (Pur) and **Coverage** (Cov) as three cells, each coloured by its own value. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. Purity below 1.0 at the subclass is other cells of the dataset landing on 151; the cluster takes only LGd cells. The n in the panel title counts cells whose cluster-level assignment passed the 0.8 bootstrap threshold; clusters holding under 5% of them are not drawn. A level missing from a chain has the same purity and coverage as the level next to it (to within 0.01) and is folded into it. Here class 18 TH Glut folds into subclass 151, and supertype 0655 into cluster 2650. MapMyCells run with raw normalization on SMART-seq read counts.*

### 0655 TH Prkcd Grin2c Glut_2 · 🟡 MODERATE

Annotation transfer of dLGN cells from the published LGd cluster (SMART-seq v4 cells from dLGN-core, dLGN-shell, LP and LGv microdissections [1]) supports mapping to 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655] (F1=1.00; Coverage=0.99, Purity=1.00) in run at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1, with location in the dorsal part of the lateral geniculate complex [MBA:170] and its core [MBA:496345668] and Pvalb concordant; see tables.

| Property | Classical | Supertype | Best cluster | Alignment |
|---|---|---|---|---|
| Soma location | dorsal lateral geniculate nucleus [UBERON:0002479] | Dorsal part of the lateral geniculate complex [MBA:170] 2328 cells within 100 µm; core [MBA:496345668] 1841; Thalamus [MBA:549] 3549 (region_fraction_100um 0.646) | same distribution (2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650]) | CONSISTENT |
| NT type | glutamatergic | not asserted | Glut | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Pvalb expression | defining marker | 3.08 | 3.08 | CONSISTENT |
| Calb1 expression | defining marker | 3.28 | 3.28 | APPROXIMATE |
| Necab1 expression | defining marker | 2.83 | 2.83 | APPROXIMATE |
| Sex ratio | not documented | not available | not available | NOT_ASSESSED |

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas node location | Atlas metadata | PARTIAL | region_fraction_100um=0.646; strict 0.476 | atlas-internal |
| LGd transfer to supertype | Annotation transfer | SUPPORT | F1=1.00 | [1] |

*(Child-cluster breakdown: the supertype and 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650] carry the same 8341 cells and the supertype's child-cluster coverage is 1.000, so the supertype's marker values are those of this cluster; no other child cluster was assessed.)*

**Supporting evidence**
- Nearly all LGd cells (961 of 1,012 mapped) land on this supertype; supertype-level Purity is 1.00 within the dataset [1].
- Location in the dorsal lateral geniculate complex is the leading anatomical signal for the supertype (see table).

**Marker evidence provenance**
- Pvalb, Calb1 and Necab1 on the classical node all rest on one primary study [1], reported at transcript level from single-nucleus and single-cell profiling of dLGN, without morphology recovery on the sequenced cells; the study states mouse dLGN neurons cannot be grouped into discrete types.
- Calb1 and Necab1 are APPROXIMATE because both are graded shell-enriched genes, so a population-wide mean sits at a low cohort percentile. *(note: this reading follows the core-shell gradient described in [1]; it is an interpretation.)*
- A targeted literature search for quantitative Calb1/Necab1 gradients along the dLGN core-shell axis in mouse could anchor these markers more firmly.

**Concerns**
- The strict in-region fraction is 0.476 against 0.646 within 100 µm, so a sizeable share of the supertype's soma lie outside the dLGN (boundary scatter and registration uncertainty; region_fraction_100um: 0.646, above the boundary band).
- SMART-seq v4 read counts were mapped against a UMI-based reference; cluster-level splits could be affected [1].

**What would upgrade confidence:** an independent UMI-based dLGN dataset reaching F1 ≥ 0.75 at supertype level, and in situ hybridisation of Pvalb, Calb1 and Necab1 across dLGN core and shell (see Discussion).

### 2650 TH Prkcd Grin2c Glut_2 · 🟡 MODERATE

The same annotation transfer places the LGd cells on 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650] (F1=1.00; Coverage=1.00, Purity=1.00), the cluster-level best match within the supertype above, with soma in the dorsal lateral geniculate complex [MBA:170] and its core [MBA:496345668]; see tables.

| Property | Classical | Cluster | Alignment |
|---|---|---|---|
| Soma location | dorsal lateral geniculate nucleus [UBERON:0002479] | Dorsal part of the lateral geniculate complex [MBA:170] 2328 cells within 100 µm; core [MBA:496345668] 1841 (region_fraction_100um 0.646; strict 0.476) | CONSISTENT |
| NT type | glutamatergic | Glut | CONSISTENT |
| Pvalb expression | defining marker | 3.08 (cohort percentile 0.867) | CONSISTENT |
| Calb1 expression | defining marker | 3.28 (cohort percentile 0.233) | APPROXIMATE |
| Necab1 expression | defining marker | 2.83 (cohort percentile 0.200) | APPROXIMATE |
| Sex ratio | not documented | not available | NOT_ASSESSED |

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas node location | Atlas metadata | PARTIAL | region_fraction_100um=0.646; strict 0.476 | atlas-internal |
| LGd transfer to cluster | Annotation transfer | SUPPORT | F1=1.00 | [1] |

*(Per-property fact: Pvalb is concordant on this cluster, whereas Calb1 and Necab1 are approximate; the 0655 supertype above carries identical values.)*

**Supporting evidence**
- 961 of the 1,012 LGd cells map to this cluster, giving Coverage=1.00 and Purity=1.00 within the dataset [1].
- Stage A ranked this cluster first among its five-member cohort (score 9 against a next-best 6).

**Concerns**
- Same location spread and platform caveats as for the supertype; Purity applies within the dLGN, LP and LGv dissections only and says nothing about atlas cells from other regions.
- The atlas cluster is spatially broader than the dLGN (region_fraction_100um: 0.646), so the mapping does not claim the cluster is exclusive to dLGN relay neurons.

**What would upgrade confidence:** as for the supertype.

<details>
<summary>### Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| — | 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655] | 8341 | 🟡 MODERATE | LGd transfer F1=1.00 to supertype | Primary |
| 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650] | 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655] | 8341 | 🟡 MODERATE | LGd transfer F1=1.00 to cluster | Primary (cluster level) |
| 2649 TH Prkcd Grin2c Glut_1 [CS20230722_CLUS_2649] | 0654 TH Prkcd Grin2c Glut_1 [CS20230722_SUPT_0654] | 4943 | 🔴 LOW | Ventral posteromedial thalamus location | Eliminated (somatosensory thalamus location) |
| 2651 TH Prkcd Grin2c Glut_3 [CS20230722_CLUS_2651] | 0656 TH Prkcd Grin2c Glut_3 | 4961 | 🔴 LOW | Medial geniculate location | Eliminated (medial geniculate location) |
| 2656 TH Prkcd Grin2c Glut_5 [CS20230722_CLUS_2656] | 0658 TH Prkcd Grin2c Glut_5 [CS20230722_SUPT_0658] | 389 | 🔴 LOW | Only 2 LGd cells transfer | Eliminated (few LGd cells transfer) |
| 2672 TH Prkcd Grin2c Glut_8 [CS20230722_CLUS_2672] | 0661 TH Prkcd Grin2c Glut_8 | 1055 | 🔴 REFUTED | Lateral posterior location | Eliminated (lateral posterior location) |
| — | 0654 TH Prkcd Grin2c Glut_1 [CS20230722_SUPT_0654] | 7731 | 🔴 LOW | Ventral posteromedial location | Eliminated (somatosensory thalamus location) |
| — | 0657 TH Prkcd Grin2c Glut_4 [CS20230722_SUPT_0657] | 1474 | 🔴 REFUTED | Submedial and lateral posterior location | Eliminated (wrong thalamic nuclei) |
| — | 0658 TH Prkcd Grin2c Glut_5 [CS20230722_SUPT_0658] | 5602 | 🔴 REFUTED | Lateral dorsal location | Eliminated (lateral dorsal location) |
| — | 0872 SCsg Gabrr2 Gaba_1 [CS20230722_SUPT_0872] | 5355 | 🔴 LOW | Superior colliculus GABAergic cells | Eliminated (superior colliculus GABAergic) |

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The classical type is a glutamatergic dLGN relay neuron (definition basis CLASSICAL_MULTIMODAL) with soma in the dorsal lateral geniculate nucleus [UBERON:0002479] [1][2][3][4][5][6][7][8][9][10], NT type supported by [11][12][13][6], and defining markers Pvalb, Calb1 and Necab1 [1].

**Atlas mapping query.** Candidate atlas clusters were retrieved from the taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE182211 (LGd) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells local, hierarchical, 100 bootstrap iterations, raw counts |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 2187 (2114 after quality control) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1/manifest.yaml) |
| Script (external) | README.md (86bfcc0 (branch base; run 2026-11-17)) |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1/f1_matrix.csv) |
| Caveats | WMBv1 training did not include these SMART-seq v4 cells, so the mapping is an independent test; full-length read counts were mapped as raw counts against a UMI-based 10x reference without gene-length correction; purity is within the dLGN, LP and LGv dissections only. |

**Atlas data sources.** Taxonomy stats file: precomputed_stats_ABC_revision_230821.h5 (CCN20230722).

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

*Generated by evidencell `b939968` at 2026-12-01T11:13:05+00:00 from [kb/graphs/thalamus/dlgn_relay_neuron.yaml](kb/graphs/thalamus/dlgn_relay_neuron.yaml).*

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_dlgn_relay_neuron_to_CS20230722_CLUS_2650 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | [1] |
| edge_dlgn_relay_neuron_to_CS20230722_SUPT_0655 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | [1] |
| other eight candidates | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL (one NO_EVIDENCE) | [1] |

</details>

---

## Discussion

**Primary mapping:** Dorsal Lateral Geniculate Nucleus (dLGN) Principal Thalamocortical Relay Neuron → 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650] (within 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655]) at MODERATE confidence. Key support: annotation transfer and atlas location metadata. Key caveats: location spread beyond the dLGN and a SMART-seq to UMI platform mismatch.

The Cell Ontology has no specific term for this population; thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] is the closest ancestor. Broad parent only; mapping confidence LOW. CL:4023187 'koniocellular cell' (LGN koniocellular-layer neuron, primate-oriented) is a RELATED candidate for the Calb1/Necab1 shell subpopulation, not for the whole dLGN relay type.

### Proposed experiments and follow-ups

1. **Independent UMI-based dLGN transfer.** What: map a UMI-based dLGN single-nucleus dataset onto WMBv1. Target: F1 ≥ 0.75 at CLUSTER level on 2650 TH Prkcd Grin2c Glut_2. Expected output: AnnotationTransferEvidence on both edges. Resolves: platform-mismatch concern and questions 1 and 2.
2. **Core versus shell spatial check.** What: in situ hybridisation of Pvalb, Calb1 and Necab1 across dLGN core and shell, compared with the cluster's registered soma positions. Target: show whether the cluster spans both zones. Expected output: LiteratureEvidence or spatial evidence on the node. Resolves: questions 2 and 3.

### Open questions

1. Does the transfer of 961 of 1,012 LGd cells to one cluster hold with an independent, UMI-based dLGN dataset?
2. Does 2650 TH Prkcd Grin2c Glut_2 cover both the core and the shell of dLGN, given the graded Pvalb versus Calb1/Necab1 axis?
3. Do the atlas-side Calb1/Necab1 percentiles reflect shell neurons mapping elsewhere in the atlas? (The classical node names a possible later core/shell split.)
4. A literature trawl for quantitative Calb1/Necab1 gradients in mouse dLGN is needed to corroborate the single-source marker evidence.

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Bakken et al. 2021 | [34473054](https://pubmed.ncbi.nlm.nih.gov/34473054/) | soma location |
| [2] | Stebbins et al. 2026 | [41814933](https://pubmed.ncbi.nlm.nih.gov/41814933/) | soma location |
| [3] | Hammer et al. 2014 | [25011644](https://pubmed.ncbi.nlm.nih.gov/25011644/) | soma location |
| [4] | El-Danaf et al. 2015 | [26174426](https://pubmed.ncbi.nlm.nih.gov/26174426/) | soma location |
| [5] | Huang et al. 2023 | [37913772](https://pubmed.ncbi.nlm.nih.gov/37913772/) | soma location |
| [6] | Müllner & Roska 2023 | [38917805](https://pubmed.ncbi.nlm.nih.gov/38917805/) | soma location |
| [7] | Roth et al. 2015 | [26691828](https://pubmed.ncbi.nlm.nih.gov/26691828/) | soma location |
| [8] | Yang et al. 2017 | [29252999](https://pubmed.ncbi.nlm.nih.gov/29252999/) | soma location |
| [9] | Ibrahim et al. 2021 | [34478630](https://pubmed.ncbi.nlm.nih.gov/34478630/) | soma location |
| [10] | Campbell et al. 2024 | [38890758](https://pubmed.ncbi.nlm.nih.gov/38890758/) | soma location |
| [11] | Govek et al. 2022 | [36476860](https://pubmed.ncbi.nlm.nih.gov/36476860/) | neurotransmitter type |
| [12] | https://doi.org/10.1101/2023.05.01.538832 | — | neurotransmitter type |
| [13] | Monavarfeshani et al. 2017 | [28965517](https://pubmed.ncbi.nlm.nih.gov/28965517/) | neurotransmitter type |


<!-- verdict-block-start: edge_dlgn_relay_neuron_to_CS20230722_SUPT_0655 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.65
  relationship: skos:closeMatch
  mapping_cardinality: "1:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Annotation transfer of dLGN-microdissected SMART-seq v4 cells gives F1=1.00 to CS20230722_SUPT_0655 in at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1, with location in the dorsal lateral geniculate complex (region_fraction_100um: 0.646); 1 of 3 markers CONSISTENT (Pvalb) while Calb1 and Necab1 are APPROXIMATE as graded shell-enriched genes.
  reconciliation_note: >
    Paired with its single best child cluster edge (2650 TH Prkcd Grin2c Glut_2); both carry the same 8341 cells and child-cluster coverage 1.000, so the supertype behaves as one cluster and is written as closeMatch 1:1 rather than broadMatch.
  caveats:
    - caveat_type: MERFISH_REGISTRATION_UNCERTAINTY
      description: Strict in-region fraction is 0.476 versus 0.646 within 100 um, so spatial registration could account for part of the soma spread beyond the dLGN.
    - caveat_type: SINGLE_DATASET
      description: Annotation transfer rests on one SMART-seq v4 dataset mapped as raw counts against a UMI-based reference.
    - caveat_type: MARKER_NOT_SPECIFIC
      description: Calb1 and Necab1 are graded shell-enriched genes, so they are APPROXIMATE at population level.
  proposed_experiments:
    - Map an independent UMI-based dLGN dataset onto the taxonomy and target F1 of at least 0.75 at supertype level, attaching AnnotationTransferEvidence.
    - In situ hybridisation of Pvalb, Calb1 and Necab1 across dLGN core and shell to test whether the supertype spans both zones.
  unresolved_questions:
    - Does the supertype cover both dLGN core and shell given the graded Pvalb versus Calb1/Necab1 axis?
    - Trawl literature for quantitative Calb1 and Necab1 gradients along the mouse dLGN core-shell axis to anchor the single-source marker evidence.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_relay_neuron_to_CS20230722_CLUS_2650 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.65
  relationship: skos:closeMatch
  mapping_cardinality: "1:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Annotation transfer of dLGN-microdissected SMART-seq v4 cells gives F1=1.00 to CS20230722_CLUS_2650 in at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1, with location in the dorsal lateral geniculate complex (region_fraction_100um: 0.646, strict region_fraction 0.476); 1 of 3 markers CONSISTENT (Pvalb), Calb1 and Necab1 APPROXIMATE.
  reconciliation_note: >
    Paired with the 0655 TH Prkcd Grin2c Glut_2 supertype edge (CS20230722_SUPT_0655); the supertype and this cluster carry the same 8341 cells, so they are the same population at two levels.
  caveats:
    - caveat_type: MERFISH_REGISTRATION_UNCERTAINTY
      description: Strict in-region fraction is 0.476 versus 0.646 within 100 um, so the cluster extends beyond the dLGN and is not claimed to be exclusive to it.
    - caveat_type: SINGLE_DATASET
      description: Annotation transfer rests on one SMART-seq v4 dataset mapped as raw counts against a UMI-based reference, which could affect cluster-level assignments.
    - caveat_type: MARKER_NOT_SPECIFIC
      description: Calb1 and Necab1 are graded shell-enriched genes, so they are APPROXIMATE at population level.
  proposed_experiments:
    - Map an independent UMI-based dLGN dataset onto the taxonomy and target F1 of at least 0.75 at cluster level, attaching AnnotationTransferEvidence.
    - In situ hybridisation of Pvalb, Calb1 and Necab1 across dLGN core and shell to test whether the cluster spans both zones.
  unresolved_questions:
    - Does the cluster cover both dLGN core and shell given the graded Pvalb versus Calb1/Necab1 axis?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_relay_neuron_to_CS20230722_CLUS_2649 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] Location is concentrated in the ventral posteromedial thalamus (region_fraction_100um: 0.112) and annotation transfer of the dLGN cells does not reach this cluster at the supertype level.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_relay_neuron_to_CS20230722_CLUS_2651 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] Location is concentrated in the medial geniculate complex (region_fraction_100um: 0.131) rather than the dLGN, and annotation transfer of the dLGN cells does not reach this cluster.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_relay_neuron_to_CS20230722_CLUS_2656 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] Only 2 mapped cells reach this cluster from the dLGN-microdissected cells and region_fraction_100um is 0.408, with the lateral dorsal nucleus leading.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_relay_neuron_to_CS20230722_CLUS_2672 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Location is discordant: cells lie mainly in the lateral posterior nucleus (region_fraction_100um: 0.017) and annotation transfer does not reach this cluster.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_relay_neuron_to_CS20230722_SUPT_0654 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] Location is concentrated in the ventral posteromedial thalamus (region_fraction_100um: 0.103) and dLGN cells barely transfer to this supertype.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_relay_neuron_to_CS20230722_SUPT_0657 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Location is discordant: cells lie mainly in the submedial and lateral posterior nuclei (region_fraction_100um: 0.024).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_relay_neuron_to_CS20230722_SUPT_0658 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Location is discordant: cells lie mainly in the lateral dorsal nucleus (region_fraction_100um: 0.077) and dLGN cells barely transfer to this supertype.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_relay_neuron_to_CS20230722_SUPT_0872 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] Superficial superior colliculus GABAergic population (region_fraction_100um: 0.132) with no transfer of dLGN cells to this supertype.
```
<!-- verdict-block-end -->
