# TRN Ecel1+ Shell (Edge) GABAergic Neuron — WMBv1 (CCN20230722) Mapping Report
*2026-11-14 · Source: `/Users/do12/Documents/GitHub/evidencell_content/evidencell_6/kb/graphs/thalamus/trn_ecel1_shell_neuron.yaml`*

---

## Introduction

The thalamic reticular nucleus (TRN) is a thin shell of GABAergic neurons between thalamus and cortex that provides the major inhibitory output onto thalamic relay nuclei [1]. Its neurons are not uniform: they lie along a transcriptomic gradient whose extremes are marked by mutually exclusive Spp1 and Ecel1 expression, and the Ecel1+ pole occupies the bordering shell, projects to higher-order thalamic nuclei and bursts less [1][2]. Mapping this pole onto the WMBv1 atlas matters because the atlas has no TRN-specific label and the Spp1/Ecel1 split is a functionally distinct, sleep-relevant subdivision of the nucleus.

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments. This matters here because the defining property of the Ecel1+ pole is its higher-order thalamic projection, which the atlas cannot register; only the shell soma position and the Ecel1 transcript can be compared directly.

| Property | Value | References |
|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] (bordering shell of the TRN) | [1], [2] |
| Neurotransmitter | GABAergic | [1], [3] |
| Markers | Ecel1 | [1], [2] |
| Negative markers | Spp1 | [1], [2] |
| Neuropeptides | none recorded | — |
| Cell Ontology | GABAergic neuron (CL:0000617), broad match | — |

<details>
<summary>### Details — source evidence for classical type properties</summary>

- **Soma location:** shell position described in a review of TRN heterogeneity and in the primary single-cell/connectivity study · mouse · [1], [2]
  > .Our recent single-cell RNA sequencing analysis of the TRN demonstrated two neuronal populations defined by a transcriptomic gradient of over 100 differentially expressed genes. SPP1 and ECEL1 are the two genes most differentially expressed by the two transcriptional poles of this gradient. SPP1-expressing (Spp1+) and ECEL1-expressing (Ecel1+) neurons have distinct anatomical localization, efferent connectivity, electrophysiological profiles, and opposing functions in regulating sleep rhythms. (Li et al., 2020) Specifically, Spp1+ neurons are located in the central core of the TRN, exhibit high bursting activity, project to first-order (FO) thalamic nuclei, and contribute to sleep spindle generation and delta rhythm power during slow-wave sleep. Conversely, Ecel1+ neurons, found in the bordering shell of the TRN, exhibit low bursting activity, project to higher-order (HO) thalamic nuclei, and antagonize sleep spindle duration. In addition to distinct outputs to thalamic nuclei, the TRN also receives abundant inputs from cortical, thalamic, and other subcortical regions.
  > — Hartley et al. 2024, Heterogeneity and characterized subtypes · [1] <!-- quote_key: 274495776_ea6ec372 -->
- **Markers and negative markers (Ecel1 present, Spp1 absent):** single-cell transcriptomic gradient with mutually exclusive markers at the extremes · mouse · [2]
  > The thalamic reticular nucleus (TRN), the major source of thalamic inhibition, regulates thalamocortical interactions that are critical for sensory processing, attention and cognition1–5. TRN dysfunction has been linked to sensory abnormality, attention deficit and sleep disturbance across multiple neurodevelopmental disorders6–9. However, little is known about the organizational principles that underlie its divergent functions. Here we performed an integrative study linking single-cell molecular and electrophysiological features of the mouse TRN to connectivity and systems-level function. We found that cellular heterogeneity in the TRN is characterized by a transcriptomic gradient of two negatively correlated gene-expression profiles, each containing hundreds of genes. Neurons in the extremes of this transcriptomic gradient express mutually exclusive markers, exhibit core or shell-like anatomical structure and have distinct electrophysiological properties. The two TRN subpopulations make differential connections with the functionally distinct first-order and higher-order thalamic nuclei to form molecularly defined TRN–thalamus subnetworks. Selective perturbation of the two subnetworks in vivo revealed their differential role in regulating sleep. In sum, our study provides a comprehensive atlas of TRN neurons at single-cell resolution and links molecularly defined subnetworks to the functional organization of thalamocortical circuits. A study integrating single-cell RNA-sequencing and electrophysiology data shows that in mouse, the cellular repertoire of the thalamic reticular nucleus is characterized by a transcriptomic gradient defined at its extremes by mutually exclusive expression of Spp1 and Ecel1, providing insights into the organizational principles underlying the divergent functions of this brain region.
  > — Li et al. 2020, Major neuronal classes with soma in the mouse thalamic region · [2] <!-- quote_key: 220696191_0d9ab57d -->
