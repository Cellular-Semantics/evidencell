# Dorsal Lateral Geniculate Nucleus (dLGN) Local GABAergic Interneuron — WMBv1 Mapping Report
*2026-11-11 · Source: `kb/graphs/thalamus/dlgn_gabaergic_interneuron.yaml`*

---

## Introduction

Local GABAergic interneurons of the dorsal lateral geniculate nucleus (dLGN-INs) are a small inhibitory population inside an otherwise excitatory relay nucleus: stereological counts put them at 5.6% of adult mouse dLGN neurons [4]. They provide feed-forward inhibition of relay cells through both axonal outputs and dendro-dendritic synapses within retinogeniculate triads [5][7], and they arise from Sox14/Otx2-expressing precursors that migrate from the dorsal midbrain rather than from the diencephalon [5]. Placing this type in the WMBv1 taxonomy therefore means finding atlas populations that carry a midbrain-like inhibitory identity while still being found in the dorsal lateral geniculate nucleus [UBERON:0002479].

**Location note.** WMBv1 location data derives from MERFISH spatial registration and records **soma position** only. Axonal and dendritic projection targets are not reflected in atlas cluster location fields and are not used in mapping assessments. This matters here because dLGN-INs are defined by a thalamic soma position but a tectal developmental origin, so a cluster whose cells sit mainly in the superior colliculus is not automatically a mismatch.

| Property | Value | References |
|---|---|---|
| Soma location | dorsal lateral geniculate nucleus [UBERON:0002479] | [1][2][3][4][5] |
| NT | GABAergic | [1][2][4][5] |
| Markers | Gad1, Sox14, Otx2, Grm5, Hcn3 | Gad1 [3][6]; Sox14, Otx2 [5]; Grm5 [7][8]; Hcn3 [9] |
| Negative markers | none recorded | — |
| Neuropeptides | none recorded | — |
| CL term | GABAergic interneuron [CL:0011005] (BROAD) | — |

<details>
<summary>Details — source evidence for classical type properties</summary>

- **Soma location / abundance:** unbiased stereology with GABA immunolabeling · adult C57BL/6 mouse · [4]
  > they are 5.6% of dLGN neurons and just 1.9% of the LP neurons.
  > — Evangelio et al. 2018, Structure, location, and heterogeneity · [4] <!-- quote_key: 4792744_fdf8e890 -->
- **Soma location / morphology:** GFP-labelled interneurons in GAD67-GFP mice, in vitro recording · mouse · [3]
  > GFP-expressing interneurons were evenly distributed throughout dLGN and had highly complex and widespread dendritic processes that often crossed eye-specific borders.
  > — Seabrook et al. 2013, Structure, location, and heterogeneity · [3] <!-- quote_key: 15010690_ba27881b -->
- **Gad1 (reporter-based):** GAD67-GFP transgenic reporter targeting of interneurons · mouse · [3][6]
  > GAD67-GFP mice, which express GFP in dLGN interneurons
  > — Charalambakis et al. 2019, Developmental origin and maturation · [6] <!-- quote_key: 73481430_aac25d77 -->
- **Sox14 / Otx2 and developmental origin:** developmental tracing in mouse; the statement concerns the precursor cells that generate dLGN-INs, not adult expression · [5]
  > during early postnatal development Sox14/Otx2-expressing precursor cells migrate from the dorsal midbrain to generate dLGN- INs.
  > — Jager et al. 2016, Developmental origin and maturation · [5] <!-- quote_key: 264044014_f908cf73 -->
- **Grm5:** dendro-dendritic triad synapses with mGluR5 on interneuron spines; pharmacological and ultrastructural evidence rather than transcript measurement · [7][8]
  > RGC inputs to the interneuron spine are in close proximity to GABA release machinery and to metabotropic glutamate receptors type 5 (mGluR5s) expressed in interneurons
  > — Pressler & Regehr 2013, Connectivity and circuit organization · [7] <!-- quote_key: 15874961_b12c2a40 -->
