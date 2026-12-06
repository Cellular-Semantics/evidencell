# Thalamic reticular nucleus (TRN/RT) GABAergic neuron — WMBv1 (CCN20230722) Mapping Report
*2026-11-11 · Source: `/Users/do12/Documents/GitHub/evidencell_content/evidencell_6/kb/graphs/thalamus/trn_gabaergic_neuron.yaml`*

---

## Introduction

The thalamic reticular nucleus (TRN/RT) is a thin sheet of GABAergic neurons that surrounds the anterior, lateral and ventral surfaces of the dorsal thalamus, sits in the path of corticothalamic and thalamocortical axons, and sends inhibitory projections to relay thalamic nuclei rather than to cortex [4][6]. In mouse, TRN neurons are not a single uniform population: they span a transcriptomic gradient whose two poles are marked by mutually exclusive Spp1 (core) and Ecel1 (shell) expression, with distinct electrophysiology and distinct connectivity to first-order and higher-order thalamic nuclei [1]. The mapping question is therefore at which level of the WMBv1 taxonomy the whole TRN GABAergic population, as defined by classical markers and location, finds a clean counterpart.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments. This matters here because TRN axons innervate the dorsal thalamic relay nuclei; a cluster whose cells sit in the dorsal thalamus would be a relay-neuron candidate and not a TRN candidate, and only soma position in the reticular nucleus counts as location support.

| Property | Value | References |
|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | [1] [2] [3] [4] [5] [6] |
| Neurotransmitter | GABAergic | [2] [1] [3] [4] [7] [8] |
| Defining markers | Pvalb | [9] [10] [11] [12] |
| | Gad1 | [7] [11] |
| | Gad2 | [7] |
| | Sst | [13] [14] |
| Negative markers | Gabra4, Gabrd, Penk | no citation recorded on the node |
| Neuropeptides | Sst | [15] [13] |
| Cell Ontology term | GABAergic neuron (CL:0000617), broader-than mapping | — |

Pvalb is a majority marker and not a universal one: Sellers et al. call TRN neurons a near homogeneous population defined by parvalbumin expression [9], while Flores et al. give Pvalb in about 70% of TRN cells [11]. Sst marks most TRN neurons in cat and monkey [15], but in rodent it marks a subpopulation distinct from the PV cells [13].

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Soma location:** review of structure and anatomical location · [4]
  > The thalamic reticular nucleus is a relatively thin sheet of neurons that surrounds the anterior, lateral and, to some extent, ventral surfaces of the dorsal thalamus, and it is entirely composed of GABAergic cells. Because of its anatomical position the thalamic reticular nucleus is traversed by virtually all axons connecting the dorsal thalamus with the neocortex, giving the nucleus its reticulated appearance and name; it also receives collateral branches from corticothalamic fibers originating in cortical layer VI (Figures 3 and 5). Thalamic reticular nucleus neurons do not project directly to the cortex although they widely project to the relay thalamic nuclei
  > — Andrés et al. 2011, Structure and anatomical location · [4] <!-- quote_key: 22614021_6bd1f0a7 -->
- **Neurotransmitter:** review of neurotransmitters, receptors and neuropeptides · [7]
  > The reticular thalamic nucleus consists of densely packed neurons containing the neurotransmitter GABA. It surrounds the lateral border of the thalamus, has extensive reciprocal connections with thalamocortical neurons, and is thought to be involved in attentional processes. The reticular thalamic nucleus also receives direct and indirect inputs from the basal ganglia, suggesting that it may be involved in relaying motor information to the thalamus and cortex
  > — Delfs et al. 1996, Neurotransmitters, receptors, and neuropeptides · [7] <!-- quote_key: 13838378_1a066ef6 -->
- **Pvalb marker:** developmental and marker literature · [9]
  > The ability to modulate the flow of information is supported by a second abundant neuronal type, the inhibitory GABA neurons of the reticular nucleus of the thalamus (TRN). TRN neurons are defined by the expression of the parvalbumin gene (Biasi et al., 1994), their fast spiking action and specific connectivity, which is strictly confined within the thalamus. While TRN neurons are a near homogeneous population
  > — Sellers et al. 2014, Developmental origin and maturation · [9] <!-- quote_key: 13962500_281f85a8 -->
