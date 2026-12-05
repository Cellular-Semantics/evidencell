# dLGN Core Relay Neuron — WMBv1 Mapping Report
*2026-11-25 · Source: `/Users/do12/Documents/GitHub/evidencell_content/evidencell_2/kb/graphs/thalamus/dlgn_core_relay_neuron.yaml`*

---

## Introduction

Excitatory thalamocortical relay cells make up the large majority of neurons in the mouse dorsal lateral geniculate nucleus (dLGN) and carry retinal input to primary visual cortex. The ventromedial core of the nucleus is occupied mainly by X-like and Y-like relay cells, in contrast to the W-like cells of the dorsolateral shell [1][2][3]. Whether this anatomically defined core population has a distinct transcriptomic counterpart in the whole-mouse-brain atlas determines how core relay neurons can be anchored to atlas clusters.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments. This matters here because dLGN relay axons terminate densely in layer 4 of primary visual cortex [5]; the atlas places the soma, not the terminal field, so only the dLGN core location is used for matching.

| Property | Value | References |
|---|---|---|
| Soma location | Dorsal part of the lateral geniculate complex, core [MBA:496345668] (also recorded: Primary visual area, layer 4 [MBA:721], the axonal target in V1) | [1] [2] [3] [4] [5] [6] |
| NT | excitatory | [1] [2] |
| Markers | Pvalb (graded, enriched in core) | [4] |
| Negative markers | none recorded (Calb1 and Necab1 are lower in core than shell but not shown to be absent) | [4] |
| Neuropeptides | none recorded | — |
| Cell Ontology term | thalamic excitatory neuron (CL:4023068), BROAD | — |

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Soma location (core vs shell distribution):** literature review · mouse dLGN · [1]
  > Two main types of neurons exist in dLGN, both of which are innervated by retinal afferents. Principal neurons, or thalamocortical (TC) relay cells, are excitatory projection neurons that originate from the caudal progenitor domain within the thalamic ventricular zone (i.e., prosomer 2) (Altman et al., 1989)(Puelles et al., 2003)(Vue et al., 2007) during rodent embryogenesis. Ultimately TC progenitor cells differentiate into at least three morphologically distinct classes in nocturnal rodents-biconical X-like cells, symmetrical Y-like cells, and hemispheric W-like TC cells (Krahe et al., 2011)(Ling et al., 2012). These classes of TC relay cells closely resemble those reported in cats (Friedlander et al., 1981) and higher mammals (Irvin et al., 1993). Just as classes of relay cells are differentially distributed in cat and primate dLGN (Sherman, 1985;Nassi & Callaway, 2009), they are uniquely distributed in mouse dLGN: W-like cells occupy the dorsolateral shell of mouse dLGN and X-and Y-like cells occupy the ventromedial dLGN core (Krahe et al., 2011).
  > — Monavarfeshani et al. 2017, Structure, abundance, and anatomical location · [1] <!-- quote_key: 4601077_8f3fc6a4 -->
- **NT and soma location:** literature review · mouse dLGN · [2]
  > Principal retinorecipient neurons of mouse dLGN are thalamocortical relay cells (TRCs) (Guido, 2018). These excitatory neurons make up the majority (80%-90%) of neurons in dLGN and can be divided into three morphologically distinct types: W-like TRCs which are hemispheric in shape, X-like TRCs which are biconical in shape, and Y-like TRCs which are radially symmetrical in shape (Krahe et al., 2011). While axons from distinct types of RGCs appear to project into a "hidden" laminar organization within mouse dLGN (Martin, 2004)(Reese, 1988)(Hong et al., 2011), the three types of TRCs do not demonstrate clear laminar distribution. Instead, W- like cells occupy the shell region of dLGN, while X-and Y-like cells occupy the core of the mouse dLGN (Krahe et al., 2011).
  > — Stebbins et al. 2026, Structure, abundance, and anatomical location · [2] <!-- quote_key: 286491924_f2e9799b -->
- **Soma location (primary study):** relay-cell reconstruction · mouse dLGN · [3]
  > Y-like cells occupied a central core that also contained ipsilateral eye projections, whereas W-like cells were found along the perimeter of dLGN.
  > — Krahe et al. 2011 · [3] <!-- quote_key: 16328698_4dcf4944 -->
