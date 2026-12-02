# Anteroventral thalamic nucleus (AV) excitatory projection neuron — WMBv1 Mapping Report
*2026-11-15 · Source: `kb/graphs/thalamus/anteroventral_thalamic_nucleus_excitatory_neuron.yaml`*

---

## Introduction

The anteroventral nucleus is one of the three anterior thalamic nuclei, and its glutamatergic projection neurons are one of three discrete excitatory cell types that single-cell and spatial transcriptomics resolve in the mouse ATN, one per nucleus; within AV, transcripts, protein products and long-range inputs vary along a dorsomedial–ventrolateral gradient [2]. AV neurons projecting to retrosplenial cortex fall in transcriptomic clusters annotated as AV [3]. The mapping question is therefore which Whole Mouse Brain (WMBv1) type is the AV excitatory population, and whether the node's two published markers, C1ql2 and Bdnf, point to that type.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments.

For AV this matters because the projection-defined AV subtypes in the literature are told apart by their cortical targets [1], which soma position cannot see. What soma position can show is whether an atlas type's cells sit inside the anteroventral nucleus or in the neighbouring anterodorsal and lateral dorsal nuclei, and here that is the most discriminating evidence available.

### Classical type

| Property | Value | References |
|---|---|---|
| Soma location | anteroventral nucleus of thalamus [UBERON:0002685] | [1] [2] [3] |
| Neurotransmitter | glutamatergic | [1] [4] |
| Markers | C1ql2; Bdnf (both from a single marker statement whose source is still being verified; see below) | [1] |
| Cell Ontology | thalamic excitatory neuron (CL:4023068), BROAD | — |
| Definition basis | CLASSICAL_ANATOMICAL | — |

Shared ATN properties (Slc17a6, glutamatergic identity) are recorded on the parent ATN node and apply here by inheritance.

<details>
<summary>Details — source evidence for classical type properties</summary>

- **Soma location:** projection-defined ATN cell types, adult mouse · [1]. The node's notes record that this passage could not be found in the text of the cited paper, so its source is unverified:
  > Second, the AV contains three unique neuron types: AV1 neurons are located in dorsomedial AV and project to prelimbic, anterior cingulate, and anterior retrosplenial areas. AV2 neurons are found in ventrolateral AV and project to granular retrosplenial and ventral visual stream areas. AV3 neurons are found in dorsolateral AV and project to both prefrontal and visual cortical areas.
  > — Hintiryan et al. 2025 · [1] <!-- quote_key: 279797062_79c8b7ec -->
- **Soma location:** single-cell RNA-seq, spatial transcriptomics and multiplexed FISH of the adult mouse ATN · [2]
  > Combining single-cell RNA sequencing, spatial transcriptomics, and multiplexed fluorescent in situ hybridization, we identify three discrete excitatory cell-type clusters that correspond to the known nuclei of the ATN and uncover marker genes, molecular pathways, and putative functions of these cell types. We further illustrate graded spatial variation along the dorsomedial- ventrolateral axis for all individual nuclei of the ATN and additionally demonstrate that the anteroventral nucleus exhibits spatially covarying protein products and long-range inputs.
  > — Kapustina et al. 2024 · [2] <!-- quote_key: 268122794_e9176ba6 -->
- **Soma location:** Epi-Retro-Seq of retrogradely labelled thalamic projection neurons, adult mouse; retrosplenial-projecting clusters 13 and 26 annotated as AV · [3]
  > Notably, TH RSP neurons showed no overlap in enriched clusters with any other cortical projections, and were uniquely enriched in clusters 13, 26 and 47. These clusters were annotated by their gene expression patterns as belonging to the anteroventral (AV) nucleus (clusters 13 and 26), and anterodorsal (AD) nucleus (cluster 47), which is consistent with TH RSP projections originating from anterior thalamic nuclei 21 .
  > — Epi-Retro-Seq preprint 2023 · [3] <!-- quote_key: 258464391_5a791974 -->
- **NT type:** projection-defined ATN cell types, adult mouse · [1]
  > . all 13 projection-defined ATN cell types are glutamatergic neurons, distinct in local morphology and topological organization
  > — Hintiryan et al. 2025 · [1] <!-- quote_key: 279797062_9833fcee -->
- **NT type:** embryonic single-cell RNA-seq lineage trajectories, developing mouse · [4]
  > Our analysis revealed the sequential emergence of glutamatergic thalamic nuclei, where lateral and intermediate nuclei such as the AD/AV/AM
  > — Govek et al. 2022 · [4] <!-- quote_key: 254404676_7a6fba23 -->
- **Markers (C1ql2, Bdnf):** marker statement, assay not stated, adult mouse · [1]. This quote came from an ASTA deep-research report and has not yet been checked against the paper:
  > . the superior marker genes identified for each ATN subnuclei were Pvalb for the AD, C1ql2 for the AV, and Rspo2 for the AM, while Bdnf and Tnnt1 mark the AV and AM, respectively
  > — Hintiryan et al. 2025 · [1] <!-- quote_key: 279797062_7b604467 -->

