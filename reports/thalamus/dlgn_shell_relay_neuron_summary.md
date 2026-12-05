# dLGN Shell Relay Neuron — WMBv1 Mapping Report
*2026-11-25 · Source: `kb/graphs/thalamus/dlgn_shell_relay_neuron.yaml`*

---

## Introduction

Thalamocortical relay neurons of the dorsolateral shell of the mouse dorsal lateral geniculate nucleus (dLGN) are excitatory cells that, unlike the core population, project to the superficial layers of primary visual cortex and receive direction-selective retinal and collicular input. Mapping them to the Whole Mouse Brain atlas (WMBv1) tests whether the atlas resolves the shell as a transcriptomic population distinct from the core.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments. This matters here because the shell relay cells are defined partly by their cortical layer 1 target (Primary visual area, layer 1 [MBA:593]); that target is a projection site, not a soma location, and plays no part in the atlas comparison.

| Property | Value | References |
|---|---|---|
| Soma location | Dorsal part of the lateral geniculate complex, shell [MBA:496345664] (dorsolateral shell of mouse dLGN) | [1], [2], [3], [4], [5], [6], [7] |
| Projection target (not a soma location) | Primary visual area, layer 1 [MBA:593] (L1 of V1) | [1], [6], [7] |
| NT | Excitatory | [1], [2] |
| Markers | Calb1, Necab1 (graded, enriched in shell relative to core) | [4] |
| Negative markers | none recorded (Pvalb is lower in shell than core but not shown to be absent) | [4] |
| Neuropeptides | none recorded | — |
| CL term | thalamic excitatory neuron (CL:4023068) | — |

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Soma location (shell):** W-like relay cells occupy the dorsolateral shell · mouse · [1]
  > Just as classes of relay cells are differentially distributed in cat and primate dLGN (Sherman, 1985;Nassi & Callaway, 2009), they are uniquely distributed in mouse dLGN: W-like cells occupy the dorsolateral shell of mouse dLGN and X-and Y-like cells occupy the ventromedial dLGN core (Krahe et al., 2011).
  > — Monavarfeshani et al. 2017, Structure, abundance, and anatomical location · [1] <!-- quote_key: 4601077_8f3fc6a4 -->
- **Soma location and NT (excitatory relay cells):** · mouse · [2]
  > W- like cells occupy the shell region of dLGN, while X-and Y-like cells occupy the core of the mouse dLGN (Krahe et al., 2011).
  > — Stebbins et al. 2026, Structure, abundance, and anatomical location · [2] <!-- quote_key: 286491924_f2e9799b -->
- **Soma location (calbindin-positive shell):** · mouse · [3]
  > functional direction-selective RGC types (DS-RGCs) with known molecular identities revealed a superficial cryptic lamination of the mouse dLGN [1,(Huberman et al., 2008) that is coincident with the calbindin positive shell [3].
  > — Leiwe et al. 2016, Structure, abundance, and anatomical location · [3] <!-- quote_key: 14389058_e2e97d92 -->
- **Markers (Calb1, Necab1):** single-nucleus transcriptomic clustering of mouse dLGN · mouse · [4]
  > Genes for calcium binding proteins were expressed in opposing gradients in TC neurons across mouse dLGN: Pvalb-expressing neurons were enriched in the core (and primate M and P neurons), Calb1-and Necab1-expressing neurons were enriched in the shell (and K neurons).
  > — Bakken et al. 2021, dLGN principal neurons and local inhibitory cells · [4] <!-- quote_key: 237389962_1dd0f6d1 -->
- **Soma location (perimeter of dLGN):** · mouse · [5]
  > W-like cells were found along the perimeter of dLGN.
  > — Krahe et al. 2011, unknown · [5] <!-- quote_key: 16328698_4dcf4944 -->
- **Projection target (layer 1 of V1):** review of retrograde tracing · mouse · [6]
  > Retrograde tracing studies indicate that the projections to L1 originate from the shell region of dLGN.
  > — Huang et al. 2023, Structure, abundance, and anatomical location · [6] <!-- quote_key: 264598574_32e8c9a5 -->
- **Projection target (dorsal shell, L1-projecting):** · mouse · [7]
  > L1-projecting neurons located in the dorsal shell of dLGN, which might represent a pathway that is functionally distinct from the main dLGN input into L429-31.
  > — Roth et al. 2015, Visual response properties · [7] <!-- quote_key: 8247989_7810a2a4 -->

</details>

Cell Ontology mapping: thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] (BROAD).

