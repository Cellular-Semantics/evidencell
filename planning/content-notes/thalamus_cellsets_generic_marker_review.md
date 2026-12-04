# Thalamus markers to revisit after the cell-set analysis (2026-12-04)

Source: `research/thalamus/cellsets_generic_20261204/` (review.md, LOG.md).
Branch `content/thalamus-cell-sets-generic`. Nothing below has been changed in
the KB: DE never adds a marker, and changing one needs literature and curator
review. Each item names the data, the marker's type, and what would settle it.

Tags: `#thalamus` `#markers` `#curation-review`

## Weak or graded, not wrong

- **`dlgn_core_relay_neuron` Pvalb (TRANSCRIPT, Bakken 2021)** and
  **`dlgn_shell_relay_neuron` Calb1, Necab1 (TRANSCRIPT, Bakken 2021).**
  In Bakken's own cells, batch × driver held fixed (de_run_20261204_bakken2021_lgn_sets):
  Pvalb detected in 95% of core and 82% of shell LGd cells (CPM 53 vs 24);
  Calb1 in 88% vs 97%; Necab1 in 42% vs 89%. All three are graded; Necab1
  is the sharpest. Scnn1a (core, 51% vs 15%) and Trhde (shell) separate as
  well as Pvalb/Calb1. The source and the data are the same paper, so this
  is a reproduction, not independent support. Suggest: keep, and say in the
  marker notes that these are gradient (enrichment) markers, not on/off;
  consider Necab1 as the lead shell marker and Scnn1a for core, both quoted
  in the paper (RNAscope).
- **`anterior_thalamic_nucleus_excitatory_neuron` Sox2 (TRANSCRIPT,
  embryonic scRNA-seq).** In adult Kapustina cells, Sox2 is detected in 15%
  of derived-AD and ~50% of AV/AM cells (de_run_20261204_kapustina2024_atn_nuclei).
  The source is developmental lineage data. Suggest: check whether an adult
  source supports Sox2 as an ATN marker; otherwise mark it as a lineage
  (developmental) marker in notes.

## Not measured, so no conclusion

- **`anterodorsal_thalamic_nucleus_excitatory_neuron` Htr2a (TRANSCRIPT,
  MERFISH).** Detected in ≤3% of cells of every Kapustina label, but WMB
  cluster 2614 (AD) has mean 3.4. Kapustina's plate data are shallow
  (~3.9k reads/cell); treat as not measured. No change.
- **`anterodorsal_thalamic_nucleus_excitatory_neuron` C1ql2.** It is one of
  the genes the derived AD label was made from; its expression on that label
  is circular and is not evidence either way.

## Scope of an umbrella marker

- **`lgv_igl_gabaergic_neuron` Sox14 (TRANSGENE_REPORTER, Sox14Gfp/Cre).**
  Transcript: GABA4 95%, GABA6 82%, GABA3 2%, GABA5 6% (Bakken). The node
  declares GABA3–6 as its SUBSET source, and Bakken 2021 says GABA2–6 belong
  to the Sox14-negative, Dlx/Nkx2-2 branch (quote 237389962_810ea1b2) while
  "some types" in LGv/IGL express Sox14. A reporter marker's absence is not a
  contradiction, but the umbrella now covers Sox14-transcript-negative LGv
  types (GABA3, GABA5) and, by the paper, forebrain-lineage ones. Suggest a
  curator decision: either the umbrella is "LGv/IGL GABAergic" without Sox14
  as a defining marker, or Sox14 stays and GABA3/GABA5 are attached to
  `vlgn_gabaergic_neuron` only. Literature needed: a source on the lineage
  of LGv GABAergic subtypes (e.g. Sox14 vs Dlx5 fate mapping in LGv).
- **`lgv_igl_sox14_gabaergic_neuron` Sox14 (TRANSGENE_REPORTER).** GABA4 and
  GABA6 are the Sox14-transcript-high LGv/IGL clusters. A CANDIDATE
  at_source_sets entry is proposed in review.md; it needs no marker change.

## Concordant (no action; recorded for the reports)

- **`igl_npy_geniculohypothalamic_neuron` Npy (PROTEIN, NOT_STATED; rat)** and
  **`igl_enkephalinergic_geniculogeniculate_neuron` Penk (NOT_STATED,
  TRANSCRIPT), negative Npy (PROTEIN; rat).** In mouse GABA6 (IGL), Npy-high
  and Penk-high cells are nearly disjoint (16 and 47 of 82 cells, 3 both).
  The rat protein markers and the mouse transcripts agree.