- **Soma location and Pvalb gradient (transcriptomic):** single-cell transcriptomics · mouse dLGN · [4]
  > Based on the dissection area as well as the differentially expressed genes, all glutamatergic cells from dLGN belong to a single cluster ‘dLGN’ (Figure 4A–C, Figure 4—figure supplement 1D). Cells within this cluster are not homogeneous, with the major axis of gene expression variation corresponding to the core vs. shell anatomical axis (Figure 4D, Supplementary file 5).
  > — Bakken et al. 2021, Results — Transcriptomic cell types in mouse dLGN, LP, and LGv · [4] <!-- quote_key: 237389962_45eeb70e -->

</details>

Cell Ontology mapping: thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] (BROAD).

---

## Results

Annotation transfer of dissection-defined dLGN core cells from a single-cell transcriptomic study of mouse dLGN (Bakken 2021) supports mapping the core relay population to the thalamic glutamatergic supertype 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655] and its single leading cluster 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650] (F1=0.795 at cluster level; see table and annotation transfer description below). The same dLGN shell dissection lands on the same cluster, so the atlas does not resolve the core/shell axis and the mapping is to a population broader than the core alone.

The source labels are dissection enrichments along a continuous gradient rather than discrete transcriptomic types [4], so the transfer evidence is best read as showing where the core cells go in the atlas, not as proof that the cluster is core-specific.

![Filtered AT figure for dLGN core relay neuron](figures/f1_for_dlgn_core_relay_neuron.png)

*F1 across taxonomy levels for the Bakken et al. 2021 "LGd core" dissection group (the "LGd shell" group of the same run is not drawn). Nodes show F1, **Purity** (Pur) and **Coverage** (Cov) as three cells, each coloured by its own value. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. Purity is measured against all glutamatergic dLGN cells in the run, so its shortfall from 1.0 is the shell-dissected cells landing on the same targets. The n in the panel title counts cells whose cluster-level assignment passed the 0.8 bootstrap threshold; clusters holding under 5% of them are not drawn. A level missing from a chain has the same purity and coverage as the level next to it (to within 0.01) and is folded into it. Here class 18 TH Glut folds into subclass 151, and supertype 0655 into cluster 2650. MapMyCells run with raw normalization on SMART-seq read counts.*

### 0655 TH Prkcd Grin2c Glut_2 · 🟡 MODERATE

Annotation transfer of microdissected dLGN core cells (SMART-seq v4 single-cell transcriptomics; Bakken 2021 [4]) and location and Pvalb alignment support a broad mapping of the core relay population onto supertype 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655] at MODERATE confidence (supertype F1=0.79; 97% of core cells mapped there). The supertype carries essentially all its cells in one cluster (8341 cells), so the supertype and the cluster describe the same population.

| Property | Classical | Supertype | Best cluster | Alignment |
|---|---|---|---|---|
| Soma location | Dorsal part of the lateral geniculate complex, core [MBA:496345668] | region_fraction_100um 0.511 (strict 0.221); Thalamus [MBA:549], dLGN [MBA:170] and dLGN core [MBA:496345668] all painted | same values as supertype (CLUS_2650) | SUPT: CONSISTENT; CLUS: CONSISTENT |
| NT type | excitatory | not asserted | Glut (CLUS_2650) | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Pvalb expression | defining marker | 3.08 (child-cluster coverage 1.000) | 3.08 (CLUS_2650) | CONSISTENT |
| Sex ratio | not documented | not available | not available (CLUS_2650) | NOT_ASSESSED |

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas region and cell counts for 0655 TH Prkcd Grin2c Glut_2 | Atlas metadata | PARTIAL | region_fraction_100um=0.511 | atlas-internal |
| Bakken 2021 LGd core to WMBv1 (MapMyCells) | Annotation transfer | SUPPORT | F1=0.79 at supertype | [4] |

*(Child-cluster breakdown: the supertype is carried by a single leading child cluster, CLUS_2650, with child-cluster coverage 1.000 for Pvalb; no other child cluster was assessed.)*