</details>

### Cell Ontology mapping

Cell Ontology mapping: thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] (BROAD).

---

## Results

Soma position from MERFISH registration places the AV excitatory neuron in 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642], whose somata lie 70% inside the anteroventral nucleus and 91% inside or within 100 µm of it (see soma heat-map and Table 1); this is the primary mapping, at moderate confidence. The node's two listed markers do not support it: differential expression and atlas expression both place C1ql2 and Bdnf highest in the neighbouring anterodorsal supertype, 0641 AD Serpinb7 Glut_1 [CS20230722_SUPT_0641], whose somata lie in the anterodorsal nucleus, not in AV (see the DE table below).

There is no annotation-transfer evidence for this node, so the call rests on soma position, atlas expression and a stored differential-expression panel of the three anterior-nucleus supertypes.

### Differential expression between the anterior-nucleus supertypes

A stored CAP differential-expression panel compares the three supertypes that hold the anterior-nucleus excitatory neurons, 0641 AD Serpinb7 Glut_1 [CS20230722_SUPT_0641], 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] and 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662], pairwise in both directions and each against the other 34 supertypes of the WMBv1 thalamic glutamatergic class. Each comparison lists the top 200 genes by SCORE and, separately, by LOG_FOLD_CHANGE ([run record](../../kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/manifest.yaml)). Mean expression is from the WMBv1 MapMyCells precomputed statistics.

**C1ql2, the node's first listed marker, is a marker of the anterodorsal supertype in this run, not of the anteroventral one.** It ranks highest on 0641 AD Serpinb7 Glut_1: it is the **rank 1 gene by SCORE** for 0641 against the rest of the thalamic glutamatergic class (rank 10 by LOG_FOLD_CHANGE), rank 5 by SCORE against 0642 AV Col27a1 Glut_1 (rank 66 by LOG_FOLD_CHANGE), and rank 4 by SCORE against 0662 TH Prkcd Grin2c Glut_9 (rank 25 by LOG_FOLD_CHANGE). Its mean expression is 8.74 in 0641, 1.01 in 0642 and 0.11 in 0662. For 0642, C1ql2 is absent from both top-200 lists against 0641, and appears only by LOG_FOLD_CHANGE against 0662 (rank 10) and against the rest of the class (rank 8), never in a SCORE list. So C1ql2 is somewhat higher in the AV supertype than in the AM supertype or the thalamic class at large, but 7.7 log2 units lower than in the AD supertype (mean 1.01 against 8.74 log2(CPM+1)), where it is the top-scoring gene. The atlas's own metadata agrees: C1ql2 is listed as a defining marker of 0641 AD Serpinb7 Glut_1 and of its child 2613 AD Serpinb7 Glut_1 [CS20230722_CLUS_2613] (Table 1). The published marker therefore points to the anterodorsal type. Whether C1ql2 stays on this node depends on verification of the marker quote it rests on (279797062_7b604467, an ASTA-report quote not yet checked against Hintiryan et al. 2025 [1]); that check is being done separately, and this report does not change the marker.

| Gene | Mean expression 0641 AD / 0642 AV / 0662 AM-located | DE result (ranking) | Reading |
|---|---|---|---|
| C1ql2 (node marker) | 8.74 / 1.01 / 0.11 | 0641 vs rest: SCORE rank 1, LOG_FOLD_CHANGE rank 10; 0641 vs 0642: SCORE 5, LOG_FOLD_CHANGE 66; 0641 vs 0662: SCORE 4, LOG_FOLD_CHANGE 25; 0642 vs 0662 and 0642 vs rest: LOG_FOLD_CHANGE 10 and 8 only; 0642 vs 0641: in neither list | Points to the AD supertype |
| Bdnf (node marker) | 6.44 / 3.51 / 4.09 | In no top-200 list of any comparison, under either ranking | Does not discriminate; highest mean in the AD supertype |
| Npsr1 (atlas-side) | 0.50 / 8.67 / 0.54 | 0642 vs 0641: LOG_FOLD_CHANGE rank 1, SCORE 29; 0642 vs 0662: LOG_FOLD_CHANGE 1, SCORE 3; 0642 vs rest: LOG_FOLD_CHANGE 1, SCORE 5 | Separates the AV supertype from both siblings and from the class |
| Itga4 (atlas-side) | 0.34 / 7.31 / 4.18 | 0642 vs 0641: LOG_FOLD_CHANGE 7, SCORE 42; 0642 vs 0662: SCORE 15, LOG_FOLD_CHANGE 54; 0642 vs rest: SCORE 12, LOG_FOLD_CHANGE 15 | Separates the AV supertype, most strongly from AD |