- **Hcn3 and heterogeneity:** electrophysiology, molecular biology, immunohistochemistry and cluster analysis of mouse dLGN interneurons · [9]
  > Two subclasses of IN were resolved by unsupervised cluster analysis.
  > — Leist et al. 2016, Structure, location, and heterogeneity · [9] <!-- quote_key: 1898525_516c7674 -->

</details>

Cell Ontology mapping: GABAergic interneuron [[CL:0011005](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0011005)] (BROAD).

---

## Results

Annotation transfer from the published Bakken et al. 2021 mouse dLGN GABAergic clusters (Chrna1, Chrna2 and Chrna3 clusters pooled; 452 cells), together with marker expression alignment, supports mapping the dLGN interneuron to the supertype 0872 SCsg Gabrr2 Gaba_1 [CS20230722_SUPT_0872] at moderate confidence: essentially all source cells land on the 213 SCsg Gabrr2 Gaba subclass and this supertype (F1=1.00 at both levels; see property comparison table). The same evidence shows the cells spread across child clusters, led by 3798 SCsg Gabrr2 Gaba_1 [CS20230722_CLUS_3798] (F1=0.50) and 3797 SCsg Gabrr2 Gaba_1 [CS20230722_CLUS_3797] (F1=0.48), so the supportable mapping is at supertype level, and the supertype is broader than the dLGN interneuron because it also holds superior colliculus superficial-grey GABAergic neurons.

![Filtered AT figure for dLGN GABAergic interneuron](figures/f1_for_dlgn_gabaergic_interneuron.png)

*F1 across taxonomy levels. Source group: the Bakken et al. 2021 dLGN GABAergic interneuron cohort (Chrna1, Chrna2 and Chrna3 clusters pooled to one dLGN GABA (Chrna1-3) group; 452 cells), compared against all other cells in the dataset. Coverage = fraction of source-group cells landing on a target; Purity = fraction of the target's cells coming from the source group, measured within the Bakken dataset only and therefore inflated for targets WMBv1 shares with non-dLGN populations. F1 ≥ 0.5 at a level indicates a clean mapping at that resolution. The n in the panel title counts cells whose cluster-level assignment passed the 0.8 bootstrap threshold; clusters holding under 5% of them are not drawn. A level missing from a chain has the same purity and coverage as the level next to it (to within 0.01) and is folded into it. Here subclass 213 SCsg Gabrr2 Gaba folds into supertype 0872. The fall in F1 at cluster level reflects the three transcriptomic subtypes pooled in the source group. Counts-based input (raw).*

### 0872 SCsg Gabrr2 Gaba_1 · 🟡 MODERATE

**Table 1 — Property comparison**

| Property | Classical | Supertype 0872 | Best cluster 3798 | Alignment |
|---|---|---|---|---|
| Soma location | dorsal lateral geniculate nucleus [UBERON:0002479] | superior colliculus and midbrain dominant (Midbrain [MBA:313] 613 cells within 100 µm; Superior colliculus, sensory related [MBA:302] 358) | Midbrain [MBA:313] 99; Thalamus [MBA:549] 91; Superior colliculus, motor related, intermediate gray layer [MBA:10] 63 | SUPT: APPROXIMATE; CLUS: APPROXIMATE |
| NT type | GABAergic | not asserted | GABA | SUPT: NOT_ASSESSED; CLUS: CONSISTENT |
| Gad1 expression | defining marker | 10.26 | 10.35 | CONSISTENT |
| Sox14 expression | defining marker | 5.46 | 6.09 | CONSISTENT |
| Otx2 expression | defining marker | 8.15 | 8.50 | CONSISTENT |
| Grm5 expression | defining marker | 11.32 | 11.41 | CONSISTENT |
| Hcn3 expression | defining marker | 0.67 | 0.36 | CONSISTENT (low values; see concerns) |
| Sex ratio | not documented | not available | not assessed | NOT_ASSESSED |

*(5 of 5 child clusters assessed show the Gad1, Sox14, Otx2 and Grm5 profile concordant with the classical type; location is approximate in 4 of 5 and discordant in 1 (3800 SCsg Gabrr2 Gaba_1 [CS20230722_CLUS_3800]). Best match: 3798 SCsg Gabrr2 Gaba_1 [CS20230722_CLUS_3798].)*