The core relay cells place in the atlas's thalamic glutamatergic subclass and supertype with high coverage, and Pvalb, the one defining marker recorded for core, is expressed at a high level, in line with its enrichment in the core and its association with primate M and P cells [4]. The relay cells' location overlaps the dLGN, but only about half of the supertype's cells fall within 100 µm of the dLGN core, so the supertype also draws on neighbouring thalamic territory.

**Marker evidence provenance.** Pvalb was established by single-cell transcriptomics of dissected dLGN (transcript level), but the study separates core and shell only by dissection, not by confirmed cell identity, and describes Pvalb as graded across dLGN rather than discrete [4]. The atlas lists Pvalb under the MERFISH panel category for CLUS_2650; this is a probe-panel annotation and not independent evidence of marker importance. No atlas annotation/expression discrepancy was found: Pvalb is well expressed (3.08).

**Concerns**
- The same atlas cluster receives 99.7% of dLGN shell cells, so the supertype cannot separate core from shell (see Discussion).
- Source labels are dissection enrichments; purity within the target is 0.66, reflecting the 2:1 core:shell cell ratio rather than specificity.
- Location is only partly concentrated in the dLGN core (region_fraction_100um 0.511, strict 0.221; boundary scatter with possible registration error, weak counter-evidence).
- Source data are SMART-seq v4 read counts against a UMI-based reference without gene-length correction.

**What would upgrade confidence:** annotation transfer from a source that separates core from shell by genetic or connectional identity (for example retrograde tracing from layer 4 of V1) rather than dissection, and a primary study testing Pvalb in morphologically identified X- and Y-like cells.

### 2650 TH Prkcd Grin2c Glut_2 · 🟡 MODERATE

Annotation transfer of microdissected dLGN core cells (Bakken 2021 [4]) and location and Pvalb alignment support a broad mapping of the core relay population to cluster 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650] (F1=0.795; 636 of 682 core cells), the leading child of the supertype 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655]. Because the supertype comprises this single leading cluster, the two edges report one population at two levels.

| Property | Classical | Supertype | Best cluster | Alignment |
|---|---|---|---|---|
| Soma location | Dorsal part of the lateral geniculate complex, core [MBA:496345668] | region_fraction_100um 0.511 (strict 0.221) | Thalamus [MBA:549], dLGN [MBA:170], dLGN core [MBA:496345668] (count_100um 1841) | CONSISTENT |
| NT type | excitatory | not asserted | Glut | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Pvalb expression | defining marker | 3.08 | 3.08 (cohort percentile 0.500) | CONSISTENT |
| Sex ratio | not documented | not available | not available | NOT_ASSESSED |

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas region and cell counts for 2650 TH Prkcd Grin2c Glut_2 | Atlas metadata | PARTIAL | region_fraction_100um=0.511 | atlas-internal |
| Bakken 2021 LGd core to WMBv1 (MapMyCells) | Annotation transfer | SUPPORT | F1=0.795 at cluster | [4] |

*(Concordance for the named cluster: Pvalb, glutamatergic identity and dLGN core location are all concordant on CLUS_2650; nothing in the atlas distinguishes it from the shell-derived cells, which land on the same cluster.)*

The cluster is the atlas's thalamic glutamatergic type for the Prkcd Grin2c lineage, and it also receives the shell cells; the annotation-transfer result is therefore consistent with the report that mouse dLGN relay neurons form a continuum rather than discrete types [4].

**Concerns**
- Same cluster receives 97.2% of core and 99.7% of shell cells; the core is not separately resolved.
- Location APPROXIMATE-level scatter: region_fraction_100um 0.511 with strict region_fraction 0.221 indicates soma near the dLGN core boundary rather than centred in it (boundary scatter; could reflect registration error; weak counter-evidence).
- Source labels are enrichments, not types; SMART-seq v4 against a UMI reference.

**What would upgrade confidence:** a source dataset or spatial transcriptomic study resolving core from shell cells, and tests of whether Pvalb-high versus Calb1/Necab1-high cells separate within this cluster.

### Candidates audited (full top-K)

