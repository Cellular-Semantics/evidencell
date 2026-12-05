# Thalamic glutamatergic projection (thalamocortical relay) neuron — WMBv1 Mapping Report
*2026-11-11 · Source: `kb/graphs/thalamus/thalamic_glutamatergic_projection_neuron.yaml`*

---

## Introduction

Glutamatergic projection neurons of the thalamus proper relay sensory, motor, and cognitive information to cortex, and form a graded family rather than a single uniform type; the mapping asks how this family sits within the Allen Brain Cell Atlas taxonomy.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments. This matters here because the defining feature of the family is its cortical projection, which the atlas location fields cannot show; cortex-projection evidence enters only through the annotation transfer experiment.

| Property | Value | References |
|---|---|---|
| Soma location | dorsal thalamus [UBERON:0004703]; ventral lateral nucleus of thalamus [UBERON:0001925]; medial dorsal nucleus of thalamus [UBERON:0002739] | [1], [2], [3], [4], [5] |
| NT | glutamatergic | [6], [5], [2] |
| Markers | Slc17a6 (pan-type); Pvalb, Tnnt1, Calb1, Calb2, Necab1 (subpopulation / gradient markers) | Slc17a6 [5], [7], [8]; Pvalb [3], [9]; Tnnt1 [3]; Calb1 [4], [9]; Calb2 [3]; Necab1 [3] |
| Cell Ontology term | thalamic excitatory neuron (CL:4023068), BROAD | — |

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Soma location:** thalamic transcriptomic classes and nuclei · mouse · [2]
  > Glutamatergic neurons in thalamus proper form a single class (class 18 TH Glut), whereas habenula neurons belong to a distinct class (class 17 MH-LH Glut) (Figure S2B).
  > — Turner et al. 2025, Classification systems and naming conflicts · [2] <!-- quote_key: 282311854_83c180d9 -->
- **Markers (graded axis; Pvalb, Tnnt1, Calb2, Necab1):** single-cell RNA-seq with multiplexed in situ validation in retrogradely labelled thalamic neurons · mouse · [3]
  > Therefore, spatially organized transcriptomic differences can exist even within individual thalamic nuclei.
  > — Phillips et al. 2019, Classification systems and naming conflicts · [3] <!-- quote_key: 116905066_4cfb88d1 -->
- **Markers (Calb1, Pvalb as core/matrix):** reconstruction of Calb1-defined mediodorsal neurons · mouse · [4]
  > Whether the nice correspondence of intracellular calcium binding proteins and matrix/core neuron types translates to mouse remains unknown.
  > — Zhao et al. 2026, Molecular markers linked to classic core, matrix, and projection styles · [4] <!-- quote_key: 289441883_3e761209 -->
- **Slc17a6 / glutamatergic NT:** snRNA-seq of human medial thalamus · human · [7]
  > The thalamic excitatory neurons (ExN_Tha) predominantly expressed SLC17A6 (coding VGLUT2), whereas the cortical excitatory neurons (ExN_FrC) primarily expressed SLC17A7 (coding VGLUT1) (Supplementary Fig. 1a).
  > — Nishioka et al. 2026, Paraventricular and other midline glutamatergic neurons · [7] <!-- quote_key: 284543245_f2cc3213 -->
- **Slc17a6 (mediodorsal nucleus):** snRNA-seq of human mediodorsal thalamus · human · [5]
  > We identified excitatory neurons, marked by expression of SLC17A6 (VGluT2), inhibitory neurons, which comprised nearly 40% of neurons in our samples and expressed SOX14 -consistent with midbrain origin -and several non-neuronal populations (Fig. 1c; Supplementary data table 1).
  > — Schulmann et al. 2024, Major neuronal classes with soma in the mouse thalamic region · [5] <!-- quote_key: 272427114_aebcb418 -->

</details>

Cell Ontology mapping: thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] (BROAD).

---

## Results

