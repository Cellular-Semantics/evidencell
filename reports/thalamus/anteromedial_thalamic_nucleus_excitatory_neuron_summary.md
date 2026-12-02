# Anteromedial thalamic nucleus (AM) excitatory projection neuron — WMBv1 Mapping Report
*2026-11-15 · Source: `kb/graphs/thalamus/anteromedial_thalamic_nucleus_excitatory_neuron.yaml`*

---

## Introduction

The anteromedial nucleus is the medial member of the anterior thalamic nuclei, and its glutamatergic projection neurons are the most diverse of the three nuclei: projection mapping in mouse is reported to describe AM1, AM2 and AM3 types throughout the nucleus and five more in topographic subdomains [1] (this account rests on an ASTA-report quote that the node's notes flag as not found in the text of the source paper), and spatial transcriptomics resolves AM into discrete subdomains [3]. Single-cell and spatial transcriptomics nonetheless recover one discrete excitatory cluster per anterior nucleus [2]. The mapping question is therefore whether the Whole Mouse Brain atlas (WMBv1) has a type that corresponds to AM as a whole, and how its clusters relate to the subdomains inside it.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments.

This matters here because the AM subtypes are defined mainly by their cortical projection targets [1], which soma position cannot see. What soma position can show is how cleanly each atlas type sits inside AM, and whether a cluster favours its dorsal or ventral part.

### Classical type

| Property | Value | References |
|---|---|---|
| Soma location | anteromedial nucleus of thalamus [UBERON:0002681] | [1] [2] [3] |
| Neurotransmitter | glutamatergic | [1] [4] |
| Markers | Rspo2; Tnnt1 (Tnnt1 labels two AM subpopulations, AM3 and the dorsal-cap AMdc, not every AM neuron) | [1]; [1] [5] |
| Cell Ontology | thalamic excitatory neuron (CL:4023068), BROAD | — |
| Definition basis | CLASSICAL_ANATOMICAL | — |

Slc17a6 and the shared anterior-nucleus properties are recorded on the parent ATN node and apply here by inheritance. Every literature quote on this node comes from an ASTA report and is still pending verification against the source papers.

<details>
<summary>Details — source evidence for classical type properties</summary>

- **Soma location:** brain-wide connectomics with molecular markers, adult mouse AM · [1]
  > . Specifically, the AV contains AV1, AV2 and AV3 neuron types, while the AD contains AD1 and AD2 types. The AM contains the most neuron types, with AM1, AM2 and AM3 in all portions and ADP, AMd, AMv, AMdc and AMV in their corresponding topographic domains
  > — Hintiryan et al. 2025 · [1] <!-- quote_key: 279797062_049553b3 -->
- **Soma location:** single-cell RNA-seq, spatial transcriptomics and multiplexed FISH, adult mouse ATN · [2]
  > Combining single-cell RNA sequencing, spatial transcriptomics, and multiplexed fluorescent in situ hybridization, we identify three discrete excitatory cell-type clusters that correspond to the known nuclei of the ATN and uncover marker genes, molecular pathways, and putative functions of these cell types. We further illustrate graded spatial variation along the dorsomedial- ventrolateral axis for all individual nuclei of the ATN and additionally demonstrate that the anteroventral nucleus exhibits spatially covarying protein products and long-range inputs.
  > — Kapustina et al. 2024 · [2] <!-- quote_key: 268122794_e9176ba6 -->
- **Soma location:** THALMANAC, MERFISH (ABC Atlas) registered to CCFv3, adult mouse · [3]
  > The thalamus connects the sensory organs and major subcortical brain regions with the neocortex. The thalamus has long been divided into multiple discrete nuclei, based on cytoarchitecture, histochemical stains, and mesoscale connectivity. However, thalamic nuclei do not completely describe thalamic organization. For example, some boundaries between thalamic nuclei are disputed, whereas other nuclei are known to contain subdomains with distinct connectivity and function. Moreover, the correspondence between cellular gene expression and other properties of thalamic projection neurons remains to be established. Spatial analysis of single cell gene expression provides a basis for reevaluating thalamic organization. We present the THALMANAC, (THALamusMERFISH ANalysis and ACcess) a Findable, Accessible, Interoperable, Reusable and Reproducible (FAIRR) resource for exploring and analyzing single-cell transcriptomic variation in the thalamus. The THALMANAC provides streamlined access to thalamic gene expression data registered to the common coordinate framework and tools for quantitative analysis and visualization of these data, all encapsulated in a reproducible, cloud computing platform. Using this resource, we find that gene expression generally supports the parcellation of thalamus into distinct nuclei. Some nuclei, such as the anteromedial nucleus, are additionally composed of discrete subdomains, while other nuclei share patterns of gene expression or are arrayed on a spatial gradient of gene expression. The THALMANAC establishes spatial transcriptomic data as a foundation for delineating thalamic organization. Graphical Abstract
  > — Turner et al. 2025 · [3] <!-- quote_key: 282311854_6f08b319 -->
- **NT type:** projection-defined cell typing with molecular markers, adult mouse · [1]
  > . all 13 projection-defined ATN cell types are glutamatergic neurons, distinct in local morphology and topological organization
  > — Hintiryan et al. 2025 · [1] <!-- quote_key: 279797062_9833fcee -->
- **NT type:** embryonic single-cell RNA-seq lineage trajectories, developing mouse · [4]
  > Our analysis revealed the sequential emergence of glutamatergic thalamic nuclei, where lateral and intermediate nuclei such as the AD/AV/AM
  > — Govek et al. 2022 · [4] <!-- quote_key: 254404676_7a6fba23 -->
- **Rspo2, Tnnt1:** marker statement (assay not stated), adult mouse AM · [1]
  > . the superior marker genes identified for each ATN subnuclei were Pvalb for the AD, C1ql2 for the AV, and Rspo2 for the AM, while Bdnf and Tnnt1 mark the AV and AM, respectively
  > — Hintiryan et al. 2025 · [1] <!-- quote_key: 279797062_7b604467 -->
- **Tnnt1:** marker labelling (assay not stated); Tnnt1 marks the AM3 and AMdc subpopulations · [1]
  > . Within the AM, Tnnt1 labels two distinct populations, one in the principal AM and another in the AM dorsal cap. We show that this selective labeling corresponds to different pathway-defined cell types, such that Tnnt1+ principal AM neurons correspond with AM3, while Tnnt1+ dorsal cap neurons correspond with AMdc. The most ventral AMV neuron type is also selectively labeled by Col5a1, while the dorsally located ADP is labeled by Cacna2d1, and at least one more broadly distributed AM cell type is distinguished by Calb1
  > — Hintiryan et al. 2025 · [1] <!-- quote_key: 279797062_289edc65 -->
- **Tnnt1:** differential expression in WMBv1 thalamic glutamatergic neurons (CAP dataset 2365), supertype 0662 TH Prkcd Grin2c Glut_9 against 0641 AD Serpinb7 Glut_1 and against 0642 AV Col27a1 Glut_1, both by SCORE · [5]

</details>

### Cell Ontology mapping

Cell Ontology mapping: thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] (BROAD).

