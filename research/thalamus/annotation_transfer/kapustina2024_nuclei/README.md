# Kapustina 2024 ATN per-nucleus labels: source checks

Supports `kb/annotation_transfer_runs/at_run_20261202_kapustina2024_atn_nuclei_mmc_wmbv1/`.
Paper: Kapustina et al. 2024, *Cell Rep* 43:113842, PMID:38427564, doi:10.1016/j.celrep.2024.113842.

## Primary text

- **Source.** The version-of-record PDF, open access under CC BY-NC-ND 4.0
  (stated on p. 1; Crossref records the same licence). It is kept locally,
  and gitignored, at
  `inputs/papers/open_access/kapustina2024_celrep/1-s2.0-S2211124724001700-main.pdf`.
- **Not reachable automatically.**
  - The paper is not in PMC or Europe PMC full text.
  - There is no preprint.
  - cell.com, ScienceDirect and bioRxiv return 403 to automated fetches.
- **Quote check.** `verify_quotes.py` confirms each candidate quote is an
  exact substring of the whitespace-normalised `pdftotext` output.
  - All 12 candidates in `candidate_quotes.json` pass
    (`quote_verification.tsv`).
  - The 9 that the KB cites were added to `references/thalamus/` via
    `write_quote_to_refs`, with source_method `TARGETED_FULLTEXT_RETRIEVAL`.
    The keys are in `quote_keys.json`.

## Where per-cell labels were looked for

| Source | Result |
|---|---|
| GEO:GSE227627 | counts + well metadata, no cluster column |
| figshare doi:10.6084/m9.figshare.25091150 (CC BY 4.0) | R scripts only. `doSeurat.r` loads an undeposited `clusterRes04.rds`. `scVisiumMerge.r` names the scRNA-seq Seurat clusters `AV_sc, AM_sc, OT_sc, AD_sc` |
| scrnaseq.janelia.org/atn | cluster means only (c0 = AV, c1 = AM, c2 = AD), no per-cell export |

## Authors' cluster means vs derived labels

`portal_cluster_means_2026-12-02.tsv` holds the authors' portal means for 45
genes: the published and held-out markers plus the KB node markers.
`portal_vs_derived.tsv` compares them with the derived labels' mean
log1p(CPM).

- The top cluster agrees for 43/45 genes, with median across-cluster r = 1.00.
- The two disagreements are Ccdc151 (barely detected) and Khdrbs2.

This independently checks that the derived AD / AV / AM labels reproduce the
authors' clusters. It is not used in deriving them.

## Existing ATN-child marker quotes vs Kapustina 2024

Every existing child marker cites an ASTA-report quote (status `pending`):

- 279797062_7b604467, Hintiryan 2025, for Pvalb, C1ql2, Bdnf, Rspo2 and Tnnt1.
- 281327532_26dbfa46, Ekins 2025, for Htr2a.

Hintiryan's full text (PMC12216302) could not be retrieved this session:
Europe PMC returned HTTP 500. So 7b604467 itself remains unverified.

| Node | Marker | Kapustina primary text | Authors' portal data | Action |
|---|---|---|---|---|
| AV | C1ql2 | **Contradicts.** It is the AD cluster-1 marker, confined to AD by mFISH, with sharp reciprocal boundaries | AD 3.50 vs AV 0.18 | **Removed** from AV |
| AV | Bdnf | not mentioned | AD-highest (AD 1.35, AV 0.45) | none; flagged for review |
| AD | Pvalb | not mentioned | AD-highest | none |
| AD | Htr2a | not mentioned | barely detected | none |
| AM | Rspo2 | not mentioned | not in portal; undetected in GEO counts | none; flagged |
| AM | Tnnt1 | not mentioned | AM-highest | none |

Also noted: the Discussion calls Foxp2 AV-selective, but in the authors' own
portal data Foxp2 is highest in AM.