Annotation transfer evidence from retrogradely labelled, manually dissected thalamocortical neurons (Phillips 2019; 1,952 cells from five cortical projection systems) supports mapping the family to the 18 TH Glut class (F1=0.996; run `at_run_20261127_phillips2019_pooled_mmc_wmbv1`), with most cells resolving to the 151 TH Prkcd Grin2c Glut subclass (F1=0.928; see property comparison tables). Resolution is lost below the subclass: the pooled cells spread across many supertypes and clusters (best supertype 0666 TH Prkcd Grin2c Glut_13 [CS20230722_SUPT_0666], F1=0.287), as expected for a family spanning many nuclei.

![Filtered AT figure for thalamic glutamatergic projection neuron](figures/f1_for_thalamic_glutamatergic_projection_neuron.png)

*F1 across taxonomy levels for the pooled Phillips et al. 2019 thalamocortical group (all five cortical projection systems in one source group). Nodes show F1, **Purity** (Pur) and **Coverage** (Cov) as three cells, each coloured by its own value. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. Nearly all scored cells belong to the source group, so Purity is 1.0 at every target and only Coverage discriminates. The n in the panel title counts cells whose cluster-level assignment passed the 0.8 bootstrap threshold; clusters holding under 5% of them are not drawn. A level missing from a chain has the same purity and coverage as the level next to it (to within 0.01) and is folded into it. Most cells fall on supertypes and clusters too small to draw, which is the loss of resolution below the subclass described above. MapMyCells run with raw normalization.*

### 18 TH Glut (class) · 🟡 MODERATE

Annotation transfer from cortex-projecting thalamic neurons across all five sampled projection systems (visual, motor, prefrontal, auditory, somatosensory) maps almost completely onto the 18 TH Glut class (coverage 0.991, F1=0.996, run `at_run_20261127_phillips2019_pooled_mmc_wmbv1`), and all six classical markers are consistent with the class (see tables). The call is moderate rather than high because the experiment pooled every cell under one label, so Purity is 1.0 at every target by construction and only coverage carries information; the pooled sample also under-represents midline and intralaminar nuclei. The class is the one Turner et al. describe as containing the glutamatergic neurons of thalamus proper, distinct from habenula neurons.

**Property alignment**

| Property | Classical | Atlas value | Alignment |
|---|---|---|---|
| Soma location | dorsal thalamus [UBERON:0004703]; ventral lateral nucleus of thalamus [UBERON:0001925]; medial dorsal nucleus of thalamus [UBERON:0002739] | Thalamus [MBA:549] (strict fraction 0.096, within 100 µm 0.16) | APPROXIMATE |
| NT type | glutamatergic | not asserted | NOT_ASSESSED |
| Slc17a6 expression | defining marker | 9.15 | CONSISTENT |
| Pvalb expression | defining marker | 0.92 | CONSISTENT |
| Tnnt1 expression | defining marker | 2.78 | CONSISTENT |
| Calb1 expression | defining marker | 6.59 | CONSISTENT |
| Calb2 expression | defining marker | 5.52 | CONSISTENT |
| Necab1 expression | defining marker | 6.93 | CONSISTENT |
| Sex ratio | not documented | not available | NOT_ASSESSED |

*(Child-cluster breakdown not assessed — see proposed experiments.)*

**Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Phillips 2019 retrograde-labelled thalamocortical neurons, MapMyCells | Annotation transfer | PARTIAL | F1 at class and subclass in text | [3] |
| Atlas region and cell counts | Atlas metadata | PARTIAL | region fractions in table | atlas-internal |

**Supporting evidence**
- Retrograde labelling from five cortical areas means every pooled cell is a thalamocortical projection neuron by design; 1,915 of them (99%) transfer confidently to this class [3].
- Atlas expression of Slc17a6 (9.81 in the leading cluster) and Necab1, Calb1 and Tnnt1 all fall in the upper range of their cohorts, as expected for glutamatergic thalamic relay cells; Calb2 is low in some clusters and high in others, matching its role as a gradient marker [3].