- **Neurotransmitter:** GABAergic · [1], [3]
  > The thalamic reticular nucleus (TRN), a thin shell of GABAergic neurons positioned between the thalamus and cortex, receives its excitatory drive from the collateral projections of both thalamocortical and corticothalamic neurons and sends its inhibitory input to the thalamus to modulate thalamic activity
  > — Hartley et al. 2024, Heterogeneity and characterized subtypes · [1] <!-- quote_key: 274495776_8970fb4f -->
  > At the cellular level, the TRN is composed of GABAergic inhibitory neurons
  > — Flores et al. 2026, Structure and anatomical location · [3] <!-- quote_key: 285258741_6a1a977c -->

</details>

Cell Ontology mapping: GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] (BROAD).

---

## Results

Annotation transfer of the deposited Ecel1+ population from Li et al. 2020 (single-nucleus RNA-seq of TRN neurons, with Spp1/Ecel1 identity assigned by the authors' per-cell binarised marker calls) lands wholly within the 093 RT-ZI Gnb3 Gaba subclass [CS20230722_SUBC_093] (F1=0.48, coverage 1.00; see figure and property comparison table), which is the supportable level of mapping. Below subclass the Ecel1+ cells scatter over several supertypes and clusters, with 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] leading at supertype level (F1=0.36) and 1593 RT-ZI Gnb3 Gaba_3 [CS20230722_CLUS_1593] the best-placed child cluster (F1=0.31); this scatter is a gradient-shaped, one-to-many correspondence rather than a failed match.

![AT figure for TRN Ecel1+ shell neuron](figures/f1_for_trn_ecel1_shell_neuron.png)

*F1 across taxonomy levels for the Li et al. 2020 Ecel1+ source group (n=212 cells; 1 source group). Each panel row is a source-cell group; nodes show F1, **Purity** (Pur) and **Coverage** (Cov) as three cells, each coloured by its own value. Coverage = fraction of source-group cells landing on this target; Purity = fraction of this target's cells coming from the source group. With a single source group, differences between targets are driven mainly by coverage. F1 >= 0.5 at a level indicates a clean mapping at that resolution; none is reached here below class level, and the cluster-level scatter fits a population defined as one end of a gradient.*

The query was mapped as pre-normalised log2CPM derived from a transcripts-per-million table without counts, so the F1 values are indicative rather than counts-grade (see Methods).

### 093 RT-ZI Gnb3 Gaba · 🟡 MODERATE

**Primary candidate.** Marker expression, regional registration and annotation transfer from the Li et al. 2020 Ecel1+ population (single-nucleus RNA-seq; shell identity from the authors' binarised Spp1/Ecel1 calls) support mapping the Ecel1+ shell neurons onto the whole 093 RT-ZI Gnb3 Gaba subclass [CS20230722_SUBC_093] at MODERATE confidence (F1=0.48 in `at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1`; see figure and property comparison table). All 212 source cells map to this subclass (coverage 1.00), but the subclass is much larger than the TRN shell: it also carries Spp1-high core-type neurons and zona incerta neurons, so purity is 0.32.

**Table 1. Property comparison (subclass, supertype and best child cluster for the paired candidates)**

| Property | Classical | Subclass 093 [CS20230722_SUBC_093] | Supertype 0433 [CS20230722_SUPT_0433] | Best cluster 1593 [CS20230722_CLUS_1593] |
|---|---|---|---|---|
| Soma location | thalamic reticular nucleus [UBERON:0001903] | region_fraction_100um 0.923 (strict 0.820): CONSISTENT | region_fraction_100um 0.947 (strict 0.877): CONSISTENT | region_fraction_100um 0.986 (strict 0.880): CONSISTENT |
| NT type | GABAergic | GABA: CONSISTENT | not asserted: NOT_ASSESSED | GABA: CONSISTENT |
| Ecel1 expression | defining marker | 6.06: CONSISTENT | 5.92: CONSISTENT | 5.21: CONSISTENT |
| Spp1 expression | absent (negative marker) | 0.41: DISCORDANT | 0.11: DISCORDANT (marginal) | 0.14: DISCORDANT (marginal) |
| Sex ratio | not documented | not available | not available | not assessed |

*(Child-cluster breakdown for the subclass was assessed through the supertype and cluster candidates only: Ecel1 is expressed in every child cluster, Spp1 is near zero in supertypes 0431, 0432 and 0434, 0.11 in 0433 but 1.96 in 0435. Best match: CS20230722_CLUS_1593.)*

**Table 2. Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas region registration | Atlas metadata | PARTIAL | region_fraction_100um=0.923 | atlas-internal |
| Li 2020 Ecel1+ MapMyCells AT (GEO:GSE145273) | Annotation transfer | PARTIAL | F1=0.48 (subclass) | — |

**Supporting evidence**
- Location: the subclass is centred on the thalamic reticular nucleus (Thalamus and Reticular nucleus of the thalamus [MBA:262] together hold about 8,000 painted cells within 100 um), matching the shell soma position [1][2].
- Ecel1 is expressed in every child cluster of the subclass (mean 6.06, 0.92 cohort percentile), consistent with the defining marker [2].
- Annotation transfer places every Ecel1+ cell on this subclass, and the class-level target (12 HY GABA) is the same lineage.

**Marker evidence provenance**
- Ecel1 (defining marker): transcript-level evidence from single-cell RNA-seq in the primary study [2], with the core/shell arrangement repeated by the review [1]. Cell-type specificity rests on the same dataset that supplies the annotation-transfer labels, so the agreement is not independent of the source.
- Spp1 (negative marker): transcript-level in the same study [2]. Atlas expression is 0.41 at subclass level because the subclass includes the Spp1-high cluster 1604 (Spp1 7.6 log2CPM, Ecel1 0.9, per the annotation transfer run record). This is a mixture effect, not heterogeneity within shell neurons. The atlas flags Ecel1 as highly expressed among siblings but absent from its metadata marker lists (METADATA DISCREPANCY EXPRESSED_NOT_LISTED, sibling percentile 0.974); Ecel1 is not an atlas-listed marker for this subclass.
- No atlas annotation/expression discrepancy of the LISTED_NOT_EXPRESSED type was found on this edge.

**Concerns**
- Spp1 is detected (0.41) and scored DISCORDANT; it reflects inclusion of Spp1-high core-type neurons within the subclass.
- Annotation transfer is a mapping of a binarised gradient pole: purity is only 0.32 and the Ecel1+ population is not isolated by the subclass.
- The query was normalised as log2CPM from a TPM table, so F1 is indicative only.
- Zona incerta neurons share the subclass (region_fraction_100um 0.923 with 0.820 strict is high; boundary scatter, weak counter-evidence); the Ecel1+ result supports shell TRN neurons mapping into the subclass, not the reverse.
- Projection identity is indirect: higher-order projection bias comes from retrograde labelling plus FISH in separate animals, not from the sequenced nuclei.

**What would upgrade confidence:** a patch-seq or Ecel1-driver-targeted dataset with morphology and projection recovery mapped to WMBv1 at supertype level; a counts-based re-analysis of the Li et al. 2020 data with F1 at least 0.50 at subclass level; spatial confirmation (MERFISH) that Ecel1-high, Spp1-low cells of cluster 093 cover the TRN shell.

### 0433 RT-ZI Gnb3 Gaba_3 · 🔴 LOW

The best-concentrated supertype for the Ecel1+ population is 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] (F1=0.36, purity 0.72, coverage 0.24; see figure), supported by Ecel1 expression (5.92) and strong thalamic reticular nucleus registration (region_fraction_100um 0.947), at LOW confidence because only a quarter of Ecel1+ cells land here and Spp1 is marginally above detection (0.11). It is paired with its best child cluster 1593 RT-ZI Gnb3 Gaba_3 [CS20230722_CLUS_1593] below.

**Supporting evidence**
- Location is centred on the thalamic reticular nucleus (Reticular nucleus of the thalamus [MBA:262], 1,427 painted cells within 100 um) [1][2].
- Ecel1 is expressed in all child clusters (child-cluster coverage 1.00).

**Marker evidence provenance:** Spp1 is at 0.11, just above the 0.1 detection floor (DISCORDANT, marginal; cohort percentile 0.896 reflects that several sibling clusters sit lower). No LISTED_NOT_EXPRESSED atlas discrepancy was reported for this edge.

**Concerns**
- Distributed signal: Ecel1+ cells also fall on supertypes 0435 and 0432 (see candidates table), so the supportable mapping is a one-to-many correspondence.
- Spp1 detected at marginal level (DISCORDANT).
- F1 values are indicative (log2CPM query).

**What would upgrade confidence:** counts-based data showing the Ecel1+ population concentrates on this supertype with F1 at least 0.50, and a lit trawl for Spp1 heterogeneity within shell neurons.

### 1593 RT-ZI Gnb3 Gaba_3 · 🔴 LOW

Within supertype 0433, 1593 RT-ZI Gnb3 Gaba_3 [CS20230722_CLUS_1593] is the best-placed cluster for Ecel1+ shell neurons: annotation transfer from the Li et al. 2020 Ecel1+ population gives Purity=0.81, Coverage=0.19, F1=0.31, and the cluster sits almost entirely in the thalamic reticular nucleus (region_fraction_100um 0.986), at LOW confidence because cluster-level F1 is well under 0.5. Marker concordance on this cluster is Ecel1 5.21 present and Spp1 0.14 near the detection limit.

**Supporting evidence**
- Location is the strongest of any candidate (region_fraction_100um 0.986, strict 0.880).
- Annotation transfer places 25 Ecel1+ cells here at purity 0.81.

**Marker evidence provenance:** Ecel1 is 5.21 (cohort percentile 0.657, the lowest of the paired candidates). Spp1 0.14 is DISCORDANT only marginally. No atlas listed-versus-expressed discrepancy was reported.

**Concerns**
- Cluster-level F1=0.31 is below 0.5: source cells are scattered across multiple atlas clusters; a cleaner signal lives at coarser levels.
- Spp1 marginally detected.
- The better-scoring cluster by F1, 1601 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1601] (F1=0.34), has Spp1 at 1.15 and was not preferred.
- Indicative F1 only (log2CPM).