---

## Results

Soma position from MERFISH registration, together with marker expression that differential expression places on the AM side of the anterior-nucleus supertypes, supports mapping AM to the supertype 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662] (63% of its registered somata in the anteromedial nucleus; see heat-map and property comparison table). Within it, two of the three child clusters are AM-centred: 2676 TH Prkcd Grin2c Glut_9 [CS20230722_CLUS_2676] is the most AM-confined and spans the dorsal and ventral parts, and 2675 TH Prkcd Grin2c Glut_9 [CS20230722_CLUS_2675] is biased to the ventral part, which fits the subdomain structure reported for AM [1][3] (see the cluster heat-maps); the third, 2674, has fewer than half its somata in AM. The 2676 heat-map split comes from the Zhuang MERFISH dataset (10.1038/s41586-023-06808-9), the others from the Yao dataset (10.1038/s41586-023-06812-z); the same ranking holds on Stage A strict region fractions (2676 0.725, 2675 0.688, 2674 0.464).

No annotation transfer covers this node, so the call rests on soma position, two literature markers and differential expression. Of the two markers, Rspo2 is below detection in every candidate except 0664 TH Prkcd Grin2c Glut_11 (0.16, just above threshold), which has no AM somata, and Tnnt1 is high in 0662 but also in several other thalamic supertypes. The differential expression panel compares 0662 only with the anterodorsal and anteroventral supertypes, so it separates AM from its anterior-nucleus neighbours but not from the other TH Prkcd Grin2c supertypes that were also candidates. Those are separated by soma position.

### Differential expression: where the AM markers point

A stored CAP differential-expression panel ([`de_run_20261201_wmb_th_atn_supertype_panel`](../../kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/de_results.yaml)) compares the three anterior-nucleus supertypes, 0641 AD Serpinb7 Glut_1, 0642 AV Col27a1 Glut_1 and 0662 TH Prkcd Grin2c Glut_9, with each other in both directions and each with the other 34 supertypes of the thalamic glutamatergic class, keeping the top 200 genes by SCORE and by LOG_FOLD_CHANGE [5]. The table reads the node's two markers from it and checks each call against atlas mean expression (`TaxonomyDB.expression()`, MapMyCells precomputed statistics):

| Gene | Mean expression AD / AV / AM supertype | 0662 vs 0641 (AD) | 0662 vs 0642 (AV) | 0662 vs rest of thalamic Glut | Reading |
|---|---|---|---|---|---|
| Tnnt1 | 0.77 / 3.68 / 6.24 | SCORE rank 97; LOG_FOLD_CHANGE rank 54 | SCORE rank 85; not in the LOG_FOLD_CHANGE top 200 | in neither top-200 list | Points to AM over AD and AV. Not AM-specific within the thalamic glutamatergic class: 0662 is 6th of 35 supertypes by mean, behind 0654, 0655 and 0656 TH Prkcd Grin2c (8.08–8.64), 0667 TH Prkcd Grin2c Glut_14 (7.98) and 0663 TH Prkcd Grin2c Glut_10 (6.84) |
| Rspo2 | 0.01 / 0.00 / 0.03 | not in either list | not in either list | not in either list | Below detection in all three. The highest supertype mean in the class is 0.16 (0664 TH Prkcd Grin2c Glut_11), just above the 0.1 detection threshold, in a supertype with no AM somata |

Tnnt1 therefore does the work the literature asks of it against the two neighbouring nuclei: by both rankings against AD, and by SCORE against AV, it sits on the AM side. The AV comparison is the weaker one: the AV supertype also expresses Tnnt1 at a moderate level, and the gene does not reach the LOG_FOLD_CHANGE list there. Absence from a top-200 list is not absence of expression; for Rspo2 the expression column, not the DE, is what shows it is undetected.