**Marker evidence provenance**
- Slc17a6 is the only pan-family marker; its sources [5], [7], [8] are human snRNA-seq studies, so mouse support rests on the atlas class annotation and this transfer experiment.
- Pvalb, Tnnt1, Calb2 and Necab1 are established in mouse by Phillips et al. as markers of profiles along a single axis, not of every member [3]; scoring them as universal is not appropriate.
- Calb1 and Pvalb as core/matrix markers are established in primates; whether the correspondence holds in mouse is unresolved [4].
- Atlas annotation/expression comparison: for the class, Slc17a6, Tnnt1, Calb1 and Necab1 are highly expressed among siblings but absent from the atlas metadata marker lists, so the atlas lists understate the family markers.

**Concerns**
- Location is APPROXIMATE (region_fraction_100um: 0.16): the class spans every thalamic nucleus, whereas the classical node names three specific regions *(note: the discordance is a consequence of comparing a whole-class distribution to a short region list, not of off-target cells)*.
- Purity carries no information in this single-label experiment (coverage only).

**What would upgrade confidence:** annotation transfer with nucleus-resolved source labels and a second independent dataset that includes midline and intralaminar nuclei; both would add AnnotationTransferEvidence with purity that actually discriminates.

### 151 TH Prkcd Grin2c Glut (subclass) · 🟡 MODERATE

The same annotation transfer evidence places 1,573 pooled cortex-projecting cells (coverage 0.865, F1=0.928) on the 151 TH Prkcd Grin2c Glut subclass, the largest component of the family in this sample; the subclass is narrower than the family, since 150 CM-IAD-CL-PCN Sema5b Glut, 149 PVT-PT Ntrk1, 153 MG-POL-SGN Nts and other subclasses receive the remaining confident cells. Five of six classical markers are consistent with the subclass; Calb2 is approximate (see tables).

**Property alignment**

| Property | Classical | Atlas value | Alignment |
|---|---|---|---|
| Soma location | dorsal thalamus [UBERON:0004703]; ventral lateral nucleus of thalamus [UBERON:0001925]; medial dorsal nucleus of thalamus [UBERON:0002739] | Thalamus [MBA:549] (strict fraction 0.087, within 100 µm 0.121) | APPROXIMATE |
| NT type | glutamatergic | Glut | CONSISTENT |
| Slc17a6 expression | defining marker | 9.19 | CONSISTENT |
| Pvalb expression | defining marker | 1.40 | CONSISTENT |
| Tnnt1 expression | defining marker | 5.15 | CONSISTENT |
| Calb1 expression | defining marker | 7.05 | CONSISTENT |
| Calb2 expression | defining marker | 3.63 | APPROXIMATE |
| Necab1 expression | defining marker | 7.04 | CONSISTENT |
| Sex ratio | not documented | not available | NOT_ASSESSED |

*(Child-cluster breakdown not assessed — see proposed experiments.)*

**Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Phillips 2019 retrograde-labelled thalamocortical neurons, MapMyCells | Annotation transfer | PARTIAL | F1 at class and subclass in text | [3] |
| Atlas region and cell counts | Atlas metadata | PARTIAL | region fractions in table | atlas-internal |

**Supporting evidence**
- 1,573 of 1,952 pooled cells map to this subclass with high bootstrap support (median bootstrap 1.0), from a dataset in which every cell was retrogradely labelled from cortex [3].
- Atlas expression of Pvalb, Tnnt1, Calb1, and Necab1 is concordant with the classical subpopulation markers (see table).

**Marker evidence provenance**
- Tnnt1 is highly expressed among this subclass's siblings but absent from its atlas metadata marker list, so atlas annotation understates it.
- Marker provenance for Pvalb, Tnnt1, Calb2 and Necab1 is a single primary study [3]; Calb1 relies on [4] and [9], the latter a review-style synthesis of core/matrix markers.

**Concerns**
- Location is APPROXIMATE (region_fraction_100um: 0.12); the atlas places the subclass mainly in ventral posteromedial and posterior complex nuclei, sensory-relay regions within the family but not named on the classical node *(note: interpretation from neuroanatomy)*.
- Only the major projection complex per cortical target was sampled, which inflates this subclass relative to the whole family [3].

**What would upgrade confidence:** annotation transfer from a dataset sampling midline and intralaminar nuclei to measure the family's share outside this subclass.