- **Pvalb marker (coverage):** · [11]
  > glutamate decarboxylase 67 and parvalbumin (PV), which is expressed in approximately 70% of these cells (Klimczak et al., 2024). These neurons exhibit distinct properties, including a specific topographic distribution. The TRN is primarily composed of two types of cells: core (inner neurons) and edge neurons, which have distinct structural and functional characteristics (Lam et al., 2011)(Li et al., 2020)(Martinez-Garcia et al., 2020). Core neurons are located mainly in the central region of the TRN and are distinguished by their larger somas and more extensive dendritic trees, allowing for greater integration of synaptic inputs. Additionally, these cells almost exclusively express secreted phosphoprotein 1 gene (Li et al., 2020).
  > — Flores et al. 2026, Structure and anatomical location · [11] <!-- quote_key: 285258741_478ed0bb -->
- **Sst neuropeptide:** immunoreactivity in cat and monkey · [15]
  > the inhibition exerted by the nucleus reticularis operates by means of y-aminobutyric acid (GABA) because they could demonstrate, in neurons of the nucleus, high immunoreactivity to the synthetic enzyme of the GABA mechanism, glutamic acid decarboxylase (GAD). We report here that at least the majority of neurons in the nucleus reticular-is of the cat are also characterized by immunoreactivity to antisera prepared against somatostatin, a neuropeptide itself reported to have mainly inhibitory effects on neural and hormonal function (see Iversen et al., 1978a, b;Reichlin, 1980)
  > — Graybiel & Elde 1983, Connectivity · [15] <!-- quote_key: 2564943_95c06a97 -->
- **Sst marker (rodent subpopulation):** PV and SOM subpopulations of nRT dissociated by connectivity, physiology and circuit function · [13]
- **Gad1 / Gad2:** in situ hybridization for both glutamate decarboxylase isoforms in reticular thalamic neurons · [7]

</details>

Cell Ontology mapping: GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] (BROAD).

---

## Results

Annotation transfer evidence from 670 Pvalb-tdTomato micro-dissected TRN nuclei (Li et al. 2020 [1]) places the TRN GABAergic population in the 093 RT-ZI Gnb3 Gaba subclass (F1=1.00; 667 of 670 nuclei), with the strongest supertype-level correspondence in 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] (F1=0.91) and, within it, 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] as the leading cluster (F1=0.77); see figure and property comparison table. The remaining nuclei spread across the sibling RT-ZI Gnb3 supertypes and many clusters, which fits a source population that mixes core and shell cells (see figure).

![AT figure for Thalamic reticular nucleus (TRN/RT) GABAergic neuron](figures/f1_for_trn_gabaergic_neuron.png)

*F1 across taxonomy levels for the Li et al. 2020 Pvalb-tdTomato TRN cohort (single source group "TRN Pvalb+"; n=670 nuclei). Each panel row is a source-cell group; nodes show F1, **Purity** (Pur) and **Coverage** (Cov) as three cells, each coloured by its own value. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. With a single source group, Purity is 1.0 at every target and only Coverage discriminates. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution.*

The query was mapped as pre-normalised log2(CPM+1) expression because the source dataset was published only as ln(TPM+1) without counts, so the F1 values are indicative rather than counts-grade; a sensitivity run without the gene-length correction agreed with the corrected run for 95.4% of nuclei at cluster level. Because every query nucleus carries one label, the low F1 at lower-ranked targets reflects the core-plus-shell composition of the source and should not be read as a mismatch.

### Property alignment