**What would upgrade confidence:** counts-based or spatial data confirming that shell neurons segregate into 0433-clusters; targeted trawl for Ecel1 gradient substructure within shell neurons.

<details>
<summary>### Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 093 RT-ZI Gnb3 Gaba [CS20230722_SUBC_093] | — | 9558 | 🟡 MODERATE | All Ecel1+ cells map; F1=0.48 | Primary |
| 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] | — | 2195 | 🔴 LOW | Best supertype F1=0.36 | Secondary |
| 1593 RT-ZI Gnb3 Gaba_3 [CS20230722_CLUS_1593] | 0433 RT-ZI Gnb3 Gaba_3 [CS20230722_SUPT_0433] | 1330 | 🔴 LOW | Best-located cluster; F1=0.31 | Supports broader mapping |
| 1580 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1580] | 0431 RT-ZI Gnb3 Gaba_1 [CS20230722_SUPT_0431] | 297 | ⚪ UNCERTAIN | Mostly zona incerta soma position | Eliminated (zona incerta-like, little transfer) |
| 1581 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1581] | 0431 RT-ZI Gnb3 Gaba_1 [CS20230722_SUPT_0431] | 219 | ⚪ UNCERTAIN | Hypothalamic/zona incerta position | Eliminated (hypothalamic location, little transfer) |
| 1582 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1582] | 0431 RT-ZI Gnb3 Gaba_1 [CS20230722_SUPT_0431] | 535 | 🔴 LOW | Three Ecel1+ cells only | Eliminated (negligible transfer) |
| 1583 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1583] | 0431 RT-ZI Gnb3 Gaba_1 [CS20230722_SUPT_0431] | 194 | 🔴 LOW | One Ecel1+ cell only | Eliminated (negligible transfer) |
| 1584 RT-ZI Gnb3 Gaba_1 [CS20230722_CLUS_1584] | 0431 RT-ZI Gnb3 Gaba_1 [CS20230722_SUPT_0431] | 150 | ⚪ UNCERTAIN | Hypothalamic/zona incerta position | Eliminated (zona incerta-like, little transfer) |
| 1601 RT-ZI Gnb3 Gaba_5 [CS20230722_CLUS_1601] | 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | 1007 | 🔴 LOW | Best cluster F1=0.34 but Spp1 1.15 | Eliminated (Spp1 expressed) |
| 0431 RT-ZI Gnb3 Gaba_1 [CS20230722_SUPT_0431] | — | 1597 | 🔴 LOW | Eight Ecel1+ cells; F1=0.08 | Eliminated (negligible transfer) |
| 0432 RT-ZI Gnb3 Gaba_2 [CS20230722_SUPT_0432] | — | 2036 | 🔴 LOW | 20 Ecel1+ cells; F1=0.19 | Eliminated (minor transfer) |
| 0434 RT-ZI Gnb3 Gaba_4 [CS20230722_SUPT_0434] | — | 569 | 🔴 LOW | Six Ecel1+ cells; F1=0.06 | Eliminated (negligible transfer) |
| 0435 RT-ZI Gnb3 Gaba_5 [CS20230722_SUPT_0435] | — | 3161 | 🔴 LOW | Purity 0.21; Spp1 1.96 | Eliminated (Spp1 expressed, mixed) |
| ZI Pax6 Gaba_9 [CS20230722_SUPT_0467] | — | 815 | ⚪ UNCERTAIN | Off-target zona incerta type | Eliminated (outside reticular nucleus) |

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The classical node is the TRN Ecel1+ shell (edge) GABAergic neuron, defined on a CLASSICAL_MULTIMODAL evidence base: GABAergic [1][3], soma in the bordering shell of the thalamic reticular nucleus [UBERON:0001903] [1][2], Ecel1-positive [1][2] and Spp1-negative. It is one pole of a continuous Spp1/Ecel1 gradient within TRN neurons, not a discrete cluster.

