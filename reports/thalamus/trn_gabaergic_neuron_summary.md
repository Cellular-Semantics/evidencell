# Thalamic reticular nucleus (TRN/RT) GABAergic neuron — WMBv1 (CCN20230722) Mapping Report
*2026-11-11 · Source: `kb/graphs/thalamus/trn_gabaergic_neuron.yaml`*

---

## Introduction

The thalamic reticular nucleus is a thin sheet of GABAergic neurons wrapped around the anterior and lateral faces of the dorsal thalamus; it is the major source of inhibition onto thalamic relay nuclei and gates thalamocortical traffic for sensory processing, attention and sleep [1], [4]. Its neurons are not uniform: single-nucleus RNA-seq resolves a continuous transcriptomic gradient whose extremes, marked by mutually exclusive Spp1 and Ecel1, form core- and shell-like subnetworks with first-order and higher-order thalamic nuclei [1]. This report maps the whole TRN population (the umbrella node; the two gradient poles are separate KB nodes) onto the Whole Mouse Brain taxonomy.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments.

This matters little for TRN, whose axons stay inside the thalamus [4], [6], but two points follow. First, the TRN is thin and is traversed by thalamocortical and corticothalamic fibres [4], [6], so registered somata spill into the adjoining internal capsule and other fibre tracts. Second, the Allen Mouse Brain Atlas treats the reticular nucleus as a single structure with no core or shell parts, so soma position cannot show where a cell sits on the core/shell axis.

### Classical type

| Property | Value | References |
|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | [1], [2], [3], [4], [5], [6] |
| Neurotransmitter | GABAergic | [1], [2], [3], [4], [7], [8] |
| Defining markers | Pvalb (majority, ~70% of TRN cells, not universal), Gad1, Gad2, Sst (a subpopulation in rodent; the majority of neurons in cat and monkey) | Pvalb [9], [10], [11], [12]; Gad1 [7], [11]; Gad2 [7]; Sst [13], [14] |
| Negative markers | Gabra4, Gabrd (review statement, assay not stated); Penk (Met-enkephalin immunostaining, cat) | Penk [15] |
| Neuropeptides | Sst | [13], [15] |
| Definition basis | Classical multimodal | — |
| Cell Ontology | GABAergic neuron (CL:0000617), broad | — |

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Soma location:** single-nucleus RNA-seq with electrophysiology and connectivity mapping · adult mouse TRN · [1]
  > The thalamic reticular nucleus (TRN), the major source of thalamic inhibition, regulates thalamocortical interactions that are critical for sensory processing, attention and cognition1–5.
  > — Li et al. 2020, Major neuronal classes with soma in the mouse thalamic region · [1] <!-- quote_key: 220696191_0d9ab57d -->
- **Soma location / neurotransmitter:** Epi-Retro-Seq, snmC-seq and scRNA-seq integration · adult mouse RT · [2]
  > Other more ventral and lateral regions of the thalamus (such as LGv and RT) contain GABAergic inhibitory neurons that are either reciprocally connected with thalamic excitatory neurons or project to subcortical structures such as the basal ganglia and brainstem 20 .
  > — Zhou et al. 2023, Major neuronal classes with soma in the mouse thalamic region · [2] <!-- quote_key: 258464391_a576f421 -->
- **Soma location / neurotransmitter:** MERFISH (ABC Atlas) registered to CCFv3 · adult mouse RT, class 12 HY GABA · [3]
  > class 12 HY GABA is found in the reticular thalamus, zona incerta and ventral lateral geniculate nucleus (CCFv3 annotations; RT, ZI, and LGv, respectively, see Table S1) but also in the hypothalamus
  > — Turner et al. 2025, Classification systems and naming conflicts · [3] <!-- quote_key: 282311854_83c180d9 -->
- **Soma location / neurotransmitter:** review · [4]
  > The thalamic reticular nucleus is a relatively thin sheet of neurons that surrounds the anterior, lateral and, to some extent, ventral surfaces of the dorsal thalamus, and it is entirely composed of GABAergic cells.
  > — Andrés et al. 2011, Structure and anatomical location · [4] <!-- quote_key: 22614021_6bd1f0a7 -->
- **Soma location:** review · [5]
  > The thalamic reticular nucleus (TRN) is a thin lamellar layer of cells between the outer medullary plate of the thalamus and the internal capsule that surrounds the anterior and lateral aspects of the main body of the thalamus
  > — Gao et al. 2024, Structure and anatomical location · [5] <!-- quote_key: 269061517_9804a4e1 -->
- **Soma location:** review (background) · rodent TRN sectors · [6]
  > Corticothalamic and thalamocortical fibers pass through the TRN giving off collaterals that innervate the reticular cells
  > — Pazo et al. 2013, Structure and anatomical location · [6] <!-- quote_key: 45471682_d26faa77 -->
- **Neurotransmitter / Gad1 / Gad2:** single-cell in situ hybridization for GAD65 and GAD67 mRNA · rat reticular thalamic nucleus · [7]
  > Sections of the reticular thalamic nucleus were processed for in situ hybridization histochemistry at the single cell level with RNA probes for both isoforms of glutamate decarboxylase (M(r) 65,000: glutamate decarboxylase 65 and M(r) 67,000: glutamate decarboxylase 67), the rate limiting enzyme of GABA synthesis.
  > — Delfs et al. 1996, Neurotransmitters, receptors, and neuropeptides · [7] <!-- quote_key: 13838378_20379fb3 -->
- **Neurotransmitter:** electron-microscopic immunocytochemistry for glutamic acid decarboxylase · cat somatosensory TRN · [8]
  > Electron microscopic immunocytochemistry of the same part of the reticular nucleus revealed processes immunoreactive for glutamic acid decarboxylase and identifiable as both collateral axon terminals and presynaptic dendrites of GABAergic reticular nucleus cells.
  > — Yen et al. 1985, Connectivity · [8] <!-- quote_key: 11351142_bb87302f -->
- **Pvalb:** statement citing earlier work (assay not stated) · mouse TRN · [9]
  > TRN neurons are defined by the expression of the parvalbumin gene (Biasi et al., 1994), their fast spiking action and specific connectivity, which is strictly confined within the thalamus.
  > — Sellers et al. 2014, Developmental origin and maturation · [9] <!-- quote_key: 13962500_281f85a8 -->
- **Pvalb:** PV immunohistochemistry · rodent thalamus · [10]
  > Interestingly, many inhibitory neurons in this nucleus express PV and, in rodents, the thalamic PV+ inhibitory neurons are almost exclusively located in the TRN (Lein et al., 2007).
  > — Klimczak et al. 2024, Markers and anatomical context · [10] <!-- quote_key: 273588794_cb2ac3cf -->