**Table 1 — Property comparison** (values from the atlas precomputed statistics; expression in the atlas's log scale).

| Property | Classical | Subclass 093 RT-ZI Gnb3 Gaba | Supertype 0435 | Best cluster 1604 | Alignment |
|---|---|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | region_fraction_100um 0.923 (strict 0.820) | region_fraction_100um 0.948 (strict 0.854) | region_fraction_100um 0.976 (strict 0.904) | CONSISTENT at all three |
| NT type | GABAergic | GABA | not asserted | GABA | CONSISTENT (subclass, cluster); NOT_ASSESSED (supertype) |
| Pvalb expression | defining marker | 7.68 | 10.95 | 11.17 | CONSISTENT |
| Gad1 expression | defining marker | 9.66 | 10.73 | 11.87 | CONSISTENT |
| Gad2 expression | defining marker | 10.71 | 10.82 | 10.84 | CONSISTENT |
| Sst expression | defining marker / neuropeptide | 5.75 | 7.39 | 5.97 | CONSISTENT |
| Gabra4 expression | negative marker | 4.50 | 2.92 | 2.71 | DISCORDANT at all three |
| Gabrd expression | negative marker | 0.75 | 2.31 | 2.51 | DISCORDANT at all three |
| Penk expression | negative marker | 0.15 | 0.11 | 0.00 | SUBC: DISCORDANT; SUPT: DISCORDANT; CLUS: CONSISTENT |
| Sex ratio | not documented | not available | not available | not assessed | NOT_ASSESSED |

*(Child-cluster breakdown for supertype 0435: Pvalb, Gad1, Gad2 and Sst each have child-cluster coverage 1.000, so the defining markers are carried by all of its children; of the 517 nuclei that map to the supertype, 315 land on 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604], with the remaining RT-ZI Gnb3 Gaba_5 clusters each taking fewer than 40.)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Li et al. 2020 Pvalb+ TRN annotation transfer to subclass 093 | Annotation transfer | SUPPORT | F1=1.00 | [1] |
| Atlas location of subclass 093 | Atlas metadata | PARTIAL | region_fraction_100um=0.923 | atlas-internal |
| Li et al. 2020 Pvalb+ TRN annotation transfer to supertype 0435 | Annotation transfer | SUPPORT | F1=0.91 | [1] |
| Atlas location of supertype 0435 | Atlas metadata | PARTIAL | region_fraction_100um=0.948 | atlas-internal |
| Li et al. 2020 Pvalb+ TRN annotation transfer to cluster 1604 | Annotation transfer | SUPPORT | F1=0.77 | [1] |
| Atlas location of cluster 1604 | Atlas metadata | PARTIAL | region_fraction_100um=0.976 | atlas-internal |

### 093 RT-ZI Gnb3 Gaba subclass · 🟡 MODERATE

Annotation transfer evidence from Pvalb-tdTomato-targeted, micro-dissected TRN nuclei (Li et al. 2020 [1]) supports mapping the whole TRN GABAergic population to the 093 RT-ZI Gnb3 Gaba subclass at moderate confidence (F1=1.00; 667 of 670 nuclei; see figure and property comparison table). The correspondence runs from the TRN to the subclass and not the reverse: the subclass also contains zona incerta neurons, and its 9558 cells (10x) span far more than the reticular nucleus (*note: region data show 0.923 of its cells within 100 µm of the queried region, so the zona incerta share is modest in this atlas sample*).

**Supporting evidence**
- The cohort maps almost entirely to this subclass (coverage 0.996, purity 1.0) [1]. The cohort was sampled from Pvalb-tdTomato TRN tissue, so source-cell identity as TRN is established by the driver line and micro-dissection (Li et al. 2020 [1]).
- Soma position: 0.923 of the subclass's cells lie within 100 µm of the reticular nucleus [MBA:262] (0.820 strictly inside), with the thalamus [MBA:549] the leading painted region.
- Pvalb, Gad1, Gad2 and Sst are all expressed, with child-cluster coverage 1.000 for each, and the atlas annotates the subclass GABAergic, matching the classical NT type.

**Marker evidence provenance**
- Pvalb, Gad1, Gad2: transcript-level support for Gad1 and Gad2 comes from in situ hybridization in reticular thalamic neurons [7]; Pvalb support is protein-level and review-level in the cited sources [9][10][11][12], and the studies confirm the identity of the cells by anatomical position in the nucleus. Pvalb covers about 70% of TRN cells [11], so its atlas-wide detection is expected to be high but not uniform.
- Sst: immunoreactivity evidence in cat and monkey [15] and PV/SOM subpopulation work in rodent and human [13]; the species and subpopulation difference is a real source of heterogeneity.
- Atlas annotation versus expression: the atlas metadata marker lists for this subclass do not list Pvalb, Gad1, Gad2, Sst or Gabrd although they are highly expressed among its sibling subclasses (sibling percentile 0.974); no listed marker is missing from the expression data.
- Negative markers Gabra4, Gabrd and Penk carry no citation on the classical node, so their DISCORDANT readings cannot yet be weighed against a primary source.

**Concerns**
- Gabra4 (4.50), Gabrd (0.75) and Penk (0.15) are detectable, whereas the classical type records them as absent. Gabrd sits at sibling percentile 0.846; these may reflect expression in a minority of the subclass's cells or in neighbouring ZI neurons that share the subclass (*note: Gabra4 and Gabrd are better known as thalamic relay neuron GABA-A receptor subunit genes, so contamination from adjacent relay cells in micro-dissected or registered tissue cannot be excluded*).
- Taxonomy-level breadth: the subclass is broader than the reticular nucleus.
- Single source dataset, mapped as pre-normalised expression.