**Atlas mapping query.**
Candidate atlas clusters were retrieved from the WMBv1 (CCN20230722) taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.**
Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE145273 (Li et al. 2020 TRN Pvalb+ subtype labels, SCP344 Type annotation: Spp1+ (264), Ecel1+ (212), DN (160), DP (34); 670 cells) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells local (cell_type_mapper v1.7.5, hierarchical, default parameters, log2CPM normalisation) |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 670 (670 retained) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/manifest.yaml) |
| Script (external) | ../../../research/thalamus/annotation_transfer/li2020_trn/README.md |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1/f1_matrix.csv) |
| Query normalisation | log2CPM (from ln(TPM+1) with gene-length correction); F1 indicative, not counts-grade |
| Caveats | Gradient labels, so purity should be read with F1. Ecel1+ is one-to-many ("093 minus the Spp1-high cluster"); no single target reaches F1 0.6. DP and DN labels are scored but not attached to any KB node. Projection identity is indirect (retrograde labelling and FISH in separate animals). Some Ecel1-high, Pvalb-low 093 clusters received few or no TRN cells and are probably zona incerta. Labels required a one-row shift versus the SCP344 API pairing. |

**Atlas data sources.** WMBv1 (CCN20230722); expression from `precomputed_stats_ABC_revision_230821.h5` (SHA-256 b21ca985652fb25f9608f99005139a40757133a76fbe845ae5b175c5c26a447b).