---

## Results

Annotation transfer evidence from mouse SMART-seq v4 cells of the glutamatergic dLGN cluster, grouped by dissection of the shell (Bakken et al. 2021 [4]), supports placing the dLGN shell relay neuron within the supertype 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655] (F1=0.51), together with matching Calb1 and Necab1 expression in that supertype (see property comparison table). The same transfer places 99.7% of shell cells in a single cluster, 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650], but core-dissected cells land there too (97.2%), so the atlas does not separate shell from core.

The F1 of 0.51 reflects only the roughly 2:1 core to shell cell ratio sharing one target, not a shell-specific match; the shell label is a dissection enrichment along a continuous gradient rather than a transcriptomic type, and the source-side expression in this dataset was read as raw counts from a read-based platform against a UMI-based reference (see Methods).

![Filtered AT figure for dLGN shell relay neuron](figures/f1_for_dlgn_shell_relay_neuron.png)

*F1 across taxonomy levels for the Bakken et al. 2021 "LGd shell" dissection group (the "LGd core" group of the same run is not drawn). Nodes show F1, **Purity** (Pur) and **Coverage** (Cov) as three cells, each coloured by its own value. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. Purity is measured against all glutamatergic dLGN cells in the run, so its shortfall from 1.0 is the core-dissected cells landing on the same targets: the shell group takes every one of its targets jointly with the core group. The n in the panel title counts cells whose cluster-level assignment passed the 0.8 bootstrap threshold; clusters holding under 5% of them are not drawn. A level missing from a chain has the same purity and coverage as the level next to it (to within 0.01) and is folded into it. Here class 18 TH Glut folds into subclass 151, and supertype 0655 into cluster 2650. MapMyCells run with raw normalization on SMART-seq read counts.*

### 0655 TH Prkcd Grin2c Glut_2 · 🟡 MODERATE

**Supertype mapping.** The shell relay neuron is best placed as a part of the supertype 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655], which also holds the core relay population; MapMyCells assigns all 330 shell cells to the 18 TH Glut class and 151 TH Prkcd Grin2c Glut subclass (F1=0.49) and 325 of them to this supertype (F1=0.51, coverage 1.00, purity 0.34).

**Property comparison**

| Property | Classical | Supertype | Best cluster | Alignment |
|---|---|---|---|---|
| Soma location | Dorsal part of the lateral geniculate complex, shell [MBA:496345664] | Thalamus [MBA:549] 3549 cells within 100 µm; Dorsal part of the lateral geniculate complex [MBA:170] 2328; Dorsal part of the lateral geniculate complex, core [MBA:496345668] 1841 | same pattern (2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650]) | APPROXIMATE |
| NT type | excitatory | not asserted | Glut | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Calb1 expression | defining marker | 3.28 | 3.28 | CONSISTENT |
| Necab1 expression | defining marker | 2.83 | 2.83 | CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

