# Anterior Thalamic Nuclei (ATN) Excitatory Projection Neuron — WMBv1 Mapping Report
*2026-11-11 · Source: `kb/graphs/thalamus/anterior_thalamic_nucleus_excitatory_neuron.yaml`*

---

## Introduction

The anterior thalamic nuclei (ATN) are the anterodorsal (AD), anteroventral (AV) and anteromedial (AM) nuclei, a Papez-circuit component whose excitatory projection neurons link hippocampal-formation, mammillary and cortical circuits. This node is the shared scaffold for the three nucleus-level neurons; mapping it to the WMBv1 taxonomy asks where the ATN as a whole sits in the atlas hierarchy, and how much of it any single atlas type can claim.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments. This matters here because ATN neurons project widely to retrosplenial, cingulate and presubicular cortex; those targets say nothing about where the somata sit.

| Property | Value | References |
|---|---|---|
| Soma location | anterior nuclear group [UBERON:0002788]; anterodorsal nucleus of thalamus [UBERON:0002679]; anteroventral nucleus of thalamus [UBERON:0002685]; anteromedial nucleus of thalamus [UBERON:0002681] | [1], [2], [3], [4], [5], [6] |
| NT | excitatory (glutamatergic) | [1], [2], [4], [7] |
| Markers | Slc17a6 (vGluT2); Sox2; Cadm1 | [7]; [2]; [2] |
| Cell Ontology | thalamic excitatory neuron (CL:4023068), BROAD | — |

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Soma location:** single-cell and spatial transcriptomics with in situ hybridization, three excitatory clusters matching AD, AV and AM · mouse · [1]
  > we identify three discrete excitatory cell-type clusters that correspond to the known nuclei of the ATN
  > — Kapustina et al. 2024, Anterior thalamic nucleus excitatory neurons · [1] <!-- quote_key: 268122794_5c2e793b -->
- **Soma location:** classical anatomy · [3]
  > Classically it can be subdivided into three subnuclei, the anteromedial (AM), anterodorsal (AD) and anteroventral (AV) nuclei
  > — Weininger et al. 2019, Introduction · [3] <!-- quote_key: 67007873_77302731 -->
- **NT type:** projection-defined ATN types · [4]
  > all 13 projection-defined ATN cell types are glutamatergic neurons
  > — Hintiryan et al. 2025, Shared cellular properties of excitatory projection neurons across ATN · [4] <!-- quote_key: 279797062_9833fcee -->
- **NT type / Slc17a6:** review · [7]
  > TC neurons are positive for the excitatory neurotransmitter transporter 2 (vGluT2)
  > — Clascá et al. 2012, Developmental origin and maturation of excitatory ATN neurons · [7] <!-- quote_key: 23594973_a7fbdba3 -->
- **Sox2:** developmental trajectory of the Shh-responsive thalamic lineage · mouse · [2]
  > The expression of Sox2 was ubiquitous in the progenitors and was preserved throughout the cTh.N1 population
  > — Govek et al. 2022, Developmental origin and maturation of excitatory ATN neurons · [2] <!-- quote_key: 254404676_945613ab -->
- **Cadm1:** same lineage · mouse · [2]
  > The expression of Cadm1 was initiated in a subset of early cTh.N1 post-mitotic cells and preserved in the thalamic nuclei that derive from this population
  > — Govek et al. 2022, Developmental origin and maturation of excitatory ATN neurons · [2] <!-- quote_key: 254404676_f2ac5044 -->
</details>

Cell Ontology mapping: thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] (BROAD).

---

## Results

Annotation transfer of microdissected anterior thalamic cells (Kapustina 2024, GEO:GSE227627; one pooled "ATN" source group) places the ATN squarely in the thalamic glutamatergic class (18 TH Glut, F1=0.98), and at finer levels most strongly on the anteroventral lineage, 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] (F1=0.68; see property comparison table). Because the source group spans AD, AV and AM by design, the finer-level scores measure how much of the dissected ATN falls in each atlas type, not how well any one type represents the ATN; a second, AM-dominant supertype, 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662], takes a further share (see tables below).

The run reports that 850 of the cells passing the class-level threshold map to the thalamic glutamatergic class, that the source group is a mixture of nuclei (and a few neighbouring-nucleus edge catches), and that AD is under-represented relative to its anatomical share, so AD-related numbers are thin.

![Filtered AT figure for anterior thalamic nucleus excitatory neuron](figures/f1_for_anterior_thalamic_nucleus_excitatory_neuron.png)

