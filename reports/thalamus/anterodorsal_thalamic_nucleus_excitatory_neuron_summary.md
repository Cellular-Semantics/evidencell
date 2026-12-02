# Anterodorsal thalamic nucleus (AD) excitatory projection neuron — WMBv1 Mapping Report
*2026-11-15 · Source: `kb/graphs/thalamus/anterodorsal_thalamic_nucleus_excitatory_neuron.yaml`*

---

## Introduction

The anterodorsal nucleus of thalamus [UBERON:0002679] is one of the three anterior thalamic nuclei. Its glutamatergic projection neurons are one of three discrete excitatory cell-type clusters that match the known nuclei of the anterior thalamus, with graded transcriptional variation along the dorsomedial–ventrolateral axis within each nucleus [2]. In mouse, AD expresses the serotonin 2A receptor gene Htr2a more strongly than any other thalamic nucleus, and the anterior thalamus is one of two main glutamatergic inputs to the low-rheobase neurons of granular retrosplenial cortex [5]. *(note: the source attributes this input to the anterior thalamus as a whole, not to AD specifically.)* *(note: the KB node's curated connectivity notes also place AD in the head-direction circuit, with inputs from the lateral mammillary nucleus; those primary sources are not in this report's reference set.)*

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments. For AD neurons this matters because their defining projection targets (postsubiculum, retrosplenial and visual cortices, mammillary regions) lie far from the thalamus, so only the soma position in AD is compared here.

### Classical type

| Property | Value | References |
|---|---|---|
| Soma location | anterodorsal nucleus of thalamus [UBERON:0002679] | [1] [2] [3] |
| Neurotransmitter | glutamatergic | [1] [4] |
| Defining markers | Pvalb; Htr2a | Pvalb [1]; Htr2a [5] [6] |
| Cell Ontology | thalamic excitatory neuron (CL:4023068), BROAD | — |
| Definition basis | CLASSICAL_ANATOMICAL | — |

Slc17a6 and the shared anterior-thalamic properties are recorded on the parent node, `anterior_thalamic_nucleus_excitatory_neuron`, and apply here by inheritance.

<details>
<summary>Details — source evidence for classical type properties</summary>

All literature quotes below came in through an ASTA deep-research report and are still pending verification against the source papers.

- **Soma location:** single-cell RNA-seq, spatial transcriptomics and multiplexed FISH of the adult mouse anterior thalamus · [2]
  > Combining single-cell RNA sequencing, spatial transcriptomics, and multiplexed fluorescent in situ hybridization, we identify three discrete excitatory cell-type clusters that correspond to the known nuclei of the ATN and uncover marker genes, molecular pathways, and putative functions of these cell types. We further illustrate graded spatial variation along the dorsomedial- ventrolateral axis for all individual nuclei of the ATN and additionally demonstrate that the anteroventral nucleus exhibits spatially covarying protein products and long-range inputs.
  > — Kapustina et al. 2024 · [2] <!-- quote_key: 268122794_e9176ba6 -->
- **Soma location:** brain-wide connectomics with molecular markers, adult mouse AD · [1]. This quote defines the AD1 (dorsolateral AD) and AD2 (ventromedial AD) projection types. The KB node's notes record that this passage could not be found in the text of the cited paper, so its source is unverified.
  > . First, the AD contains two highly distinct neuron types: AD1 and AD2. AD1 neurons are located in dorsolateral AD and project to postsubiculum, laterodorsal visual area, laterointermediate visual area, and subcortical mammillary regions. AD2 neurons are located in the ventromedial AD and project to retrosplenial, visual, postsubicular, and subcortical mammillary regions. Second, the AV contains three unique neuron types: AV1 neurons are located in dorsomedial AV and project to prelimbic, anterior cingulate, and anterior retrosplenial areas. AV2 neurons are found in ventrolateral AV and project to granular retrosplenial and ventral visual stream areas. AV3 neurons are found in dorsolateral AV and project to both prefrontal and visual cortical areas. Third, the AM contains at least eight connectionally distinct neuron types. AM1 neurons are found throughout the nucleus and project to cingulate and retrosplenial cortices. AM2 neurons are found in ventrolateral AM and project to prefrontal cortex, area prostriata, and ventral visual stream areas. AM3 neurons are found throughout the nucleus and project to prefrontal, cingulate and retrosplenial cortices. Other AM types include ADP neurons (dorsal aspect of the posterior AM) that project to prelimbic, cingulate, and visual cortices; AMd neurons (dorsal aspect of the middle AM) that project to cingulate and visual cortices; AMv neurons (ventral aspect of the middle AM) that project to prelimbic and cingulate cortices; AMdc neurons (rostral aspect of the AM dorsal cap) that project to prelimbic and cingulate cortices; and AMV neurons (caudal aspect of the AM ventral border) that project to ventral orbital, agranular insular and entorhinal cortices
  > — Hintiryan et al. 2025 · [1] <!-- quote_key: 279797062_79c8b7ec -->