The panel also shows that 0662 is a distinct atlas type and not part of either neighbour: its own atlas naming gene Calca ranks near the top of its comparison with the rest of the class (LOG_FOLD_CHANGE rank 2, SCORE rank 9; mean 6.17, against at most 2.59 in any other TH Prkcd Grin2c supertype). Calb1, which the Tnnt1 quote names for "at least one more broadly distributed AM cell type" [1], is SCORE rank 2 for 0662 against AV and rank 14 against AD (mean 8.24 vs 1.48 and 0.61). *(note: Calca and Calb1 are used here only to characterise the atlas supertype; neither is a marker on this node, and Calb1 is high in most TH Prkcd Grin2c supertypes, so it would not separate 0662 from them.)*

The panel does not compare 0662 with the other TH Prkcd Grin2c candidates (0661, 0664, 0667) or with 0652 CM-IAD-CL-PCN Sema5b Glut_4. Those comparisons were not fetched for this report; they are proposed below.

### 0662 TH Prkcd Grin2c Glut_9 · 🟡 MODERATE

**Table 1 — Property comparison**

| Property | Classical | Supertype (CS20230722_SUPT_0662) | Best cluster (2676 TH Prkcd Grin2c Glut_9, CS20230722_CLUS_2676) | Alignment |
|---|---|---|---|---|
| Soma location | anteromedial nucleus of thalamus [UBERON:0002681] | 63% in Anteromedial nucleus [MBA:127], 22% within 100 µm, 15% beyond (see heat-map) | 72% in Anteromedial nucleus [MBA:127], 15% within 100 µm, 13% beyond (Zhuang dataset; the supertype split is from the Yao dataset) | CONSISTENT |
| NT type | glutamatergic | not asserted at supertype level | Glut | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Rspo2 expression | defining marker | 0.03 (cohort pct 0.714) | 0.00 | DISCORDANT |
| Tnnt1 expression | defining marker | 6.24 (cohort pct 0.893; child coverage 1.000) | 7.20 (cohort pct 0.907) | CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

![Soma distribution for Anteromedial thalamic nucleus (AM) excitatory projection neuron target](figures/CS20230722_SUPT_0662_anat_cell_ratio_230777aa.png)