**What would upgrade confidence:** counts-based (UMI) TRN data from an independent study mapped to the same taxonomy (AnnotationTransferEvidence, target F1 ≥ 0.75 at supertype level); a primary-study citation for each negative marker; spatial gene-expression data showing the ZI share of the subclass.

### 0435 RT-ZI Gnb3 Gaba_5 supertype · 🟡 MODERATE

Annotation transfer evidence from Pvalb-tdTomato-targeted TRN nuclei (Li et al. 2020 [1]) supports a mapping of the core pole of TRN to 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] at moderate confidence (F1=0.91; 517 of 670 nuclei; see figure and property comparison table). The supertype is narrower than the whole GABAergic TRN population: the source cohort contains both core and shell cells, and 0435 holds the core-dominated majority [1].

**Supporting evidence**
- Coverage 0.833 with purity 1.0 [1]; 3161 cells (10x), 0.948 of them within 100 µm of the reticular nucleus [MBA:262].
- Defining markers Pvalb (10.95), Gad1 (10.73), Gad2 (10.82) and Sst (7.39) are strongly expressed and consistent (see table).
- Spp1 marks core TRN neurons [11] and the supertype's dominant cluster in the transfer matches that core population (*note: Spp1 is not part of this node's defining markers; the Spp1 core population is described on its own node*).

**Marker evidence provenance:** as for the subclass above. No supertype name repeats a classical marker symbol, so no nominal marker concordance arises.

**Concerns**
- Negative markers Gabra4 (2.92), Gabrd (2.31, cohort percentile 0.987) and Penk (0.11, just above the 0.1 detection floor) are DISCORDANT; Gabrd is among the highest-ranked genes in the cohort, which is the strongest of the three counter-signals.
- Heterogeneity: the supertype covers the core pole, so the shell population (Ecel1) is expected on other supertypes (0431-0434) and is not represented by this supertype [1].
- Distributed transfer: 315 of 517 nuclei land on cluster 1604; the rest spread over sibling clusters.

**What would upgrade confidence:** a counts-based TRN dataset (AnnotationTransferEvidence; F1 ≥ 0.80 at supertype level); explicit Gabrd and Gabra4 literature for mouse TRN neurons.

### 1604 RT-ZI Gnb3 Gaba_5 cluster · 🔴 LOW

Annotation transfer evidence from the same Pvalb-tdTomato TRN cohort (Li et al. 2020 [1]) identifies 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] as the leading cluster within supertype 0435 (F1=0.77; Coverage=0.63, Purity=1.00; 315 of 670 nuclei), but only as a core-pole counterpart at low confidence. Pvalb is expressed at 11.17 and Gad1 at 11.87 (cohort percentiles 0.994), the location agrees (0.976 of its 162 cells within 100 µm of the reticular nucleus; 0.904 strictly inside), and the cluster is annotated GABAergic; see property comparison table.

**Supporting evidence**
- Best cluster-level F1 in the run, with every other cluster below 0.14.
- Gad2 (10.84) and Sst (5.97) are consistent; Penk is absent (0.00).

**Concerns**
- Gabra4 (2.71) and Gabrd (2.51, cohort percentile 0.989) are DISCORDANT negative markers.
- Coverage of 0.63 means over a third of the Pvalb+ nuclei map elsewhere in the supertype; the cluster is a core-weighted subset, not a type equivalent to the umbrella TRN population.
- The map is indicative only (pre-normalised input, single dataset).

**What would upgrade confidence:** a counts-based dataset reproducing the 1604-dominated distribution; spatial expression of the discordant GABA-A receptor subunits in identified TRN cells.