*(Child-cluster breakdown is not available beyond the child coverage of 1.000 for both Calb1 and Necab1; whether Calb1 and Necab1 are graded across the supertype's children has not been assessed — see proposed experiments.)*

**Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas location of 0655 TH Prkcd Grin2c Glut_2 | Atlas metadata | PARTIAL | within 100 µm fraction 0.419; strict 0.181 | atlas-internal |
| Bakken 2021 LGd shell to supertype | Annotation transfer | PARTIAL | F1=0.51 | [4] |

**Marker evidence provenance**
- **Calb1 and Necab1:** transcript-level, from single-cell clustering of mouse dLGN relay neurons, where both are enriched in the shell in graded fashion [4]. The study did not isolate the classical shell population by morphology or a driver line; shell identity rests on the dissection and on enrichment gradients, so the markers support shell enrichment, not a discrete shell type.
- Atlas expression for both genes is high (3.28 and 2.83) and the cohort contains only one competing supertype, so these values show the markers are present, not that they discriminate shell from core.

**Concerns**
- Core-dissected cells map to the same cluster (97.2% core versus 99.7% shell), so the mapping cannot distinguish the shell from the core relay population.
- Location is only approximate (boundary scatter: `region_fraction_100um: 0.419`, strict `region_fraction: 0.181`; the supertype's cells are spread across the thalamus, the whole dLGN and the core as well as the shell; could reflect registration error or genuine spread; weak counter-evidence).
- The source label is a dissection enrichment, and the transfer used read-count data from a different platform from the UMI reference; the F1 is indicative only.
- Bakken et al. report graded rather than discrete shell and core populations, which is the expected cause of the shared target.

**What would upgrade confidence:** an annotation transfer from a shell-specific source (for example Calb1-defined or projection-identified L1-projecting relay cells) that separates from core relay neurons at cluster level (F1 of at least 0.75 for a shell-specific target); and a check of Calb1 and Necab1 gradients across the child clusters of this supertype.

### 2650 TH Prkcd Grin2c Glut_2 · 🔴 LOW

**Best cluster within the supertype.** 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650] is the cluster that receives 325 of the 330 shell cells (F1=0.51, coverage 1.00, purity 0.34), identical to the supertype-level value because this is the dominant child. It is the only cluster in the cohort with both dLGN shell location and excitatory neurotransmitter, and carries Calb1 (3.28) and Necab1 (2.83), but it is equally the target of core relay cells, so it represents the dLGN relay population broadly rather than the shell specifically.

**Concerns**
- Shell and core cells share this cluster, so the mapping is to a broader population than the classical shell type.
- Location is approximate (`region_fraction_100um: 0.419`, strict `region_fraction: 0.181`; boundary scatter; weak counter-evidence).
- Same dissection-enrichment source and platform caveats as for the supertype.

**What would upgrade confidence:** evidence that the cluster's shell-located cells differ from its core-located cells (for example spatially resolved Calb1 and Pvalb expression within the cluster), or a shell-specific transfer source.

<details>
<summary>### Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| — | 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655] | 8341 | 🟡 MODERATE | Shell cells transfer here, F1=0.51 | Primary |
| 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650] | 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655] | 8341 | 🔴 LOW | Shared with core cells | Secondary |
| — | 0872 SCsg Gabrr2 Gaba_1 [CS20230722_SUPT_0872] | 5355 | 🔴 REFUTED | Superior colliculus, not dLGN | Eliminated (wrong region, GABAergic collicular type) |

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The dLGN shell relay neuron (definition basis CLASSICAL_ANATOMICAL) is an excitatory [1], [2] thalamocortical relay cell located in the dorsolateral shell of dLGN, Dorsal part of the lateral geniculate complex, shell [MBA:496345664] [1]–[7], with Calb1 and Necab1 as graded defining markers [4] and a layer 1 projection to Primary visual area, layer 1 [MBA:593] [1], [6], [7].

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE182211 (derived relabel of the Bakken et al. 2021 glutamatergic LGd cluster by dissection region: "LGd shell", 330 cells, versus "LGd core", 682 cells) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells; F1 scored with `annotation-transfer score` at bootstrap threshold 0.8 against labels_coreshell.json |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 2187 (filtered to 1012) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1/manifest.yaml) |
| Script (external) | ../at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1/README.md (86bfcc0, branch base; run 2026-11-17) |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1/f1_matrix.csv) |
| Query normalisation | raw counts |
| Caveats | Derived relabel scored apart from the published labels by design; each label is a dissection enrichment along a continuous gradient. Core cells (97.2%) and shell cells (99.7%) land in the same cluster, so F1 (0.80 core, 0.51 shell) reflects the 2:1 core to shell cell ratio and not a separate shell target. Purity is within LGd cells only. SMART-seq v4 read counts are compared with a UMI reference without gene-length correction. |

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