Bdnf's absence from every top-200 list is not absence of expression: it is expressed in all three supertypes (above), most in 0641. Npsr1 and Itga4 are listed only to show that 0642 has strong genes of its own; they carry no literature support for AV and are not node markers *(note: they are candidates for a targeted literature search only; see proposed experiments)*. The 0642 vs rest comparison was CAP-precomputed and the others computed on demand, so log fold changes are compared only within a comparison, never across.

### 0642 AV Col27a1 Glut_1 · 🟡 MODERATE

**Table 1 — Property comparison**

| Property | Classical | Supertype (CS20230722_SUPT_0642) | Best cluster | Alignment |
|---|---|---|---|---|
| Soma location | anteroventral nucleus of thalamus [UBERON:0002685] | 70% in Anteroventral nucleus of thalamus [MBA:255], 21% within 100 µm, 9% beyond (see heat-map) | not resolved: both children are AV-centred (66% and 75% in AV; see child heat-maps) | CONSISTENT |
| NT type | glutamatergic | not asserted at supertype level | Glut (both children) | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| C1ql2 expression | defining marker | 1.01 (cohort pct 0.917) | 1.31 (CLUS_2616); 0.72 (CLUS_2615) | CONSISTENT (but see DE: 7.7 log2 units lower than the AD supertype, 1.01 against 8.74 log2(CPM+1)) |
| Bdnf expression | defining marker | 3.51 (cohort pct 0.542) | 3.26 (CLUS_2616); 3.76 (CLUS_2615) | CONSISTENT (mid-cohort) |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

![Soma distribution for Anteroventral thalamic nucleus (AV) excitatory projection neuron target](figures/CS20230722_SUPT_0642_anat_cell_ratio_f898d4ca.png)