<details>
<summary>Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650] | 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655] | 8341 | 🟡 MODERATE | Core cells land here, F1=0.795 | Primary |
| (supertype) | 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655] | 8341 | 🟡 MODERATE | Core cells land in supertype, F1=0.79 | Secondary |
| (supertype) | 0872 SCsg Gabrr2 Gaba_1 [CS20230722_SUPT_0872] | 5355 | 🔴 REFUTED | GABAergic collicular type | Eliminated (collicular GABAergic, no core cells) |

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** dLGN core relay neuron is a CLASSICAL_ANATOMICAL type: an excitatory thalamocortical relay neuron [1][2] with soma in the dLGN core [MBA:496345668] [1][2][3][4], defined by anatomy as the non-shell (calbindin-poor) part of the nucleus, with Pvalb as a graded, core-enriched marker [4].

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE182211 (derived "LGd core" / "LGd shell" labels on the Bakken 2021 glutamatergic dLGN cluster, split by dissection region) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells output re-scored with `annotation-transfer score` against labels_coreshell.json |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 2187 (filtered to 1012) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1/manifest.yaml) |
| Script (external) | ../at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1/README.md (86bfcc0 (branch base; run 2026-11-17)) |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1/f1_matrix.csv) |
| Caveats | Derived relabel scored apart from the published labels; core (97.2%) and shell (99.7%) cells land in the same cluster, so F1 (0.80 core, 0.51 shell) only reflects the 2:1 core:shell cell ratio; each label is a dissection enrichment, not a transcriptomic type; SMART-seq v4 read counts against a UMI reference with no gene-length correction. Query normalisation: raw. |

Per-level best targets for LGd core: class 18 TH Glut [CS20230722_CLAS_18] (F1=0.81), subclass 151 TH Prkcd Grin2c Glut [CS20230722_SUBC_151] (F1=0.81), supertype 0655 TH Prkcd Grin2c Glut_2 (F1=0.79), cluster 2650 TH Prkcd Grin2c Glut_2 (F1=0.795; Purity=0.66, Coverage=1.00 at class and subclass levels).

**Atlas data sources.** WMBv1 (CCN20230722), atlas precomputed stats: precomputed_stats_ABC_revision_230821.h5 (pseudobulk SHA-256: b21ca985652fb25f9608f99005139a40757133a76fbe845ae5b175c5c26a447b).

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

*Generated by evidencell `b939968` at 2026-12-01T11:12:49+00:00 from [kb/graphs/thalamus/dlgn_core_relay_neuron.yaml](kb/graphs/thalamus/dlgn_core_relay_neuron.yaml).*

**Evidence base table**

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_dlgn_core_relay_neuron_to_CS20230722_CLUS_2650 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal, [4] |
| edge_dlgn_core_relay_neuron_to_CS20230722_SUPT_0655 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal, [4] |
| edge_dlgn_core_relay_neuron_to_CS20230722_SUPT_0872 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal |

</details>

---

## Discussion

**Primary mapping:** dLGN core relay neuron → 2650 TH Prkcd Grin2c Glut_2 [CS20230722_CLUS_2650] at MODERATE confidence, paired with its supertype 0655 TH Prkcd Grin2c Glut_2 [CS20230722_SUPT_0655]. Key support: annotation transfer from dissected dLGN core cells and dLGN location with Pvalb expression. Key caveats: the dLGN shell maps to the same cluster, so the atlas does not resolve core from shell, and the location is only partly concentrated within the dLGN core.

The Cell Ontology has no specific term for this population; thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] is the closest ancestor. Searched CL for geniculate, relay, thalamic and thalamocortical terms; no term describes dLGN core relay neurons. CL:4023068 (excitatory neuron with soma in the thalamic complex) contains the type and is the most specific such term. EXACT would need a CL term for dLGN core relay neuron.

**Interpretation.** The biologically sensible reading is that the core relay neurons are a graded part of one thalamic glutamatergic population in the atlas, which also contains shell relay neurons. This agrees with the report that mouse dLGN relay neurons form a graded continuum rather than discrete transcriptomic types, with calcium-binding protein genes in opposing core and shell gradients [4].

### Proposed experiments and follow-ups