*Soma distribution of CS20230722_SUPT_0662 across the Allen brain anatomy, from the interbrain down (regions ≥ 2% of the supertype's registered cells; colour = cell fraction). The cells concentrate in the Anteromedial nucleus [MBA:127] (63%), dorsal part more than ventral, consistent with the classical type's soma location. Region names and shares outside AM come from the heat-map tool (`evidencell.anat_heatmap`).*

The supertype sits in AM with most of the rest at its edge: the soma split against the AM term is 63% in, 22% within 100 µm (boundary scatter; weak counter-evidence) and 15% beyond. As regions outside AM, the heat-map tool's summary lists the Interanterodorsal nucleus of the thalamus [MBA:1113] (17% of all registered cells, including any within 100 µm of AM), the Anteroventral nucleus of thalamus [MBA:255] (7%) and the Medial group of the dorsal thalamus [MBA:444] (5.7%), of which the rendered heat-map shows the Mediodorsal nucleus of thalamus [MBA:362] at 4.0% *(note: the interanterodorsal nucleus lies between the anterodorsal nuclei and adjoins AM, and the anteroventral and mediodorsal nuclei border AM laterally and caudally; these are adjacent regions and weak counter-evidence)*.

*(3 of 3 child clusters show Tnnt1 expressed and none expresses Rspo2; 2 of 3 have AM-centred somata: 2676 TH Prkcd Grin2c Glut_9 [CS20230722_CLUS_2676] 72% in AM (Zhuang dataset), 2675 TH Prkcd Grin2c Glut_9 [CS20230722_CLUS_2675] 69% (Yao dataset), while 2674 TH Prkcd Grin2c Glut_9 [CS20230722_CLUS_2674] has 46% in AM and 30% of its cells in the interanterodorsal nucleus (Yao dataset). Stage A strict fractions give the same order: 0.725, 0.688, 0.464. Best match: CLUS_2676.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma registration | Atlas metadata | PARTIAL | region_fraction_100um 0.852; strict 0.630 | atlas-internal |

Soma position places 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662] in the anteromedial nucleus, and Tnnt1, the one AM marker the atlas can measure, puts it on the AM side of the anterior-nucleus supertypes; the call is a close match at moderate confidence. AM is anatomically defined, and this is the only candidate whose somata are mostly inside it: every other candidate supertype has 6% or fewer of its somata in AM (see the candidates table). *(note: the three child clusters together span the dorsal and ventral parts of AM, which is what a nucleus-level type made of several subdomains [1][3] would be expected to look like.)* The confidence is held at moderate by the evidence type: there is no annotation transfer from AM-identified cells, one of the two markers is undetected, and the literature behind both markers is not yet verified.

**Supporting evidence**
- Soma registration: region_fraction_100um 0.852 and strict region_fraction 0.630 at the anteromedial nucleus; 1,149 of 1,348 registered cells in or within 100 µm of AM (heat-map tool).
- Tnnt1 mean 6.24 (cohort percentile 0.893), expressed in all three child clusters; differential expression ranks it for 0662 against the AD supertype (SCORE 97, LOG_FOLD_CHANGE 54) and against the AV supertype (SCORE 85) [5].
- NT: all three child clusters are glutamatergic in the atlas.

**Marker evidence provenance**
- **Rspo2:** rests on a single marker statement with no stated assay [1], from an ASTA-report quote that is pending verification. In the atlas it is below detection in 0662 (0.03) and in every candidate except 0664 TH Prkcd Grin2c Glut_11 (0.16, just above threshold), which has no AM somata; that is the class maximum, and its cluster 2679 TH Prkcd Grin2c Glut_11 reaches only 0.27 (`TaxonomyDB.expression()`). *(note: this reads as a detection limit of the 10x data or a misattributed quote, not as a marker of another type.)* Verification of the quote is handled separately and is not proposed here.
- **Tnnt1:** two literature sources, both with no stated assay [1]. The second says Tnnt1 labels two AM subpopulations (AM3 and the dorsal-cap AMdc), not all AM neurons. The node's notes record that this quote's AM-type and marker wording has not been found in the text of PMID:40593635. The differential-expression sources on Tnnt1 [5] are about atlas types and support the literature marker only as far as the literature itself is verified.
- **Atlas annotation:** Tnnt1 is on the atlas MERFISH panel for the 0662 child clusters; that is a probe-selection fact, not evidence of marker importance. No LISTED_NOT_EXPRESSED discrepancy is recorded for this supertype.
- **Supertype-name circularity:** none (neither marker appears in the supertype name).
- **Targeted literature search:** a primary transcript-level source for Tnnt1 in adult mouse AM (in situ labelling or spatial transcriptomics) would anchor the marker independently of the ASTA quotes.

**Concerns**
- Rspo2 DISCORDANT (below detection) on this and every candidate except 0664 (0.16, just above threshold, no AM somata); see provenance above.
- 22% of somata lie within 100 µm of AM (boundary scatter — could reflect registration error; weak counter-evidence) and 15% beyond; the largest share outside the anterior nuclei proper is in the interanterodorsal nucleus (17% of all registered cells; adjacent region — Interanterodorsal nucleus of the thalamus; weak counter-evidence).
- Tnnt1 is not AM-specific within the thalamic glutamatergic class, so it cannot separate 0662 from other TH Prkcd Grin2c supertypes; that separation rests on soma position alone.
- NT type is not asserted at supertype level in the atlas.

**What would upgrade confidence**
- Annotation transfer from AM-labelled single cells (AnnotationTransferEvidence; F1 ≥ 0.75 at supertype level).
- Pairwise differential expression of 0662 against 0661, 0664 and 0667 TH Prkcd Grin2c, by SCORE and LOG_FOLD_CHANGE, to test whether Tnnt1 or another quoted AM marker separates them.
- Verification of the Tnnt1 quotes against Hintiryan et al. 2025 [1].

### 2676 TH Prkcd Grin2c Glut_9 · 🔴 LOW

**Table 1 — Property comparison**

| Property | Classical | Supertype (0662 TH Prkcd Grin2c Glut_9) | Cluster (CS20230722_CLUS_2676) | Alignment |
|---|---|---|---|---|
| Soma location | anteromedial nucleus of thalamus [UBERON:0002681] | 63% in Anteromedial nucleus [MBA:127] | 72% in Anteromedial nucleus [MBA:127], 15% within 100 µm, 13% beyond; dorsal 39%, ventral 33% (see heat-map) | CONSISTENT |
| NT type | glutamatergic | not asserted | Glut | CONSISTENT |
| Rspo2 expression | defining marker | 0.03 | 0.00 (cohort pct 0.000) | DISCORDANT |
| Tnnt1 expression | defining marker | 6.24 | 7.20 (cohort pct 0.907) | CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

![Soma distribution for Anteromedial thalamic nucleus (AM) excitatory projection neuron target](figures/CS20230722_CLUS_2676_anat_cell_ratio_7f527102.png)

*Soma distribution of CS20230722_CLUS_2676 (as before: regions ≥ 2% of registered cells, colour = cell fraction). This cluster's figure draws on the second WMBv1 MERFISH dataset (Zhuang lab; 10.1038/s41586-023-06808-9), which holds more of its registered cells. The cells concentrate in the Anteromedial nucleus [MBA:127] (72%), split almost evenly between its dorsal and ventral parts.*

Of the 0662 clusters, 2676 is the most confined to AM, with the highest strict in-region share and the highest Tnnt1 of the three. *(note: the soma split for this cluster comes from the Zhuang dataset and the supertype split from the Yao dataset, so the two are close but not directly comparable.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma registration | Atlas metadata | PARTIAL | region_fraction_100um 0.870; strict 0.725 | atlas-internal |

2676 TH Prkcd Grin2c Glut_9 [CS20230722_CLUS_2676] is a narrower part of AM, at low confidence: its somata are AM-centred across both the dorsal and ventral parts, and it has the strongest Tnnt1 expression of the 0662 clusters, but nothing ties it to a particular AM subtype. Tnnt1 labels AM3 (throughout the principal nucleus) and AMdc (the dorsal cap) [1], and a cluster spanning dorsal and ventral AM with high Tnnt1 would fit AM3 *(note: an interpretation; no cluster-level evidence links it to AM3)*.

**Supporting evidence**
- Soma registration: region_fraction_100um 0.870, strict region_fraction 0.725 (Stage A); 72% in AM in the heat-map tool's split.
- Tnnt1 7.20, cohort percentile 0.907.

**Concerns**
- Rspo2 undetected (0.00).
- The supertype, not the cluster, is the level that matches AM as a whole; this cluster is one of three AM subdivisions.
- No cluster-level differential expression or annotation transfer separates it from 2674 and 2675.

**What would upgrade confidence**
- Differential expression among the three 0662 clusters (cluster labelset, both directions, both rankings) to see whether Tnnt1 or a quoted subtype marker (Col5a1, Cacna2d1, Calb1 [1]) distinguishes them.
- Annotation transfer from AM cells labelled by subtype or subdomain.

### 2675 TH Prkcd Grin2c Glut_9 · 🔴 LOW

**Table 1 — Property comparison**

| Property | Classical | Supertype (0662 TH Prkcd Grin2c Glut_9) | Cluster (CS20230722_CLUS_2675) | Alignment |
|---|---|---|---|---|
| Soma location | anteromedial nucleus of thalamus [UBERON:0002681] | 63% in Anteromedial nucleus [MBA:127] | 69% in Anteromedial nucleus [MBA:127], 23% within 100 µm, 8% beyond; ventral part [MBA:1104] 46%, dorsal part [MBA:1096] 23% (see heat-map) | CONSISTENT |
| NT type | glutamatergic | not asserted | Glut | CONSISTENT |
| Rspo2 expression | defining marker | 0.03 | 0.04 (cohort pct 0.870) | DISCORDANT |
| Tnnt1 expression | defining marker | 6.24 | 4.87 (cohort pct 0.704) | CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

![Soma distribution for Anteromedial thalamic nucleus (AM) excitatory projection neuron target](figures/CS20230722_CLUS_2675_anat_cell_ratio_dec05481.png)

*Soma distribution of CS20230722_CLUS_2675 (as before). The cells concentrate in the Anteromedial nucleus [MBA:127] (69%), mostly in its ventral part [MBA:1104], consistent with the classical type's soma location.*

2675 is the ventral cluster of 0662: twice as many of its somata lie in ventral as in dorsal AM. Outside AM the heat-map tool lists small shares in the Anteroventral nucleus of thalamus [MBA:255] (8.4% of all cells), the ventral medial nucleus (8.4%) and the perireunensis nucleus (6.6%) *(note: the ventral medial nucleus and the perireunensis nucleus both lie ventral to AM; adjacent regions, weak counter-evidence)*.

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma registration | Atlas metadata | PARTIAL | region_fraction_100um 0.916; strict 0.688 | atlas-internal |

2675 TH Prkcd Grin2c Glut_9 [CS20230722_CLUS_2675] is a narrower, ventrally biased part of AM, at low confidence. It has the highest proximity fraction of all candidates and Tnnt1 at a moderate level. Hintiryan et al. describe ventral AM types (AMv in ventral middle AM, AMV at the caudal ventral border, the latter labelled by Col5a1) [1], but Col5a1 is near zero in this cluster (0.05, `TaxonomyDB.expression()`), so it does not look like AMV *(note: interpretation; soma position alone cannot assign an AM subtype)*.

**Supporting evidence**
- Soma registration: region_fraction_100um 0.916, strict region_fraction 0.688; the ventral-part bias is visible in the heat-map.
- Tnnt1 4.87, cohort percentile 0.704.

**Concerns**
- Rspo2 undetected (0.04, below the detection threshold).
- Lower Tnnt1 than the other two 0662 clusters; if Tnnt1 marks only AM3 and AMdc [1], part of this cluster may be a Tnnt1-low AM type.

**What would upgrade confidence**
- As for 2676: cluster-level differential expression within 0662 and subtype-labelled annotation transfer.

<details>
<summary>Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662] | — | 2900 | 🟡 MODERATE | 63% somata in AM; Tnnt1 AM-side by DE | Primary |
| 2676 TH Prkcd Grin2c Glut_9 [CS20230722_CLUS_2676] | 0662 TH Prkcd Grin2c Glut_9 | 717 | 🔴 LOW | 72% in AM; highest Tnnt1 of 0662 | Secondary (part of AM) |
| 2675 TH Prkcd Grin2c Glut_9 [CS20230722_CLUS_2675] | 0662 TH Prkcd Grin2c Glut_9 | 1247 | 🔴 LOW | 69% in AM, ventral-biased | Secondary (part of AM) |
| 2668 TH Prkcd Grin2c Glut_8 [CS20230722_CLUS_2668] | 0661 TH Prkcd Grin2c Glut_8 | 482 | 🔴 LOW | 35% in AM; lowest Tnnt1 | Eliminated (minor AM share, other supertype) |
| 2674 TH Prkcd Grin2c Glut_9 [CS20230722_CLUS_2674] | 0662 TH Prkcd Grin2c Glut_9 | 936 | 🔴 LOW | 46% in AM; 30% interanterodorsal | Supports broader mapping (less AM-confined) |
| 2677 TH Prkcd Grin2c Glut_10 [CS20230722_CLUS_2677] | 0663 TH Prkcd Grin2c Glut_10 | 141 | 🔴 REFUTED | Somata in parataenial nucleus | Eliminated (parataenial, not AM) |
| 0652 CM-IAD-CL-PCN Sema5b Glut_4 [CS20230722_SUPT_0652] | — | 3447 | 🔴 REFUTED | 2% in AM; midline/intralaminar | Eliminated (midline-intralaminar type) |
| 0661 TH Prkcd Grin2c Glut_8 [CS20230722_SUPT_0661] | — | 4713 | 🔴 REFUTED | 6% in AM; lateral group | Eliminated (lateral thalamus) |
| 0664 TH Prkcd Grin2c Glut_11 [CS20230722_SUPT_0664] | — | 1910 | 🔴 REFUTED | No AM somata (Yao dataset) | Eliminated (no AM cells) |
| 0667 TH Prkcd Grin2c Glut_14 [CS20230722_SUPT_0667] | — | 1786 | 🔴 REFUTED | 6% in AM; medial/intralaminar | Eliminated (medial thalamus) |

Ten candidate edges in total. The soma shares in this table come from the heat-map tool's summary against Anteromedial nucleus [MBA:127] on the dataset with the most registered cells for each node. 0664 TH Prkcd Grin2c Glut_11 carries the highest Rspo2 of any candidate (0.16) but has no somata in AM in that dataset; Rspo2 at that level does not outweigh location for an anatomically defined type.

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The AM excitatory projection neuron is defined anatomically (`definition_basis`: CLASSICAL_ANATOMICAL) as the glutamatergic projection neurons of the anteromedial nucleus of thalamus [UBERON:0002681] [1][2][3]. Glutamatergic identity rests on projection-type profiling [1] and developmental lineage [4]. Defining markers are Rspo2 [1] and Tnnt1 [1], with differential-expression sources on Tnnt1 [5]. All literature quotes on the node are from an ASTA report, pending verification.

**Atlas mapping query.**
Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.**
Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Soma heat-maps.** `python -m evidencell.anat_heatmap` with root Interbrain (MBA:1129), cutoff 2%, and `--summary --target MBA:127` (the anteromedial nucleus, the term queried in candidate search) for the in-region / within-100 µm / beyond-100 µm split. Each figure uses the MERFISH dataset with the most registered cells for that node: 10.1038/s41586-023-06812-z for 0662 (1,348 cells) and 2675 (346 cells); 10.1038/s41586-023-06808-9 for 2676 (432 cells). In the summary, `beyond_100um` is a share of all registered cells, and the per-region shares outside AM count all of a region's cells, including those within 100 µm of AM.

**Differential expression.** Stored run [`kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/`](../../kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/manifest.yaml): CAP dataset "Whole Mouse Brain Taxonomy, Thalamic excitatory neurons" (https://celltype.info/project/803/dataset/2365; the whole thalamic glutamatergic class), labelset `supertype`, cell sets 0641 AD Serpinb7 Glut_1 (720 cells), 0642 AV Col27a1 Glut_1 (7,531) and 0662 TH Prkcd Grin2c Glut_9 (2,900), each compared with the other two and with the other 34 supertypes of the class. `cap degs` (cap-client 0.4.0), top 200 genes per ranking, p ≤ 0.01, seed 42, fetched by SCORE and by LOG_FOLD_CHANGE. All comparisons used here are on-demand; 0662 vs rest fell back to on-demand because CAP has no precomputed DE for that label. Every DE call cited was checked against atlas mean expression (`TaxonomyDB.expression()`). Read with `just de-lookup --dataset https://celltype.info/project/803/dataset/2365 --labelset supertype --label "0662 TH Prkcd Grin2c Glut_9" [--vs …] --ranking SCORE|LOG_FOLD_CHANGE`. A curator analysis of the same run is at [`research/thalamus/de_atn_supertypes_20261201/notes.md`](../../research/thalamus/de_atn_supertypes_20261201/notes.md).

**Atlas data sources.** WMBv1 (CCN20230722) MapMyCells precomputed statistics, precomputed_stats_ABC_revision_230821.h5.

**Anti-hallucination.**
All citations, atlas accessions, ontology CURIEs, and verbatim literature
quotes in this report are validated against the evidencell knowledge base
at write time. Authored-prose evidence narratives are validated against
their source `evidence_items[*].explanation` fields. The pre-write hook
rejects any unresolvable identifier or unattributed blockquote. Specific
mapping limitations and caveats are documented per-candidate in the
Discussion section.

<details>
<summary>Evidence base</summary>

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0662 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2676 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2675 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2674 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2668 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2677 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0652 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0661 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0664 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0667 | ATLAS_METADATA | PARTIAL | atlas-internal |

</details>

*Generated by evidencell `d67c096` at
2026-12-02T17:25:30+00:00 from
[kb/graphs/thalamus/anteromedial_thalamic_nucleus_excitatory_neuron.yaml](../../kb/graphs/thalamus/anteromedial_thalamic_nucleus_excitatory_neuron.yaml).*

</details>

---

## Discussion

### Best candidate and caveats

**Primary mapping:** Anteromedial thalamic nucleus (AM) excitatory projection neuron → 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662] at MODERATE confidence. Key support: soma position (63% in AM, the only candidate with a majority there) and Tnnt1, which differential expression places on the AM side of the anterodorsal and anteroventral supertypes. Key caveats: ambiguous marker evidence (Rspo2 undetected; Tnnt1 not specific within thalamic glutamatergic types; all marker quotes pending verification) and no annotation transfer.

At cluster level AM divides among the three 0662 clusters, two of which, 2676 (AM-confined, dorsal and ventral) and 2675 (ventral-biased), are narrower parts of AM; the third, 2674, sits more at the AM–interanterodorsal border. This fits the reported subdomain structure of AM [1][3], but no evidence yet assigns a cluster to a projection-defined AM subtype. Differential expression did its job against the neighbouring nuclei; what it has not yet done is test 0662 against the other TH Prkcd Grin2c supertypes, which today are excluded by location alone.

The Cell Ontology has no specific term for this population; thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] is the closest ancestor. No nucleus-specific CL term (searched anterior/anteromedial thalamic); broad parent only. Mapping confidence MEDIUM. Potential CL contribution.