*Generated by evidencell `b939968` at 2026-12-01T11:12:52+00:00 from [kb/graphs/thalamus/dlgn_shell_relay_neuron.yaml](kb/graphs/thalamus/dlgn_shell_relay_neuron.yaml).*

**Evidence base table**

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_dlgn_shell_relay_neuron_to_CS20230722_SUPT_0655 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | [4] |
| edge_dlgn_shell_relay_neuron_to_CS20230722_CLUS_2650 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | [4] |
| edge_dlgn_shell_relay_neuron_to_CS20230722_SUPT_0872 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | — |

</details>

---

## Discussion

**Primary mapping:** dLGN shell relay neuron → 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655] at MODERATE confidence. Key support: annotation transfer from dissected shell cells and shared Calb1 and Necab1 expression. Key caveats: shell and core relay cells land on the same cluster (the atlas does not resolve the core to shell axis) and approximate soma location.

The Cell Ontology has no specific term for this population; thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] is the closest ancestor. Searched CL for geniculate, relay, thalamic, thalamocortical and koniocellular terms. CL:4023068 (excitatory neuron with soma in the thalamic complex) contains the type and is the most specific such term. CL:4023187 koniocellular cell (neuron in a koniocellular layer of the LGN; primate-oriented) overlaps the calbindin-positive shell but is defined by layer, and mouse shell is not established as koniocellular layers, so it was not chosen as a containing term. EXACT would need a CL term for dLGN shell relay neuron.

### Proposed experiments and follow-ups

- **Shell-specific annotation transfer.** What: transfer a source that targets shell relay cells directly (for example retrograde-labelled L1-projecting dLGN neurons, or Calb1-defined cells) to WMBv1 CCN20230722. Target: F1 of at least 0.75 for a cluster or supertype distinct from the core's target. Expected output: AnnotationTransferEvidence. Resolves: whether the shell is separable from the core in WMBv1 (open question 1); the completed dissection-based run already showed that dissection labels alone do not separate them, so a different source is required.
- **Spatial check within the shared cluster.** What: compare the soma positions and Calb1, Pvalb and Necab1 expression of cells in the shared cluster between the shell and core zones. Target: a significant shell-to-core expression difference within the cluster. Expected output: refinement of property comparisons for the cluster edge. Resolves: open questions 1 and 2.

### Open questions