*F1 across taxonomy levels for the Kapustina et al. 2024 pooled "ATN" source group (AD, AV and AM dissected together). Nodes show F1, **Purity** (Pur) and **Coverage** (Cov) as three cells, each coloured by its own value. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. The source contains only ATN cells, so Purity is 1.0 at every target and only Coverage discriminates. The n in the panel title counts cells whose cluster-level assignment passed the 0.8 bootstrap threshold; clusters holding under 5% of them are not drawn. A level missing from a chain has the same purity and coverage as the level next to it (to within 0.01) and is folded into it. The anteroventral branch (0642) takes the largest share; the AD branch (0641) is thin, as noted above. MapMyCells run with raw normalization.*

### 0642 AV Col27a1 Glut_1 · 🟡 LOW (supertype, with best child cluster)

Marker expression, soma-location registration and annotation transfer from microdissected ATN cells (Kapustina 2024) support placing the AV-dominated portion of the ATN in 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] (F1=0.68 at supertype level, `at_run_20261117_kapustina2024_atn_mmc_wmbv1`); this is a mapping of part of the ATN onto the atlas type, not an equivalence. Within the supertype, 2615 AV Col27a1 Glut_1 [CS20230722_CLUS_2615] is the leading child cluster (F1=0.46) ahead of 2616 AV Col27a1 Glut_1 [CS20230722_CLUS_2616] (F1=0.42); the two share the same supertype, and annotation transfer is distributed across them rather than concentrated on one.

| Property | Classical | Supertype | Best cluster | Alignment |
|---|---|---|---|---|
| Soma location | anterior nuclear group [UBERON:0002788]; AD [UBERON:0002679]; AV [UBERON:0002685]; AM [UBERON:0002681] | Thalamus [MBA:549] count_100um=1722; Anteroventral nucleus of thalamus [MBA:255] count_100um=1572 | Thalamus [MBA:549] count_100um=821; Anteroventral nucleus of thalamus [MBA:255] count_100um=735; Lateral dorsal nucleus of thalamus [MBA:155] count_100um=379 (CLUS_2615) | SUPT: CONSISTENT; CLUS: CONSISTENT |
| NT type | excitatory (glutamatergic) | not asserted | Glut (CLUS_2615) | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Slc17a6 expression | defining marker | 9.23 | 9.22 (CLUS_2615) | CONSISTENT |
| Sox2 expression | defining marker | 5.36 | 4.63 (CLUS_2615) | SUPT: APPROXIMATE; CLUS: CONSISTENT |
| Cadm1 expression | defining marker | 7.69 | 7.93 (CLUS_2615) | CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

*(Of the two child clusters assessed, both are concordant for location and for Slc17a6 and Cadm1; Sox2 is concordant on CLUS_2615 and only approximate on CLUS_2616. Best match: CLUS_2615. Other children of the supertype were not assessed.)*

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas node location and cohort | Atlas metadata | PARTIAL | location CONSISTENT; region_fraction_100um=1.000 on the child clusters | atlas-internal |
| MapMyCells transfer of ATN (GEO:GSE227627) | Annotation transfer | PARTIAL | F1=0.68 (supertype); F1=0.46 (CLUS_2615) | — |

Marker provenance. Slc17a6 is cited to a review [7] rather than a primary study of ATN neurons, and the Clascá review itself notes that ATN relay neurons often carry low Gad1/Gad2 transcript without GABAergic protein, a caution for transcript-based neurotransmitter calls. Sox2 and Cadm1 are established in the cTh.N1 developmental trajectory [2], which also gives rise to VPM, VA/VL and VM, so neither is ATN-specific; Sox2 ranks low within its cohort on the leading child (cohort percentile 0.091 on CLUS_2615, 0.455 on CLUS_2616). No atlas-metadata marker disagreement is recorded on these edges. A targeted search for ATN-specific markers on AV, AM and AD neurons would give the mapping more discriminating support than these shared scaffold markers.

**Concerns**
- Annotation transfer is distributed across child clusters (cluster-level F1 below 0.5), and the pooled source group is a mixture of nuclei, so the supertype F1 is not an AV-specific result.
- The ATN scaffold is broader than the atlas type: AM-dominant and other supertypes absorb part of the source group.
- Single source dataset, adult wild-type mice, hand-picked cells; per-cell nucleus labels are not deposited.

**What would upgrade confidence:** annotation transfer with nucleus-resolved source labels (AD, AV, AM) from the Kapustina data, targeting F1 of at least 0.75 at supertype level for AV, would turn this into direct AnnotationTransferEvidence for the AV child node; mapping at class level is a separate, stronger question.

### 0662 TH Prkcd Grin2c Glut_9 · 🟡 LOW

