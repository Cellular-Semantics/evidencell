# Ventral Lateral Geniculate Nucleus / Intergeniculate Leaflet (LGv/IGL) GABAergic Neuron — WMBv1 Mapping Report
*2026-11-11 · Source: `/Users/do12/Documents/GitHub/evidencell_content/evidencell_2/kb/graphs/thalamus/lgv_igl_gabaergic_neuron.yaml`*

---

## Introduction

The ventral lateral geniculate nucleus (LGv, also called vLGN) and the adjacent intergeniculate leaflet (IGL) are retinorecipient visual nuclei whose neurons are almost entirely GABAergic projection cells rather than thalamocortical relay cells. Mapping this population onto the WMBv1 taxonomy matters because the LGv/IGL is a prethalamic-derived, non-glutamatergic part of the thalamic complex that the atlas splits across several transcriptomic groups.

> The intergeniculate leaflet (IGL) and ventral lateral geniculate nucleus (LGv) are visual nuclei within the lateral geniculate complex of the mouse thalamus that are composed almost exclusively of GABAergic projection neurons. These neurons receive direct retinal input and extend projections to numerous subcortical visual and nonvisual targets, including visual structures, vestibular nuclei, and nuclei involved in circadian behavior and eye movements (Harrington, 1997; Morin and Blanchard, 2001; Morin and Allen, 2006; Seabrook et al., 2017)
> — Brock et al. 2022, Connectivity and circuit function of vLGN GABAergic neurons · [5] <!-- quote_key: 247159795_fb7a534b -->

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments. This matters here because LGv/IGL neurons project to the superior colliculus, pretectum, vestibular nuclei and circadian nuclei [5]; those targets are not evidence of where the somata sit, and the atlas comparison below used only the LGv and IGL entries of the node's location list (region filter MBA:178 and MBA:27).

### Classical type

| Property | Value | References |
|---|---|---|
| Soma location | Ventral lateral geniculate nucleus [UBERON:0002480]; Intergeniculate leaflet of the lateral geniculate complex [UBERON:0035975]; further sites recorded on the node: Superior colliculus [UBERON:0001945], Pretectal region [MBA:1100], Olivary pretectal nucleus [MBA:706], Vestibular nuclei [MBA:701], Zona incerta [MBA:797], Suprachiasmatic nucleus [MBA:286], Subparaventricular zone [MBA:347], Ventrolateral preoptic nucleus [MBA:689], Lateral habenula [MBA:186], Parabrachial nucleus, lateral division [MBA:881], Nucleus of reuniens [MBA:181], Periaqueductal gray [MBA:795] | [1]–[12] |
| NT | GABAergic | [1], [2], [3], [5], [6], [13], [14], [15] |
| Markers | Sox14, Gata2 | [5] |
| Negative markers | none recorded | |
| Neuropeptides | none recorded | |

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Neurotransmitter type:** immunological and transgenic labelling in mouse vLGN/IGL · [5]
  > .We observed complete overlap of GFP and tdTomato expression in the LGv and IGL (Fig. 1D), and no overlap in dLGN. This demonstrates that all cells of the LGv and IGL that are derived from the pTH-R also express Sox14 and are GABAergic
  > — Brock et al. 2022, Connectivity and circuit function of vLGN GABAergic neurons · [5] <!-- quote_key: 247159795_0eefb318 -->
- **Markers (Sox14, Gata2):** transcription factors absent from dLGN · [5]
  > .During embryogenesis, dLGN and IGL/ LGv arise from separate developmental domains, the pTH-C and pTH-R domains, respectively (Vue et al., 2007; Nakagawa and O’Leary, 2001; Suzuki-Hirano et al., 2015). In accordance with this distinct developmental origin, previous work has shown that dLGN is composed of glutamatergic relay neurons, whereas IGL/LGv are almost entirely GABAergic and express transcription factors absent in dLGN, including Sox14 and Gata2 (Borghuis et al., 2014; Seabrook et al., 2017; delogu et al., 2012; Jager et al., 2021)
  > — Brock et al. 2022, Connectivity and circuit function of vLGN GABAergic neurons · [5] <!-- quote_key: 247159795_aeeef91c -->