**Table 2 — Evidence support**

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas location of 0872 | Atlas metadata | PARTIAL | region_fraction_100um=0.132; strict region_fraction=0.108 | atlas-internal |
| Bakken 2021 dLGN GABA (Chrna1-3) MapMyCells transfer | Annotation transfer | SUPPORT | F1=1.00 at supertype; F1=1.00 at subclass | [2] |

The dLGN interneuron maps most cleanly to the whole 0872 supertype: 443 of the 452 transferred cells land on it (Coverage=1.00, Purity=1.00 within the Bakken dataset), and all five classical markers are measured in it with child-cluster coverage of 1.00. The WMBv1 placement is mainly superior colliculus, which fits the tectal origin of dLGN-INs [5] but means the atlas supertype is a broader population than the classical type. Location is only boundary-compatible (region_fraction_100um: 0.132; strict region_fraction: 0.108 — soma largely in the superior colliculus rather than the dorsal lateral geniculate nucleus; weak counter-evidence at supertype level, since the classical type may be one component of a larger tectal-derived GABAergic family).

**Marker evidence provenance**
- **Gad1:** established by GAD67-GFP reporter targeting of dLGN interneurons [3][6] (transgene-driven, transcript-adjacent). Atlas mean 10.26, cohort percentile 0.905.
- **Sox14, Otx2:** the source statement concerns the dorsal-midbrain precursors that generate dLGN-INs, not adult expression [5]; atlas values (Sox14 5.46, Otx2 8.15, both near the top of the five-member cohort) are therefore a consistent but indirect check.
- **Grm5:** supported by pharmacology and electron-microscopic localisation to interneuron spines [7][8], protein-level and function-level rather than transcript-level. Atlas mean 11.32 is high.
- **Hcn3:** reported as the abundant HCN isoform in dLGN interneurons [9], but atlas mean is 0.67 at the cohort's 0.048 percentile (see Concerns).

**Concerns**
- Hcn3 is scored CONSISTENT, yet its atlas mean is low (0.67 at supertype; 0.36 in cluster 3798) and sits at the bottom of the cohort (percentile 0.048 and 0.033). The ventral lateral geniculate supertypes show higher Hcn3 (1.78 to 3.49). Flag for investigation: either the classical-side marker is carried by a subset (the small cell subclass resolved by Leist et al. [9]) or the atlas does not capture it well.
- Location is soma-position-APPROXIMATE with the tectum dominant; thalamic cells are a minority of the supertype (region_fraction_100um: 0.132).
- The source cohort pools three published transcriptomic subtypes (Chrna1, Chrna2, Chrna3) and the dataset is SMART-seq read counts against a UMI-based reference without gene-length correction; cells were not in the WMBv1 training set.
- A single source dataset supports the transfer.

**What would upgrade confidence:** retrieving a second dLGN interneuron dataset for annotation transfer (target F1 >= 0.75 at supertype level independent of Bakken et al.); a spatial or histological check of which 0872 child clusters are thalamic (LGd) rather than collicular; and a targeted literature search for Hcn3 expression in morphology-confirmed dLGN interneurons.

### 3798 SCsg Gabrr2 Gaba_1 · 🔴 LOW

Annotation transfer places the most dLGN interneuron cells on 3798 SCsg Gabrr2 Gaba_1 [CS20230722_CLUS_3798] among the child clusters of 0872 SCsg Gabrr2 Gaba_1 [CS20230722_SUPT_0872] (F1=0.50; Purity=1.00, Coverage=0.34, 122 of 452 cells), so it is the leading but incomplete cluster-level candidate. It has the strongest thalamic signal of the 0872 children: Thalamus [MBA:549] holds 91 cells within 100 µm (region_fraction_100um: 0.282; strict region_fraction: 0.214), approximately half of the cluster being thalamic per the run caveats, with Gad1 10.35, Sox14 6.09, Otx2 8.50 and Grm5 11.41 all concordant (see property comparison table). Its Hcn3 mean is 0.36 (cohort percentile 0.033), the lowest of any candidate.

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas location of 3798 | Atlas metadata | PARTIAL | region_fraction_100um=0.282 | atlas-internal |
| Bakken 2021 dLGN GABA (Chrna1-3) MapMyCells transfer | Annotation transfer | PARTIAL | F1=0.50 at cluster | [2] |