<details>
<summary>### Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 093 RT-ZI Gnb3 Gaba (subclass) | — | 9558 | 🟡 MODERATE | Pvalb+ TRN nuclei map here, F1=1.00 | Supports broader mapping |
| 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | — | 3161 | 🟡 MODERATE | Core-pole supertype, F1=0.91 | Primary |
| 1604 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1604] | 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | 162 | 🔴 LOW | Best cluster, F1=0.77 | Secondary |
| 0432 RT-ZI Gnb3 Gaba_2 [CS20230722_SUPT_0432] | — | 2036 | 🔴 LOW | Pvalb+ transfer F1=0.07 | Eliminated (little Pvalb+ transfer) |
| 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] | — | 2195 | 🔴 LOW | Pvalb+ transfer F1=0.19 | Eliminated (little Pvalb+ transfer) |
| 0434 RT-ZI Gnb3 Gaba_4 [CS20230722_SUPT_0434] | — | 569 | 🔴 LOW | Pvalb+ transfer F1=0.02 | Eliminated (scattered location, no transfer) |
| 0442 PVHd-SBPV Six3 Prox1 Gaba_1 [CS20230722_SUPT_0442] | — | 1281 | 🔴 REFUTED | Hypothalamic, Pvalb-low | Eliminated (hypothalamic location) |
| 1584 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1584] | 0431 RT-ZI Gnb3 Gaba_1 | 150 | 🔴 LOW | Pvalb 0.50, Sst 0.29 | Eliminated (Pvalb and Sst near-absent) |
| 1586 RT-ZI Gnb3 Gaba_2 [CS20230722_CLUS_1586] | 0432 RT-ZI Gnb3 Gaba_2 [CS20230722_SUPT_0432] | 453 | 🔴 LOW | Pvalb+ transfer F1=0.02 | Eliminated (little Pvalb+ transfer) |
| 1593 RT-ZI Gnb3 Gaba_3 [CS20230722_CLUS_1593] | 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] | 1330 | 🔴 LOW | Pvalb+ transfer F1=0.12 | Eliminated (little Pvalb+ transfer) |
| 5274 COP NN_1 [CS20230722_CLUS_5274] | 1181 COP NN_1 | 172 | 🔴 REFUTED | Outside TRN; Pvalb, Gad1 near-absent | Eliminated (non-neuronal, wrong location) |

</details>

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The classical node (definition basis CLASSICAL_MULTIMODAL) is a GABAergic neuron of the thalamic reticular nucleus [UBERON:0001903] [1][2][3][4][5][6], with GABAergic neurotransmitter identity [2][1][3][4][7][8], defining markers Pvalb [9][10][11][12], Gad1 [7][11], Gad2 [7] and Sst [13][14], Sst as neuropeptide [15][13], and negative markers Gabra4, Gabrd and Penk without citation. The species is left unspecified; the primary evidence is mouse, with rat, cat and primate sources as cross-species context.

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts, unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE145273 ("TRN Pvalb+": 670 of the authors' 671 Pvalb-tdTomato TRN nuclei, Broad Single Cell Portal SCP344; DOI 10.1038/s41586-020-2504-5) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells local (cell_type_mapper v1.7.5, hierarchical, default parameters, log2CPM normalization); query built from the deposited ln(TPM+1) table, remapped to WMBv1 Ensembl IDs (18,591 genes), gene-length corrected, scored with bootstrap threshold 0.8 |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 670 (670 retained) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_li2020_trn_pvalb_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_pvalb_mmc_wmbv1/manifest.yaml) |
| Script (external) | ../../../research/thalamus/annotation_transfer/li2020_trn/README.md |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_pvalb_mmc_wmbv1/f1_matrix.csv) |
| Caveats | Query normalisation: published only as ln(TPM+1) with no counts; mapped as pre-normalised log2(CPM+1); gene-length bias corrected with Ensembl 102 union-of-exon lengths; sensitivity run without correction agreed at 99.9% (subclass), 98.7% (supertype), 95.4% (cluster); F1 indicative, not counts-grade. Single-label run: purity 1.0 by construction, F1 reduces to coverage; the label mixes core and shell cells. The source is the Pvalb+ subset of TRN GABAergic cells; subclass 093 also contains zona incerta neurons, so the run supports TRN to 093 only. |

**Atlas data sources.** WMBv1 (CCN20230722); atlas expression read from `precomputed_stats_ABC_revision_230821.h5`; query normalisation of the AT run is log2CPM.

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

**Evidence base table**

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_trn_gabaergic_neuron_to_CS20230722_SUBC_093 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | [1], atlas-internal |
| edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0435 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | [1], atlas-internal |
| edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1604 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | [1], atlas-internal |
| edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0433 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | [1], atlas-internal |
| edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0432 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | [1], atlas-internal |
| edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0434 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | [1], atlas-internal |
| edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0442 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | [1], atlas-internal |
| edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1584 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | [1], atlas-internal |
| edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1586 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | [1], atlas-internal |
| edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1593 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | [1], atlas-internal |
| edge_trn_gabaergic_neuron_to_CS20230722_CLUS_5274 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; NO_EVIDENCE | [1], atlas-internal |