- **Soma location:** Epi-Retro-Seq, adult mouse · [3]. Retrosplenial-projecting thalamic neurons were enriched in three clusters, two annotated as AV and one (cluster 47) as AD (quote key `258464391_5a791974`; the stored text has encoding artefacts and is not reproduced here).
- **Neurotransmitter:** projection-defined cell typing with molecular markers, adult mouse · [1]
  > . all 13 projection-defined ATN cell types are glutamatergic neurons, distinct in local morphology and topological organization
  > — Hintiryan et al. 2025 · [1] <!-- quote_key: 279797062_9833fcee -->
- **Neurotransmitter:** embryonic scRNA-seq lineage trajectories, developing mouse · [4]
  > Our analysis revealed the sequential emergence of glutamatergic thalamic nuclei, where lateral and intermediate nuclei such as the AD/AV/AM
  > — Govek et al. 2022 · [4] <!-- quote_key: 254404676_7a6fba23 -->
- **Pvalb:** marker statement, assay not stated, adult mouse AD · [1]
  > . the superior marker genes identified for each ATN subnuclei were Pvalb for the AD, C1ql2 for the AV, and Rspo2 for the AM, while Bdnf and Tnnt1 mark the AV and AM, respectively
  > — Hintiryan et al. 2025 · [1] <!-- quote_key: 279797062_7b604467 -->
- **Htr2a:** transcript level. MERFISH and Thalamoseq re-analysis, confirmed by RNAScope FISH, adult mouse · [5]
  > While granular retrosplenial cortex receives glutamatergic long-range inputs from a wide variety of cortical and subcortical sources, we have shown that LR neurons are only strongly innervated by two primary glutamatergic sources: anterior thalamus and dorsal subiculum (Brennan et al., 2020) (Supplementary Fig. 7). Using MERFISH (Yao et al., 2023) and RNA sequencing (Thalamoseq) (Phillips et al., 2019) datasets, we analyzed Htr2a mRNA in glutamatergic thalamic nuclei (Fig. 3A; Supplementary Fig. 8). We found that the anterodorsal nucleus (AD) strongly expresses Htr2a (Fig. 3B), with higher expression levels than all other thalamic nuclei (Fig. 3C; Supplementary Fig. 8A). We confirmed selective expression of Htr2a in AD thalamus using fluorescent in situ hybridization (RNAScope) experiments (Supplementary Fig. 8B)
  > — Ekins et al. 2025 · [5] <!-- quote_key: 281327532_26dbfa46 -->
- **Htr2a (differential expression):** three sources on the WMBv1 thalamic-excitatory partition (CAP dataset 2365), each ranked by log fold change. Supertype 0641 AD Serpinb7 Glut_1 is compared against 0642 AV Col27a1 Glut_1, against 0662 TH Prkcd Grin2c Glut_9, and against all other cells of the partition · [6]. See "Differential expression between the anterior-thalamic supertypes" in Results.

</details>

**Cell Ontology mapping.** thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] (BROAD).

---

## Results

Soma position, the atlas annotation and differential expression of Htr2a support mapping AD excitatory projection neurons to the supertype 0641 AD Serpinb7 Glut_1 [CS20230722_SUPT_0641]. This is the only supertype of its subclass, and 87% of its registered somata lie in the anterodorsal nucleus (see soma heat-map). Among the 35 thalamic glutamatergic supertypes it has the highest Htr2a expression, and Htr2a separates it from the anteroventral and anteromedial supertypes by log fold change (see DE table). Its two child clusters, 2613 AD Serpinb7 Glut_1 [CS20230722_CLUS_2613] and 2614 AD Serpinb7 Glut_1 [CS20230722_CLUS_2614], both express Htr2a and both sit mainly in AD. They differ in Pvalb and in how tightly they are confined to the nucleus (see property comparison table and cluster heat-maps).

### Differential expression between the anterior-thalamic supertypes

A stored panel run compares the three anterior-thalamic supertypes pairwise, in both directions, and each against the other supertypes of the WMBv1 thalamic-excitatory partition, ranked both by score and by log fold change ([`kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/`](../../kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/manifest.yaml)). Its only purpose here is to show which atlas supertype this node's two published markers point to. The table also gives mean expression from the atlas precomputed statistics.

| Marker | Mean expression AD / AV / AM supertype | Rank among 35 thalamic glutamatergic supertypes | 0641 vs 0642 AV | 0641 vs 0662 AM | 0641 vs rest of partition |
|---|---|---|---|---|---|
| Htr2a | 2.88 / 0.01 / 0.00 | 1st (next: 0673 MG-POL-SGN Nts Glut_2, 1.22) | logFC 6.75, rank 45 by logFC; not in the top 200 by score | logFC 6.43, rank 56 by logFC; not in the top 200 by score | logFC 7.55, rank 12 by logFC; not in the top 200 by score |
| Pvalb | 1.06 / 1.05 / 0.47 | 10th (highest: 0654 TH Prkcd Grin2c Glut_1, 5.77) | not in the top 200 by either ranking | not in the top 200 by either ranking | not in the top 200 by either ranking |