*(Child-cluster breakdown: this cluster and 3797 together receive 237 of the 452 transferred cells; see the supertype section for the 5-cluster inventory.)*

**Concerns:** only 0.34 of source cells land here, consistent with the cells being distributed across several clusters (the three published subtypes are not resolved by single clusters); the lead over 3797 is slim (F1=0.50 vs F1=0.48), so the ranking between them is not robust.

**What would upgrade confidence:** per-subtype transfer (Chrna1, Chrna2 and Chrna3 separately) to test whether subtypes resolve to distinct clusters, and a second dataset reaching cluster-level F1 >= 0.75.

### 3797 SCsg Gabrr2 Gaba_1 · 🔴 LOW

3797 SCsg Gabrr2 Gaba_1 [CS20230722_CLUS_3797] is the second-ranked cluster-level target within 0872 SCsg Gabrr2 Gaba_1 [CS20230722_SUPT_0872] (F1=0.48; Purity=1.00, Coverage=0.31, 113 of 452 cells) and the largest cluster of the supertype (1305 cells), but its location is mainly collicular (Superior colliculus, sensory related [MBA:302] 91 cells; Superior colliculus, superficial gray layer [MBA:842] 79) with region_fraction_100um: 0.138 (boundary scatter; could reflect registration error or genuine tectal localisation; weak counter-evidence). Markers are concordant (Gad1 10.34, Sox14 5.89, Otx2 8.36, Grm5 11.43; Hcn3 0.63) (see property comparison table).

| Evidence | Type | Supports | Headline | Source |
|---|---|---|---|---|
| Atlas location of 3797 | Atlas metadata | PARTIAL | region_fraction_100um=0.138 | atlas-internal |
| Bakken 2021 dLGN GABA (Chrna1-3) MapMyCells transfer | Annotation transfer | PARTIAL | F1=0.48 at cluster | [2] |

**Concerns:** as for 3798, the cells are distributed across clusters; the collicular location here is the closest to a counter-signal among the three leading candidates.

**What would upgrade confidence:** the same per-subtype transfer and spatial resolution of LGd-resident cells described above.

<details>
<summary>Candidates audited (full top-K)</summary>

| WMBv1 cluster | Supertype | Cells (10x) | Confidence | Key evidence | Verdict |
|---|---|---:|---|---|---|
| 0872 SCsg Gabrr2 Gaba_1 [CS20230722_SUPT_0872] | — | 5355 | 🟡 MODERATE | Subclass and supertype F1=1.00; markers concordant | Primary |
| 3798 SCsg Gabrr2 Gaba_1 [CS20230722_CLUS_3798] | 0872 SCsg Gabrr2 Gaba_1 | 950 | 🔴 LOW | Top child cluster F1=0.50; thalamic cells present | Secondary |
| 3797 SCsg Gabrr2 Gaba_1 [CS20230722_CLUS_3797] | 0872 SCsg Gabrr2 Gaba_1 | 1305 | 🔴 LOW | Child cluster F1=0.48; mainly collicular | Secondary |
| 3799 SCsg Gabrr2 Gaba_1 [CS20230722_CLUS_3799] | 0872 SCsg Gabrr2 Gaba_1 | 742 | 🔴 LOW | Child cluster F1=0.29 | Eliminated (minor share of source cells) |
| 3801 SCsg Gabrr2 Gaba_1 [CS20230722_CLUS_3801] | 0872 SCsg Gabrr2 Gaba_1 | 227 | 🔴 LOW | Child cluster F1=0.06 | Eliminated (almost no source cells) |
| 3800 SCsg Gabrr2 Gaba_1 [CS20230722_CLUS_3800] | 0872 SCsg Gabrr2 Gaba_1 | 679 | 🔴 LOW | Child cluster F1=0.03; location discordant | Eliminated (almost no source cells) |
| 0840 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_7 [CS20230722_SUPT_0840] | — | 763 | 🔴 LOW | Class-level transfer only; Sox14 0.16 | Eliminated (ventral geniculate identity) |
| 0838 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_5 [CS20230722_SUPT_0838] | — | 763 | 🔴 LOW | Class-level transfer only; Otx2 2.01 | Eliminated (ventral geniculate identity) |
| 0837 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_4 [CS20230722_SUPT_0837] | — | 887 | 🔴 LOW | Class-level transfer only; Gad1 percentile low | Eliminated (ventral geniculate identity) |
| 0836 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_3 [CS20230722_SUPT_0836] | — | 792 | 🔴 LOW | Class-level transfer only; Otx2 0.23 | Eliminated (Otx2 near absent) |