- **Core/shell-resolved reference data.** Obtain a dataset in which core and shell relay cells are separated by identity rather than microdissection (for example retrograde labelling from V1 layer 1 versus layer 4, or spatial transcriptomics across dLGN), score it against WMBv1, and attach the result as annotation-transfer evidence. Target: separate cluster- or supertype-level targets for core and shell, or a quantitative gradient (Pvalb versus Calb1/Necab1) within CLUS_2650. Resolves: whether the broad mapping can be narrowed.
- **Atlas-side gradient analysis.** Test whether cells of CLUS_2650 with high Pvalb versus high Calb1 and Necab1 differ in dLGN core versus shell spatial location in the atlas's MERFISH data; expected output is location evidence on the node.
- **Primary Pvalb evidence.** A targeted literature search for Pvalb in morphologically identified X- and Y-like core relay cells, to anchor the single defining marker beyond a transcriptomic gradient.

### Open questions

1. Does WMBv1 contain any cluster or supertype that is specific to dLGN core relay neurons, or is core only a graded sub-population of CS20230722_CLUS_2650 (shared with the shell)?
2. How much of the supertype's non-dLGN location (region_fraction_100um 0.511) reflects other thalamic nuclei versus registration error at the dLGN boundary?
3. Does the posterodorsal monocular domain suggested by Krahe et al. [3] separate from the central core in transcriptomic data?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Monavarfeshani et al. 2017 | [28965517](https://pubmed.ncbi.nlm.nih.gov/28965517/) | soma location |
| [2] | Stebbins et al. 2026 | [41814933](https://pubmed.ncbi.nlm.nih.gov/41814933/) | soma location |
| [3] | Krahe et al. 2011 | [22131405](https://pubmed.ncbi.nlm.nih.gov/22131405/) | soma location |
| [4] | Bakken et al. 2021 | [34473054](https://pubmed.ncbi.nlm.nih.gov/34473054/) | soma location |
| [5] | Huang et al. 2023 | [37913772](https://pubmed.ncbi.nlm.nih.gov/37913772/) | soma location |
| [6] | Roth et al. 2015 | [26691828](https://pubmed.ncbi.nlm.nih.gov/26691828/) | soma location |

<!-- verdict-block-start: edge_dlgn_core_relay_neuron_to_CS20230722_CLUS_2650 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.6
  relationship: skos:broadMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Annotation transfer of the dissected dLGN core cells (F1=0.79 at CS20230722_SUPT_0655, run at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1) places them on CS20230722_CLUS_2650 with Pvalb CONSISTENT; the same cluster also receives the dLGN shell cells, so the cluster is broader than the core.
  reconciliation_note: >
    Paired with edge_dlgn_core_relay_neuron_to_CS20230722_SUPT_0655: the supertype is carried by this single leading cluster, so both edges describe one population at two levels; core and shell are not separated by the atlas.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: Core and shell source labels both map to CS20230722_CLUS_2650, so the atlas does not resolve the core/shell axis; F1 reflects the core:shell cell ratio.
  proposed_experiments:
    - Obtain a source dataset separating dLGN core from shell by identity rather than dissection and score it against the atlas.
  unresolved_questions:
    - Does any WMBv1 node resolve dLGN core relay neurons separately from shell relay neurons?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_core_relay_neuron_to_CS20230722_SUPT_0655 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.55
  relationship: skos:broadMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] Annotation transfer of the dissected dLGN core cells reaches CS20230722_SUPT_0655 at F1=0.79 (run at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1) with Pvalb CONSISTENT and dLGN core location CONSISTENT; the supertype also holds shell cells, so it is broader than the core.
  reconciliation_note: >
    Paired with edge_dlgn_core_relay_neuron_to_CS20230722_CLUS_2650, the single leading child cluster of this supertype.
  caveats:
    - caveat_type: TAXONOMY_LEVEL_MISMATCH
      description: Shell cells map to the same supertype, so core is not separated from shell; NT type is not asserted at supertype level.
  proposed_experiments:
    - Obtain a source dataset separating dLGN core from shell by identity rather than dissection and score it against the atlas.
  unresolved_questions:
    - Does any WMBv1 node resolve dLGN core relay neurons separately from shell relay neurons?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_core_relay_neuron_to_CS20230722_SUPT_0872 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] CS20230722_SUPT_0872 is a GABAergic superior colliculus type; the core relay neuron is excitatory and no core cells transfer to it.
```
<!-- verdict-block-end -->