- **Neurotransmitter type (vLGN):** · [13]
  > .While glutamatergic thalamocortical relay neurons are the predominant neuronal cell type in most thalamic nuclei including dLGN, virtually all neurons in vLGN are GABAergic, including their projection neurons (Gabbott et al., 1994)(Sabbagh et al., 2018) (218551905)(Huang et al., 2019)(Huang et al., 2020)(Salay et al., 2021). These GABAergic neurons are richly diverse and highly organized, with transcriptionally distinct cell types stratified into laminar domains across the lateral-medial axis of the nucleus (218551905)
  > — Govindaiah et al. 2023, Structure, location, and subdivision of mouse vLGN · [13] <!-- quote_key: 255502436_f64915a5 -->
- **Neurotransmitter type (IGL):** · [15]
  > A large fraction of neurons in IGL generate GABA (Moore & Speh, 1993), few are glutamatergic, and none project axons to visual cortex (Harrington, 1997).
  > — Monavarfeshani et al. 2017, vLGN and IGL · [15] <!-- quote_key: 4601077_d5dd8daf -->
- **Subdivision heterogeneity:** · [4]
  > Studies previously found that vLGNe consists of transcriptionally distinct GABAergic subtypes distributed into at least four adjacent laminae.
  > — Stebbins et al. 2024 · [4] <!-- quote_key: 271906359_dab09e39 -->

</details>

Cell Ontology mapping: GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] (BROAD).

---

## Results

Annotation transfer from a single-cell dataset of mouse thalamic GABAergic cells pooled to the LGv/IGL group, together with marker and location comparison against atlas annotations, supports mapping the LGv/IGL GABAergic neurons mainly to the subclass 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba [CS20230722_SUBC_203] (F1=0.66; see tables below), with the remainder falling in the subclass 109 LGv-ZI Otx2 Gaba [CS20230722_SUBC_109]. The pooled group is spread over several atlas subclasses and two atlas classes, so the supportable mapping is at subclass level and cluster-level transfer is sparse (best-supertype F1=0.25 to 0840 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_7 [CS20230722_SUPT_0840]).

![Filtered AT figure for LGv/IGL GABAergic neuron](figures/f1_for_lgv_igl_gabaergic_neuron.png)

*F1 across taxonomy levels for the pooled "LGv/IGL GABA (GABA2-6)" group. Nodes are coloured by F1 with **Purity** (Pur) and **Coverage** (Cov) shown inline. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. The n in the panel title counts cells whose cluster-level assignment passed the 0.8 bootstrap threshold; clusters holding under 5% of them are not drawn. A level missing from a chain has the same purity and coverage as the level next to it (to within 0.01) and is folded into it. Subclass 109 LGv-ZI Otx2 Gaba is not drawn although it is the second-ranked subclass (F1=0.47, Cov=0.31, 90 cells): its cells are spread over clusters that each fall below the 5% cutoff. The 101 ZI Pax6 Gaba branch is the share of the pooled group that lands on zona incerta types.*

The transfer source was the pooled "LGv/IGL GABA (GABA2-6)" group of 295 cells (five published GABAergic clusters placed by the authors outside dLGN, in IGL and LGv) scored against the whole remaining dataset (1,819 other cells), so Purity is measured against all other cells in the dataset. Coverage is the fraction of pooled cells landing on a target; Purity is the fraction of target-assigned cells that come from the pooled group. Pooling five transcriptomic clusters into one anatomical class means F1 is expected to peak at subclass level and to be split across subclasses. The input was SMART-seq read counts mapped against a UMI-based reference, so F1 values are best read as indicative of the subclass-level landing rather than precise.

### 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba [CS20230722_SUBC_203] · 🟡 MODERATE

This subclass is the main atlas home of the LGv/IGL GABAergic population: nearly half of the pooled source cells land on it, and all of the cells that land there come from the pool (F1=0.66; Coverage 0.49, Purity 1.00, 143 cells), and both defining markers are expressed (see property comparison table). Its soma location is only approximately matched, because the subclass also extends into the midbrain and neighbouring thalamic territory.