- **Pvalb / Gad1 / core-pole Spp1:** review statement (assay not stated) · [11]
  > glutamate decarboxylase 67 and parvalbumin (PV), which is expressed in approximately 70% of these cells (Klimczak et al., 2024).
  > — Flores et al. 2026, Structure and anatomical location · [11] <!-- quote_key: 285258741_478ed0bb -->
- **Pvalb:** immunohistochemistry · rat TRN, postnatal development to 1 year · [12]
  > The thalamic reticular neurons are GABAergic, and parvalbumin is always colocalized with GABA in these cells.
  > — Malinova et al. 2013, Developmental origin and maturation · [12] <!-- quote_key: 28027406_16344549 -->
- **Sst (marker and neuropeptide):** SOM-IRES-Cre reporter lines with SOM immunostaining (rodent), SOM immunostaining (human) · SOM marks a subpopulation distinct from PV cells · [13]
  > We dissociated the connectivity, physiology, and circuit functions of neurons within rodent nRT, based on parvalbumin (PV) and somatostatin (SOM) expression, and validated the existence of such populations in human nRT.
  > — Clemente-Perez et al. 2017, Neurotransmitters, receptors, and neuropeptides · [13] <!-- quote_key: 4577451_49fd75a1 -->
- **Sst:** statement citing Li et al. 2020 (assay not stated) · mouse · [14]
  > PHb GABA neurons, which are defined by the coexpression of Vgat, Gad1, and Gad2, do not express parvalbumin or somatostatin, classic markers of TRN neurons
  > — Weil et al. 2022, Markers and anatomical context · [14] <!-- quote_key: 249575101_cb3f6032 -->
- **Sst neuropeptide:** somatostatin immunohistochemistry · cat and monkey · [15]
  > We report here that at least the majority of neurons in the nucleus reticular-is of the cat are also characterized by immunoreactivity to antisera prepared against somatostatin
  > — Graybiel & Elde 1983, Connectivity · [15] <!-- quote_key: 2564943_95c06a97 -->
- **Penk (negative):** Met-enkephalin immunostaining · cat nucleus reticularis · [15]. No verbatim quote is held in this report's evidence set.
- **Gabra4, Gabrd (negative):** a review statement on rodent nRT citing two earlier studies, assay not stated. The source is not in this report's reference list.

</details>

Cell Ontology mapping: GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] (BROAD).

---

## Results

Annotation transfer of single-nucleus RNA-seq profiles from micro-dissected, Pvalb-tdTomato-labelled TRN (Li et al. 2020 [1]), together with marker expression and MERFISH soma position, places the TRN in subclass 093 RT-ZI Gnb3 Gaba [CS20230722_SUBC_093]: 667 of 670 source nuclei land there, and 80% of the subclass's registered somata lie inside the reticular nucleus (see figures and Table 1). Within the subclass, most nuclei land on supertype 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] (F1=0.91) and its cluster 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] (F1=0.77); differential expression shows that 1604 is the Spp1-high core pole of the TRN gradient while its four sibling clusters carry Ecel1, so the TRN spans several clusters and supertypes rather than matching any one of them.

![Annotation transfer for TRN GABAergic neurons](figures/f1_for_trn_gabaergic_neuron.png)

*F1 across taxonomy levels for the one source group relevant to the TRN GABAergic neuron: Li et al. 2020's Gad2+ Pvalb+ TRN cluster, run as a single label ("TRN Pvalb+", 670 nuclei) [1]. Nodes are coloured by F1 with **Purity** (Pur) and **Coverage** (Cov) shown inline. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. With a single source group, Purity is 1.0 at every target and only Coverage discriminates. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. The panel header counts the 500 nuclei with a confident cluster-level call; clusters holding under 5% of them are not drawn.*

The source data were published only as ln(TPM+1) from full-length Smart-seq2 libraries, so the query was mapped as pre-normalised log2(CPM+1) expression with a gene-length correction rather than as counts; read the F1 values as indicative rather than counts-grade. A sensitivity run without the correction agreed cell-for-cell at 99.9% (subclass), 98.7% (supertype) and 95.4% (cluster), and because the label mixes core and shell cells, low cluster-level F1 here is expected scatter, not mismatch.

### 093 RT-ZI Gnb3 Gaba · 🟡 MODERATE

**Table 1 — Property comparison**

| Property | Classical | Subclass 093 | Best cluster (1604) | Alignment |
|---|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | 80% in Reticular nucleus of the thalamus [MBA:262], 12% within 100 µm, 8% beyond (see soma figure) | 89% in RT, 9% within 100 µm, 2% beyond | CONSISTENT |
| NT type | GABAergic | GABA | GABA | CONSISTENT |
| Pvalb expression | defining marker | 7.68 (cohort pct 0.962) | 11.17 | CONSISTENT |
| Gad1 expression | defining marker | 9.66 | 11.87 | CONSISTENT |
| Gad2 expression | defining marker | 10.71 | 10.84 | CONSISTENT |
| Sst expression | defining marker / neuropeptide | 5.75 | 5.97 | CONSISTENT |
| Gabra4 expression | negative marker | 4.50 | 2.71 | DISCORDANT |
| Gabrd expression | negative marker | 0.75 | 2.51 | DISCORDANT |
| Penk expression | negative marker | 0.15 | 0.00 | SUBC: DISCORDANT (borderline); CLUS: CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

![Soma distribution for TRN GABAergic neuron target](figures/CS20230722_SUBC_093_anat_cell_ratio_120c871a.png)