*AD = 0641 AD Serpinb7 Glut_1; AV = 0642 AV Col27a1 Glut_1; AM = 0662 TH Prkcd Grin2c Glut_9. Expression values are from `TaxonomyDB.expression()` (precomputed_stats_ABC_revision_230821.h5). Ranks and log fold changes are from `just de-lookup` on the panel run. All three AD comparisons were computed on demand by CAP from the same cells. The vs-rest comparison fell back to on-demand because CAP has no precomputed DE for this label, so log fold changes can be compared across these three columns.*

**Htr2a.** It points to 0641 by both lines of evidence: it is near-absent in AV and AM and is the top thalamic glutamatergic supertype for this gene. It appears only in the log-fold-change lists. Its absence from the score-ranked top 200 means other genes outrank it on that ranking, not that it lacks expression. Htr2a is highest in 0641 among thalamic supertypes, but it is not brain-specific. Brain-wide, many cortical and subcortical supertypes express it more highly. The highest is 0104 L6b EPd Glut_2, at 7.92 (`TaxonomyDB.expression()`, all supertypes). Among this node's candidates, the lateral habenula supertype 0637 LH Pou4f1 Sox1 Glut_1 [CS20230722_SUPT_0637] expresses it at 3.24, above 0641, and is excluded by soma position. This fits the published claim, which is about thalamic nuclei [5].

**Pvalb.** It does not distinguish AD from AV. Supertype means are equal (1.06 vs 1.05), and Pvalb is in no top-200 list of the nine comparisons. Within AD it is uneven: 2614 AD Serpinb7 Glut_1 [CS20230722_CLUS_2614] has a mean of 1.89, while 2613 AD Serpinb7 Glut_1 [CS20230722_CLUS_2613] has 0.24. Pvalb on this node rests on a literature quote that is still pending verification [1]. These data are reported as they stand. They do not decide the quote's status.

*(note: the strongest 0641-vs-AV separators in the run are genes that this node does not list as markers, e.g. Hcn1, ranked 2nd by score, and Gpr139, ranked 1st by log fold change, against 0642. They describe the atlas type, not the classical one. They are candidates for a literature search, not markers.)*

### Property comparison

| Property | Classical | Supertype 0641 [CS20230722_SUPT_0641] | Cluster 2613 [CS20230722_CLUS_2613] | Cluster 2614 [CS20230722_CLUS_2614] | Alignment |
|---|---|---|---|---|---|
| Soma location | anterodorsal nucleus of thalamus [UBERON:0002679] | 87.1% in AD, 12.2% within 100 µm, 0.8% beyond (n=1190; heat-map below) | 59.1% in AD, 25.1% within 100 µm, 15.8% beyond (n=678) | 94.0% in AD, 6.0% within 100 µm, 0% beyond (n=715) | CONSISTENT (all three) |
| NT type | glutamatergic | not asserted on supertype | Glut | Glut | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Pvalb expression | defining marker | 1.06 (child coverage 1.0) | 0.24 | 1.89 | SUPT: CONSISTENT; 2613: APPROXIMATE; 2614: CONSISTENT |
| Htr2a expression | defining marker | 2.88 (child coverage 1.0) | 2.38 | 3.38 | CONSISTENT (all three) |
| Sex ratio | not documented | not available | MFR 6.69 | MFR 8.09 | NOT_ASSESSED |

*Soma shares come from `anat_heatmap --summary --target MBA:64` (Anterodorsal nucleus [MBA:64]). Each is computed on the single MERFISH dataset that its figure draws on, 0641 and 2614 share doi:10.1038/s41586-023-06812-z, and 2613 uses doi:10.1038/s41586-023-06808-9, so the cell counts differ between columns. Expression comes from the property comparisons. MFR values come from the taxonomy DB `nodes` table (query-taxonomy-db), which records no classical expectation for comparison. 2613 has 587 cells in the 10x data and 2614 has 133; together they make up all 720 cells of 0641.*

*(2 of 2 child clusters express Htr2a concordantly with the classical type. 1 of 2 (CLUS_2614) also carries Pvalb, and the other, CLUS_2613, has low Pvalb. Both are AD-dominant by soma position. CLUS_2614 is the most AD-confined.)*

![Soma distribution for AD excitatory projection neuron target 0641](figures/CS20230722_SUPT_0641_anat_cell_ratio_16fc92a8.png)