**Anti-hallucination.**
All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

*Generated by evidencell `53ba5ed` at 2026-11-29T19:44:54+00:00 from [kb/graphs/thalamus/trn_ecel1_shell_neuron.yaml](kb/graphs/thalamus/trn_ecel1_shell_neuron.yaml).*

**Evidence base table**

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| edge_trn_ecel1_shell_neuron_to_CS20230722_SUBC_093 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal, GEO:GSE145273 |
| edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0433 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal, GEO:GSE145273 |
| edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1593 | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal, GEO:GSE145273 |
| Eleven other top-K edges (CLUS_1580-1584, CLUS_1601, SUPT_0431, 0432, 0434, 0435, 0467) | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal, GEO:GSE145273 |

</details>

---

## Discussion

### Best candidate and caveats

**Primary mapping:** TRN Ecel1+ shell neuron → 093 RT-ZI Gnb3 Gaba [CS20230722_SUBC_093] at MODERATE confidence. Key support: annotation transfer (Li 2020 Ecel1+ cells, coverage 1.00) and atlas region registration. Key caveats: AMBIGUOUS_MAPPING (Spp1 detected at 0.41 because of Spp1-high neighbours) and the one-to-many scatter below subclass.

The Cell Ontology has no specific term for this population; GABAergic neuron [[CL:0000617](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0000617)] is the closest ancestor. Confidence LOW. BROAD to the generic GABAergic neuron only. No CL term exists for thalamic reticular nucleus neurons or their subtypes (searched: thalamic reticular nucleus, reticular thalamic, perigeniculate, prethalamus, GABAergic neuron thalamus, Spp1, Ecel1). Potential CL new-term contribution.