*Soma distribution of CS20230722_SUBC_093 across the brain anatomy ontology (regions holding ≥ 2% of the subclass's registered cells; colour = cell fraction). The cells concentrate in the Reticular nucleus of the thalamus (80%), consistent with the classical type's soma location; the zona incerta part of the subclass name is a small fringe, falling inside the hypothalamic lateral zone row (2.6%).*

*(Child-cluster coverage is 1.000 for Pvalb, Gad1, Gad2 and Sst across the subclass; the negative markers are expressed at varying levels across it, and the Spp1-high core profile is confined to cluster 1604. Best match: CLUS_1604.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma position and metadata | Atlas metadata | PARTIAL | region_fraction_100um 0.923; strict 0.820 | atlas-internal |
| Li 2020 TRN Pvalb+ nuclei, MapMyCells | Annotation transfer | SUPPORT | 667/670 nuclei to 093; log2CPM query | — |

Marker expression and annotation transfer from transgene-labelled, micro-dissected TRN nuclei [1] support placing the TRN GABAergic neuron in subclass 093 RT-ZI Gnb3 Gaba [CS20230722_SUBC_093]; the subclass is slightly broader than the TRN, so this is the containing atlas type rather than an exact counterpart. Almost every source nucleus lands here, the subclass expresses all four defining markers, and four-fifths of its somata sit in the reticular nucleus with most of the rest just across its boundary. Among the 23 GABAergic RT-resident candidates scored for this node, 093 stood well clear (discovery score 8 against a next-best 4).

**Supporting evidence**
- Annotation transfer of the Li 2020 Pvalb+ TRN nuclei: class 12 HY GABA takes all confidently assigned nuclei and subclass 093 takes 667 of 670 (see figure). The source cells were defined by anatomy (micro-dissected TRN) and a Pvalb reporter, so this is direct evidence of where TRN cells sit in the taxonomy, not convergence on a shared marker.
- Soma position: 80% of the 8,535 registered cells in the reticular nucleus, 12% within 100 µm of it and 8% beyond (heat-map summary on the Zhuang et al. MERFISH dataset). Turner et al. place class 12 HY GABA in RT, zona incerta and ventral LGN [3]; the heat-map shows that within subclass 093 the RT share dominates.
- Pvalb, Gad1, Gad2 and Sst are all expressed across the subclass (child-cluster coverage 1.000).

**Marker evidence provenance**
- **Pvalb:** protein-level evidence (immunohistochemistry) in rodent TRN [10], [12], plus statements with no stated assay [9], [11]. Flores et al. give PV in about 70% of TRN cells [11], so Pvalb is a majority marker rather than a universal one. The atlas confirms it at transcript level.
- **Gad1 / Gad2:** transcript-level, single-cell in situ hybridization in rat reticular nucleus [7]; the review statement in [11] adds GAD67.
- **Sst:** in rodent, SOM marks a subpopulation distinct from PV cells (reporter lines plus immunostaining) [13]; in cat and monkey, at least the majority of reticular neurons are somatostatin-immunoreactive [15]. Weil et al.'s description of Sst as a classic TRN marker cites Li et al. without a stated assay [14]. Sst as a pan-TRN marker therefore holds for carnivore and primate, and only as a subpopulation marker in mouse.
- **Gabra4 / Gabrd:** the only support is a review statement on rodent nRT with no stated assay, and it is not in this report's reference list. The atlas detects both transcripts throughout the subclass. This is a weakly sourced negative-marker claim meeting clear transcript-level expression (see Concerns).
- **Penk:** cat Met-enkephalin immunostaining [15]. Penk is effectively absent in the atlas (0.15 at subclass level, at the detection floor; 0.00 in cluster 1604), so the DISCORDANT label at subclass level is borderline.
- **Atlas annotation:** Pvalb, Gad1, Gad2, Sst and Gabrd are strongly expressed in 093 relative to its siblings (sibling percentile 0.974) but are not on the atlas metadata marker lists for the subclass. No marker is listed but unexpressed.

**Concerns**
- Cells outside the reticular nucleus: 12% lie within 100 µm (boundary scatter — could reflect registration error; weak counter-evidence) and 8% beyond 100 µm; fibre tracts hold 7.8% of all somata (internal capsule 4.7%). *(note: the internal capsule borders the TRN laterally [5], and fibres pass through the nucleus [6], so fibre-tract calls are the expected registration spill for a thin sheet.)* A smaller fringe lies in the hypothalamic lateral zone, which holds the zona incerta, and the pallidum (2.6% and 2.1%). *(note: the zona incerta lies ventral to the thalamus near the ventral pole of the TRN; this fringe is why the subclass is broader than the TRN.)*
- Gabra4 (4.50) and Gabrd (0.75) are detectable across the subclass, and differential expression shows Gabrd is enriched in cluster 1604 relative to the rest of the hypothalamic partition (log fold change 4.55, rank 35 by log fold change; absent from the score-ranked list). The negative-marker claim rests on a review statement with no stated assay. *(note: absence of the receptor subunit protein at synapses could coexist with detectable mRNA.)*
- Single source dataset, mapped as pre-normalised log2(CPM+1) expression; F1 is indicative, not counts-grade.

**What would upgrade confidence**
- An independent counts-based TRN dataset mapped to CCN20230722 (target: ≥ 95% of source cells on subclass 093) as AnnotationTransferEvidence.
- A primary source testing Gabra4 and Gabrd in identified mouse TRN neurons, at transcript and protein level.

### 0435 RT-ZI Gnb3 Gaba_5 · 🟡 MODERATE

**Table 1 — Property comparison**

| Property | Classical | Supertype 0435 | Best cluster (1604) | Alignment |
|---|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | 83% in RT [MBA:262], 12% within 100 µm, 5% beyond | 89% in RT, 9% within 100 µm, 2% beyond | CONSISTENT |
| NT type | GABAergic | not asserted at supertype | GABA | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Pvalb expression | defining marker | 10.95 (cohort pct 0.987) | 11.17 | CONSISTENT |
| Gad1 expression | defining marker | 10.73 | 11.87 | CONSISTENT |
| Gad2 expression | defining marker | 10.82 | 10.84 | CONSISTENT |
| Sst expression | defining marker / neuropeptide | 7.39 | 5.97 | CONSISTENT |
| Gabra4 expression | negative marker | 2.92 (cohort pct 0.208) | 2.71 | DISCORDANT |
| Gabrd expression | negative marker | 2.31 (cohort pct 0.987) | 2.51 | DISCORDANT |
| Penk expression | negative marker | 0.11 | 0.00 | SUPT: DISCORDANT (borderline); CLUS: CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

![Soma distribution for TRN GABAergic neuron target](figures/CS20230722_SUPT_0435_anat_cell_ratio_a7d41855.png)

*Soma distribution of CS20230722_SUPT_0435 across the brain anatomy ontology (regions holding ≥ 2% of the supertype's registered cells; colour = cell fraction). The cells concentrate in the Reticular nucleus of the thalamus (83%), consistent with the classical type's soma location; fibre tracts hold the largest share (8.3% of all somata; internal capsule 4.1%), with about 5% elsewhere in the thalamus, and there is no zona incerta row.*

*(All five child clusters express Pvalb, Gad1, Gad2 and Sst (child-cluster coverage 1.000). The Spp1-high core profile is confined to one child, 1604; the other four carry higher Ecel1 (see differential expression below). Best match: CLUS_1604.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma position and metadata | Atlas metadata | PARTIAL | region_fraction_100um 0.948; strict 0.854 | atlas-internal |
| Li 2020 TRN Pvalb+ nuclei, MapMyCells | Annotation transfer | SUPPORT | F1=0.91 at supertype (517 nuclei) | — |

Annotation transfer from transgene-labelled TRN nuclei [1] and marker expression identify supertype 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] as the largest TRN component in the atlas (F1=0.91; Coverage 0.83), but the supertype is narrower than the TRN: it is one of several RT-resident supertypes of subclass 093. It is the most RT-confined supertype of the subclass (83% of somata in the nucleus, no zona incerta row) and expresses Pvalb at the top of its cohort.

**Supporting evidence**
- 517 of 670 source nuclei land on 0435; the next supertype, 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433], takes 64 (see figure).
- All four defining markers at high level, with Pvalb at cohort percentile 0.987 among the five RT-resident GABAergic candidates.
- Soma: 83% in the reticular nucleus and 12% within 100 µm of it.

**Differential expression within 0435.** A stored CAP panel compares cluster 1604 with each of its four siblings in both directions, and 1604 with the rest of the WMBv1 hypothalamic-neurons partition (the 171,281-cell CAP dataset holding class 12 HY GABA; not the whole brain), each ranked by score and by log fold change (top 200 genes, p < 0.01).

| Comparison | Ranking | Classical / gradient markers in the list (rank) |
|---|---|---|
| 1604 vs each sibling (1600–1603) | log fold change | Spp1 rank 1 or 2 in all four |
| 1604 vs each sibling | score | Gad1 rank 1–6 in all four; Spp1 rank 8–22 |
| each sibling vs 1604 | log fold change | Ecel1 rank 17–31 in all four |
| each sibling vs 1604 | score | Ecel1 rank 28–61 in all four; Sst rank 174 (1600 only) |
| 1604 vs rest of partition | score | Gad1 rank 1, Pvalb rank 8, Gad2 rank 110 |
| 1604 vs rest of partition | log fold change | Spp1 rank 2, Pvalb rank 5, Gabrd rank 35, Sst rank 86 |

Atlas mean expression (TaxonomyDB, log2 CPM-scale) agrees: Spp1 is 7.60 in 1604 and ≤ 1.15 in the four siblings, Ecel1 is 0.88 in 1604 and 4.24–6.12 in the siblings, and Pvalb is 10.78–11.17 in all five, which is why Pvalb appears in no sibling comparison. Li et al. place mutually exclusive Spp1 and Ecel1 at the two extremes of the TRN gradient [1], and Flores et al. describe core neurons as almost exclusively expressing Spp1 [11]:

> Core neurons are located mainly in the central region of the TRN and are distinguished by their larger somas and more extensive dendritic trees, allowing for greater integration of synaptic inputs. Additionally, these cells almost exclusively express secreted phosphoprotein 1 gene (Li et al., 2020).
> — Flores et al. 2026, Structure and anatomical location · [11] <!-- quote_key: 285258741_478ed0bb -->

The published markers therefore point to 1604 as the core pole and to its siblings as the Ecel1 side of the gradient: supertype 0435 contains both poles and is not a core-only type. Pvalb, the umbrella node's main marker, is equally high across 0435 and is among the strongest discriminators of 1604 from the hypothalamic partition, as expected for a pan-TRN marker. *(note: Sst is higher in three of the four Ecel1-side siblings (8.03–9.16) than in 1604 (5.97), which fits the rodent SOM subpopulation that connects to distinct thalamocortical circuits [13]; the DE lists show it only weakly, in one sibling comparison by score.)*

**Concerns**
- The TRN is broader than 0435: 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] (88% of somata in the reticular nucleus, Pvalb 10.28, Sst 7.79) and 0432 RT-ZI Gnb3 Gaba_2 [CS20230722_SUPT_0432] (65% strict, 82% within 100 µm) are also RT-resident yet take few Li 2020 nuclei (F1 0.19 and 0.07).
- Nuclei landing on 0435 spread over its clusters: of the 517, 315 land on 1604, 104 on its four siblings; the remainder have no confident cluster-level call.
- Gabra4 and Gabrd are detectable (Gabrd 2.31, at cohort percentile 0.987), against a weakly sourced negative-marker claim. Penk (0.11) sits at the detection floor.
- Single source dataset, log2CPM query; F1 is indicative.

**What would upgrade confidence**
- A counts-based TRN dataset mapped to CCN20230722, testing whether the 0435 versus 0433 split of TRN cells holds (target F1 ≥ 0.80 for 0435).
- Spatial expression of Spp1, Ecel1, Pvalb and Sst in RT, to place 0433 and 0432 on the core/shell axis.

### 1604 RT-ZI Gnb3 Gaba_5 · 🟡 MODERATE

**Table 1 — Property comparison**

| Property | Classical | Supertype 0435 | Cluster 1604 | Alignment |
|---|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | 83% in RT | 89% in RT [MBA:262], 9% within 100 µm, 2% beyond | CONSISTENT |
| NT type | GABAergic | not asserted | GABA | CONSISTENT |
| Pvalb expression | defining marker | 10.95 | 11.17 (cohort pct 0.994) | CONSISTENT |
| Gad1 expression | defining marker | 10.73 | 11.87 (cohort pct 0.994) | CONSISTENT |
| Gad2 expression | defining marker | 10.82 | 10.84 | CONSISTENT |
| Sst expression | defining marker / neuropeptide | 7.39 | 5.97 (atlas category NEUROPEPTIDE) | CONSISTENT |
| Gabra4 expression | negative marker | 2.92 | 2.71 | DISCORDANT |
| Gabrd expression | negative marker | 2.31 | 2.51 (cohort pct 0.989) | DISCORDANT |
| Penk expression | negative marker | 0.11 | 0.00 | CONSISTENT |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

![Soma distribution for TRN GABAergic neuron target](figures/CS20230722_CLUS_1604_anat_cell_ratio_53d775d7.png)

*Soma distribution of CS20230722_CLUS_1604 across the brain anatomy ontology (regions holding ≥ 2% of the cluster's registered cells; colour = cell fraction). The cells concentrate in the Reticular nucleus of the thalamus (89%), consistent with the classical type's soma location. The atlas does not divide the nucleus into core and shell, so the figure cannot show where in the TRN these cells sit.*

*(Per-cluster facts: Spp1 high and Ecel1 near-absent on 1604, the reverse of its four siblings; Penk absent on 1604, present at the detection floor on its parent supertype.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas soma position and metadata | Atlas metadata | PARTIAL | region_fraction_100um 0.976; strict 0.904 | atlas-internal |
| Li 2020 TRN Pvalb+ nuclei, MapMyCells | Annotation transfer | SUPPORT | F1=0.77 at cluster (315 nuclei) | — |

Annotation transfer and differential expression identify cluster 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] as the single largest cluster-level home of TRN nuclei (F1=0.77; Coverage 0.63) and as the Spp1-high core pole of the TRN gradient, so it is a part of the TRN rather than its counterpart. It is the most RT-confined candidate (89% of somata in the nucleus) and ranks first among the RT-resident GABAergic clusters scored for this node (discovery score 10 against a next-best 8, cohort of 5).

**Supporting evidence**
- 315 of the 670 source nuclei land on 1604; the next cluster, 1601, takes 37 (see figure).
- Differential expression (log fold change ranking): Spp1 is the first- or second-ranked gene for 1604 against every sibling, and Ecel1 is enriched in every sibling against 1604. By score, Gad1 ranks first against the hypothalamic partition and among the top six against each sibling.
- Pvalb, Gad1 and Gad2 at the top of the cohort; Penk absent.

**Concerns**
- 1604 is one pole of a continuous gradient [1]. Li et al.'s source label mixes core and shell cells, so the umbrella TRN node cannot map 1:1 to it; the core node of the KB is its natural counterpart.
- 1604 holds 162 cells in the 10x data, a small cluster (its MERFISH registration counts 3,604 cells).
- Gabra4 (2.71) and Gabrd (2.51, cohort percentile 0.989) are detectable, and Gabrd is enriched against the hypothalamic partition by log fold change; the negative-marker claim is weakly sourced.
- Single source dataset, log2CPM query; F1 is indicative.

**What would upgrade confidence**
- Reproducing the cluster-level distribution with a counts-based TRN dataset (target F1 ≥ 0.75 at cluster level).

<details>
<summary>### Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 093 RT-ZI Gnb3 Gaba [CS20230722_SUBC_093] | — | 9558 | 🟡 MODERATE | 667/670 nuclei; 80% somata in RT | Primary |
| 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | — | 3161 | 🟡 MODERATE | Supertype F1=0.91; spans core and shell | Secondary (part of TRN) |
| 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] | 0435 RT-ZI Gnb3 Gaba_5 | 162 | 🟡 MODERATE | Cluster F1=0.77; Spp1-high core pole | Secondary (core pole) |
| 1584 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1584] | 0431 RT-ZI Gnb3 Gaba_1 | 150 | 🔴 LOW | Pvalb and Sst near-absent | Eliminated (Pvalb-low, ZI-leaning) |
| 1586 RT-ZI Gnb3 Gaba_2 [CS20230722_CLUS_1586] | 0432 RT-ZI Gnb3 Gaba_2 | 453 | 🔴 LOW | RT cluster; 4 source nuclei | Eliminated (few TRN nuclei land) |
| 1593 RT-ZI Gnb3 Gaba_3 [CS20230722_CLUS_1593] | 0433 RT-ZI Gnb3 Gaba_3 | 1330 | 🔴 LOW | RT cluster; 31 source nuclei | Eliminated (minor TRN component) |
| 0432 RT-ZI Gnb3 Gaba_2 [CS20230722_SUPT_0432] | — | 2036 | 🔴 LOW | 65% somata in RT; 22 nuclei | Eliminated (minor TRN component) |
| 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] | — | 2195 | 🔴 LOW | 88% somata in RT; 64 nuclei | Eliminated (minor TRN component) |
| 0434 RT-ZI Gnb3 Gaba_4 [CS20230722_SUPT_0434] | — | 569 | 🔴 LOW | 24% somata in RT; pallidum | Eliminated (mostly outside RT) |
| 0442 PVHd-SBPV Six3 Prox1 Gaba_1 [CS20230722_SUPT_0442] | — | 1281 | 🔴 REFUTED | 1% somata in RT; hypothalamic | Eliminated (hypothalamic, Pvalb-low) |
| 5274 COP NN_1 [CS20230722_CLUS_5274] | 1181 COP NN_1 | 172 | 🔴 REFUTED | Non-neuronal; 0.7% in RT | Eliminated (oligodendrocyte lineage) |