Soma registration in the anteromedial nucleus and a smaller share of annotation transfer (F1=0.38; see table) place the AM-dominant part of the ATN in 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662], at low confidence because the pooled source group does not resolve AM.

| Property | Classical | Supertype | Best cluster | Alignment |
|---|---|---|---|---|
| Soma location | anterior nuclear group [UBERON:0002788]; AD [UBERON:0002679]; AV [UBERON:0002685]; AM [UBERON:0002681] | Thalamus [MBA:549] count_100um=1348; Anteromedial nucleus [MBA:127] count_100um=1149; Anteromedial nucleus, dorsal part [MBA:1096] count_100um=940 | not assessed | CONSISTENT |
| NT type | excitatory (glutamatergic) | not asserted | not assessed | NOT_ASSESSED |
| Slc17a6 expression | defining marker | 9.57 | not assessed | CONSISTENT |
| Sox2 expression | defining marker | 5.15 | not assessed | APPROXIMATE |
| Cadm1 expression | defining marker | 8.23 | not assessed | CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

*(Child-cluster breakdown not assessed — see proposed experiments.)*

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas node location and cohort | Atlas metadata | PARTIAL | location CONSISTENT | atlas-internal |
| MapMyCells transfer of ATN (GEO:GSE227627) | Annotation transfer | PARTIAL | F1=0.38 (supertype) | — |

**Concerns**
- Transfer coverage at supertype level is low (F1 below 0.5) and the pooled source label cannot separate AM from adjacent medial nuclei.
- The same shared scaffold-marker caveats as above apply (Sox2 approximate, markers not ATN-specific).

**What would upgrade confidence:** annotation transfer with an AM-resolved source label; the AM child node holds the AM-specific markers.

<details>
<summary>### Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| — | 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] | 7531 | 🟡 LOW | AV supertype holds about half the ATN source cells | Primary |
| 2615 AV Col27a1 Glut_1 [CS20230722_CLUS_2615] | 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] | 3666 | 🟡 LOW | Leading child cluster, scattered transfer | Secondary |
| — | 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662] | 2900 | 🟡 LOW | AM-region supertype, minor transfer share | Supports broader mapping |
| 2616 AV Col27a1 Glut_1 [CS20230722_CLUS_2616] | 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] | 3865 | 🟡 LOW | Sibling of leading cluster, weaker transfer | Eliminated (weaker sibling child cluster) |
| 5237 Astroependymal NN_1 [CS20230722_CLUS_5237] | 1169 Astroependymal NN_1 | 329 | 🔴 REFUTED | Non-neuronal, Slc17a6 near zero | Eliminated (non-neuronal) |
| 5238 Astroependymal NN_1 [CS20230722_CLUS_5238] | 1169 Astroependymal NN_1 | 57 | 🔴 REFUTED | Non-neuronal, Slc17a6 near zero | Eliminated (non-neuronal) |
| 5257 Ependymal NN_1 [CS20230722_CLUS_5257] | 1175 Ependymal NN_1 [CS20230722_SUPT_1175] | 402 | 🔴 REFUTED | Ventricular, Slc17a6 near zero | Eliminated (ependymal, wrong location) |
| — | 1160 Astro-NT NN_2 [CS20230722_SUPT_1160] | 139205 | 🔴 REFUTED | Brain-wide astrocytes, no ATN cells | Eliminated (non-neuronal) |
| — | 1175 Ependymal NN_1 [CS20230722_SUPT_1175] | 2981 | 🔴 REFUTED | Ventricular, Slc17a6 near zero | Eliminated (ependymal, wrong location) |
| — | 1176 Ependymal NN_2 [CS20230722_SUPT_1176] | 278 | 🔴 REFUTED | Choroid plexus/ventricle location | Eliminated (ependymal, wrong location) |

</details>

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The ATN excitatory projection neuron is defined on a CLASSICAL_ANATOMICAL basis: glutamatergic (excitatory) neurons [1], [2], [4], [7] with soma in the anterior nuclear group and its AD, AV and AM nuclei [1]–[6], carrying the defining markers Slc17a6 [7], Sox2 [2] and Cadm1 [2].

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE227627 (Kapustina et al. 2024 ATN microdissected cells, scored as one label "ATN") |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells local (cell_type_mapper v1.7.5, hierarchical, default parameters, raw normalization) |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 1216 (filtered to 912) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_kapustina2024_atn_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_kapustina2024_atn_mmc_wmbv1/manifest.yaml) |
| Script (external) | README.md |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_kapustina2024_atn_mmc_wmbv1/f1_matrix.csv) |
| Caveats | Single-label run, so purity is 1.0 by construction and F1 reduces to coverage; class-level coverage is the robust read-out. The label is a mixture of nuclei by design, with AD under-represented. No QC filter was published with the deposited files (the 1,000-gene cut is ours). Adult wild-type mice, hand-picked cells; dissociation stress genes likely present. |