*Generated by evidencell `53ba5ed` at 2026-11-29T19:44:53+00:00 from
[kb/graphs/thalamus/trn_gabaergic_neuron.yaml](kb/graphs/thalamus/trn_gabaergic_neuron.yaml).*

</details>

---

## Discussion

### Best candidate and caveats

**Primary mapping:** Thalamic reticular nucleus (TRN/RT) GABAergic neuron → 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] at MODERATE confidence for the core pole, within a moderate-confidence correspondence of the whole population to the 093 RT-ZI Gnb3 Gaba subclass. Key support: annotation transfer from Pvalb-tdTomato TRN nuclei and consistent reticular-nucleus location with strong Pvalb, Gad1, Gad2 and Sst expression. Key caveats: the negative markers Gabra4 and Gabrd are detectable on every candidate, and the input to the transfer was pre-normalised expression from a single dataset.

The Cell Ontology has no specific term for this population; GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] is the closest ancestor. Added 2026-11-14 (TRN_GABA.pdf ingest; confidence MEDIUM). Only a generic parent was found; no CL term exists for thalamic reticular nucleus neurons (searched: thalamic reticular nucleus, reticular thalamic, perigeniculate, prethalamus, GABAergic neuron thalamus, Spp1, Ecel1). Potential CL new-term contribution. CL:0000617 definition carries no PMID/DOI refs. For mapping purposes this means the umbrella type should be matched at the broadest level the atlas supports, and the subclass level is the one at which the source cohort is almost entirely captured.

*(note: the supertype and cluster results should be read as the core end of the Spp1/Ecel1 gradient described by Li et al. [1]; the shell end is described on a separate node and is not resolved by this umbrella.)*

### Proposed experiments and follow-ups

1. **Counts-based TRN annotation transfer.** What: map an independent UMI-based TRN dataset to CCN20230722 with MapMyCells. Target: F1 ≥ 0.80 at supertype level for 0435 RT-ZI Gnb3 Gaba_5. Expected output: AnnotationTransferEvidence replacing the indicative log2CPM result. The completed Li et al. 2020 run resolved the subclass and supertype correspondence but not whether that holds under counts-grade input; no second dataset is declared on this node, so identifying one is an evidence-extraction gap. Resolves questions 1 and 2.
2. **Shell-population check.** What: use the companion Spp1-core and Ecel1-shell nodes, and spatial expression of Spp1 and Ecel1, to test whether supertypes 0431-0434 hold the shell population. Target: assign each of 0432, 0433 and 0434 to the core or shell pole. Expected output: LiteratureEvidence or spatial expression evidence on the companion nodes. Resolves question 3.
3. **Negative-marker literature trawl.** What: targeted search for primary mouse studies on Gabra4, Gabrd and Penk in identified TRN neurons. Expected output: LiteratureEvidence with quote_key on the node. Resolves question 4.
4. **Separating TRN from zona incerta inside subclass 093.** What: spatial expression or retrograde-tracing data distinguishing TRN from ZI cells within the subclass. Expected output: AtlasQuery or spatial evidence on the subclass edge. Resolves question 5.

### Open questions