### Proposed experiments and follow-ups

1. **Differential expression against the other AM candidates.**
   - *Already done:* pairwise and vs-rest DE for 0662 against the AD and AV supertypes; it settles Tnnt1 as AM-side against both neighbours.
   - *What:* pairwise DE of 0662 TH Prkcd Grin2c Glut_9 against 0661, 0664 and 0667 TH Prkcd Grin2c (both directions, SCORE and LOG_FOLD_CHANGE) on CAP dataset 2365, stored as a DE run.
   - *Target:* whether Tnnt1, or another AM marker with a literature quote, ranks for 0662 against each.
   - *Expected output:* further DIFFERENTIAL_EXPRESSION MarkerSources on literature markers only; resolves whether 0662 is separated from its subclass siblings by markers as well as by location.
2. **Cluster-level differential expression within 0662.** 2674, 2675 and 2676 against each other (cluster labelset), to test whether the quoted subtype markers (Tnnt1 for AM3/AMdc, Col5a1 for AMV, Cacna2d1 for ADP, Calb1 [1]) separate them. Resolves the subtype questions on the 2676 and 2675 edges.
3. **Annotation transfer from AM-identified cells.** A per-nucleus annotation-transfer run (AD/AV/AM-labelled source cells) is in preparation elsewhere; when it lands, check that AM-labelled cells reach 0662 (target F1 ≥ 0.75 at supertype level) and how they spread over its three clusters. Expected output: AnnotationTransferEvidence on the 0662 and cluster edges.
4. **Literature.** Verify the Tnnt1 quotes against the full text of Hintiryan et al. 2025 [1], and find a primary transcript-level source for Tnnt1 in adult AM. Rspo2 is handled by a separate quote-verification task.