**Atlas data sources.** WMBv1 (CCN20230722); expression from precomputed_stats_ABC_revision_230821.h5.

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

*Generated by evidencell `b939968` at 2026-12-01T11:13:08+00:00 from [kb/graphs/thalamus/anterior_thalamic_nucleus_excitatory_neuron.yaml](kb/graphs/thalamus/anterior_thalamic_nucleus_excitatory_neuron.yaml).*

<details>
<summary>Evidence base table</summary>

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0642 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; GEO:GSE227627 |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2615 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; GEO:GSE227627 |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0662 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; GEO:GSE227627 |
| edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2616 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; GEO:GSE227627 |
| edges to CLUS_5237, CLUS_5238, CLUS_5257, SUPT_1160, SUPT_1175, SUPT_1176 | ATLAS_METADATA; ANNOTATION_TRANSFER | class-level transfer only (F1 0 on the non-neuronal class) | atlas-internal; GEO:GSE227627 |

</details>
</details>

---

## Discussion

**Primary mapping:** Anterior Thalamic Nuclei (ATN) excitatory projection neuron → 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] at LOW confidence. Key support: annotation transfer from microdissected ATN cells and location registration in the anteroventral nucleus. Key caveats: the transfer is distributed across clusters and the pooled source label mixes nuclei, so the supertype is a part of the ATN, not equivalent to it.

The Cell Ontology has no specific term for this population; thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] is the closest ancestor. Nucleus-specific subset of CL thalamic excitatory neuron; no ATN-specific CL term found. Mapping confidence MEDIUM. The class-level result (the ATN falls in 18 TH Glut, F1=0.98) is consistent with that broad CL term, whereas no single supertype can represent the ATN scaffold.

### Proposed experiments and follow-ups

- **Nucleus-resolved annotation transfer.** What: re-score the Kapustina 2024 dataset (GEO:GSE227627) with per-nucleus source labels (AD, AV, AM). Target: F1 of at least 0.75 at supertype level for the matching supertype of each nucleus. Expected output: AnnotationTransferEvidence on each nucleus-level child node. Resolves: the mixed-source limitation affecting the supertype edges 0642 and 0662 (question 1). The deposited files carry no per-cell nucleus label, so this requires the authors' cluster assignments.
- **ATN-specific marker evidence.** What: evidence extraction of AD, AV and AM markers (on the child nodes) and a targeted check of Sox2 and Cadm1 specificity within the thalamic glutamatergic class. Expected output: LiteratureEvidence / marker comparisons. Resolves: question 2.

### Open questions