</details>

---

### Methods

<details>
<summary>Data sources, analyses, and reproducibility receipts</summary>

**Classical type definition.** The dLGN local GABAergic interneuron (definition basis: CLASSICAL_NEUROCHEMICAL) is a GABAergic neuron [1][2][4][5] with soma in the dorsal lateral geniculate nucleus [UBERON:0002479] [1][2][3][4][5], defined by Gad1 [3][6], Sox14 and Otx2 [5], Grm5 [7][8] and Hcn3 [9]. No negative markers or neuropeptides are recorded.

**Atlas mapping query.** Candidate atlas clusters were retrieved from the WMBv1 taxonomy (CCN20230722) at ranks 0 (cluster) and 1 (supertype), scored on region match, NT type, measured expression of the classical type's defining, negative and neuropeptide markers, and sex bias when applicable. Full scoring rules: `workflows/map-cell-type.md`.

**Property alignment.** Each defining property of the classical type was compared to the corresponding atlas-side value via the `property_comparisons` schema, with alignments graded CONSISTENT / APPROXIMATE / DISCORDANT / NOT_ASSESSED. Atlas-side numerical values came from the atlas's MapMyCells precomputed statistics (precomputed_stats_ABC_revision_230821.h5; cluster means, with coarser levels as averages of their clusters' means, weighted by the stats file's cell counts — unweighted for WMBv1, whose stats file records one cell per cluster) and from MERFISH spatial registration for soma location.

**Annotation transfer.**