<details>
<summary>### Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 18 TH Glut class |  | 115401 | 🟡 MODERATE | AT F1=0.996 to class; 6 of 6 markers consistent | Primary |
| 151 TH Prkcd Grin2c Glut subclass |  | 68480 | 🟡 MODERATE | AT F1=0.928 to subclass; 1,573 cells | Secondary |
| 2635 CM-IAD-CL-PCN Sema5b Glut_1 [CS20230722_CLUS_2635] | 0649 CM-IAD-CL-PCN Sema5b Glut_1 | 3128 | 🔴 LOW | Class-level transfer only; cluster F1 negligible | Eliminated (one cluster; minor share of cells) |
| 2677 TH Prkcd Grin2c Glut_10 [CS20230722_CLUS_2677] | 0663 TH Prkcd Grin2c Glut_10 | 141 | 🔴 LOW | Parataenial/PVT-region cluster; few cells | Eliminated (one cluster; minor share of cells) |
| 2681 TH Prkcd Grin2c Glut_12 [CS20230722_CLUS_2681] | 0665 TH Prkcd Grin2c Glut_12 | 1275 | 🔴 LOW | Mediodorsal-region cluster; few cells | Eliminated (one cluster; minor share of cells) |
| 2682 TH Prkcd Grin2c Glut_12 [CS20230722_CLUS_2682] | 0665 TH Prkcd Grin2c Glut_12 | 324 | 🔴 LOW | Mediodorsal-region cluster; few cells | Eliminated (one cluster; minor share of cells) |
| 2684 TH Prkcd Grin2c Glut_13 [CS20230722_CLUS_2684] | 0666 TH Prkcd Grin2c Glut_13 | 326 | ⚪ UNCERTAIN | Only 1 pooled cell mapped; location discordant | Eliminated (single cluster; few cells, off-target location) |
| 146 LH Pou4f1 Sox1 Glut subclass |  | 2767 | ⚪ UNCERTAIN | Habenular subclass; no pooled transfer | Eliminated (lateral habenula; wrong structure) |
| 147 AD Serpinb7 Glut subclass |  | 720 | 🔴 LOW | Anterodorsal nucleus subclass; no pooled transfer | Eliminated (anterodorsal nucleus; separate type) |
| 150 CM-IAD-CL-PCN Sema5b Glut subclass |  | 13604 | 🔴 LOW | Intralaminar subclass; 4% coverage | Eliminated (minor subclass; low coverage) |
| 154 PF Fzd5 Glut subclass |  | 6788 | 🔴 LOW | Parafascicular subclass; coverage 0.2% | Eliminated (parafascicular subclass; near-zero coverage) |
| 0649 CM-IAD-CL-PCN Sema5b Glut_1 [CS20230722_SUPT_0649] |  | 5604 | 🔴 LOW | Intralaminar supertype; supertype F1 low | Eliminated (single supertype; minor share of cells) |
| 0654 TH Prkcd Grin2c Glut_1 [CS20230722_SUPT_0654] |  | 7731 | 🔴 LOW | Location discordant with named regions | Eliminated (sensory-nuclei supertype; discordant location) |
| 0663 TH Prkcd Grin2c Glut_10 [CS20230722_SUPT_0663] |  | 4309 | 🔴 LOW | Midline-region supertype; supertype F1 low | Eliminated (single supertype; minor share of cells) |
| 0665 TH Prkcd Grin2c Glut_12 [CS20230722_SUPT_0665] |  | 1599 | 🔴 LOW | Mediodorsal supertype; supertype F1 low | Eliminated (single supertype; minor share of cells) |
| 0666 TH Prkcd Grin2c Glut_13 [CS20230722_SUPT_0666] |  | 3110 | 🔴 LOW | Best supertype, but only 17% coverage | Eliminated (single supertype; most cells elsewhere) |