*Soma distribution of CS20230722_SUPT_0642 across the brain anatomy ontology (regions ≥ 2% of the supertype's registered cells, one MERFISH dataset; bar label = share of all registered cells). The cells concentrate in the Anteroventral nucleus of thalamus [MBA:255] (70%), consistent with the classical type's soma location; the Lateral dorsal nucleus of thalamus [MBA:155] holds 18% of all registered cells and the Anterodorsal nucleus [MBA:64] 3.5%.*

Of the supertype's registered somata, 70.4% are inside the anteroventral nucleus, 20.9% are outside it but within 100 µm, and 8.7% lie further away. The largest region outside AV, in both the summary and the heat-map, is the lateral dorsal nucleus, with 18.4% of all registered cells, a share that includes cells within 100 µm of AV *(note: the lateral dorsal nucleus adjoins AV dorsolaterally and the Allen anatomy groups it with the anterior nuclei; adjacent region, weak counter-evidence)*.

*(2 of 2 child clusters show the same profile: AV-centred somata, C1ql2 low (0.72 and 1.31) and Bdnf mid-level; neither leads, so the supportable mapping is at supertype level.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma registration and marker expression | Atlas metadata | PARTIAL | region_fraction_100um 0.913; strict 0.719 | atlas-internal |

Soma position identifies 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] as the anteroventral excitatory population, at moderate confidence: it is the only supertype of its subclass, it is named for AV in the atlas, and 70% of its somata lie inside the anteroventral nucleus with a further 21% within 100 µm (see heat-map). This is the 1:1 picture Kapustina et al. report, one discrete excitatory type per ATN nucleus [2]. The confidence ceiling comes from the markers: neither of the node's two listed markers selects this supertype, and the stronger one, C1ql2, selects its anterodorsal neighbour (see the DE table). Stage A's marker scoring reflects this: in the 5-member cohort of glutamatergic clusters with somata in or near AV, the two anterodorsal clusters ranked first and second on C1ql2 and Bdnf, while the two AV clusters ranked third and fourth on markers despite their much stronger location.

**Supporting evidence**
- Soma registration: Stage A region_fraction_100um 0.913 and strict region_fraction 0.719 for the anteroventral nucleus [MBA:255]; the single-dataset soma split is 70% in, 21% within 100 µm, 9% beyond.
- Atlas identity: the supertype is named for AV, and in the stored DE panel it is separated from both anterior-nucleus siblings and from the rest of the thalamic glutamatergic class by its own genes (Npsr1, Itga4; see DE table), so it is a distinct atlas type, not part of a continuum with AD or AM.
- Both child clusters are glutamatergic and AV-centred.

**Marker evidence provenance**
- **C1ql2:** a single marker statement, assay not stated, from an ASTA-report quote that is still pending verification against Hintiryan et al. 2025 [1]. No transcript-level study on identified AV neurons is cited. Atlas data contradict it as an AV marker: the gene is listed as a DEFINING marker on 0641 AD Serpinb7 Glut_1 and its child cluster 2613, and DE ranks it first by SCORE for that supertype against the thalamic glutamatergic class. On this supertype it is expressed at 1.01, which Stage B scores CONSISTENT only because the cohort is small (cohort percentile 0.917 of 5 members at rank 1) *(note: the CONSISTENT label reflects detectability, not specificity)*. Its fate on this node depends on the quote verification.
- **Bdnf:** rests on the same pending quote. It is expressed at mid-cohort level here (3.51, cohort percentile 0.542) and higher in the anterodorsal supertype (6.44); DE does not rank it in any comparison, so it neither supports nor refutes this mapping.
- **Atlas annotation vs. expression:** no LISTED_NOT_EXPRESSED or LISTED_NO_EXPRESSION_DATA discrepancy is recorded on this edge.
- **Supertype-name circularity:** none; neither node marker appears in the supertype name.
- Because neither node marker discriminates AV, the node has no literature marker that selects its atlas type. A targeted literature search for AV-specific transcripts (for example Npsr1, Itga4) in the ATN single-cell and in-situ literature, including Kapustina et al. 2024 [2], would address this.

**Concerns**
- The node's markers point to the anterodorsal supertype, not to this one (see DE table). This is a provenance question about the markers, not evidence that AV neurons are anterodorsal: soma position places the AD supertype outside AV (next section).
- 8.7% of somata lie beyond 100 µm of AV; the lateral dorsal nucleus holds 18.4% of all registered cells, including some within 100 µm *(note: adjacent region — Lateral dorsal nucleus of thalamus [MBA:155]; weak counter-evidence)*.
- NT type is not asserted at supertype level in the atlas; both child clusters are glutamatergic.
- No annotation transfer: no AV-labelled cells have yet been scored against the atlas.

**What would upgrade confidence**
- Annotation transfer from an AV-labelled source group onto WMBv1, with F1 ≥ 0.75 at supertype level (AnnotationTransferEvidence).
- A verified literature marker for AV that the atlas confirms, replacing or confirming C1ql2 and Bdnf once quote 279797062_7b604467 is checked.

<details>
<summary>Child-cluster soma heat-maps (2615 and 2616 AV Col27a1 Glut_1)</summary>

![Soma distribution for child cluster 2615 AV Col27a1 Glut_1](figures/CS20230722_CLUS_2615_anat_cell_ratio_836c8e93.png)

*Soma distribution of 2615 AV Col27a1 Glut_1 [CS20230722_CLUS_2615] (regions ≥ 2% of registered cells). 65.8% of somata are in the Anteroventral nucleus of thalamus [MBA:255], 23.8% within 100 µm and 10.5% beyond; the Lateral dorsal nucleus of thalamus [MBA:155] holds 23.4% of all registered cells and the Anterodorsal nucleus [MBA:64] 7.1%.*

![Soma distribution for child cluster 2616 AV Col27a1 Glut_1](figures/CS20230722_CLUS_2616_anat_cell_ratio_2820a576.png)

*Soma distribution of 2616 AV Col27a1 Glut_1 [CS20230722_CLUS_2616] (regions ≥ 2% of registered cells). 74.6% of somata are in the Anteroventral nucleus of thalamus [MBA:255], 18.3% within 100 µm and 7.1% beyond; the Lateral dorsal nucleus of thalamus [MBA:155] holds 13.8% of all registered cells.*

The two clusters differ mainly in how many of their cells sit toward the lateral dorsal nucleus *(note: this could correspond to the dorsomedial–ventrolateral gradient within AV reported by Kapustina et al. [2], but the Allen anatomy has no AV subdivisions, so the soma data cannot test that here)*.

</details>

### 0641 AD Serpinb7 Glut_1 · 🔴 LOW

**Table 1 — Property comparison**

| Property | Classical | Supertype (CS20230722_SUPT_0641) | Best cluster | Alignment |
|---|---|---|---|---|
| Soma location | anteroventral nucleus of thalamus [UBERON:0002685] | 0% in Anteroventral nucleus of thalamus [MBA:255], 24% within 100 µm, 76% beyond; 87% in Anterodorsal nucleus [MBA:64] (see heat-map) | Anterodorsal nucleus [MBA:64] main region in both children | APPROXIMATE (Stage B); evidence against AV |
| NT type | glutamatergic | not asserted at supertype level | Glut (both children) | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| C1ql2 expression | defining marker | 8.74 (cohort pct 0.958; atlas category DEFINING) | 9.09 (CLUS_2614); 8.38 (CLUS_2613, atlas category DEFINING) | CONSISTENT |
| Bdnf expression | defining marker | 6.44 (cohort pct 0.958) | 6.99 (CLUS_2614); 5.89 (CLUS_2613) | CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

![Soma distribution for Anteroventral thalamic nucleus (AV) excitatory projection neuron candidate](figures/CS20230722_SUPT_0641_anat_cell_ratio_98ba16d6.png)

*Soma distribution of CS20230722_SUPT_0641 across the brain anatomy ontology (regions ≥ 2% of the supertype's registered cells, one MERFISH dataset; bar label = share of all registered cells). The cells concentrate in the Anterodorsal nucleus [MBA:64] (87%), not in the classical type's anteroventral nucleus; a further 7% register to fibre tracts (medial forebrain bundle system, stria medullaris; region names from the heat-map).*

None of this supertype's somata register inside the anteroventral nucleus in this dataset; 24.0% lie within 100 µm of it and 76.0% further away. The Anterodorsal nucleus [MBA:64] holds 87.1% of all registered cells; this share counts every cell registered to AD, so it can include some of the cells within 100 µm of AV, but the summary does not say how many *(note: AD adjoins AV dorsomedially, so many of the cells within 100 µm are probably AD cells at the shared border)*. Stage A's strict region_fraction of 0.135 for this supertype is higher than the 0% here because Stage A takes the larger value across two MERFISH datasets; the heat-map uses one.

*(2 of 2 child clusters, 2613 and 2614 AD Serpinb7 Glut_1, express C1ql2 and Bdnf highly and have their main soma location in the anterodorsal nucleus.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma registration and marker expression | Atlas metadata | PARTIAL | region_fraction_100um 0.288; strict 0.135 | atlas-internal |

This anterodorsal supertype is where the node's published markers point, but soma position argues against it being the AV population, and it is kept here at low confidence only to show that conflict. C1ql2 and Bdnf are both expressed most strongly here among the candidates (Table 1), and C1ql2 is its top-scoring DE gene against the thalamic glutamatergic class. But its somata lie in the anterodorsal nucleus (see heat-map), the atlas names it for AD, and Kapustina et al. resolve AD and AV as separate excitatory types [2]. If the marker quote proves to be a misreading, this edge has no remaining support; if it is verified, the conflict between the published markers and the atlas would need a closer look at the source's AV definition.

**Supporting evidence**
- C1ql2 and Bdnf: highest means among the candidates (8.74 and 6.44), with child-cluster coverage 1.000 for both; C1ql2 is an atlas DEFINING marker here.

**Marker evidence provenance**
- As for 0642: both markers rest on one pending ASTA-report quote, assay not stated [1]. Their concordance with this supertype is concordance with the anterodorsal type, so it supports the markers being AD markers, not this mapping.

**Concerns**
- 0% of somata inside AV in the single-dataset split; 76.0% lie beyond 100 µm, and the anterodorsal nucleus holds 87.1% of all registered cells *(note: adjacent region — Anterodorsal nucleus [MBA:64]; adjacency makes it weak counter-evidence by distance, but the atlas and the literature treat AD as a separate nucleus-level type, which is strong counter-evidence by identity)*.
- 7% of registered cells fall in fibre tracts (heat-map), consistent with border registration around the anterodorsal nucleus *(note: interpretation)*.

**What would upgrade or retire this edge**
- Verification of quote 279797062_7b604467 against the full text of Hintiryan et al. 2025 [1]. A misreading would retire this edge.
- Annotation transfer from AV-labelled cells: little transfer to this supertype would refute it.

<details>
<summary>Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] | — | 7531 | 🟡 MODERATE | 70% somata in AV; AV-named supertype | Primary |
| 0641 AD Serpinb7 Glut_1 [CS20230722_SUPT_0641] | — | 720 | 🔴 LOW | C1ql2 top DE gene; somata in AD | Secondary (where the markers point) |
| 2613 AD Serpinb7 Glut_1 [CS20230722_CLUS_2613] | 0641 AD Serpinb7 Glut_1 | 587 | 🔴 LOW | C1ql2 high; somata in anterodorsal nucleus | Eliminated (anterodorsal cluster) |
| 2614 AD Serpinb7 Glut_1 [CS20230722_CLUS_2614] | 0641 AD Serpinb7 Glut_1 | 133 | 🔴 LOW | C1ql2 high; somata in anterodorsal nucleus | Eliminated (anterodorsal cluster) |
| 2615 AV Col27a1 Glut_1 [CS20230722_CLUS_2615] | 0642 AV Col27a1 Glut_1 | 3666 | 🔴 LOW | AV-centred; no lead over sibling | Eliminated as a separate mapping (covered by 0642) |
| 2616 AV Col27a1 Glut_1 [CS20230722_CLUS_2616] | 0642 AV Col27a1 Glut_1 | 3865 | 🔴 LOW | AV-centred; no lead over sibling | Eliminated as a separate mapping (covered by 0642) |
| 2636 CM-IAD-CL-PCN Sema5b Glut_1 [CS20230722_CLUS_2636] | 0649 CM-IAD-CL-PCN Sema5b Glut_1 | 1373 | 🔴 REFUTED | Somata in midline/intralaminar nuclei | Eliminated (midline/intralaminar location) |
| 0649 CM-IAD-CL-PCN Sema5b Glut_1 [CS20230722_SUPT_0649] | — | 5604 | 🔴 REFUTED | 5% of somata in or near AV | Eliminated (midline/intralaminar location) |
| 0662 TH Prkcd Grin2c Glut_9 [CS20230722_SUPT_0662] | — | 2900 | 🔴 REFUTED | Somata in anteromedial nucleus; C1ql2 0.11 | Eliminated (anteromedial type) |
| 0501 BST-po Iigp1 Glut_1 [CS20230722_SUPT_0501] | — | 155 | 🔴 REFUTED | C1ql2 absent; bed nucleus/pallidal | Eliminated (C1ql2 absent, wrong region) |

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The AV excitatory projection neuron is defined anatomically (definition basis CLASSICAL_ANATOMICAL) as the glutamatergic [1] [4] projection neuron with soma in the anteroventral nucleus of thalamus [UBERON:0002685] [1] [2] [3]. Its two defining markers, C1ql2 and Bdnf, rest on one marker statement [1] taken from an ASTA deep-research report and not yet verified against the paper. Shared ATN properties, including Slc17a6, are on the parent ATN node.

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`. The queried region was Anteroventral nucleus of thalamus [MBA:255] with a glutamatergic NT filter; each rank's surviving cohort had 5 members.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Soma heat-maps.** Rendered with `python -m evidencell.anat_heatmap {accession} CCN20230722 --root MBA:567 --cutoff 0.02`; the in-region / within 100 µm / beyond splits come from the same tool's `--summary --target MBA:255` output. Each figure and split uses one MERFISH dataset (10.1038/s41586-023-06812-z), the one with the most registered cells for that node (1,722 cells for 0642, 1,190 for 0641, 821 for 2615, 901 for 2616). Region names without a facts-file identifier (anterior group of the dorsal thalamus, fibre tracts, medial forebrain bundle system, stria medullaris) come from this tool.

**Differential expression.** Stored panel run [`de_run_20261201_wmb_th_atn_supertype_panel`](../../kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/manifest.yaml) (results: [`de_results.yaml`](../../kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/de_results.yaml)), from CAP dataset [2365](https://celltype.info/project/803/dataset/2365), the WMBv1 thalamic glutamatergic class (115,401 cells, 35 supertypes). Tool: cap-client 0.4.0 (`cap degs`); design: pairwise in both directions between 0641, 0642 and 0662, and each against the other 34 supertypes; top 200 genes per comparison by SCORE and by LOG_FOLD_CHANGE, p ≤ 0.01, seed 42. Method per comparison: 0642 vs rest CAP-precomputed; all others on demand (0641 vs rest and 0662 vs rest fell back to on-demand). Ranks were read with `just de-lookup --dataset https://celltype.info/project/803/dataset/2365 --labelset supertype --label "<label>" [--vs "<label>"] --ranking SCORE|LOG_FOLD_CHANGE` and from the results file. No new DE was fetched for this report. Mean expression in the DE table is from `TaxonomyDB.expression()` on the same stats file. A curator-side analysis of the same run is in `research/thalamus/de_atn_supertypes_20261201/notes.md`; every number used here was checked against the run or the expression accessor.

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

**Evidence base**

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0642 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0641 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2613 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2614 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2615 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2616 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2636 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0649 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0662 | ATLAS_METADATA | PARTIAL | atlas-internal |
| edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0501 | ATLAS_METADATA | PARTIAL | atlas-internal |

*Generated by evidencell `d67c096` at 2026-12-02T17:25:27+00:00 from [kb/graphs/thalamus/anteroventral_thalamic_nucleus_excitatory_neuron.yaml](../../kb/graphs/thalamus/anteroventral_thalamic_nucleus_excitatory_neuron.yaml).*

</details>

---

## Discussion

### Best candidate and caveats

**Primary mapping:** Anteroventral thalamic nucleus (AV) excitatory projection neuron → 0642 AV Col27a1 Glut_1 [CS20230722_SUPT_0642] at MODERATE confidence. Key support: soma position (70% in AV, 91% in or within 100 µm) and the one-type-per-nucleus structure of the ATN [2]. Key caveats: the node's markers do not select this supertype and C1ql2 selects its anterodorsal neighbour; no annotation transfer yet.

The Cell Ontology has no specific term for this population; thalamic excitatory neuron [[CL:4023068](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:4023068)] is the closest ancestor. No nucleus-specific CL term (searched anterior/anteroventral thalamic, head direction cell); broad parent only. Mapping confidence MEDIUM. Potential CL contribution; CL has no head-direction cell term.

The main result of this report is about the node's markers rather than its atlas type. Soma position and differential expression give a consistent picture of the atlas: one AV supertype, distinct from the AD and AM supertypes, with its own strong genes. The published C1ql2 marker does not fit that picture: in the DE panel it is the top-scoring gene of the anterodorsal supertype. Both readings cannot be right unless the source defines AV differently from the atlas. The likeliest explanation is a misreading in the ASTA report, but only checking the paper can settle it *(note: interpretation)*.

### Proposed experiments and follow-ups

1. **Verify the marker quote.** *What:* check quote 279797062_7b604467 against the full text of Hintiryan et al. 2025 [1]. *Target:* confirm or correct which nucleus each named marker (Pvalb, C1ql2, Bdnf, Rspo2, Tnnt1) is assigned to. *Expected output:* verified quote status; the C1ql2 and Bdnf markers on this node are kept or moved accordingly (owned by the separate verification session). *Resolves:* open questions 1–2; the 0641 edge.
2. **Find a literature marker for AV.** *What:* targeted literature search of the ATN single-cell and in-situ literature, including Kapustina et al. 2024 [2], for AV-enriched transcripts; atlas-side candidates to search for are Npsr1 and Itga4, which separate 0642 from both siblings in the DE panel. *Target:* a primary, transcript-level quote naming a gene as enriched in AV. *Expected output:* a LiteratureEvidence-backed defining marker, then a DE MarkerSource citing the stored panel. *Resolves:* open question 3.
3. **Annotation transfer from AV-labelled cells.** *What:* a per-nucleus annotation transfer of the Kapustina et al. ATN cells onto WMBv1, with AV-labelled cells as their own source group, is in preparation and not yet in the KB; when it lands, score the AV group against 0642 and 0641. *Target:* F1 ≥ 0.75 at supertype level for 0642, and little transfer to 0641. *Expected output:* AnnotationTransferEvidence on both edges. *Resolves:* the moderate ceiling on 0642; retires or keeps 0641.
4. **Cluster-level DE within AV.** *What:* a new DE comparison (not fetched here) of 2615 AV Col27a1 Glut_1 against 2616 AV Col27a1 Glut_1, both directions, by SCORE and by LOG_FOLD_CHANGE, stored with `just import-de-run`. *Target:* genes that separate the two clusters, to compare with the dorsomedial–ventrolateral gradient reported in AV [2]. *Expected output:* a stored DE run. *Resolves:* open question 4.

### Open questions

1. Is C1ql2 an AV marker in Hintiryan et al. 2025, or an ASTA misreading? In WMBv1 it is the top-scoring DE gene of the anterodorsal supertype and 7.7 log2 units lower in the AV supertype (mean 1.01 against 8.74 log2(CPM+1)).
2. Same question for Bdnf, which rests on the same quote and is expressed more in the anterodorsal supertype than in the AV supertype, though DE does not rank it.
3. Which literature marker, verified at transcript level, selects the AV supertype?
4. Do the two AV clusters (2615, 2616) correspond to the dorsomedial–ventrolateral gradient in AV, or to the AV1–AV3 projection types, whose source passage is itself unverified?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Hintiryan et al. 2025 | [40593635](https://pubmed.ncbi.nlm.nih.gov/40593635/) | soma location; neurotransmitter type; markers (pending quote) |
| [2] | Kapustina et al. 2024 | [38427564](https://pubmed.ncbi.nlm.nih.gov/38427564/) | soma location; one excitatory type per ATN nucleus |
| [3] | Epi-Retro-Seq preprint, [doi:10.1101/2023.05.01.538832](https://doi.org/10.1101/2023.05.01.538832) | — | soma location (retrosplenial-projecting AV clusters) |
| [4] | Govek et al. 2022 | [36476860](https://pubmed.ncbi.nlm.nih.gov/36476860/) | neurotransmitter type |

<!-- verdict-block-start: edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0642 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.6
  relationship: skos:closeMatch
  mapping_cardinality: "1:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Soma position anchors the match to CS20230722_SUPT_0642:
    region_fraction_100um 0.913 and strict 0.719 for the anteroventral nucleus
    (single-dataset split 70% in, 21% within 100 um, 9% beyond), it is the only
    supertype of the AV-named subclass, and the ATN resolves as one excitatory
    type per nucleus. Close rather than exact because neither node marker selects
    it: C1ql2 is 1.01 here vs 8.74 in the anterodorsal supertype
    CS20230722_SUPT_0641, where the stored DE panel ranks it first by SCORE
    against the thalamic glutamatergic class; Bdnf is mid-cohort (3.51) and in no
    DE list. AT absent.
  reconciliation_note: >
    Paired with the 0641 edge, which carries the node's markers but not its soma
    location. The marker conflict is a provenance question on the pending quote
    279797062_7b604467, owned by a separate verification session; this verdict
    does not depend on the markers.
  caveats:
    - caveat_type: NO_DISCRIMINATING_MARKER
      description: >
        The node's markers C1ql2 and Bdnf rest on one pending ASTA-report quote.
        C1ql2 is the top-scoring DE gene (SCORE rank 1 vs the thalamic
        glutamatergic class) of the anterodorsal supertype CS20230722_SUPT_0641
        and is 1.01 vs 8.74 in this supertype; Bdnf is not ranked in any
        comparison. No node marker selects this supertype.
    - caveat_type: MERFISH_REGISTRATION_UNCERTAINTY
      description: >
        8.7% of registered somata lie beyond 100 um of the anteroventral nucleus;
        the lateral dorsal nucleus holds 18.4% of all registered cells, including
        some within 100 um (adjacent nucleus; weak counter-evidence).
  proposed_experiments:
    - >
      Verify quote 279797062_7b604467 against the full text of PMID:40593635 to
      settle whether C1ql2 and Bdnf are AV markers.
    - >
      Targeted literature search for an AV-enriched transcript; atlas-side
      candidates Npsr1 and Itga4 separate this supertype from both anterior-nucleus
      siblings in the stored DE panel but have no literature support yet.
    - >
      When the per-nucleus annotation transfer of the Kapustina ATN cells is in
      the KB, score the AV-labelled source group against this supertype (target
      F1 >= 0.75 at supertype level).
    - >
      New DE comparison of CS20230722_CLUS_2615 vs CS20230722_CLUS_2616 (both
      directions, SCORE and LOG_FOLD_CHANGE) to test whether the two AV clusters
      follow the dorsomedial-ventrolateral gradient reported for AV.
  unresolved_questions:
    - >
      Which literature marker, verified at transcript level, selects the AV
      supertype? Neither C1ql2 nor Bdnf does.
    - >
      Do the two AV clusters correspond to the dorsomedial-ventrolateral gradient
      in AV or to the AV1-AV3 projection types (source passage unverified)?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0641 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  relationship: evidencell:UncertainRelationship
  rationale: >
    [tier:NEXT] The node's markers point here (C1ql2 8.74, Bdnf 6.44; C1ql2 is
    an atlas DEFINING marker of CS20230722_SUPT_0641 and its SCORE rank-1 DE gene
    against the thalamic glutamatergic class), but soma position argues against
    an AV identity: 0% of registered somata in the anteroventral nucleus in the
    single-dataset split, 87.1% of all registered cells in the anterodorsal
    nucleus (Stage A strict region_fraction 0.135, region_fraction_100um 0.288),
    and the atlas names it for AD.
  reconciliation_note: >
    Live only through the pending marker quote 279797062_7b604467. If the quote
    is a misreading (C1ql2 belonging to AD), this edge should move to REFUTED;
    the primary mapping is the 0642 edge. Left as UncertainRelationship until
    the quote is verified.
  caveats:
    - caveat_type: DISCORDANT_ANATOMY
      description: >
        Somata lie in the anterodorsal nucleus, not the anteroventral nucleus:
        0% in, 24.0% within 100 um, 76.0% beyond in the single-dataset split.
    - caveat_type: MARKER_NOT_SPECIFIC
      description: >
        Marker concordance here rests on one pending ASTA-report quote; the
        concordance supports C1ql2 and Bdnf being anterodorsal genes rather
        than this mapping.
  proposed_experiments:
    - >
      Verify quote 279797062_7b604467 against the full text of PMID:40593635;
      a misreading retires this edge.
    - >
      When AV-labelled annotation transfer is available, confirm that little of
      the AV source group transfers to this supertype.
  unresolved_questions:
    - >
      Is C1ql2 an AV marker in PMID:40593635, or an ASTA misreading? In WMBv1 it
      is the top-scoring DE gene of the anterodorsal supertype.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2613 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Anterodorsal child cluster of CS20230722_SUPT_0641: high C1ql2
    (8.38, atlas DEFINING) and Bdnf, but somata centred on the anterodorsal
    nucleus (region_fraction_100um 0.332); covered by the 0641 edge.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2614 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Anterodorsal child cluster of CS20230722_SUPT_0641: highest
    C1ql2 (9.09) and Bdnf of the cohort, but somata centred on the anterodorsal
    nucleus (region_fraction_100um 0.243); covered by the 0641 edge.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2615 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  rationale: >
    [tier:CUT] AV-centred child of CS20230722_SUPT_0642 (65.8% of somata in the
    anteroventral nucleus) with no evidence that it leads its sibling
    CS20230722_CLUS_2616; the mapping is held at supertype level.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2616 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  rationale: >
    [tier:CUT] AV-centred child of CS20230722_SUPT_0642 (74.6% of somata in the
    anteroventral nucleus) with no evidence that it leads its sibling
    CS20230722_CLUS_2615; the mapping is held at supertype level.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_CLUS_2636 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Midline/intralaminar cluster (mediodorsal and central medial
    nuclei lead its location); region_fraction_100um 0.104 and strict 0.019
    for the anteroventral nucleus; C1ql2 0.40.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0649 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Midline/intralaminar supertype; Stage B location DISCORDANT
    (region_fraction_100um 0.047, strict 0.006); C1ql2 0.14 with child coverage
    0.25.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0662 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Anteromedial-nucleus supertype (anteromedial nucleus leads its
    location; region_fraction_100um 0.182 for AV); C1ql2 0.11, and the stored
    DE panel separates it from the AV supertype.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_anteroventral_thalamic_nucleus_excitatory_neuron_to_CS20230722_SUPT_0501 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] Bed-nucleus/pallidal supertype outside the anterior thalamus;
    C1ql2 0.00 (DISCORDANT) and region_fraction_100um 0.153, strict 0.012.
```
<!-- verdict-block-end -->