*Soma distribution of CS20230722_SUPT_0641 across the brain anatomy ontology (regions holding ≥ 5% of the supertype's registered cells; colour = cell fraction). The cells concentrate in the Anterodorsal nucleus (87%), consistent with the classical type's soma location. The remaining branch, fiber tracts, holds 7.3% of all registered cells (anat-heatmap summary). Only 0.8% of cells lie more than 100 µm from AD, so the mapping is essentially confined to the nucleus.*

### Evidence support

| Edge target | Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|---|
| 0641 AD Serpinb7 Glut_1 [CS20230722_SUPT_0641] | Atlas node location and expression | Atlas metadata | PARTIAL | region_fraction_100um 0.992; strict 0.897 | atlas-internal |
| 2613 AD Serpinb7 Glut_1 [CS20230722_CLUS_2613] | Atlas node location and expression | Atlas metadata | PARTIAL | region_fraction_100um 0.842; strict 0.654 | atlas-internal |
| 2614 AD Serpinb7 Glut_1 [CS20230722_CLUS_2614] | Atlas node location and expression | Atlas metadata | PARTIAL | region_fraction_100um 1.000; strict 0.963 | atlas-internal |

No annotation transfer or other experimental evidence is attached to these edges yet. The differential expression above is stored as marker evidence on the classical node's Htr2a marker [6], not on the edges.

### 0641 AD Serpinb7 Glut_1 · 🟡 MODERATE

0641 AD Serpinb7 Glut_1 [CS20230722_SUPT_0641] is the atlas counterpart of the AD excitatory neuron as a whole, supported by soma position, a near-total match of the defining marker Htr2a, and differential expression against the neighbouring anterior-thalamic supertypes. Confidence is held at moderate because no annotation transfer from a dataset of identified AD neurons is attached yet. It is the only supertype of the subclass 147 AD Serpinb7 Glut (taxonomy DB), and 87.1% of its somata lie inside the Anterodorsal nucleus [MBA:64] with another 12.2% within 100 µm. Stage A ranked it first of five supertypes passing the AD region filter (score 5 vs next-best 3).

**Supporting evidence**
- Soma position: 99.2% of cells are in or within 100 µm of AD (`region_fraction_100um` 0.992, strict 0.897). See the heat-map.
- Htr2a 2.88, the highest of the 35 thalamic glutamatergic supertypes. Both child clusters express it (child coverage 1.0). It separates 0641 from 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] (0.01) and from the anteromedial supertype (0.00) by log fold change [6]. This matches the published claim that AD expresses Htr2a more highly than all other thalamic nuclei [5].
- Pvalb 1.06, detectable but not specific (see DE section).
- *(note: the atlas label itself names AD. That label was assigned from the same MERFISH registration, so the name and the soma data are not independent. The soma heat-map is the measured evidence.)*

**Marker evidence provenance**
- **Htr2a:** transcript level. MERFISH and Thalamoseq re-analysis with RNAScope confirmation, scoped to AD among thalamic nuclei [5]. The atlas expression and the DE agree with it. The quote is pending verification against the paper.
- **Pvalb:** the assay is not stated in the source passage, and the passage names Pvalb as the "superior marker" for AD without identifying the cells [1]. The quote is pending verification and is handled in a separate session. In the atlas, Pvalb does not separate AD from AV.
- No atlas annotation/expression discrepancy was recorded on this edge. The atlas metadata for 0641 lists C1ql2 and Eps8l2 as defining markers (taxonomy DB). Neither is a marker on this KB node.

**Concerns**
- Fiber tracts hold 7.3% of the registered cells (anat-heatmap summary), and only 0.8% of all cells lie more than 100 µm from AD *(boundary scatter — could reflect registration error; weak counter-evidence)*.
- Pvalb, one of the two defining markers, does not distinguish this supertype from AV.
- Projection subtypes within AD (AD1/AD2 [1]) and graded dorsomedial–ventrolateral variation [2] are not resolved at supertype level. The AD1/AD2 source is itself unverified.

**What would upgrade confidence**
- Annotation transfer from a dataset with nucleus-identified AD cells landing on this supertype (AnnotationTransferEvidence, supertype-level coverage ≥ 0.8).
- Verification of the Htr2a and Pvalb literature quotes against the source papers.

### 2614 AD Serpinb7 Glut_1 · 🟡 MODERATE

2614 AD Serpinb7 Glut_1 [CS20230722_CLUS_2614] is a subpopulation of AD excitatory neurons, entirely confined to the nucleus by soma position and expressing both defining markers. It is the smaller of the two AD clusters (133 cells in the 10x data). 94.0% of its somata are in AD and the rest within 100 µm, with none beyond. It has the highest Htr2a (3.38) and Pvalb (1.89) of any candidate within AD.

![Soma distribution for AD excitatory projection neuron target 2614](figures/CS20230722_CLUS_2614_anat_cell_ratio_76907461.png)