### Open questions

1. Rspo2 is below detection in every thalamic glutamatergic supertype of the atlas except 0664 TH Prkcd Grin2c Glut_11 (0.16, just above threshold), which has no AM somata. Is it a real AM marker below 10x detection, or a misreading in the source report? (Verification owned elsewhere.)
2. Does any cluster of 0662 correspond to a specific projection-defined AM type (AM3, AMdc, AMv, AMV …)?
3. Do the interanterodorsal somata of 0662, concentrated in cluster 2674, belong to AM neurons at the border or to a distinct border population?
4. Which marker, if any, separates 0662 from 0667 TH Prkcd Grin2c Glut_14 and the other Tnnt1-high TH Prkcd Grin2c supertypes?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Hintiryan et al. 2025 | [40593635](https://pubmed.ncbi.nlm.nih.gov/40593635/) | soma location; NT type; Rspo2, Tnnt1; AM subtypes |
| [2] | Kapustina et al. 2024 | [38427564](https://pubmed.ncbi.nlm.nih.gov/38427564/) | soma location |
| [3] | Turner et al. 2025 · [doi:10.1101/2025.09.30.679413](https://doi.org/10.1101/2025.09.30.679413) | — | soma location; AM subdomains |
| [4] | Govek et al. 2022 | [36476860](https://pubmed.ncbi.nlm.nih.gov/36476860/) | NT type |
| [5] | Yao et al. 2023 (WMBv1) · [doi:10.1038/s41586-023-06812-z](https://doi.org/10.1038/s41586-023-06812-z) | — | Tnnt1 differential expression (CAP dataset 2365) |

<!-- verdict-block-start: edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0662 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.6
  relationship: skos:closeMatch
  mapping_cardinality: "1:1"
  mapping_justification: semapv:UnreviewedManualMapping
  rationale: >
    [tier:STRONGEST] Soma position anchors CS20230722_SUPT_0662 to the
    anteromedial nucleus (region_fraction_100um 0.852, strict 0.630; 63% of
    registered somata in AM, the only candidate with a majority there), and
    Tnnt1 (marker_Tnnt1 CONSISTENT, mean 6.24) ranks for this supertype in
    differential expression against the AD supertype (SCORE rank 97,
    LOG_FOLD_CHANGE rank 54) and the AV supertype (SCORE rank 85). 1 of 2
    markers CONSISTENT: Rspo2 is below detection (0.03) here and in every
    candidate except 0664 (0.16, just above threshold, no AM somata). Close
    rather than exact: no annotation transfer, one marker below detection,
    and Tnnt1 is not specific within the thalamic glutamatergic class.
    MODERATE under the closeMatch rubric because one strong evidence type is
    present for an anatomically defined type (soma registration in AM,
    backed by differential expression placing Tnnt1 on the AM side of the
    AD and AV supertypes) and the contradictions are documented in caveats.
  reconciliation_note: >
    The three child clusters (2674, 2675, 2676 TH Prkcd Grin2c Glut_9) lie
    in or at AM; 2675 and 2676 are recorded as narrower parts; this
    supertype is the level that matches AM as a whole. Rspo2 is DISCORDANT
    on 9 of 10 candidate edges (all but 0664) and rests on the pending
    ASTA-report quote 279797062_7b604467, so it does not discriminate among
    candidates.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Rspo2 is DISCORDANT (0.03, below detection) on this supertype and on
        every candidate except 0664 (0.16, just above threshold, no AM
        somata); it rests on a single pending ASTA-report quote.
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Tnnt1 separates this supertype from the AD and AV supertypes in
        differential expression but is not AM-specific within the thalamic
        glutamatergic class (6th of 35 supertypes by mean); separation from
        the other TH Prkcd Grin2c supertypes rests on soma position alone.
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        22% of registered somata lie within 100 um of AM (boundary scatter)
        and 15% beyond; the interanterodorsal nucleus holds 17% of all
        registered cells (adjacent region, weak counter-evidence).
  proposed_experiments:
    - >
      Pairwise differential expression of 0662 TH Prkcd Grin2c Glut_9 against
      0661, 0664 and 0667 TH Prkcd Grin2c, both directions, by SCORE and
      LOG_FOLD_CHANGE, on CAP dataset 2365; cite only literature-quoted
      markers from it.
    - >
      Annotation transfer from AM-labelled source cells (per-nucleus run in
      preparation); target F1 of at least 0.75 at supertype level.
    - >
      Verify the Tnnt1 quotes against the full text of PMID:40593635.
  unresolved_questions:
    - >
      Which marker, if any, separates 0662 from the Tnnt1-high TH Prkcd
      Grin2c supertypes (0654, 0655, 0656, 0667)?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2676 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.4
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:UnreviewedManualMapping
  rationale: >
    [tier:NEXT] CS20230722_CLUS_2676 is the most AM-confined child of 0662
    (region_fraction_100um 0.870, strict 0.725; 72% of registered somata in
    AM, dorsal and ventral parts) with the highest Tnnt1 of the three
    (marker_Tnnt1 CONSISTENT, 7.20); 1 of 2 markers CONSISTENT, Rspo2
    undetected. A narrower part of AM; nothing yet ties it to a specific AM
    subtype.
  reconciliation_note: >
    Paired with the supertype edge to CS20230722_SUPT_0662 (close match to AM
    as a whole); this cluster is one of three AM subdivisions.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Rspo2 is DISCORDANT (0.00); no cluster-level differential expression
        or annotation transfer separates this cluster from its two siblings.
  proposed_experiments:
    - >
      Differential expression among the three 0662 clusters (cluster
      labelset, both directions, SCORE and LOG_FOLD_CHANGE) to test the
      quoted AM subtype markers Tnnt1, Col5a1, Cacna2d1 and Calb1.
  unresolved_questions:
    - >
      Does cluster 2676 correspond to the Tnnt1-positive AM3 type described
      by Hintiryan et al. 2025?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2675 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.35
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:UnreviewedManualMapping
  rationale: >
    [tier:WEAKEST] CS20230722_CLUS_2675 is the ventral-biased child of 0662
    (region_fraction_100um 0.916, strict 0.688; 69% of registered somata in
    AM, 46% in its ventral part) with moderate Tnnt1 (marker_Tnnt1
    CONSISTENT, 4.87); 1 of 2 markers CONSISTENT, Rspo2 undetected. A
    narrower, ventral part of AM; Col5a1 is near zero, so it does not look
    like the AMV type.
  reconciliation_note: >
    Paired with the supertype edge to CS20230722_SUPT_0662; one of three AM
    subdivisions.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Rspo2 is DISCORDANT (0.04); Tnnt1 is lower than in the other two 0662
        clusters, so part of this cluster may be a Tnnt1-low AM type.
  proposed_experiments:
    - >
      Differential expression among the three 0662 clusters (cluster
      labelset, both directions, SCORE and LOG_FOLD_CHANGE) to test the
      quoted AM subtype markers.
  unresolved_questions:
    - >
      Does cluster 2675 correspond to a ventral AM type (AMv) described by
      Hintiryan et al. 2025?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2674 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  rationale: >
    [tier:CUT] CS20230722_CLUS_2674 is a child of 0662 with fewer somata in
    AM (46%) and 30% of registered cells in the interanterodorsal nucleus; a
    less AM-confined part of the supertype mapping.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2668 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] CS20230722_CLUS_2668 belongs to supertype 0661, has only 35% of
    registered somata in AM and the lowest Tnnt1 of the AM-region clusters
    (2.95).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2677 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] CS20230722_CLUS_2677 somata lie mainly in the parataenial
    nucleus; under 1% are in AM (strict region_fraction 0.009).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0652 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] CS20230722_SUPT_0652 is a midline-intralaminar supertype with
    2% of registered somata in AM; Rspo2 absent and Tnnt1 low.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0661 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] CS20230722_SUPT_0661 has its largest soma share (40%) in the
    lateral group of the dorsal thalamus; 6% in AM (strict region_fraction
    0.061).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0664 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] CS20230722_SUPT_0664 has no registered somata in AM in its
    main spatial dataset (strict region_fraction 0.009 across datasets); its
    Rspo2 (0.16) is the highest of any candidate but does not outweigh
    location for an anatomically defined type.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteromedial_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0667 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] CS20230722_SUPT_0667 somata lie in the medial and intralaminar
    thalamus; 6% in AM (strict region_fraction 0.060), although Tnnt1 is high
    (7.98).
```
<!-- verdict-block-end -->