| Field | Value |
|---|---|
| Source dataset | GEO:GSE182211 (dLGN GABA (Chrna1-3): the Chrna1, Chrna2 and Chrna3 GABAergic clusters of Bakken et al. 2021 pooled; all other non-low-quality cells labelled other (non-dLGN-IN)) |
| Source species | NCBITaxon:10090 |
| Target atlas | WMBv1 (CCN20230722; SHA-256: b21ca985) |
| Method | MapMyCells output scored with `annotation-transfer score`; same mapping as the published-label run |
| Tool version | cell_type_mapper v1.7.5 |
| Bootstrap threshold | 0.8 |
| n cells | 2187 (filtered to 2114) |
| Run record | [`kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_dlgnin_mmc_wmbv1/manifest.yaml`](../../kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_dlgnin_mmc_wmbv1/manifest.yaml) |
| Script (external) | ../at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1/README.md (86bfcc0, branch base; run 2026-11-17) |
| Code reference | [https://github.com/AllenInstitute/cell_type_mapper](https://github.com/AllenInstitute/cell_type_mapper) |
| F1 matrix | [`f1_matrix.csv`](../../kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_dlgnin_mmc_wmbv1/f1_matrix.csv) |
| Query normalisation | raw (counts) |
| Caveats | The pooled label is a derived scheme declared as the source correspondence of this node; per-subtype numbers are in the published-label run. 452 of 452 cells map to the 213 SCsg Gabrr2 Gaba subclass and 443 to the 0872 supertype; WMB places this subclass mainly in superior colliculus, and the target also holds SC superficial-grey GABAergic neurons, so the result supports the dLGN interneuron as a subset of this subclass and supertype, not equivalence. Cells spread across several child clusters (best cluster F1 0.50). Source is read-count SMART-seq data against a UMI-based reference, without gene-length correction; the cells are not in the WMBv1 training set. |

**Anti-hallucination.** All citations, atlas accessions, ontology CURIEs, and verbatim literature quotes in this report are validated against the evidencell knowledge base at write time. Authored-prose evidence narratives are validated against their source `evidence_items[*].explanation` fields. The pre-write hook rejects any unresolvable identifier or unattributed blockquote. Specific mapping limitations and caveats are documented per-candidate in the Discussion section.

*Generated by evidencell `b939968` at 2026-12-01T11:12:55+00:00 from [kb/graphs/thalamus/dlgn_gabaergic_interneuron.yaml](kb/graphs/thalamus/dlgn_gabaergic_interneuron.yaml).*

**Evidence base table**

| Edge ID | Evidence types | Supports | Source |
| --- | --- | --- | --- |
| Supertype 0872 edge | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; SUPPORT | atlas-internal, [2] |
| Clusters 3798, 3799, 3797, 3801, 3800 edges | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL | atlas-internal, [2] |
| Supertypes 0840, 0838, 0837, 0836 edges | ATLAS_METADATA; ANNOTATION_TRANSFER | PARTIAL; PARTIAL (class level only) | atlas-internal, [2] |

</details>

---

## Discussion

**Primary mapping:** Dorsal lateral geniculate nucleus (dLGN) local GABAergic interneuron → 0872 SCsg Gabrr2 Gaba_1 [CS20230722_SUPT_0872] at MODERATE confidence. Key support: annotation transfer from the published mouse dLGN GABAergic clusters and concordant defining-marker expression. Key caveats: the cells distribute across child clusters, and WMBv1 places the supertype mainly in the superior colliculus rather than the dorsal lateral geniculate nucleus.

The Cell Ontology has no specific term for this population; GABAergic interneuron [[CL:0011005](https://www.ebi.ac.uk/ols4/ontologies/cl/classes?obo_id=CL:0011005)] is the closest ancestor. No thalamus- or dLGN-specific interneuron term was found in CL (searches for dLGN interneuron, thalamic interneuron, local circuit neuron thalamus and geniculate returned only the generic parent); this is a potential CL new-term contribution.

The mapping fits the developmental picture: dLGN-INs derive from tectal Sox14/Otx2 precursors [5], and the nearest WMBv1 population is a tectal (superior colliculus) GABAergic subclass whose clusters include thalamic cells. It also means the right reading is "dLGN interneuron is a thalamic component of a broader tectal-derived GABAergic type", not an exact correspondence. The ventral lateral geniculate supertypes, which are thalamic by location, lack the Sox14 and Otx2 profile and received only class-level transfer.

### 7. Proposed experiments and follow-ups

- **Per-subtype annotation transfer.** Score the Chrna1, Chrna2 and Chrna3 clusters of GEO:GSE182211 separately against WMBv1 (CCN20230722), reusing the existing MapMyCells output. Target: any subtype reaching cluster-level F1 >= 0.75. Expected output: AnnotationTransferEvidence attached to the cluster edges. Resolves: whether the three published subtypes resolve to distinct child clusters of 0872 (open questions 1 and 3).
- **Independent dataset transfer.** Annotation transfer is complete for one dataset only (Bakken et al. 2021, GEO:GSE182211, MapMyCells to WMBv1). A second mouse dLGN interneuron dataset, ideally with Gad1-reporter or Sox14 lineage targeting, would give an independent anchor. Target: F1 >= 0.75 at supertype level. Expected output: AnnotationTransferEvidence. Resolves: single-dataset caveat (question 2).
- **Spatial localisation of 0872 children.** Compare the LGd-resident fraction of each 0872 child cluster in the MERFISH registration, and its lineage-marker (Sox14, Otx2) profile. Resolves: location concern (question 3).
- **Targeted literature search for Hcn3.** Look for Hcn3 transcript or protein evidence in morphology-confirmed dLGN interneurons. Resolves: low atlas Hcn3 (question 4).

### 8. Open questions

1. Do the three published dLGN-IN subtypes (Chrna1, Chrna2, Chrna3) correspond to distinct child clusters of 0872, or do they co-occupy the same clusters? (raised on all 0872 child-cluster edges)
2. Does an independent dLGN interneuron dataset reproduce the transfer to the 213 SCsg Gabrr2 Gaba subclass and 0872 supertype?
3. Which 0872 child clusters are LGd-resident, and does the dLGN interneuron correspond to that subset only?
4. Why is Hcn3 low in the atlas for a classical defining marker; is it limited to the small-cell subclass described by Leist et al. [9]?
5. Curator decision: whether the ventral lateral geniculate supertypes (0836, 0837, 0838, 0840) warrant any follow-up or can be dropped from the graph.

---

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | https://doi.org/10.1101/2023.05.01.538832 | — | soma location |
| [2] | Bakken et al. 2021 | [34473054](https://pubmed.ncbi.nlm.nih.gov/34473054/) | soma location; annotation-transfer source dataset |
| [3] | Seabrook et al. 2013 | [24359973](https://pubmed.ncbi.nlm.nih.gov/24359973/) | soma location; Gad1 marker |
| [4] | Evangelio et al. 2018 | [29706872](https://pubmed.ncbi.nlm.nih.gov/29706872/) | soma location; abundance |
| [5] | Jager et al. 2016 | [27929058](https://pubmed.ncbi.nlm.nih.gov/27929058/) | soma location; Sox14 and Otx2; origin |
| [6] | Charalambakis et al. 2019 | [30842249](https://pubmed.ncbi.nlm.nih.gov/30842249/) | Gad1 marker |
| [7] | Pressler & Regehr 2013 | [23392677](https://pubmed.ncbi.nlm.nih.gov/23392677/) | Grm5 marker |
| [8] | Govindaiah & Cox 2006 | [17192427](https://pubmed.ncbi.nlm.nih.gov/17192427/) | Grm5 marker |
| [9] | Leist et al. 2016 | [27121468](https://pubmed.ncbi.nlm.nih.gov/27121468/) | Hcn3 marker; heterogeneity |

<!-- verdict-block-start: edge_dlgn_gabaergic_interneuron_to_CS20230722_SUPT_0872 -->
```yaml
verdict:
  confidence: MODERATE
  confidence_score: 0.65
  relationship: skos:broadMatch
  mapping_cardinality: "1:n"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:STRONGEST] Annotation transfer of the dLGN GABA (Chrna1-3) source group
    (at_run_20261117_bakken2021_lgn_dlgnin_mmc_wmbv1) lands on CS20230722_SUPT_0872
    with F1=1.00 and on its parent subclass with F1=1.00, and 5 of 5 markers CONSISTENT
    in atlas expression. The supertype is broader than the classical type (it also
    holds superior colliculus superficial-grey neurons) and region_fraction_100um: 0.132
    shows only boundary-level overlap with the dorsal lateral geniculate nucleus, so
    the supportable call is a broader match.
  reconciliation_note: >
    Paired with the best child-cluster edge: the same annotation transfer distributes
    cells across child clusters (best child-cluster F1 is well below the supertype F1), so the supertype is the
    resolution at which the mapping is clean.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Source cells spread across several child clusters; best child-cluster F1 is well below the supertype F1=1.00.
    - caveat_type: DISCORDANT_ANATOMY
      description: region_fraction_100um 0.132 and strict region_fraction 0.108; the supertype is mainly superior colliculus rather than the dorsal lateral geniculate nucleus.
    - caveat_type: SINGLE_DATASET
      description: Annotation transfer rests on a single source dataset with a derived pooled label.
    - caveat_type: TAXONOMY_LEVEL_MISMATCH
      description: Best mapping is at supertype level rather than cluster.
  proposed_experiments:
    - Score the Chrna1, Chrna2 and Chrna3 source clusters separately against the taxonomy to test whether subtypes resolve to distinct child clusters.
    - Repeat annotation transfer with an independent dLGN interneuron dataset; target F1 >= 0.75 at supertype level.
  unresolved_questions:
    - Do the three published dLGN interneuron subtypes correspond to distinct child clusters of the 0872 supertype?
    - Why is Hcn3 low in the atlas for a classical defining marker of this type?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_gabaergic_interneuron_to_CS20230722_CLUS_3798 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.4
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] Best child cluster of CS20230722_SUPT_0872 in annotation transfer
    (at_run_20261117_bakken2021_lgn_dlgnin_mmc_wmbv1; F1=0.50, Purity 1.00, Coverage
    0.34), with 5 of 5 markers CONSISTENT in atlas expression and the strongest thalamic
    signal among the supertype's children (region_fraction_100um: 0.282). Only about a
    third of source cells land here, so the cluster is a part of the classical type.
  reconciliation_note: >
    Paired with the parent supertype edge (CS20230722_SUPT_0872, broadMatch): the
    classical type spreads over several child clusters of that supertype, of which
    this cluster is the leading one by a slim margin.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Only 0.34 of source cells land on this cluster; the three published subtypes are pooled in the source group.
    - caveat_type: SINGLE_DATASET
      description: Single source dataset.
  proposed_experiments:
    - Per-subtype annotation transfer (Chrna1, Chrna2, Chrna3) to test whether subtypes resolve to distinct child clusters; target cluster-level F1 >= 0.75.
  unresolved_questions:
    - Do the three published dLGN interneuron subtypes correspond to distinct child clusters of the 0872 supertype?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_gabaergic_interneuron_to_CS20230722_CLUS_3797 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.35
  relationship: skos:narrowMatch
  mapping_cardinality: "n:1"
  mapping_justification: semapv:ManualMappingCuration
  rationale: >
    [tier:NEXT] Second-ranked child cluster of CS20230722_SUPT_0872 in annotation
    transfer (at_run_20261117_bakken2021_lgn_dlgnin_mmc_wmbv1; F1=0.48, Purity 1.00,
    Coverage 0.31) with 5 of 5 markers CONSISTENT, but located mainly in the superior
    colliculus (region_fraction_100um: 0.138).
  reconciliation_note: >
    Near-tied with the leading child cluster of the same supertype; the classical
    type spreads over several clusters of CS20230722_SUPT_0872.
  caveats:
    - caveat_type: DISTRIBUTED_ACROSS_CLUSTERS
      description: Only 0.31 of source cells land on this cluster.
    - caveat_type: DISCORDANT_ANATOMY
      description: region_fraction_100um 0.138 with a mainly collicular location; boundary-level overlap with the dorsal lateral geniculate nucleus.
  proposed_experiments:
    - Per-subtype annotation transfer (Chrna1, Chrna2, Chrna3) to test whether subtypes resolve to distinct child clusters; target cluster-level F1 >= 0.75.
  unresolved_questions:
    - Which child clusters of the 0872 supertype are LGd-resident?
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_gabaergic_interneuron_to_CS20230722_CLUS_3799 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.2
  rationale: >
    [tier:CUT] Minor share of source cells (F1=0.29, Coverage 0.17) on this child cluster of CS20230722_SUPT_0872, with markers concordant but no distinguishing support.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_gabaergic_interneuron_to_CS20230722_CLUS_3801 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Almost no source cells land on this child cluster (F1=0.06, Coverage 0.03).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_gabaergic_interneuron_to_CS20230722_CLUS_3800 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Almost no source cells land on this child cluster (F1=0.03, Coverage 0.01) and location is discordant (region_fraction_100um: 0.022).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_gabaergic_interneuron_to_CS20230722_SUPT_0840 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Ventral lateral geniculate identity with transfer only at class level (F1=0.86 at class); Sox14 near absent and location discordant (region_fraction_100um: 0.095).
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_gabaergic_interneuron_to_CS20230722_SUPT_0838 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Ventral lateral geniculate identity with transfer only at class level (F1=0.86 at class); Otx2 low relative to the tectal-like candidates.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_gabaergic_interneuron_to_CS20230722_SUPT_0837 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.15
  rationale: >
    [tier:CUT] Ventral lateral geniculate identity with transfer only at class level (F1=0.86 at class); Gad1 alignment only approximate.
```
<!-- verdict-block-end -->

<!-- verdict-block-start: edge_dlgn_gabaergic_interneuron_to_CS20230722_SUPT_0836 -->
```yaml
verdict:
  confidence: LOW
  confidence_score: 0.1
  rationale: >
    [tier:CUT] Ventral lateral geniculate identity with transfer only at class level (F1=0.86 at class); Otx2 near absent.
```
<!-- verdict-block-end -->