1. Does the 0435 RT-ZI Gnb3 Gaba_5 supertype survive a counts-grade annotation transfer test with the same F1 (edges for subclass 093, supertype 0435, cluster 1604)?
2. Does the cluster-level distribution over 1604 RT-ZI Gnb3 Gaba_5 and its sibling clusters reflect real core substructure, or the pre-normalisation of the source data?
3. Do supertypes 0432 and 0433, which sit in the reticular nucleus with high Pvalb and Sst expression, correspond to the shell population, and how should the umbrella node relate to them?
4. Why are Gabra4 and Gabrd detectable on every candidate when the classical node records them as absent: heterogeneity, tissue contamination, or an uncited negative marker (subclass 093, supertype 0435, cluster 1604)?
5. How much of subclass 093 is zona incerta, and can the broader mapping be narrowed without losing TRN cells?

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Li et al. 2020 | [32699411](https://pubmed.ncbi.nlm.nih.gov/32699411/) | soma location; Spp1/Ecel1 gradient; AT source dataset |
| [2] | https://doi.org/10.1101/2023.05.01.538832 | — | soma location |
| [3] | https://doi.org/10.1101/2025.09.30.679413 | — | soma location |
| [4] | Andrés et al. 2011 | [22110467](https://pubmed.ncbi.nlm.nih.gov/22110467/) | soma location |
| [5] | Gao et al. 2024 | [38655183](https://pubmed.ncbi.nlm.nih.gov/38655183/) | soma location |
| [6] | Pazo et al. 2013 | [23500178](https://pubmed.ncbi.nlm.nih.gov/23500178/) | soma location |
| [7] | Delfs et al. 1996 | [9053794](https://pubmed.ncbi.nlm.nih.gov/9053794/) | neurotransmitter type |
| [8] | Yen et al. 1985 | [4020436](https://pubmed.ncbi.nlm.nih.gov/4020436/) | neurotransmitter type |
| [9] | Sellers et al. 2014 | [24929424](https://pubmed.ncbi.nlm.nih.gov/24929424/) | Pvalb marker |
| [10] | Klimczak et al. 2024 | [39448557](https://pubmed.ncbi.nlm.nih.gov/39448557/) | Pvalb marker |
| [11] | Flores et al. 2026 | [41622438](https://pubmed.ncbi.nlm.nih.gov/41622438/) | Pvalb marker |
| [12] | https://doi.org/10.7546/CR-2013-66-7-13101331-16 | — | Pvalb marker |
| [13] | Clemente-Perez et al. 2017 | [28591583](https://pubmed.ncbi.nlm.nih.gov/28591583/) | Sst marker |
| [14] | Weil et al. 2022 | [35687680](https://pubmed.ncbi.nlm.nih.gov/35687680/) | Sst marker |
| [15] | Graybiel & Elde 1983 | [6133921](https://pubmed.ncbi.nlm.nih.gov/6133921/) | Sst neuropeptide |

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUBC_093 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.6
  relationship: skos:broadMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Annotation transfer (run at_run_20261117_li2020_trn_pvalb_mmc_wmbv1) of Pvalb-tdTomato TRN nuclei lands on this subclass with F1=1.00 (coverage 0.996), and the atlas region data place 0.923 of its cells within 100 um of the reticular nucleus. The subclass is broader than TRN because it also holds zona incerta cells, and the negative markers Gabra4 and Gabrd are detectable.
  reconciliation_note: >
    Broader match chosen over a closer predicate because the subclass spans more than the reticular nucleus; the paired supertype and cluster edges (0435 RT-ZI Gnb3 Gaba_5 and its best child cluster) describe the core pole within it.
  caveats:
    - caveat_type: TAXONOMY_LEVEL_MISMATCH
      description: Subclass 093 RT-ZI Gnb3 Gaba also contains zona incerta neurons, so the transfer supports TRN to 093 only and not 093 to TRN.
    - caveat_type: SINGLE_DATASET
      description: One source dataset, mapped as pre-normalised log2(CPM+1) expression because only ln(TPM+1) was published; F1 is indicative, not counts-grade.
    - caveat_type: AMBIGUOUS_MAPPING
      description: Gabra4, Gabrd and Penk, recorded as absent on the classical node, are detectable (negative_marker_Gabra4, negative_marker_Gabrd, negative_marker_Penk DISCORDANT).
  proposed_experiments:
    - Map an independent counts-based TRN dataset to CCN20230722 and attach AnnotationTransferEvidence (target F1 of at least 0.75 at supertype level).
    - Use spatial expression data to estimate the zona incerta share of subclass 093.
  unresolved_questions:
    - How much of subclass 093 RT-ZI Gnb3 Gaba is zona incerta, and can the broader mapping be narrowed without losing TRN cells?
    - Trawl literature for primary evidence on Gabra4, Gabrd and Penk in identified mouse TRN neurons; the detectable expression may be real subpopulation signal or tissue contamination.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0435 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.6
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Annotation transfer (run at_run_20261117_li2020_trn_pvalb_mmc_wmbv1) places 517 of 670 Pvalb-tdTomato TRN nuclei on CS20230722_SUPT_0435 with F1=0.91 (coverage 0.833, purity 1.0), with the reticular nucleus region_fraction_100um at 0.948 and Pvalb, Gad1, Gad2 and Sst all expressed. The supertype is the core-dominated part of a TRN population that also includes a shell pole; Gabra4 and Gabrd are detectable.
  reconciliation_note: >
    Paired with the subclass-level broader edge (CS20230722_SUBC_093) and with the best child cluster 1604 RT-ZI Gnb3 Gaba_5; the supertype is narrower than the umbrella TRN type, so a narrower predicate is used and not a close match.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Of 517 nuclei mapped to the supertype, 315 land on its best child cluster and the rest are spread over sibling clusters.
    - caveat_type: SINGLE_DATASET
      description: One source dataset, mapped as pre-normalised log2(CPM+1) expression; F1 is indicative, not counts-grade.
    - caveat_type: AMBIGUOUS_MAPPING
      description: Negative markers Gabra4, Gabrd and Penk are DISCORDANT (Gabrd 2.31 at cohort percentile 0.987).
  proposed_experiments:
    - Map an independent counts-based TRN dataset to CCN20230722 (target F1 of at least 0.80 at supertype level) and attach AnnotationTransferEvidence.
  unresolved_questions:
    - Do the sibling supertypes in the reticular nucleus correspond to the Ecel1 shell population, and how should this umbrella node relate to them?
    - Does the supertype survive a counts-grade annotation transfer test with the same F1?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1604 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.4
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] Annotation transfer (run at_run_20261117_li2020_trn_pvalb_mmc_wmbv1) gives F1=0.77 on this cluster (coverage 0.63, purity 1.0) within its parent CS20230722_SUPT_0435 (F1=0.91), the best cluster-level F1 of the run, with reticular nucleus region_fraction_100um at 0.976 and Pvalb 11.17. Coverage of 0.63 leaves over a third of nuclei elsewhere, and Gabra4 and Gabrd are detectable.
  reconciliation_note: >
    Best child within the 0435 RT-ZI Gnb3 Gaba_5 supertype; the pair describes the core pole of TRN, and the broader subclass edge (CS20230722_SUBC_093) carries the whole-population call.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Only 315 of 670 nuclei map to this cluster; the source label mixes core and shell cells.
    - caveat_type: SINGLE_DATASET
      description: One source dataset, mapped as pre-normalised log2(CPM+1) expression; F1 is indicative, not counts-grade.
    - caveat_type: AMBIGUOUS_MAPPING
      description: Negative markers Gabra4 and Gabrd are DISCORDANT (Gabrd 2.51 at cohort percentile 0.989).
  proposed_experiments:
    - Reproduce the cluster-level distribution with a counts-based TRN dataset (target F1 of at least 0.75 at cluster level).
  unresolved_questions:
    - Does the cluster-level distribution reflect core substructure, or the pre-normalisation of the source data?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0433 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.25
  rationale: >
    [tier:CUT] Reticular-nucleus supertype with strong Pvalb, Gad1 and Sst expression but only 64 Pvalb-tdTomato TRN nuclei transfer to it (F1=0.19), so it is not the main counterpart of the umbrella population.
  unresolved_questions:
    - Check whether this supertype corresponds to the Ecel1 shell population (see the companion shell node).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0432 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] Reticular-nucleus supertype with good marker expression but only 22 Pvalb-tdTomato TRN nuclei transfer to it (F1=0.07), so it is not the main counterpart of the umbrella population.
  unresolved_questions:
    - Check whether this supertype corresponds to the Ecel1 shell population (see the companion shell node).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0434 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Only 0.546 of its cells lie near the reticular nucleus, the rest in other thalamic and pallidal regions, and just 6 Pvalb-tdTomato TRN nuclei transfer to it (F1=0.02).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_SUPT_0442 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.05
  rationale: >
    [tier:CUT] Hypothalamic supertype with only 0.046 of its cells near the reticular nucleus and Pvalb expression of 0.18, so it does not correspond to TRN neurons.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1584 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Pvalb (0.50) and Sst (0.29) are near-absent and Gabra4 is high (5.40), and its parent supertype receives almost no Pvalb-tdTomato TRN nuclei (F1=0.03).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1586 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Only 4 Pvalb-tdTomato TRN nuclei map to this cluster (F1=0.02) despite good marker expression and reticular nucleus location, so it is not a main TRN counterpart.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_CLUS_1593 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] Only 31 Pvalb-tdTomato TRN nuclei map to this cluster (F1=0.12), so the cluster is a minor part of the TRN population despite good markers and location.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_gabaergic_neuron_to_CS20230722_CLUS_5274 -->
```yaml
verdict:
  confidence: REFUTED
  confidence_score: 0.02
  rationale: >
    [tier:CUT] Non-neuronal cluster with only 0.029 of its cells near the reticular nucleus and Gad1 at 0.16, so it is not a TRN GABAergic neuron population.
```
<!-- verdict-block-end -->