*Soma distribution of CS20230722_CLUS_2614 (regions ≥ 5% of the cluster's registered cells; colour = cell fraction). The cells concentrate in the Anterodorsal nucleus (94%), consistent with the classical type's soma location. No cell lies more than 100 µm outside AD.*

**Supporting evidence**
- Soma position fully within AD or its 100 µm margin (`region_fraction_100um` 1.000, strict 0.963). Stage A ranked it first of five AD-filtered clusters, tied on score with 2613 (5 vs 5).
- Htr2a 3.38 and Pvalb 1.89. It is the only AD cluster in which the published Pvalb marker is clearly expressed.

**Concerns**
- It holds only about a fifth of 0641's 10x cells, so it cannot stand for AD as a whole.
- Whether it corresponds to a published AD subpopulation (AD1/AD2, or one end of the dorsomedial–ventrolateral gradient) is untested. MBA has no sub-regions of AD, so the heat-map cannot place it within the nucleus.

**What would upgrade confidence**
- A cluster-level DE run, 2614 vs 2613 in both directions, to test whether Pvalb is a real cluster separator and to find genes that can be checked against the AD subtype literature.
- Cell-level MERFISH coordinates to test whether 2614 and 2613 occupy different parts of AD.

### 2613 AD Serpinb7 Glut_1 · 🟡 MODERATE

2613 AD Serpinb7 Glut_1 [CS20230722_CLUS_2613] is the main AD excitatory cluster (587 of 0641's 720 cells in the 10x data). It is AD-dominant by soma position and expresses Htr2a, but has low Pvalb and a looser spatial boundary than 2614. 59.1% of its somata are in AD, 25.1% within 100 µm and 15.8% further away (n=678, a different MERFISH dataset from the 2614 figure).

![Soma distribution for AD excitatory projection neuron target 2613](figures/CS20230722_CLUS_2613_anat_cell_ratio_0a1aa586.png)

*Soma distribution of CS20230722_CLUS_2613 (regions ≥ 5% of the cluster's registered cells; colour = cell fraction). The cells concentrate in the Anterodorsal nucleus (59%). The Anteroventral nucleus of thalamus [MBA:255] holds 16.2% of all registered cells, and fiber tracts 6.3% (anat-heatmap summary and render). These shares count cells at any distance from AD.*

**Supporting evidence**
- Htr2a 2.38, which matches the AD-specific marker. The atlas metadata lists C1ql2 among the cluster's defining markers, consistent with its parent supertype (taxonomy DB).
- Soma position: 84.2% of cells in or within 100 µm of AD by Stage A's cross-dataset measure (`region_fraction_100um` 0.842, strict 0.654).

**Concerns**
- Pvalb 0.24 (APPROXIMATE). The published AD marker is weak in the larger AD cluster. That fits Pvalb not being uniform across AD neurons. No gathered source documents such heterogeneity, so the point is left as an open question.
- 15.8% of cells lie more than 100 µm from AD, and the Anteroventral nucleus holds 16.2% of all registered cells *(adjacent region — Anteroventral nucleus of thalamus; weak counter-evidence)*. *(note: AV directly adjoins AD ventrally within the anterior thalamic group. This adjacency is a neuroanatomical judgement, not a measured value. The shared ancestor reported by the tool is Anterior group of the dorsal thalamus.)*

**What would upgrade confidence**
- The same cluster-level DE and spatial checks as for 2614.
- Annotation transfer from a nucleus-resolved anterior-thalamic dataset, to test whether the AV-located 2613 cells are AD-like neurons near the border or misregistered cells.

<details>
<summary>Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| — | 0641 AD Serpinb7 Glut_1 [CS20230722_SUPT_0641] | 720 | 🟡 MODERATE | 87% somata in AD; Htr2a top TH supertype | Primary |
| 2614 AD Serpinb7 Glut_1 [CS20230722_CLUS_2614] | 0641 AD Serpinb7 Glut_1 | 133 | 🟡 MODERATE | 94% in AD; Htr2a and Pvalb highest | Secondary (AD subpopulation) |
| 2613 AD Serpinb7 Glut_1 [CS20230722_CLUS_2613] | 0641 AD Serpinb7 Glut_1 | 587 | 🟡 MODERATE | Htr2a 2.38; Pvalb low; 59% in AD | Secondary (AD subpopulation) |
| — | 0637 LH Pou4f1 Sox1 Glut_1 [CS20230722_SUPT_0637] | 1298 | 🔴 REFUTED | Lateral habenula; no somata in AD | Eliminated (lateral habenula, not AD) |
| — | 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] | 7531 | 🔴 REFUTED | Htr2a absent; AV soma | Eliminated (anteroventral type; Htr2a absent) |
| — | 0652 CM-IAD-CL-PCN Sema5b Glut_4 [CS20230722_SUPT_0652] | 3447 | 🔴 REFUTED | Pvalb absent; midline/intralaminar soma | Eliminated (midline nuclei; Pvalb absent) |
| — | 1189 VLMC NN_3 [CS20230722_SUPT_1189] | 113 | 🔴 REFUTED | Non-neuronal; ventricle/choroid plexus | Eliminated (non-neuronal) |
| 2645 CM-IAD-CL-PCN Sema5b Glut_4 [CS20230722_CLUS_2645] | 0652 CM-IAD-CL-PCN Sema5b Glut_4 | 663 | 🔴 REFUTED | 0.5% strict in AD | Eliminated (interanterodorsal/midline, not AD) |
| 5238 Astroependymal NN_1 [CS20230722_CLUS_5238] | 1169 Astroependymal NN_1 | 57 | 🔴 REFUTED | Non-neuronal; third-ventricle lining | Eliminated (non-neuronal) |
| 5260 Ependymal NN_2 [CS20230722_CLUS_5260] | 1176 Ependymal NN_2 | 41 | 🔴 REFUTED | Non-neuronal; Htr2a absent | Eliminated (non-neuronal) |

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The AD excitatory projection neuron is defined anatomically (`definition_basis`: CLASSICAL_ANATOMICAL) as the glutamatergic projection neuron with soma in the anterodorsal nucleus of thalamus [UBERON:0002679] [1] [2] [3], glutamatergic [1] [4], with defining markers Pvalb [1] and Htr2a [5] [6]. Every literature quote supporting the node came in through an ASTA deep-research report and has status *pending* in the reference store. The AD1/AD2 subtype quote is additionally flagged as not found in the cited paper's text.

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`. The region filter for this node was the Anterodorsal nucleus [MBA:64] with NT glutamatergic, and five candidates passed at each rank.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Soma-distribution heat-maps.** Rendered with `uv run python -m evidencell.anat_heatmap {accession} CCN20230722 --root MBA:567 --cutoff 0.05 --figure-dir reports/thalamus/figures`. In-region, within-100 µm and beyond-100 µm shares come from the same tool's `--summary --target MBA:64`. Each figure draws on one MERFISH dataset, chosen by the tool: 0641 and 2614 on doi:10.1038/s41586-023-06812-z, 2613 on doi:10.1038/s41586-023-06808-9. Figure provenance is in each PNG's `.meta.yaml` sidecar.

**Differential expression.** Run [`de_run_20261201_wmb_th_atn_supertype_panel`](../../kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/manifest.yaml) ([results](../../kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/de_results.yaml)).

| Field | Value |
|---|---|
| Dataset | [CAP dataset 2365](https://celltype.info/project/803/dataset/2365), WMB thalamic excitatory neurons (class 18 TH Glut), labelset `supertype` |
| Cell sets | 0641 AD Serpinb7 Glut_1 (720 cells); 0642 AV Col27a1 Glut_1 (7,531); 0662 TH Prkcd Grin2c Glut_9 (2,900); rest of partition |
| Comparisons | 9: each set vs each other set in both directions, and each vs rest |
| Rankings | SCORE and LOG_FOLD_CHANGE, top 200, p ≤ 0.01 |
| Tool | `cap degs` (cap-client 0.4.0) |
| Method | on-demand for all 0641 comparisons (vs rest: fallback, no precomputed DE) |
| Lookup | `just de-lookup --dataset https://celltype.info/project/803/dataset/2365 --labelset supertype --label "0641 AD Serpinb7 Glut_1" [--vs …] --ranking …` |

No new DE was fetched for this report.

**Atlas data sources.** Expression source: CCN20230722, precomputed_stats_ABC_revision_230821.h5. No pseudobulk atlas source is recorded for this node.

**Anti-hallucination.**
All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

<details>
<summary>Evidence base</summary>

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0641 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2614 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2613 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0637 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0642 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0652 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_1189 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2645 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5238 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5260 | ATLAS_METADATA | PARTIAL | atlas-internal |

</details>

*Generated by evidencell `d67c096` at 2026-12-02T17:25:24+00:00 from [kb/graphs/thalamus/anterodorsal_thalamic_nucleus_excitatory_neuron.yaml](../../kb/graphs/thalamus/anterodorsal_thalamic_nucleus_excitatory_neuron.yaml).*

</details>

---

## Discussion

### Best candidate and caveats

**Primary mapping:** Anterodorsal thalamic nucleus (AD) excitatory projection neuron → 0641 AD Serpinb7 Glut_1 [CS20230722_SUPT_0641] at MODERATE confidence. Key support: soma position (87% in AD) and Htr2a, the top thalamic glutamatergic supertype for this gene and separated from the AV and AM supertypes by differential expression. Key caveats: no annotation transfer yet, and Pvalb does not separate AD from AV. The two child clusters, 2614 AD Serpinb7 Glut_1 [CS20230722_CLUS_2614] and 2613 AD Serpinb7 Glut_1 [CS20230722_CLUS_2613], are each a part of the AD population. Whether they correspond to the published projection or spatial subtypes within AD is open.

The Cell Ontology has no specific term for this population; thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] is the closest ancestor. The node's CL mapping notes read: No nucleus-specific CL term (searched anterior/anterodorsal thalamic, head direction cell); broad parent only. Mapping confidence MEDIUM. Potential CL contribution; CL has no head-direction cell term. (That confidence refers to the Cell Ontology placement, not to the atlas mapping verdict above.)

### Proposed experiments and follow-ups

1. **Annotation transfer from a nucleus-resolved anterior-thalamic dataset.**
   - **What:** MapMyCells transfer of AD-labelled cells from a per-nucleus single-cell anterior-thalamic dataset onto WMBv1. A run on the Kapustina et al. 2024 data is being prepared separately.
   - **Target:** supertype-level F1 ≥ 0.80 on 0641, with the cluster-level split between 2613 and 2614 reported.
   - **Expected output:** AnnotationTransferEvidence on the 0641, 2613 and 2614 edges.
   - **Resolves:** the confidence ceiling on the primary mapping, and open questions 1 and 2.
2. **Cluster-level differential expression, 2613 vs 2614.**
   - **What:** CAP DE on the WMB thalamic-excitatory dataset at cluster labelset, in both directions, ranked by score and by log fold change. Store it as a DE run.
   - **Target:** whether Pvalb ranks as a 2614-vs-2613 gene, and which genes separate the two clusters.
   - **Expected output:** a DE run in `kb/de_runs/`. A MarkerSource follows only where a literature quote names the gene.
   - **Resolves:** open questions 1 and 3.
3. **Sub-nuclear position of 2613 and 2614.**
   - **What:** cell-level MERFISH coordinates for each cluster within AD, along the dorsolateral–ventromedial axis.
   - **Target:** a clear spatial separation, which would correspond to the dorsolateral/ventromedial AD1/AD2 split [1] or the graded variation [2].
   - **Expected output:** location evidence on the cluster edges.
   - **Resolves:** open question 1.
4. **Literature follow-up.**
   - **What:** a targeted literature search for transcript-level AD markers among the genes that separate 0641 from its siblings in the DE run (Hcn1, Gpr139, Serpinb7, Rspo3). Pvalb's quote is handled in a separate verification session.
   - **Target:** primary studies on identified AD cells.
   - **Expected output:** LiteratureEvidence and quotes for any confirmed marker.
   - **Resolves:** open question 4.

### Open questions

1. Do 2613 and 2614 correspond to the projection-defined AD1/AD2 types [1] or to the dorsomedial–ventrolateral gradient [2]? The AD1/AD2 quote itself needs its source verified.
2. Are the 2613 cells registered in the anteroventral nucleus AD-like neurons near the border, or misregistered?
3. Is Pvalb heterogeneous within AD (high in 2614, low in 2613)? No gathered source records Pvalb heterogeneity among AD neurons.
4. Which of the genes that DE puts on 0641 have a published, transcript-level AD quote?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Hintiryan et al. 2025 | [40593635](https://pubmed.ncbi.nlm.nih.gov/40593635/) | soma location; NT type; Pvalb marker; AD1/AD2 subtypes |
| [2] | Kapustina et al. 2024 | [38427564](https://pubmed.ncbi.nlm.nih.gov/38427564/) | soma location; within-nucleus graded variation |
| [3] | [doi:10.1101/2023.05.01.538832](https://doi.org/10.1101/2023.05.01.538832) | — | soma location (Epi-Retro-Seq) |
| [4] | Govek et al. 2022 | [36476860](https://pubmed.ncbi.nlm.nih.gov/36476860/) | NT type |
| [5] | Ekins et al. 2025 | [40957902](https://pubmed.ncbi.nlm.nih.gov/40957902/) | Htr2a marker |
| [6] | [doi:10.1038/s41586-023-06812-z](https://doi.org/10.1038/s41586-023-06812-z) | — | Htr2a marker (WMBv1 differential expression) |

<!-- verdict-block-start: edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0641 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.7
  relationship: skos:exactMatch
  mapping_cardinality: "1:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] CS20230722_SUPT_0641 is the only supertype of the AD
    subclass; region_fraction_100um 0.992 (strict 0.897) places its somata in
    the anterodorsal nucleus, and Htr2a (2.88, child coverage 1.0) is the
    highest of the 35 thalamic glutamatergic supertypes and separates it from
    the AV and AM supertypes by log fold change in the stored DE panel run.
    Stage A ranked it first of 5 (score 5 vs next-best 3). Exact match held at
    MODERATE because no annotation transfer is attached; Pvalb (1.06) is
    present but does not separate AD from AV.
  caveats:
    - caveat_type: MARKER_NOT_SPECIFIC
      description: >
        Pvalb mean expression is equal in the AD and AV supertypes (1.06 vs
        1.05) and Pvalb is absent from every top-200 list of the DE panel run;
        its literature quote is pending verification.
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        No annotation transfer from identified AD cells; the mapping rests on
        soma position, atlas expression and differential expression of Htr2a.
  proposed_experiments:
    - >
      Annotation transfer of nucleus-labelled AD cells from a per-nucleus
      anterior-thalamic dataset onto WMBv1 (one is being prepared separately);
      target supertype-level coverage of at least 0.8 on this supertype.
    - >
      Targeted literature search for transcript-level AD markers among the
      genes that separate this supertype from its anterior-thalamic siblings
      in the stored DE run (Hcn1, Gpr139, Serpinb7, Rspo3).
  unresolved_questions:
    - >
      Pvalb does not separate the AD supertype from the AV supertype in WMBv1
      (equal means, no DE hit); trawl literature for Pvalb heterogeneity
      within AD once the Pvalb quote is verified.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2614 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.6
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] CS20230722_CLUS_2614 is an AD subpopulation: region_fraction_100um
    1.000 (strict 0.963), with no somata beyond 100 um of the nucleus, and it
    carries both defining markers (Htr2a 3.38, Pvalb 1.89). It holds about a
    fifth of the AD supertype's cells, so the classical type is broader.
  reconciliation_note: >
    Paired with the exact match to the AD supertype and the sibling narrow
    match to CS20230722_CLUS_2613; the two clusters split the supertype and
    differ in Pvalb and spatial confinement.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Correspondence to a published AD subtype (AD1/AD2, or one end of the
        dorsomedial-ventrolateral gradient) is untested; the AD1/AD2 quote's
        source is unverified.
  proposed_experiments:
    - >
      Cluster-level differential expression of this cluster against
      CS20230722_CLUS_2613 in both directions, ranked by score and by log
      fold change, stored as a DE run.
    - >
      Cell-level soma coordinates within AD for this cluster and its sibling,
      to test for a dorsolateral-ventromedial separation.
  unresolved_questions:
    - >
      Does this cluster correspond to AD1, AD2 or one end of the AD
      dorsomedial-ventrolateral gradient?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2613 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.55
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:WEAKEST] CS20230722_CLUS_2613 is the larger AD cluster (587 cells)
    and expresses Htr2a (2.38); region_fraction_100um 0.842 (strict 0.654)
    places most somata in or near AD; about 16% of registered somata lie
    more than 100 um from AD, and separately the anteroventral nucleus holds
    about 16% of all registered cells, at any distance. Pvalb is low (0.24, APPROXIMATE), so only one of
    the two published markers is matched.
  reconciliation_note: >
    Paired with the exact match to the AD supertype and the sibling narrow
    match to CS20230722_CLUS_2614.
  caveats:
    - caveat_type: MERFISH_REGISTRATION_UNCERTAINTY
      description: >
        About 16% of registered somata lie more than 100 um from AD, and the
        anteroventral nucleus holds about 16% of all registered cells; border
        neurons or registration error are not distinguished.
    - caveat_type: OTHER
      description: >
        Pvalb 0.24 against 1.89 in the sibling AD cluster; Pvalb heterogeneity
        within AD is not documented in the gathered literature.
  proposed_experiments:
    - >
      Cluster-level differential expression of this cluster against
      CS20230722_CLUS_2614 in both directions, ranked by score and by log
      fold change, stored as a DE run.
    - >
      Annotation transfer from a nucleus-resolved anterior-thalamic dataset
      to test whether the cells registered in the anteroventral nucleus are
      AD-like neurons.
  unresolved_questions:
    - >
      Are the cells of this cluster registered in the anteroventral nucleus
      AD neurons at the border, or misregistered?
    - >
      Trawl literature for Pvalb heterogeneity within AD neurons; Pvalb is
      low in this cluster but present in its sibling.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0637 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Lateral habenula supertype: region_fraction 0.000 and
    region_fraction_100um 0.012 at AD; Htr2a is high but this is a
    habenular, not anterodorsal, population.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0642 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Anteroventral supertype: Htr2a 0.01 (DISCORDANT) and
    region_fraction 0.036 at AD; the stored DE run separates the AD supertype
    from it on Htr2a by log fold change.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0652 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Midline/intralaminar supertype: Pvalb 0.08 (DISCORDANT) and
    region_fraction 0.014 at AD.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_1189 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] Non-neuronal vascular leptomeningeal supertype at the
    ventricles and choroid plexus; region_fraction 0.008 at AD.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2645 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Midline/interanterodorsal cluster: region_fraction 0.005 and
    region_fraction_100um 0.062 at AD (location DISCORDANT); Pvalb 0.12.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5238 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] Non-neuronal astroependymal cluster lining the third
    ventricle; region_fraction 0.052 at AD.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anterodorsal_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_5260 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] Non-neuronal ependymal cluster at the lateral ventricle;
    Htr2a 0.00 (DISCORDANT) and region_fraction 0.013 at AD.
```
<!-- verdict-block-end -->