1. Is the dLGN shell resolvable from the core at any WMBv1 level? Current transfer places both on one cluster, consistent with graded rather than discrete populations.
2. Are Calb1 and Necab1 graded across the child clusters of 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655]?
3. Is a direction-selective or W-like subpopulation within the shell (the shell is enriched for, but not exclusive to, W-like relay cells [5]) represented by a distinct atlas cluster?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Monavarfeshani et al. 2017 | [28965517](https://pubmed.ncbi.nlm.nih.gov/28965517/) | soma location, NT, L1 target |
| [2] | Stebbins et al. 2026 | [41814933](https://pubmed.ncbi.nlm.nih.gov/41814933/) | soma location, NT |
| [3] | Leiwe et al. 2016 | [26727264](https://pubmed.ncbi.nlm.nih.gov/26727264/) | soma location |
| [4] | Bakken et al. 2021 | [34473054](https://pubmed.ncbi.nlm.nih.gov/34473054/) | markers, soma location, annotation transfer source |
| [5] | Krahe et al. 2011 | [22131405](https://pubmed.ncbi.nlm.nih.gov/22131405/) | soma location |
| [6] | Huang et al. 2023 | [37913772](https://pubmed.ncbi.nlm.nih.gov/37913772/) | soma location, L1 target |
| [7] | Roth et al. 2015 | [26691828](https://pubmed.ncbi.nlm.nih.gov/26691828/) | soma location, L1 target |

---

<!-- verdict-block-start: edge_dlgn_shell_relay_neuron_to_CS20230722_SUPT_0655 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.55
  relationship: skos:broadMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Dissected shell cells transfer to CS20230722_SUPT_0655 (F1=0.51 in at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1) and Calb1 and Necab1 are both enriched there (2 of 2 markers CONSISTENT); core-dissected cells land on the same target, so the type is a part of a broader supertype.
  reconciliation_note: >
    Paired with edge_dlgn_shell_relay_neuron_to_CS20230722_CLUS_2650, the dominant child cluster of CS20230722_SUPT_0655; shell and core cells share both targets, so the shell cannot be resolved from the core. Location is approximate (region_fraction_100um: 0.419).
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Shell-dissected and core-dissected cells land on the same target (CS20230722_SUPT_0655), so the F1 of 0.51 reflects the core to shell cell ratio and not a shell-specific match.
    - caveat_type: MERFISH_REGISTRATION_UNCERTAINTY
      description: "Soma location is approximate (region_fraction_100um: 0.419; strict region_fraction 0.181), with cells spread across the thalamus, the whole dLGN and the core."
    - caveat_type: SINGLE_DATASET
      description: The only annotation transfer source is a dissection-derived relabel of one dataset, with read-count data mapped against a UMI reference.
  proposed_experiments:
    - Annotation transfer of a shell-specific source (retrograde-labelled L1-projecting dLGN neurons or Calb1-defined cells) to CCN20230722, targeting F1 of at least 0.75 for a target distinct from the core's.
    - Compare Calb1, Necab1 and Pvalb expression across child clusters of CS20230722_SUPT_0655 to test for a graded shell to core axis.
  unresolved_questions:
    - Is the dLGN shell resolvable from the core at any WMBv1 level, given both land on CS20230722_CLUS_2650?
    - Are Calb1 and Necab1 graded across the child clusters of CS20230722_SUPT_0655?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_shell_relay_neuron_to_CS20230722_CLUS_2650 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.4
  relationship: skos:broadMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] CS20230722_CLUS_2650 is the dominant child cluster for dissected shell cells (F1=0.51 in at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1) with Calb1 and Necab1 present (2 of 2 markers CONSISTENT), but core-dissected cells land here as well, so it represents the broader relay population.
  reconciliation_note: >
    Paired with edge_dlgn_shell_relay_neuron_to_CS20230722_SUPT_0655; the cluster-level and supertype-level F1 are identical because CS20230722_CLUS_2650 is the dominant child. Boundary location scatter (region_fraction_100um: 0.419).
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Shell and core relay cells share CS20230722_CLUS_2650, so the cluster is broader than the classical shell type.
    - caveat_type: MERFISH_REGISTRATION_UNCERTAINTY
      description: "Soma location is approximate (region_fraction_100um: 0.419; strict region_fraction 0.181)."
    - caveat_type: SINGLE_DATASET
      description: The only annotation transfer source is a dissection-derived relabel of one dataset.
  proposed_experiments:
    - Compare soma position and Calb1, Pvalb and Necab1 expression of shell-located and core-located cells within CS20230722_CLUS_2650 using spatially resolved data.
  unresolved_questions:
    - Do shell-located cells in CS20230722_CLUS_2650 differ from core-located cells in expression?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_shell_relay_neuron_to_CS20230722_SUPT_0872 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] CS20230722_SUPT_0872 is a superior colliculus type with almost no cells near the dLGN shell (region_fraction_100um: 0.053) and no shell cells transferring to it.
  caveats:
    - caveat_type: DISCORDANT_ANATOMY
      description: "Cells of CS20230722_SUPT_0872 lie in the superior colliculus, not the dLGN (region_fraction_100um: 0.053)."
  unresolved_questions: []
```
<!-- verdict-block-end -->