| Property | Classical | Atlas subclass | Alignment |
|---|---|---|---|
| Soma location | LGv [UBERON:0002480] and IGL [UBERON:0035975] | Thalamus [MBA:549] count_100um=1704; Midbrain [MBA:313] count_100um=932; Ventral part of the lateral geniculate complex [MBA:178] count_100um=751 | APPROXIMATE |
| NT type | GABAergic | GABA | CONSISTENT |
| Sox14 expression | defining marker | 2.53 (cohort percentile 0.833) | CONSISTENT |
| Gata2 expression | defining marker | 3.01 (cohort percentile 0.833) | CONSISTENT |
| Sex ratio | not documented | not available | NOT_ASSESSED |

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas region, NT and marker annotations | Atlas metadata | PARTIAL | region_fraction_100um 0.348 | atlas-internal |
| MapMyCells transfer of LGv/IGL GABA (GABA2-6) | Annotation transfer | PARTIAL | F1=0.66 at subclass | atlas-internal |

*(Child-cluster breakdown: Sox14 is detectable in 0.833 of the subclass's child clusters and Gata2 in all of them; the child-cluster-level mapping was assessed only for the five highest-ranked clusters, none of which carry more than a few cells from the pooled group.)*

**Marker evidence provenance.** Sox14 and Gata2 come from a transcript-level and reporter study of IGL/LGv in which Sox14-lineage cells were shown to be GABAergic and confined to LGv and IGL [5]; the study was performed on the nuclei themselves, not a broader population. Gata2 appears in the atlas as highly expressed among sibling clusters though not in the atlas metadata marker lists for some of the child clusters (a metadata gap, not a contradiction). Sox14 is the atlas category TF or DEFINING on several child clusters, so concordance here is partly nominal for the node's pTH-R-derived component only; the node itself records that the two markers may not cover the whole pooled population.

**Concerns.**
- Location is only APPROXIMATE (`region_fraction_100um: 0.348`; strict fraction 0.201): boundary scatter and a substantial midbrain share; weak to moderate counter-evidence, because the subclass name itself spans LGv together with the neighbouring SPFp and SPFm.
- Only 0.49 of pooled source cells land on this subclass; the rest go to the LGv-ZI Otx2 and ZI Pax6 subclasses, so this subclass accounts for part of the classical type.
- Cells from the source dataset were dissected with an imperfect boundary: 166 of the 295 pooled cells came from dLGN dissections, so some may be adjacent-nucleus cells.

**What would upgrade confidence.** Annotation transfer from a spatially registered LGv/IGL-restricted dataset (for example with LGv and IGL dissected separately) reaching F1 ≥ 0.75 at subclass level; a primary study confirming Sox14 and Gata2 in the pooled population outside the pTH-R-derived component; separate nodes for LGv and IGL.

### 0840 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_7 [CS20230722_SUPT_0840] · 🔴 LOW

The best-scoring supertype for the pooled group falls inside subclass 203 and sits in the right nucleus (region_fraction_100um 0.940; strict 0.833, with reticular nucleus of the thalamus [MBA:262] next), but only a small share of pooled cells land on it (F1=0.25; Coverage 0.15, Purity 1.00, 41 cells), so it narrows the mapping to one portion of the LGv/IGL population rather than to the whole type.

| Property | Classical | Atlas supertype | Alignment |
|---|---|---|---|
| Soma location | LGv and IGL | Thalamus [MBA:549] count_100um=113; Ventral part of the lateral geniculate complex [MBA:178] count_100um=109; Reticular nucleus of the thalamus [MBA:262] count_100um=34 | CONSISTENT |
| NT type | GABAergic | not asserted | NOT_ASSESSED |
| Sox14 expression | defining marker | 0.16 (child-cluster coverage 0.500) | CONSISTENT |
| Gata2 expression | defining marker | 2.94 (child-cluster coverage 1.000) | CONSISTENT |
| Sex ratio | not documented | not available | NOT_ASSESSED |

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas region and marker annotations | Atlas metadata | PARTIAL | region_fraction_100um 0.940 | atlas-internal |
| MapMyCells transfer of LGv/IGL GABA (GABA2-6) | Annotation transfer | PARTIAL | F1=0.25 at supertype | atlas-internal |

*(Child-cluster breakdown not assessed — see proposed experiments; Sox14 is detectable in only half of the child clusters.)*

**Concerns.**
- Sox14 mean expression is low (0.16) and detected in half of the child clusters, so the defining-marker concordance is weak (the discrepancy is the supertype mean, not necessarily a lack of Sox14+ cells).
- Supertype-level transfer is low for every supertype tested (best F1=0.25), so this supertype is the best of several low-scoring options, not a clear match.

**What would upgrade confidence.** A higher-resolution source dataset for LGv/IGL with supertype-level labels; targeted Sox14 in situ on this supertype's cells.

### 109 LGv-ZI Otx2 Gaba [CS20230722_SUBC_109] · 🔴 LOW

About a third of the pooled cells (90 cells, Coverage 0.31, Purity 1.00; F1=0.47 at subclass; F1=0.57 at the 12 HY GABA class level, where 137 pooled cells land) fall in this subclass of the hypothalamic GABA class, which the atlas places partly in LGv, and the source dataset's anatomical assignment of GABA5 to LGv implies that it holds a genuine part of the LGv population. The two defining markers are not detected on it (Sox14 0.03; Gata2 0.02, both below the detection threshold), so it represents a component of LGv GABAergic neurons that does not carry the pTH-R-derived markers.

| Property | Classical | Atlas subclass | Alignment |
|---|---|---|---|
| Soma location | LGv and IGL | Thalamus [MBA:549] count_100um=1140; Ventral part of the lateral geniculate complex [MBA:178] count_100um=772; Hypothalamus [MBA:1097] count_100um=615 | CONSISTENT |
| NT type | GABAergic | GABA | CONSISTENT |
| Sox14 expression | defining marker | 0.03 | DISCORDANT |
| Gata2 expression | defining marker | 0.02 | DISCORDANT |
| Sex ratio | not documented | not available | NOT_ASSESSED |

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas region and marker annotations | Atlas metadata | PARTIAL | region_fraction_100um 0.556 | atlas-internal |
| MapMyCells transfer of LGv/IGL GABA (GABA2-6) | Annotation transfer | PARTIAL | F1=0.47 at subclass | atlas-internal |

*(Child-cluster breakdown not assessed — see proposed experiments.)*

**Concerns.**
- Sox14 and Gata2 both fall below the minimum detectable level on this subclass. The classical node itself notes that Sox14 marks only the pTH-R-derived component and that LGv and IGL each contain a ventral prethalamic-derived region of cells with unstated Sox14 and Gata2 status [5]; heterogeneity is plausible, but the literature gathered does not establish that this component is Sox14-negative.
- Location is CONSISTENT but a share of the subclass lies in the hypothalamus (`region_fraction_100um: 0.556`; strict fraction 0.291), indicating boundary scatter.

**What would upgrade confidence.** A targeted literature search for Sox14-negative LGv GABAergic neurons; ISH of Otx2 with Sox14 and Gata2 in LGv.

<details>
<summary>### Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba [CS20230722_SUBC_203] | — | 6108 | 🟡 MODERATE | Subclass F1=0.66, Sox14 and Gata2 expressed | Primary |
| 0840 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_7 [CS20230722_SUPT_0840] | — | 763 | 🔴 LOW | Best supertype F1=0.25; LGv-restricted | Secondary |
| 109 LGv-ZI Otx2 Gaba [CS20230722_SUBC_109] | — | 5130 | 🔴 LOW | 90 pooled cells; Sox14 and Gata2 absent | Supports broader mapping |
| 3652 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_3 [CS20230722_CLUS_3652] | 0836 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_3 | 40 | ⚪ UNCERTAIN | Cluster-level transfer negligible | Eliminated (almost no transferred cells) |
| 3649 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_3 [CS20230722_CLUS_3649] | 0836 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_3 | 158 | ⚪ UNCERTAIN | Cluster-level transfer weak | Eliminated (few transferred cells) |
| 3655 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 [CS20230722_CLUS_3655] | 0837 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 | 160 | ⚪ UNCERTAIN | Cluster-level transfer weak | Eliminated (few transferred cells) |
| 3654 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 [CS20230722_CLUS_3654] | 0837 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 | 195 | ⚪ UNCERTAIN | Cluster-level transfer weak | Eliminated (almost no transferred cells) |
| 3644 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_2 [CS20230722_CLUS_3644] | 0835 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_2 | 209 | ⚪ UNCERTAIN | Cluster-level transfer negligible | Eliminated (almost no transferred cells) |
| 0837 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 [CS20230722_SUPT_0837] | — | 887 | 🔴 LOW | Supertype F1=0.21 | Eliminated (lower transfer than 0840) |
| 0838 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_5 [CS20230722_SUPT_0838] | — | 763 | 🔴 LOW | Supertype F1=0.17 | Eliminated (lower transfer, midbrain share) |
| 0835 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_2 [CS20230722_SUPT_0835] | — | 1930 | 🔴 LOW | Supertype F1=0.11 | Eliminated (low transfer, broad region) |
| 0872 SCsg Gabrr2 Gaba_1 [CS20230722_SUPT_0872] | — | 5355 | 🔴 REFUTED | Location discordant, one transferred cell | Eliminated (superior colliculus population) |

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The node is defined on an anatomical basis (CLASSICAL_ANATOMICAL): GABAergic neurons of the LGv and IGL [1], [2], [3], [5], [6], [13], [14], [15], with Sox14 and Gata2 recorded as defining markers [5] and soma locations from [1]–[12] (LGv [UBERON:0002480], IGL [UBERON:0035975], among the other sites listed in the Introduction table).

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), plus subclass (rank 2) edges added for annotation-transfer pairing, scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`. The candidate cohort for rank-0 and rank-1 comparison comprised five atlas nodes filtered to GABAergic types in MBA:178 and MBA:27.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE182211 (LGv/IGL GABA (GABA2-6), derived label: five published GABAergic clusters, 295 cells, versus 1,819 other cells) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells; cell_type_mapper |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 2187 (filtered to 2114) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1/manifest.yaml) |
| Script (external) | README.md (284638e (branch base; scored 2026-11-26)) |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1/f1_matrix.csv) |
| Caveats | Derived pooled label; the pool spans three WMB subclasses (203, 109 and a ZI Pax6 Gaba subclass), each at purity 1.0 within this dataset, and two WMB classes, so best class F1 is low (0.57) and best subclass F1 0.66; dissection support is uneven (126 of 295 cells from the LGv dissection, 166 from dLGN-core/shell, 3 from LP); not exhaustive for LGv/IGL GABA (a Sox14+ dLGN interneuron cluster placed in LGv by the authors is excluded); SMART-seq v4 read counts vs UMI reference without gene-length correction; cells not in WMBv1 training. |

**Atlas data sources.** Atlas WMBv1, taxonomy CCN20230722, expression from precomputed_stats_ABC_revision_230821.h5; SHA-256 b21ca985652fb25f9608f99005139a40757133a76fbe845ae5b175c5c26a447b.

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

*Generated by evidencell `b939968` at 2026-12-01T11:12:59+00:00 from [kb/graphs/thalamus/lgv_igl_gabaergic_neuron.yaml](kb/graphs/thalamus/lgv_igl_gabaergic_neuron.yaml).*

**Evidence base table**

| Edge ID | Evidence types | Supports | Source |
|---|---|---|---|
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3652 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3649 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3655 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3654 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3644 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0837 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0840 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0838 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0835 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0872 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUBC_203 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |
| edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUBC_109 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL | atlas-internal |

</details>

---

## Discussion

**Primary mapping:** Ventral lateral geniculate nucleus / intergeniculate leaflet (LGv/IGL) GABAergic neuron → 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba [CS20230722_SUBC_203] at MODERATE confidence. Key support: annotation transfer from the pooled LGv/IGL GABAergic source group and Sox14/Gata2 expression on the subclass. Key caveats: only approximate soma location (the subclass extends into the midbrain) and only about half of the pooled cells landing on it, with the rest in the LGv-ZI Otx2 subclass.

The Cell Ontology has no specific term for this population; GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] is the closest ancestor. Searched CL for thalamic / geniculate / GABAergic terms (labels containing "thalamic", "geniculate", "GABAergic", "interneuron", "projecting"). No CL term describes a ventral lateral geniculate / intergeniculate leaflet GABAergic neuron; CL:4023068 (thalamic excitatory neuron) is glutamatergic and CL:0011005 (GABAergic interneuron) would wrongly exclude the projection neurons that dominate this population. CL:0000617 (A neuron that uses GABA as a vesicular neurotransmitter) is the most specific term the node satisfies in full. A new CL term would need a nucleus-restricted definition (LGv/IGL, prethalamic/pTH-R-derived) to reach EXACT.

### Proposed experiments and follow-ups

1. **Separate LGv and IGL source labels.** What: annotation transfer from a dataset in which LGv and IGL cells are dissected or spatially labelled separately, scored against WMBv1. Target: F1 ≥ 0.75 at subclass level for each nucleus. Expected output: AnnotationTransferEvidence on the subclass edges. Resolves: open questions 1 and 2.
2. **Per-cluster published-label transfer.** Per-cluster numbers for the five source clusters are held in the earlier published-label run (`at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1`); a joint reading of those with this pooled run would show which source cluster feeds each atlas subclass. Resolves: open question 2.
3. **Sox14/Gata2 in situ on the LGv-ZI Otx2 subclass.** What: in situ hybridisation of Otx2, Sox14 and Gata2 in LGv. Target: Sox14/Gata2 status of Otx2+ GABAergic LGv cells. Expected output: LiteratureEvidence or marker-analysis evidence. Resolves: open question 3.

### Open questions

1. Should LGv and IGL be separate classical nodes? The pool spans both nuclei and the atlas places LGv cells in two classes.
2. Which source cluster (GABA2, GABA3, GABA4, GABA5 or GABA6) corresponds to which atlas subclass or supertype?
3. Are there Sox14-negative LGv/IGL GABAergic neurons, as the 109 LGv-ZI Otx2 Gaba landing would imply? A targeted literature trawl is warranted.
4. Do Re-projecting vLGN/IGL neurons belong to the GABAergic population (transmitter caveat recorded on the node)?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Govek et al. 2022 | [36476860](https://pubmed.ncbi.nlm.nih.gov/36476860/) | soma location |
| [2] | https://doi.org/10.1101/2023.05.01.538832 | — | soma location |
| [3] | https://doi.org/10.1101/2025.09.30.679413 | — | soma location |
| [4] | Stebbins et al. 2024 | [39160068](https://pubmed.ncbi.nlm.nih.gov/39160068/) | soma location |
| [5] | Brock et al. 2022 | [36280260](https://pubmed.ncbi.nlm.nih.gov/36280260/) | soma location, markers, NT |
| [6] | Li et al. 2023 | [37949869](https://pubmed.ncbi.nlm.nih.gov/37949869/) | soma location |
| [7] | Salay & Huberman 2021 | [34610302](https://pubmed.ncbi.nlm.nih.gov/34610302/) | soma location |
| [8] | Ribak & Peters 1975 | [1174957](https://pubmed.ncbi.nlm.nih.gov/1174957/) | soma location |
| [9] | Sabbagh et al. 2020 | [32497303](https://pubmed.ncbi.nlm.nih.gov/32497303/) | soma location |
| [10] | Huang et al. 2019 | [30795900](https://pubmed.ncbi.nlm.nih.gov/30795900/) | soma location |
| [11] | Kerschensteiner 2022 | [35385673](https://pubmed.ncbi.nlm.nih.gov/35385673/) | soma location |
| [12] | Hu et al. 2024 | [38865246](https://pubmed.ncbi.nlm.nih.gov/38865246/) | soma location |
| [13] | Govindaiah et al. 2023 | [36609305](https://pubmed.ncbi.nlm.nih.gov/36609305/) | neurotransmitter type |
| [14] | Stebbins et al. 2026 | [41814933](https://pubmed.ncbi.nlm.nih.gov/41814933/) | neurotransmitter type |
| [15] | Monavarfeshani et al. 2017 | [28965517](https://pubmed.ncbi.nlm.nih.gov/28965517/) | neurotransmitter type |

---

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUBC_203 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.55
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] The pooled LGv/IGL GABA source group transfers to CS20230722_SUBC_203 with F1=0.66 in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1 (Purity 1.00, Coverage 0.49), and both Sox14 (marker_Sox14) and Gata2 (marker_Gata2) are CONSISTENT; 2 of 2 markers CONSISTENT. Location is APPROXIMATE (region_fraction_100um: 0.348), and the classical type is broader than this subclass because the pool also lands on other subclasses.
  reconciliation_note: >
    Classical type spans several atlas subclasses (about half of pooled cells land here; the remainder on the LGv-ZI Otx2 subclass and a ZI Pax6 subclass); narrowMatch n:1 rather than closeMatch for that reason. Sibling edge edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUBC_109 carries the other main landing site.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: The source group pools five transcriptomic clusters from LGv and IGL, so F1 peaks at subclass level and is split across subclasses.
    - caveat_type: DISCORDANT_ANATOMY
      description: region_fraction_100um is 0.348 and the subclass also extends into the midbrain.
  proposed_experiments:
    - Annotation transfer from a dataset with LGv and IGL labelled separately, scored against WMBv1, targeting F1 of at least 0.75 at subclass level.
  unresolved_questions:
    - Should LGv and IGL be separate nodes, given that the pooled source group spans several atlas subclasses?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0840 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] CS20230722_SUPT_0840 is the best supertype for the pooled LGv/IGL GABA group in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1 (F1=0.25, Purity 1.00, Coverage 0.15) and is LGv-restricted (region_fraction_100um: 0.940), but covers only a small part of the classical type and Sox14 expression is low.
  reconciliation_note: >
    Child supertype of the primary subclass edge edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUBC_203; the classical type is broader than this supertype.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Low supertype-level transfer (F1=0.25) reflects the pooled source group being spread over many atlas supertypes.
  proposed_experiments:
    - Annotation transfer using a source dataset with supertype-level resolution for LGv and IGL, scored against WMBv1.
  unresolved_questions:
    - Which source cluster corresponds to this supertype?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUBC_109 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:WEAKEST] About a third of the pooled LGv/IGL GABA cells land on CS20230722_SUBC_109 in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1 (F1=0.47 at subclass, Purity 1.00, Coverage 0.31), but both defining markers are DISCORDANT (marker_Sox14, marker_Gata2 below the detection threshold), so it represents a marker-negative component of the pooled population.
  reconciliation_note: >
    Sibling to edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUBC_203; the classical type spans both subclasses. Marker discordance may reflect a Sox14-negative component of LGv; the gathered literature does not establish this.
  caveats:
    - caveat_type: MARKER_NOT_SPECIFIC
      description: Sox14 and Gata2 are both below the minimum detectable level on this subclass.
  proposed_experiments:
    - Test Sox14 and Gata2 status of Otx2-positive GABAergic LGv cells by in situ hybridisation.
  unresolved_questions:
    - Trawl literature for Sox14-negative GABAergic neurons in LGv and IGL; the atlas-side marker absence may be a real subpopulation signal not yet captured in the synthesised evidence.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3652 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Almost none of the pooled LGv/IGL GABA cells reach CS20230722_CLUS_3652 (F1=0.01 at cluster level in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1), so cluster-level correspondence is not supported.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3649 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Few pooled LGv/IGL GABA cells reach CS20230722_CLUS_3649 (F1=0.06 at cluster level in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1), so cluster-level correspondence is not supported.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3655 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Few pooled LGv/IGL GABA cells reach CS20230722_CLUS_3655 (F1=0.06 at cluster level in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1), so cluster-level correspondence is not supported.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3654 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Almost none of the pooled LGv/IGL GABA cells reach CS20230722_CLUS_3654 (F1=0.03 at cluster level in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1), so cluster-level correspondence is not supported.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_CLUS_3644 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Almost none of the pooled LGv/IGL GABA cells reach CS20230722_CLUS_3644 (F1=0.02 at cluster level in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1), so cluster-level correspondence is not supported.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0837 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] CS20230722_SUPT_0837 receives fewer pooled LGv/IGL GABA cells than the best supertype (F1=0.21 in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1), so it is not carried forward as a detailed candidate.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0838 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] CS20230722_SUPT_0838 receives few pooled LGv/IGL GABA cells (F1=0.17 in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1) and has a substantial midbrain share (region_fraction_100um: 0.547).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0835 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] CS20230722_SUPT_0835 receives few pooled LGv/IGL GABA cells (F1=0.11 in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1) and sits in a broad region (region_fraction_100um: 0.566).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_lgv_igl_gabaergic_neuron_to_CS20230722_SUPT_0872 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] CS20230722_SUPT_0872 location is DISCORDANT (region_fraction_100um: 0.032) and only one pooled cell lands on it in at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1.
```
<!-- verdict-block-end -->