The Ecel1+ pole is best understood as 093 minus its Spp1-high core-type cluster: it concentrates in the Ecel1-high, Spp1-low 093 clusters (supertype 0433 and cluster 1593 are the best-placed single targets) rather than in any one cluster, so a one-to-many mapping at subclass level is the honest resolution.

### Proposed experiments and follow-ups

1. **Counts-grade re-mapping.** Re-run annotation transfer for Ecel1+ with a counts-based TRN dataset (or SCP344 re-processed with raw counts) against WMBv1; target F1 at least 0.50 at supertype level; output AnnotationTransferEvidence attached to the supertype 0433 and cluster 1593 edges. The completed GSE145273 run (log2CPM, F1=0.48 at subclass, 0.36 at supertype) resolved the subclass question but not the supertype or cluster split.
2. **Spatial confirmation.** MERFISH or Ecel1/Spp1 smFISH registration of the 093 clusters to establish which lie in the TRN shell versus zona incerta; output: location evidence refining the cluster-level edges.
3. **Targeted literature search** for Spp1 heterogeneity within Ecel1+ shell neurons and for any Ecel1-driver patch-seq with morphology and projection recovery.

### Open questions

1. Is the marginal Spp1 detection in 0433 and 1593 (0.11 and 0.14) real shell-neuron heterogeneity or ambient signal from adjacent Spp1-high cells?
2. Which 093 clusters outside 1593 and 1601 (for example the zona incerta-like Ecel1-high, Pvalb-low clusters) belong to the TRN shell?
3. Does a SOM+ higher-order-projecting TRN population overlap this node? No source tested this.

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Hartley et al. 2024 | [39630580](https://pubmed.ncbi.nlm.nih.gov/39630580/) | soma location |
| [2] | Li et al. 2020 | [32699411](https://pubmed.ncbi.nlm.nih.gov/32699411/) | soma location |
| [3] | Flores et al. 2026 | [41622438](https://pubmed.ncbi.nlm.nih.gov/41622438/) | neurotransmitter type |

---

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUBC_093 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.55
  relationship: skos:broadMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] All Ecel1+ source cells map to CS20230722_SUBC_093 (F1=0.48 in at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1, coverage 1.00); location region_fraction_100um 0.923 and Ecel1 marker are CONSISTENT. Below subclass the Ecel1+ population scatters across supertypes, so only a broader match is supportable.
  reconciliation_note: >
    Paired with CS20230722_SUPT_0433 and CS20230722_CLUS_1593 as the best-concentrated narrower targets within the same subclass; the Ecel1+ correspondence is one-to-many (093 minus the Spp1-high core-type cluster).
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: Spp1 negative marker is DISCORDANT at subclass level (mean 0.41) because the subclass contains the Spp1-high core-type cluster; this is a mixture effect.
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Ecel1+ cells scatter across several supertypes and clusters; no target below subclass reaches F1 0.5.
  proposed_experiments:
    - Re-run annotation transfer with a counts-based TRN dataset against WMBv1 and target F1 of at least 0.50 at supertype level, because the completed GSE145273 run was mapped as log2CPM and is indicative only.
    - Confirm by MERFISH or smFISH registration which 093 clusters lie in the TRN shell versus zona incerta.
  unresolved_questions:
    - Which Ecel1-high, Spp1-low clusters of CS20230722_SUBC_093 beyond CS20230722_CLUS_1593 belong to the TRN shell rather than zona incerta?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0433 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.35
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] CS20230722_SUPT_0433 is the best-concentrated supertype for Ecel1+ cells (F1=0.36 in at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1, purity 0.72, coverage 0.24) with Ecel1 CONSISTENT and region_fraction_100um 0.947, but only a quarter of source cells land here and Spp1 is marginally detected (0.11).
  reconciliation_note: >
    Paired with its best child CS20230722_CLUS_1593; the parent subclass edge CS20230722_SUBC_093 carries the supportable broader mapping.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: Spp1 negative marker marginally DISCORDANT at 0.11, just above the 0.1 detection floor.
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Ecel1+ cells also fall on other 093 supertypes (CS20230722_SUPT_0435, CS20230722_SUPT_0432), so this supertype captures only part of the population.
  proposed_experiments:
    - Counts-based annotation transfer of the Ecel1+ population to WMBv1, target F1 of at least 0.50 at supertype level.
  unresolved_questions:
    - Is marginal Spp1 detection in CS20230722_SUPT_0433 shell-neuron heterogeneity or ambient signal from adjacent Spp1-high cells?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1593 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.3
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:WEAKEST] CS20230722_CLUS_1593 is the best-located child of CS20230722_SUPT_0433 (region_fraction_100um 0.986) with Purity=0.81 and F1=0.31 in at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1, Ecel1 CONSISTENT; cluster F1 is far below 0.5 and Spp1 is marginally detected (0.14).
  reconciliation_note: >
    Paired with parent CS20230722_SUPT_0433. CS20230722_CLUS_1601 has a slightly higher cluster F1 but Spp1 at 1.15 and sits in CS20230722_SUPT_0435, so it was not preferred.
  caveats:
    - caveat_type: AMBIGUOUS_MAPPING
      description: Spp1 negative marker marginally DISCORDANT at 0.14.
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Cluster-level F1 0.31 is below 0.5; source cells scatter across clusters and a cleaner signal lives at coarser levels.
  proposed_experiments:
    - Spatial or counts-based confirmation that TRN shell neurons segregate into the clusters of CS20230722_SUPT_0433.
  unresolved_questions:
    - Does Ecel1 gradient substructure within shell neurons explain the scatter across 093 clusters?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1580 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Soma position is mostly zona incerta/hypothalamus (region_fraction_100um 0.68, strict 0.28) and no cluster-level transfer was recorded.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1581 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Soma position is mostly hypothalamus/zona incerta and no cluster-level transfer was recorded.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1582 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Only three Ecel1+ cells land here (F1=0.04), negligible transfer.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1583 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Only one Ecel1+ cell lands here (F1=0.02), negligible transfer.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1584 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Soma position is mostly hypothalamus/zona incerta and no cluster-level transfer was recorded.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_CLUS_1601 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] Cluster-level F1=0.34 but the Spp1 negative marker is DISCORDANT (Spp1 1.15), indicating Spp1-expressing cells.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0431 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Eight Ecel1+ cells only (F1=0.08), negligible transfer.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0432 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Minor transfer (F1=0.19).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0434 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Six Ecel1+ cells only (F1=0.06), negligible transfer.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0435 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] Mixed supertype (purity 0.21) with Spp1 DISCORDANT at 1.96, so it includes Spp1-expressing neurons.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_trn_ecel1_shell_neuron_to_CS20230722_SUPT_0467 -->
```yaml
verdict:
  confidence: UNCERTAIN
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Zona incerta Pax6 supertype with region_fraction_100um 0.356 (strict 0.073) and no supertype-level Ecel1+ transfer.
```
<!-- verdict-block-end -->

