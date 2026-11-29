# Gao et al. 2023 PVT → WMBv1 (CCN20230722): annotation transfer

**Status: mapped and scored; awaiting the F1-matrix `[GATE]`.** No
`at_source_sets` declared and no nodes created yet.

Run records (one shared MapMyCells output):

- `kb/annotation_transfer_runs/at_run_20261126_gao2023_pvt_pooled_mmc_wmbv1` (pooled "PVT"; holds `mmc_results.csv`, scripts and the reproduction recipe)
- `kb/annotation_transfer_runs/at_run_20261126_gao2023_pvt_cluster_mmc_wmbv1` (PVT1–5)
- `kb/annotation_transfer_runs/at_run_20261126_gao2023_pvt_ap_mmc_wmbv1` (paper's AP grouping)

## This directory

- `scripts/`: `fetch_inputs.sh`, `build_gao2023_h5ad.py`,
  `derive_gao2023_labels.py`. These are the working copies; the vendored
  copies are in the pooled run record's `scripts/`.
- `derived/`: derivation outputs:
  - `derivation_report.md`;
  - `phase2_identity.tsv`: PVT vs neighbour naming;
  - `phase3_leiden_diagnostic.tsv`: unsupervised re-clustering, which does
    not recover PVT1–5;
  - `pvt_assignment.tsv`: per-nucleus z-scores and margin;
  - `validation_heldout.tsv` and `marker_check.tsv`: agreement with
    Supplementary file 1c.

  The label JSONs live in the run records.

## Why the labels are derived

GEO:GSE208707 deposits counts and the paper's phase-1 labels only
("Neurons (1)…(8)"). PVT1–5 and the phase-2 neuron clusters are not
deposited. Re-derivation uses only the paper's methods and its published
markers: the Results identity markers, the Figure 1-figure supplement 2 ISH,
and the Supplementary file 1c DEG tables. Labels were frozen before the
MapMyCells output was opened.

## Quote verification (important for the PVT nodes)

**Pass of 2026-11-29: every quote cited by the five existing PVT nodes.**
The nodes are `pvt_glutamatergic_neuron`, `apvt_glutamatergic_neuron`,
`ppvt_glutamatergic_neuron`, `apvt_crh_neuron` and `apvt_gck_neuron`;
together they cite 36 quotes. All were extracted from ASTA reports and
stored as `pending`. Each was checked against the cited paper in Europe PMC
(open-access full-text XML, otherwise the abstract), as follows:

- **Exact match:** the quote, lower-cased with everything but letters and
  digits removed, is a substring of the source treated the same way.
- **Partial match:** otherwise, the share of the quote's 8-word windows that
  appear in the source.
- **Paper identity:** every paper record's title matched the Europe PMC
  record for its PMID.

Script: `scripts/verify_pvt_quotes.py`. Per-quote results:
`derived/pvt_quote_verification.tsv`.

| Outcome | n | Keys |
|---|---|---|
| Verbatim → `verified` | 20 | see TSV |
| Formatting differences only → `verified` | 6 | 207218608_40dbc14a (hyphenation, from the author manuscript); 235466185_0d1595b7, 247109407_f5b6e106 and 3920351_308036ba (citation style); 284543245_c5367a6e (prose runs across a figure legend); 284543245_ca2bf035 (cut off mid-word) |
| Not in the source → left `pending` | 7 | Gao 251021326_815dcc71, _6e3c6191, _ecb498e7, _3d4954d5, _5ed06f40, _19d51130, _6820b736 |
| Version mismatch → left `pending` | 2 | Shima 264359607_8626b44b, _d839d41e |
| Cannot be checked → left `pending` | 1 | 23594973_c1b76e2f (Clascá 2012, EJN): no open-access full text; the passage is not in the abstract |

Two quotes that no node cites were also checked:

- Gao 251021326_867de772 and 251021326_36b93bd8 are verbatim and were set
  to `verified`. Including them, the pass sets 28 quotes to `verified`.
- Gao 251021326_17100715 is not in the source, like the 7 above.
- Shima 264359607_fa44530f has the same version mismatch as the two Shima
  quotes above.

**Gao 2023: 8 quotes not in the paper.** No 8-word window from any of
the eight occurs in the eLife version of record (PMC10014079), and they
contradict the paper's own data:

- Thy1, Cxcl14, Cbln2 and Tesc are not PVT DEGs in Supplementary file 1c.
  None is in the Methods RNAscope probe list (Esr1, Col12a1, Insrr,
  Hcrtr1, Drd2, Npffr1, Npsr1, Pde3a) or in the Figure 3 ISH, which adds
  Drd3.
- The quoted AP assignment ("PVT4, PVT2, and PVT5" anterior; PVT3 middle)
  is the opposite of the paper's: PVT1/PVT2 posterior, PVT3/PVT4 anterior,
  PVT5 pan-PVT.

The bioRxiv preprint (10.1101/2022.07.19.500649, v1 only) has no full text
in Europe PMC (PPR521315). bioRxiv's own site blocks scripted fetches, so a
preprint origin cannot be ruled out entirely. Even so, the eight quotes
contradict the data of the dataset that both versions share. An earlier
note here called 251021326_1e273142 and _867de772 paraphrases; that was an
artefact of citation formatting, as both are verbatim.

**Shima 2023.** The three stored Shima quotes are verbatim in the bioRxiv
preprint abstract (Europe PMC PPR453294, doi:10.1101/2022.02.13.480207).
They are not in the Cell Reports abstract indexed by PMID:37862168, which
is the citation the nodes carry. The AP-axis-as-largest-variance and
continuity points are the same in both versions, but the type count differs:
the preprint says **four** types, the published paper **five**.
264359607_d839d41e, cited on the aPVT and pPVT nodes, carries the preprint's
"four types". One fix is to re-cite the nodes to the verified
Cell Reports quote 264359607_bd93f8db.

The 8 Gao quotes feed the existing aPVT, pPVT and umbrella nodes (#253) and
the content note's PVT1–5 table. Corrections are proposed in the PR, not
made here.

Verified replacements (status `verified`, source EUROPEPMC_FULLTEXT):

| key | content |
|---|---|
| 251021326_6ecf0efa | ISH markers: Esr1 (PVT1), Col12a1 (PVT2), Npffr1 (PVT3), Hcrtr1 (PVT4), Drd3 (PVT5) |
| 251021326_d84aa264 | AP: PVT1/PVT2 pPVT; PVT3/PVT4 aPVT-biased, gradient into dorsal pPVT; PVT5 pan-PVT |
| 251021326_644f9bee | PVT4 antero-medial, PVT3 antero-lateral, PVT1 dorso-ventral pPVT, PVT2 ventral edge of pPVT |
| 251021326_1fef2fe7 | second marker set: Drd2 (PVT1), Pde3a (PVT2), Insrr (PVT3), Npsr1 (PVT4) |
| 251021326_a1d0eb44 | ≤ 30% single-cell overlap among subtype marker sets |
| 251021326_072fd9a0 | PVT structured by AP, DV and ML gradients |
| 251021326_9034ddfa | ThalamoSeq overlap: PVT1/PVT2 with PFC projectors; PVT4 auditory/visual; PVT3 prefrontal, PVT5 visual (small) |
| 251021326_a12d1cda | PL retrobead-labelled cells at the ventral edge, partially co-localised with Col12a1 |
| 251021326_f0709a5e | PVT identity markers Gck, C1ql3, Hcn1; 5,737 PVT nuclei |
| 251021326_5069b61b, _c224ece7, _9fc6bc05 | clustering phases 2 and 3 |
| 251021326_4907d87c | dissection: punches through the entire AP extent of PVT |
| 251021326_c48ad581 | 7,501 female nuclei added in revision (20,503 total) |
| 264359607_bd93f8db | Shima et al. 2023 (Cell Reports abstract): AP axis is a major variance; continuity among five types |