</details>

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The classical node is a family-level definition (CLASSICAL_MULTIMODAL) of glutamatergic neurons with soma in dorsal thalamus [UBERON:0004703], ventral lateral nucleus [UBERON:0001925] and mediodorsal nucleus [UBERON:0002739] [1]–[5], glutamatergic by NT [6], [5], [2], defined by Slc17a6 [5], [7], [8] and graded markers Pvalb [3], [9], Tnnt1 [3], Calb1 [4], [9], Calb2 [3] and Necab1 [3].

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), with subclass and class edges added, scored on region match, NT type, measured expression of the classical type's defining markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE133912 (cortex-projecting TC, all 5 systems; derived pooled label) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | Re-scoring of the MapMyCells output of at_run_20261115_phillips2019_projection_mmc_wmbv1 (cell_type_mapper v1.7.5, local, raw normalization, 100 bootstrap iterations) against a pooled label set |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 1972 (filtered to 1952) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261127_phillips2019_pooled_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261127_phillips2019_pooled_mmc_wmbv1/manifest.yaml) |
| Script (external) | README.md (7641aab (branch base; scored 2026-11-27)) |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261127_phillips2019_pooled_mmc_wmbv1/f1_matrix.csv) |
| Caveats | One pooled label, so purity is 1.0 at every target and F1 = 2c/(1+c) is a function of coverage only; sampling favours the major projection complex of each cortical target; retrograde label implies projection to at least the injected area; all cells male, adult (~P55-P160); pronase dissociation may induce stress genes |

**Atlas data sources.** WMBv1 (CCN20230722); statistics file precomputed_stats_ABC_revision_230821.h5; pseudobulk SHA-256 b21ca985652fb25f9608f99005139a40757133a76fbe845ae5b175c5c26a447b.

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

*Generated by evidencell `b939968` at 2026-12-01T11:13:02+00:00 from [kb/graphs/thalamus/thalamic_glutamatergic_projection_neuron.yaml](kb/graphs/thalamus/thalamic_glutamatergic_projection_neuron.yaml).*

**Evidence base**

| Edge ID | Evidence types | Supports | Source |
|---|---|---|---|
| CS20230722_CLUS_2684 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_CLUS_2635 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_CLUS_2677 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_CLUS_2681 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_CLUS_2682 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_SUPT_0649 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_SUPT_0666 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_SUPT_0665 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_SUPT_0663 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_SUPT_0654 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_SUBC_151 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_SUBC_150 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_SUBC_147 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_SUBC_154 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_SUBC_146 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |
| CS20230722_CLAS_18 | ANNOTATION_TRANSFER; ATLAS_METADATA | PARTIAL | [3] |

</details>

---

## Discussion

**Primary mapping:** Thalamic glutamatergic projection (thalamocortical relay) neuron → 18 TH Glut class at MODERATE confidence, with the 151 TH Prkcd Grin2c Glut subclass as the dominant narrower component. Key support: annotation transfer from retrogradely labelled thalamocortical neurons and consistent atlas expression of the defining markers. Key caveats: single pooled source dataset (purity uninformative) and approximate location.

The Cell Ontology has no specific term for this population; thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] is the closest ancestor. CL:4023068 is defined as an excitatory neuron with soma in the thalamic complex; the proposed type is the projection/relay family of thalamus proper, so the mapping is recorded as BROAD rather than EXACT. Mapping confidence MEDIUM. OLS4 exposed no PMID/DOI definition xrefs.

The biology argues against forcing finer correspondence. Phillips et al. replace a core/matrix dichotomy with a spectrum of profiles along a single axis, and Turner et al. note that thalamic subclasses span multiple nuclei while supertypes often define individual nuclei, so a family-level classical type is expected to match the atlas at class level and to fragment below subclass.

### Proposed experiments and follow-ups