1. Which atlas supertype corresponds to AD and to AM, given that the pooled source label under-samples AD and leaves AM unresolved? (the three primary candidates)
2. Are Sox2 and Cadm1, shared cTh.N1-lineage markers, informative for the ATN scaffold, or should they be replaced by nucleus-specific markers on the child nodes?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Kapustina et al. 2024 | [38427564](https://pubmed.ncbi.nlm.nih.gov/38427564/) | soma location |
| [2] | Govek et al. 2022 | [36476860](https://pubmed.ncbi.nlm.nih.gov/36476860/) | soma location |
| [3] | Weininger et al. 2019 | [30833890](https://pubmed.ncbi.nlm.nih.gov/30833890/) | soma location |
| [4] | Hintiryan et al. 2025 | [40593635](https://pubmed.ncbi.nlm.nih.gov/40593635/) | soma location |
| [5] | https://doi.org/10.1101/2023.05.01.538832 | — | soma location |
| [6] | https://doi.org/10.1101/2025.09.30.679413 | — | soma location |
| [7] | Clascá et al. 2012 | [22606998](https://pubmed.ncbi.nlm.nih.gov/22606998/) | neurotransmitter type |

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0642 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.45
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Annotation transfer of the pooled ATN source group in at_run_20261117_kapustina2024_atn_mmc_wmbv1 lands on CS20230722_SUPT_0642 with F1=0.68; location is CONSISTENT and 2 of 3 markers CONSISTENT. The atlas type is narrower than the ATN scaffold (AD and AM fall elsewhere), so the call is a narrow match at low confidence.
  reconciliation_note: >
    Paired with the best child-cluster edge under this supertype; the source label mixes AD, AV and AM, so supertype F1 describes the AV-dominated share of the ATN, not an AV-only result. Cluster-level transfer is distributed across sibling clusters.
  caveats:
    - caveat_type: TAXONOMY_LEVEL_MISMATCH
      description: The classical ATN node spans three nuclei while this supertype is AV-dominated; only part of the ATN is represented.
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Annotation transfer is spread across child clusters, with cluster-level F1 below 0.5.
    - caveat_type: SINGLE_DATASET
      description: All annotation transfer evidence comes from one microdissected dataset with a pooled source label.
  proposed_experiments:
    - Annotation transfer not yet resolved by nucleus - retrieve GEO:GSE227627, score nucleus-resolved source labels (AD, AV, AM) against CCN20230722, and attach the AnnotationTransferEvidence to the nucleus-level child nodes; target F1 of at least 0.75 at supertype level.
  unresolved_questions:
    - Which atlas supertype corresponds to AD and to AM, given the pooled ATN source label under-samples AD and leaves AM unresolved?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2615 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.35
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] CS20230722_CLUS_2615 leads the child clusters under its supertype in at_run_20261117_kapustina2024_atn_mmc_wmbv1 with F1=0.46; location is CONSISTENT and 3 of 3 markers CONSISTENT. Transfer is scattered across sibling clusters, so this is a low-confidence narrow match.
  reconciliation_note: >
    Paired with the parent supertype edge, which carries the AV-dominated mapping; this child is the leading cluster of several that share the transfer.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Cluster-level F1 is below 0.5; source cells are scattered across sibling clusters.
    - caveat_type: TAXONOMY_LEVEL_MISMATCH
      description: The pooled ATN source label spans several nuclei, so a single AV cluster cannot represent it.
  proposed_experiments:
    - Annotation transfer with nucleus-resolved source labels from GEO:GSE227627, targeting cluster-level F1 of at least 0.5 for AV.
  unresolved_questions:
    - Does the transfer scatter across the AV clusters reflect subtype structure within AV or noise in the pooled source label?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0662 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:WEAKEST] CS20230722_SUPT_0662 receives a minor share of the pooled ATN source group in at_run_20261117_kapustina2024_atn_mmc_wmbv1 (F1=0.38); location is CONSISTENT and 2 of 3 markers CONSISTENT. It is the AM-region supertype, so it is a plausible narrow match for the AM portion of the ATN at low confidence.
  reconciliation_note: >
    Secondary to the AV-dominated supertype; the pooled source label cannot resolve AM from adjacent medial nuclei.
  caveats:
    - caveat_type: TAXONOMY_LEVEL_MISMATCH
      description: Only the AM portion of the ATN scaffold is represented by this supertype.
    - caveat_type: SINGLE_DATASET
      description: Supported only by one pooled-label annotation transfer run.
  proposed_experiments:
    - Annotation transfer with an AM-resolved source label from GEO:GSE227627 against CCN20230722, targeting F1 of at least 0.5 at supertype level.
  unresolved_questions:
    - Is the AM portion of the ATN carried by this supertype alone or also by neighbouring medial thalamic supertypes?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2616 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.25
  rationale: >
    [tier:CUT] CS20230722_CLUS_2616 is a weaker sibling of the leading AV child cluster, with lower transfer coverage (F1=0.42).
  unresolved_questions:
    - Whether CS20230722_CLUS_2616 and its sibling child cluster are distinct AV subtypes is not resolved.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5238 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] CS20230722_CLUS_5238 is an astroependymal non-neuronal cluster with Slc17a6 near zero and no annotation transfer from the ATN source group.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5237 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] CS20230722_CLUS_5237 is an astroependymal non-neuronal cluster with Slc17a6 near zero and no annotation transfer from the ATN source group.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5257 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] CS20230722_CLUS_5257 is an ependymal cluster located around the ventricles, with Slc17a6 near zero and no annotation transfer from the ATN source group.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_1160 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.01
  rationale: >
    [tier:CUT] CS20230722_SUPT_1160 is a brain-wide astrocyte supertype with Slc17a6 near zero and no annotation transfer from the ATN source group.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_1175 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.01
  rationale: >
    [tier:CUT] CS20230722_SUPT_1175 is an ependymal supertype around the ventricles, with Slc17a6 near zero and no annotation transfer from the ATN source group.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterior_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_1176 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.01
  rationale: >
    [tier:CUT] CS20230722_SUPT_1176 is an ependymal supertype at the ventricles and choroid plexus, with Slc17a6 near zero and no annotation transfer from the ATN source group.
```
<!-- verdict-block-end -->