Eleven candidate edges in total. 093 is the containing subclass (broader than the TRN); 0435 and 1604 are parts of the TRN (narrower). The three RT-resident supertypes and clusters marked "minor TRN component" are genuine parts of the reticular nucleus by soma position and markers, but take few transgene-labelled TRN nuclei.

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The TRN GABAergic neuron is a classical multimodal type (`definition_basis: CLASSICAL_MULTIMODAL`): GABAergic neurons [1], [2], [3], [4], [7], [8] with somata in the thalamic reticular nucleus [UBERON:0001903] [1]–[6], defined by Pvalb [9]–[12], Gad1 [7], [11], Gad2 [7] and Sst [13], [14] (Sst also as neuropeptide [13], [15]), with Gabra4, Gabrd and Penk [15] recorded as absent.

**Atlas mapping query.**
Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`. The region term queried was Reticular nucleus of the thalamus [MBA:262].

**Property alignment.**
Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Soma distribution.** Soma heat-maps and the in-region / within-100 µm / beyond splits come from `just anat-heatmap {accession} CCN20230722 --root MBA:567 --target MBA:262`, on the MERFISH dataset with the most registered cells for each node (10.1038/s41586-023-06812-z for all three). Figures were drawn at a 2% region threshold.

**Annotation transfer**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE145273 (Li et al. 2020 TRN Gad2+ Pvalb+ cluster as one label, "TRN Pvalb+": 670 of the authors' 671 snRNA-seq nuclei from micro-dissected Pvalb-tdTomato TRN) [1] |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells local (cell_type_mapper v1.7.5, hierarchical, default parameters), query from the deposited ln(TPM+1) table converted to log2(CPM+1) with gene-length correction; F1 scoring with bootstrap threshold 0.8 |
| Query normalisation | log2CPM (pre-normalised; not counts) |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 670 (all 670 retained) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_li2020_trn_pvalb_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_pvalb_mmc_wmbv1/manifest.yaml) |
| Script (external) | [`research/thalamus/annotation_transfer/li2020_trn/README.md`](../../research/thalamus/annotation_transfer/li2020_trn/README.md) |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_pvalb_mmc_wmbv1/f1_matrix.csv) |
| Figure | `just gen-at-figure at_run_20261117_li2020_trn_pvalb_mmc_wmbv1 --source 'TRN Pvalb+'`; captions grounded on `figures/f1_for_trn_gabaergic_neuron_metrics.json` |
| Caveats | Single-label run (Purity 1.0 by construction; F1 reduces to Coverage). Sensitivity run without the gene-length correction agreed cell-for-cell at 99.9% (subclass), 98.7% (supertype), 95.4% (cluster). The SCP344 cell names are offset by one row against their annotations; corrected before defining the cell set, and irrelevant to a single-label run. |

**Differential expression.** Stored run `kb/de_runs/de_run_20261202_wmb_hy_rt_0435_cluster_panel/` (cap-client 0.4.0, `cap degs`, retrieved 2026-12-02): CAP dataset 2372, Whole Mouse Brain Taxonomy, Hypothalamic neurons (classes 12 HY GABA, 14 HY Glut, 15 HY Gnrh1 Glut and 16 HY MM Glut; 171,281 cells), cluster labelset. Nine comparisons: cluster 1604 against each of 1600, 1601, 1602 and 1603 in both directions, and 1604 against the rest of the partition; each by SCORE and by LOG_FOLD_CHANGE, top 200 genes at p < 0.01, seed 42. CAP has no pooled-sibling comparator, so siblings were compared one at a time; the 1604-vs-rest call fell back to on-demand computation. Genes reported as absent from a list were checked against `TaxonomyDB.expression()` before being read as unexpressed.

**Anti-hallucination.**
All citations, atlas accessions, ontology CURIEs, and verbatim literature
quotes in this report are validated against the evidencell knowledge base
at write time. Authored-prose evidence narratives are validated against
their source `evidence_items[*].explanation` fields. The pre-write hook
rejects any unresolvable identifier or unattributed blockquote. Specific
mapping limitations and caveats are documented per-candidate in the
Discussion section.

<details>
<summary>Evidence base table</summary>

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_trn_gabaergic_neuron_to_CS20230722_SUBC_093 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal; [1] |
| edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0435 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal; [1] |
| edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1604 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal; [1] |
| edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1584 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [1] |
| edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1586 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [1] |
| edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1593 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [1] |
| edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0433 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [1] |
| edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0432 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [1] |
| edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0434 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [1] |
| edge_trn_gabaergic_neuron_to_CS20230722_CLUS_5274 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | atlas-internal; [1] |
| edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0442 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal; [1] |

</details>

*Generated by evidencell `d67c096` at 2026-12-02T17:11:17+00:00 from [kb/graphs/thalamus/trn_gabaergic_neuron.yaml](../../kb/graphs/thalamus/trn_gabaergic_neuron.yaml).*

</details>

---

## Discussion

**Primary mapping:** Thalamic reticular nucleus (TRN/RT) GABAergic neuron → 093 RT-ZI Gnb3 Gaba [CS20230722_SUBC_093] at MODERATE confidence. Key support: annotation transfer of transgene-labelled TRN nuclei and soma position. Key caveats: a single source dataset mapped from pre-normalised expression, and detectable Gabra4/Gabrd against a weakly sourced negative-marker claim.

The subclass is the atlas type that contains the TRN. It is slightly broader than the TRN: its name records the zona incerta, and the heat-map puts a small fringe in the hypothalamic lateral zone and pallidum. Inside it, the TRN does not resolve to one supertype. Transgene-labelled TRN nuclei land mostly on 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435], and within it on 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604], yet differential expression shows that 0435 itself spans the gradient Li et al. describe [1]. Spp1 marks 1604 alone, and Ecel1 marks the other four clusters. The umbrella node is therefore best read as subclass-level, with 0435 and 1604 as named parts of it, and the core/shell question belongs to the two pole nodes. Two RT-resident supertypes, 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] and 0432 RT-ZI Gnb3 Gaba_2 [CS20230722_SUPT_0432], are also part of the nucleus by soma position and markers but take few Li 2020 nuclei. *(note: this could reflect dissection or Pvalb-reporter sampling in the source study, or a TRN population the snRNA-seq cluster did not capture; the data here do not decide between them.)*

The Cell Ontology has no specific term for this population; GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] is the closest ancestor. Added 2026-11-14 (TRN_GABA.pdf ingest; confidence MEDIUM). Only a generic parent was found; no CL term exists for thalamic reticular nucleus neurons (searched: thalamic reticular nucleus, reticular thalamic, perigeniculate, prethalamus, GABAergic neuron thalamus, Spp1, Ecel1). Potential CL new-term contribution. CL:0000617 definition carries no PMID/DOI refs.

### Proposed experiments and follow-ups

Annotation transfer has already been run once: the Li 2020 TRN Pvalb+ nuclei (GEO:GSE145273) mapped to CCN20230722 settled the subclass placement and the 0435/1604 concentration. It could not give counts-grade F1, because the data exist only as TPM, and it cannot say whether 0433 and 0432 are under-sampled TRN populations. The refined experiments below address those gaps.

1. **Counts-based annotation transfer of an independent TRN dataset.**
   - *What:* MapMyCells (hierarchical) of a UMI-count TRN single-cell or single-nucleus dataset onto CCN20230722.
   - *Target:* ≥ 95% of source cells on subclass 093; F1 ≥ 0.80 for 0435 at supertype level; a clear count of TRN cells landing on 0433 and 0432.
   - *Expected output:* AnnotationTransferEvidence on the 093, 0435 and 1604 edges.
   - *Resolves:* the indicative-F1 caveat on all three edges; open questions 2 and 3.
2. **Differential expression of 0433 against 0435, both directions.**
   - *What:* CAP DE (dataset 2372), 0433 RT-ZI Gnb3 Gaba_3 against 0435 RT-ZI Gnb3 Gaba_5 and the reverse, by score and by log fold change, stored as a DE run.
   - *Target:* whether Ecel1 / Spp1 / Sst place 0433 on the shell side of the gradient.
   - *Expected output:* MarkerSource entries with `comparator` on the pole nodes; a decision on whether 0433 belongs with the shell node.
   - *Resolves:* open question 1.
3. **Spatial expression of gradient markers in RT.**
   - *What:* multiplexed FISH or MERFISH-panel read-out of Spp1, Ecel1, Pvalb and Sst across the reticular nucleus, with cells assigned to 0432, 0433 and 0435 clusters.
   - *Target:* core vs shell position of each RT-resident supertype. The Allen atlas has no core/shell parts, so this needs a custom inner/outer segmentation of RT.
   - *Expected output:* LOCATION property comparisons at sub-nucleus resolution.
   - *Resolves:* open questions 1 and 2.
4. **Gabra4 and Gabrd in identified TRN neurons (literature first).**
   - *What:* targeted literature search for primary studies of GABA-A α4 and δ subunits in mouse TRN, at transcript and protein level; if none, receptor-subunit antibody staining together with Pvalb.
   - *Target:* whether the subunits are absent as protein while their mRNA is detectable (atlas: Gabrd enriched in 1604 against the hypothalamic partition).
   - *Expected output:* LiteratureEvidence revising or confirming the negative markers.
   - *Resolves:* open question 4.

### Open questions

1. Do the sibling supertypes in the reticular nucleus correspond to the Ecel1 shell population, and how should this umbrella node relate to them? (raised on the 0435 edge; the 0433 and 0432 edges ask the same of themselves)
2. Does the supertype placement survive a counts-grade annotation transfer test with the same F1? (0435 edge)
3. Does the cluster-level distribution reflect core substructure, or the pre-normalisation of the source data? (1604 edge)
4. Are Gabra4 and Gabrd truly absent from mouse TRN neurons? The atlas detects both throughout subclass 093, and Gabrd is enriched in cluster 1604; the detectable expression may be real subpopulation signal or a protein/mRNA difference. (093 edge, and all RT-resident edges)
5. How much of subclass 093 lies outside the reticular nucleus, and is that fringe (zona incerta, hypothalamic lateral zone, pallidum) concentrated in 0431 and 0434? (093 edge)

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Li et al. 2020 | [32699411](https://pubmed.ncbi.nlm.nih.gov/32699411/) | soma location; NT; AT source dataset; Spp1/Ecel1 gradient |
| [2] | Zhou et al. 2023 · [doi:10.1101/2023.05.01.538832](https://doi.org/10.1101/2023.05.01.538832) | — | soma location; NT |
| [3] | Turner et al. 2025 · [doi:10.1101/2025.09.30.679413](https://doi.org/10.1101/2025.09.30.679413) | — | soma location; NT; atlas class context |
| [4] | Andrés et al. 2011 | [22110467](https://pubmed.ncbi.nlm.nih.gov/22110467/) | soma location; NT |
| [5] | Gao et al. 2024 | [38655183](https://pubmed.ncbi.nlm.nih.gov/38655183/) | soma location |
| [6] | Pazo et al. 2013 | [23500178](https://pubmed.ncbi.nlm.nih.gov/23500178/) | soma location |
| [7] | Delfs et al. 1996 | [9053794](https://pubmed.ncbi.nlm.nih.gov/9053794/) | NT; Gad1; Gad2 |
| [8] | Yen et al. 1985 | [4020436](https://pubmed.ncbi.nlm.nih.gov/4020436/) | NT |
| [9] | Sellers et al. 2014 | [24929424](https://pubmed.ncbi.nlm.nih.gov/24929424/) | Pvalb marker |
| [10] | Klimczak et al. 2024 | [39448557](https://pubmed.ncbi.nlm.nih.gov/39448557/) | Pvalb marker |
| [11] | Flores et al. 2026 | [41622438](https://pubmed.ncbi.nlm.nih.gov/41622438/) | Pvalb marker; Gad1; core-pole Spp1 |
| [12] | Malinova et al. 2013 · [doi:10.7546/CR-2013-66-7-13101331-16](https://doi.org/10.7546/CR-2013-66-7-13101331-16) | — | Pvalb marker |
| [13] | Clemente-Perez et al. 2017 | [28591583](https://pubmed.ncbi.nlm.nih.gov/28591583/) | Sst marker; Sst neuropeptide |
| [14] | Weil et al. 2022 | [35687680](https://pubmed.ncbi.nlm.nih.gov/35687680/) | Sst marker |
| [15] | Graybiel & Elde 1983 | [6133921](https://pubmed.ncbi.nlm.nih.gov/6133921/) | Sst neuropeptide; Penk negative marker |

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUBC_093 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.75
  relationship: skos:broadMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Annotation transfer of 670 Li 2020 Pvalb+ TRN nuclei
    (at_run_20261117_li2020_trn_pvalb_mmc_wmbv1, MapMyCells on a log2CPM
    query) puts 667 on CS20230722_SUBC_093, and 80% of the subclass's
    registered somata lie in the reticular nucleus (12% within 100 um);
    5 of 8 markers CONSISTENT, with Gabra4 and Gabrd detectable against a
    weakly sourced negative-marker claim. Stage A discovery dominated its
    23-member GABAergic RT cohort (score 8 vs next-best 4). The subclass is
    the containing type and slightly broader than the TRN.
  reconciliation_note: >
    broad vs close: the off-RT share of the subclass is small (8% of somata
    beyond 100 um of RT; fibre tracts hold 7.8% of all somata, internal
    capsule 4.7%; 2.6% hypothalamic lateral
    zone, 2.1% pallidum in the heat-map dataset) and appears concentrated in
    supertypes 0431 and 0434. If curators decide those fringe cells are TRN,
    closeMatch 1:1 becomes the better call. Paired with
    edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0435 and
    edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1604, which are narrower
    parts of the TRN within this subclass.
  caveats:
    - caveat_type: TAXONOMY_LEVEL_MISMATCH
      description: >
        Subclass 093 RT-ZI Gnb3 Gaba is slightly broader than the TRN: 80% of
        its registered somata are in the reticular nucleus and 12% within
        100 um, with a small fringe in the hypothalamic lateral zone (which
        holds the zona incerta) and the pallidum.
    - caveat_type: SINGLE_DATASET
      description: >
        One source dataset, mapped as pre-normalised log2(CPM+1) expression
        because only ln(TPM+1) was published; F1 is indicative, not
        counts-grade.
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Gabra4 and Gabrd, recorded as absent on the classical node from a
        review statement with no stated assay, are detectable across the
        subclass (negative_marker_Gabra4, negative_marker_Gabrd DISCORDANT);
        Penk is at the detection floor (0.15).
  proposed_experiments:
    - >
      Map an independent counts-based TRN dataset to CCN20230722 with
      MapMyCells and attach AnnotationTransferEvidence (target: at least 95%
      of source cells on subclass 093).
    - >
      Trawl the literature for primary evidence on Gabra4 and Gabrd in
      identified mouse TRN neurons, at transcript and protein level.
  unresolved_questions:
    - >
      Is the off-RT fringe of subclass 093 (zona incerta, hypothalamic lateral
      zone, pallidum; under 10% of somata in the heat-map dataset)
      concentrated in supertypes 0431 and 0434, and are those cells TRN?
    - >
      Are Gabra4 and Gabrd truly absent from mouse TRN neurons? The atlas
      detects both across subclass 093 and Gabrd is enriched in cluster 1604
      against the hypothalamic partition by log fold change.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0435 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.65
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] CS20230722_SUPT_0435 takes most transgene-labelled TRN nuclei
    (F1=0.91, 517 of 670, at_run_20261117_li2020_trn_pvalb_mmc_wmbv1 with a
    log2CPM query) and is 83% RT-resident by soma; 5 of 8 markers CONSISTENT.
    Differential expression (de_run_20261202_wmb_hy_rt_0435_cluster_panel,
    log fold change ranking) shows the supertype spans both gradient poles:
    Spp1 is top-ranked for cluster 1604 against each sibling, and Ecel1 is
    enriched in all four siblings. The TRN also includes the RT-resident
    supertypes 0433 and 0432, so the supertype is a narrower part of the TRN.
  reconciliation_note: >
    Paired with edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1604 (its
    best child, the Spp1-high core pole) and with
    edge_trn_gabaergic_neuron_to_CS20230722_SUBC_093 (the containing
    subclass). The core and shell pole nodes are the natural owners of any
    finer correspondence.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: >
        Of 517 nuclei mapped to the supertype, 315 land on its best child
        cluster, 104 on its four siblings; the remainder have no confident
        cluster-level call. Differential
        expression shows the children split between an Spp1-high core
        cluster and four Ecel1-higher clusters.
    - caveat_type: TAXONOMY_LEVEL_MISMATCH
      description: >
        The TRN is broader than this supertype: 0433 and 0432 are also
        RT-resident by soma and express Pvalb and Sst, but take few source
        nuclei.
    - caveat_type: SINGLE_DATASET
      description: >
        One source dataset, mapped as pre-normalised log2(CPM+1) expression;
        F1 is indicative, not counts-grade.
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Negative markers Gabra4 and Gabrd are DISCORDANT (Gabrd 2.31 at cohort
        percentile 0.987) against a review statement with no stated assay;
        Penk 0.11 is at the detection floor.
  proposed_experiments:
    - >
      Map an independent counts-based TRN dataset to CCN20230722 with
      MapMyCells (target F1 of at least 0.80 at supertype level) and test
      whether the split of TRN cells between 0435 and 0433 holds.
    - >
      Compare supertype 0433 with 0435 by CAP differential expression in both
      directions, by score and by log fold change, to test whether 0433 sits
      on the Ecel1 shell side of the gradient.
  unresolved_questions:
    - >
      Why do so few transgene-labelled TRN nuclei land on the RT-resident
      supertypes 0433 and 0432: sampling in the source study, or a TRN
      population the source cluster did not capture?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1604 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.6
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:WEAKEST] CS20230722_CLUS_1604 is the best cluster within
    CS20230722_SUPT_0435 (F1=0.77, 315 of 670 nuclei, against F1=0.91 for the
    supertype; at_run_20261117_li2020_trn_pvalb_mmc_wmbv1, log2CPM query) and
    is 89% RT-resident; 6 of 8 markers CONSISTENT. Differential expression
    (de_run_20261202_wmb_hy_rt_0435_cluster_panel, log fold change ranking)
    puts Spp1 first or second against every sibling, marking it as the core
    pole of the TRN gradient, so it is a narrower part of the umbrella TRN.
    Stage A ranked it first in its 5-member cohort (score 10 vs next-best 8).
  reconciliation_note: >
    Best child of edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0435; both
    are narrower than the TRN, inside
    edge_trn_gabaergic_neuron_to_CS20230722_SUBC_093. The 1:1 counterpart of
    this cluster is the core pole node, not this umbrella node.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: >
        Only 315 of 670 nuclei map to this cluster; the source label mixes
        core and shell cells.
    - caveat_type: SINGLE_DATASET
      description: >
        One source dataset, mapped as pre-normalised log2(CPM+1) expression;
        F1 is indicative, not counts-grade.
    - caveat_type: AMBIGUOUS_MAPPING
      description: >
        Negative markers Gabra4 and Gabrd are DISCORDANT (Gabrd 2.51 at
        cohort percentile 0.989); Gabrd is also enriched in this cluster
        against the hypothalamic partition by log fold change.
  proposed_experiments:
    - >
      Reproduce the cluster-level distribution with a counts-based TRN
      dataset mapped by MapMyCells (target F1 of at least 0.75 at cluster
      level).
  unresolved_questions:
    - >
      Is cluster 1604 the whole TRN core, or only its Spp1-highest part? The
      MBA has no core/shell subdivision of RT, so soma position cannot say.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1584 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] CS20230722_CLUS_1584 receives no confident cluster-level
    calls; its parent supertype 0431 takes 9 source nuclei (supertype-level
    F1=0.03). The cluster is Pvalb-low (0.50) and Sst-low (0.29), with only 48% of somata strictly in
    RT and most of the rest in the hypothalamus, chiefly zona incerta
    (heat-map: hypothalamus 48%, zona incerta 42%; n=52 registered cells).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1586 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] CS20230722_CLUS_1586 is RT-resident with Pvalb and Sst high,
    but only 4 transgene-labelled TRN nuclei land on it (F1=0.02); a minor
    part of the TRN at best.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1593 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.25
  rationale: >
    [tier:CUT] CS20230722_CLUS_1593 (in CS20230722_SUPT_0433) is RT-resident
    with Pvalb and Sst high, but takes 31 transgene-labelled TRN nuclei
    (F1=0.12); a minor TRN component.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0433 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  rationale: >
    [tier:CUT] CS20230722_SUPT_0433 is RT-resident (region_fraction 0.877)
    and expresses Pvalb and Sst, but takes only 64 transgene-labelled TRN
    nuclei (F1=0.19); a part of the TRN that the source data barely sample.
  unresolved_questions:
    - >
      Does supertype 0433 sit on the Ecel1 shell side of the TRN gradient?
      Compare it with 0435 by differential expression in both directions.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0432 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] CS20230722_SUPT_0432 is partly RT-resident
    (region_fraction_100um 0.819, strict 0.655, with ventral medial thalamus
    nearby) and expresses Pvalb, but takes 22 TRN nuclei (F1=0.07).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0434 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] CS20230722_SUPT_0434 lies mostly outside RT (strict
    region_fraction 0.240, pallidum and thalamus), has Pvalb 4.04, and takes
    6 TRN nuclei (F1=0.02).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_CLUS_5274 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] CS20230722_CLUS_5274 is an oligodendrocyte-lineage
    (non-neuronal) cluster with Gad1 0.16 and 0.7% of somata in RT; it
    receives no cluster-level calls, and a single source nucleus lands only
    on its parent supertype 1181 COP NN_1 (supertype-level F1 0.003).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0442 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.03
  rationale: >
    [tier:CUT] CS20230722_SUPT_0442 is a hypothalamic supertype
    (region_fraction 0.012) with Pvalb 0.18; no TRN nuclei land on it below
    class level.
```
<!-- verdict-block-end -->