- **Nucleus-resolved annotation transfer.** What: score retrograde-tracing data with per-nucleus source labels against CCN20230722. Target: supertype-level F1 ≥ 0.5 for at least some nucleus-specific supertypes. Expected output: AnnotationTransferEvidence on the supertype edges. Resolves: open questions 1 and 4. Existing evidence (one pooled label; per-system and per-cluster results held in separate runs) resolved the class and subclass levels but could not discriminate nuclei.
- **Sampling of midline and intralaminar nuclei.** What: annotation transfer from a dataset that includes tertiary nuclei. Target: coverage of the intralaminar and midline subclasses ≥ 0.5 of sampled cells from those nuclei. Expected output: AnnotationTransferEvidence. Resolves: open question 2.
- **Mouse core/matrix test.** What: compare Pvalb and Calb1 expression across the atlas clusters of the family against projection layer targets. Target: concordant Pvalb-high/layer IV versus Calb1-high/layer I pattern. Expected output: MarkerAnalysisEvidence. Resolves: open question 3.

### Open questions

1. Which thalamic nuclei were dissected for each projection system in GEO:GSE133912 (not recorded).
2. What share of the family lies outside the 151 TH Prkcd Grin2c Glut subclass, given that midline and intralaminar nuclei were under-sampled?
3. Does the primate Pvalb = core / Calb1 = matrix correspondence hold in mouse [4]?
4. Should the family node be split into subclass- or nucleus-level types (Phillips et al. report graded profiles and within-nucleus coexistence of Pvalb- and Tnnt1-selective cells [3])?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Zhou et al. 2023 · [doi:10.1101/2023.05.01.538832](https://doi.org/10.1101/2023.05.01.538832) | — | soma location |
| [2] | Turner et al. 2025 · [doi:10.1101/2025.09.30.679413](https://doi.org/10.1101/2025.09.30.679413) | — | soma location |
| [3] | Phillips et al. · [doi:10.1101/241315](https://doi.org/10.1101/241315) | — | soma location; markers; annotation transfer source |
| [4] | Zhao et al. 2026 | [42320642](https://pubmed.ncbi.nlm.nih.gov/42320642/) | soma location; Calb1 |
| [5] | Schulmann et al. 2024 | [39282422](https://pubmed.ncbi.nlm.nih.gov/39282422/) | soma location; Slc17a6 |
| [6] | Lara-Vasquez et al. 2016 | [27411890](https://pubmed.ncbi.nlm.nih.gov/27411890/) | neurotransmitter type |
| [7] | Nishioka et al. 2026 | [41501055](https://pubmed.ncbi.nlm.nih.gov/41501055/) | Slc17a6 marker |
| [8] | Trujillo et al. 2026 | [42818922](https://pubmed.ncbi.nlm.nih.gov/42818922/) | Slc17a6 marker |
| [9] | Kim et al. 2023 | [37824646](https://pubmed.ncbi.nlm.nih.gov/37824646/) | Pvalb, Calb1 |

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_CLAS_18 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.65
  relationship: skos:closeMatch
  mapping_cardinality: "1:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Annotation transfer of retrogradely labelled thalamocortical neurons
    (at_run_20261127_phillips2019_pooled_mmc_wmbv1) lands on CS20230722_CLAS_18 with
    coverage 0.99; purity is 1.0 by construction because a single pooled
    source label was scored, so only coverage is informative. 6 of 6 markers CONSISTENT
    with the family, and Slc17a6 is the only pan-family marker. Location is APPROXIMATE
    (region_fraction_100um: 0.16) because the class spans every thalamic nucleus.
  reconciliation_note: >
    Class-level close match for a family node; paired with the subclass edge to
    CS20230722_SUBC_151, which carries 87% of the sampled cells. Predicate is closeMatch rather
    than exactMatch because the pooled source under-represents midline/intralaminar nuclei and
    location is only approximate.
  caveats:
    - caveat_type: SINGLE_DATASET
      description: >
        All annotation transfer evidence derives from one retrograde-tracing dataset
        (GEO:GSE133912, Phillips et al. 2019) with a single pooled source label, so purity is
        1.0 at every target and carries no information; only coverage discriminates.
    - caveat_type: TAXONOMY_LEVEL_MISMATCH
      description: >
        The classical node is a heterogeneous family, so resolution below the class is not
        supported; supertype and cluster transfer is low because cells spread across many nuclei.
  proposed_experiments:
    - >
      Score nucleus-resolved retrograde-tracing datasets against CCN20230722 supertypes with a
      per-nucleus source label to test whether supertype-level transfer improves once the pool is split.
  unresolved_questions:
    - >
      Which thalamic nuclei were dissected for each projection system in GEO:GSE133912 is not recorded.
    - >
      Pvalb and Calb1 are subpopulation markers; whether the primate core/matrix correspondence
      holds in mouse remains unresolved.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_SUBC_151 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.55
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] Annotation transfer (at_run_20261127_phillips2019_pooled_mmc_wmbv1) places 1,573
    of the pooled cortex-projecting cells on CS20230722_SUBC_151 (F1=0.93, coverage 0.87), the
    dominant subclass of the family; 5 of 6 markers CONSISTENT (Calb2 APPROXIMATE).
    The subclass is narrower than the family, which also includes midline and intralaminar
    subclasses, so the mapping is narrowMatch. Location is APPROXIMATE (region_fraction_100um: 0.12).
  reconciliation_note: >
    Paired with the class-level close match to CS20230722_CLAS_18; this subclass is the
    largest component of the family in the sampled cells, not the whole family.
  caveats:
    - caveat_type: SINGLE_DATASET
      description: >
        Single retrograde-tracing dataset; only the major projection complex per cortical target
        was sampled, so the dominance of this subclass partly reflects sampling.
    - caveat_type: DISCORDANT_ANATOMY
      description: >
        Atlas location is dominated by somatosensory-related nuclei, which are within the
        family but only approximately match the regions named on the classical node.
  proposed_experiments:
    - >
      Repeat annotation transfer with a dataset sampling midline and intralaminar nuclei to
      estimate the share of the family outside this subclass.
  unresolved_questions:
    - >
      Is the family better represented as several subclass-level nodes than as one node?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_CLUS_2635 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] A single intralaminar/midline cluster; the pooled cells transfer to its subclass and supertype only marginally, so it is one narrow component of the family rather than the family.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_CLUS_2677 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] A single midline-region cluster receiving almost none of the pooled cortex-projecting cells; one narrow component of the family only.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_CLUS_2681 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] A single mediodorsal-region cluster receiving a small share of the pooled cells; one narrow component of the family only.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_CLUS_2682 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] A single mediodorsal-region cluster receiving a small share of the pooled cells; one narrow component of the family only.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_CLUS_2684 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Only one cortex-projecting cell mapped to this cluster and its cells lie mostly outside the dorsal thalamic regions named for the classical type (region_fraction_100um 0.048); a single narrow cluster cannot stand for the family.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_SUBC_146 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.1
  rationale: >
    [tier:CUT] This subclass is centred on the lateral habenula rather than thalamus proper, and no pooled cortex-projecting cells transferred to it.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_SUBC_147 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] The anterodorsal nucleus subclass received no transfer from the pooled cells beyond class level, and anterior-nucleus neurons are authored as a separate nucleus-specific type.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_SUBC_150 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.25
  rationale: >
    [tier:CUT] The intralaminar/midline subclass is a genuine part of the family but received a small share of the pooled cells (coverage 0.04); it is one narrow component, not the match for the family.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_SUBC_154 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] The parafascicular subclass received almost none of the pooled cells (coverage 0.002); it is a narrow component of the family only.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_SUPT_0649 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] An intralaminar/midline supertype receiving a small share of the pooled cells; it is one narrow component of the family rather than the family.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_SUPT_0654 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] A large somatosensory-thalamus supertype whose location is discordant with the dorsal-thalamic regions named for the classical type and which captures a small share of pooled cells.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_SUPT_0663 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] A midline/mediodorsal-region supertype receiving almost none of the pooled cells; one narrow component of the family only.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_SUPT_0665 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] A mediodorsal-region supertype receiving a small share of the pooled cells; one narrow component of the family only.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_thalamic_glutamatergic_projection_neuron_to_CS20230722_SUPT_0666 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] The best-scoring supertype still captures only a minority of pooled cells (coverage 0.17) and its location is approximate; it is a component of the subclass-level mapping rather than an independent match.
```
<!-- verdict-block-end -->

