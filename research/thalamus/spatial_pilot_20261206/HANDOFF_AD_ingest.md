# Hand-off: AD projection identity — ingest and evidence extraction

For a new Claude Code session started in `evidencell_wt/spatial-pilot-thalamus`
(branch `spatial-pilot-thalamus`), so that the pre-edit hook checks KB writes
against this branch.

The earlier session ran from `evidencell_main`. Its hook resolved references
and DE runs against `main`, which lacks this branch's additions, so ingest and
extraction need a session started here.

## Goal

Bring two papers into the KB through the standard path. Their findings tie
the projections of anterodorsal thalamic nucleus (AD) neurons to cell-level
identity. Then decide whether the AD node should split into two subtypes, with
calretinin as the distinguishing marker.

## Papers

| | Semantic Scholar corpus | DOI | Licence |
|---|---|---|---|
| Hijazi, Jiang, … Hasselmo, "Granularity of thalamic head direction cells" (bioRxiv 2025) | 282314049 | 10.1101/2025.09.08.674912 | CC BY-NC-ND (preprint) |
| Epi-Retro-Seq: "Brain-wide Correspondence Between Neuronal Epigenomics and Long-Distance Projections" (bioRxiv 2023; Nature 2023, 10.1038/s41586-023-06823-w, CC BY) | 258464391 | 10.1101/2023.05.01.538832 | CC BY |

258464391 is already a reference in the KB, as a source for the dLGN
interneuron node. Check `references/thalamus/` before ingesting it again.

## How (standard path only)

1. **Ingest each paper:** `just fetch-reference CorpusId:<id>`, then the
   reference store's validated ingest path. Don't write `references/**` by
   hand.
2. **Extract quotes:** run `workflows/evidence-extraction.md` for
   `anterodorsal_thalamic_nucleus_excitatory_neuron`, using the passages in
   `lit_ad_projection/` (raw responses in `raw/`; regenerate with
   `search.py`). Its subagent steps must be dispatched, not run inline. Write
   node content from the schema slices (`just schema-subset`). Quote keys must
   come out of the ingest, never be made up.
3. **Claims to look for**, verbatim from each paper's own text:
   - **282314049:**
     - calretinin (CR+) cells are medial in AD and CR− cells lateral (juxtacellular labelling with immunohistochemistry);
     - CR+ cells project preferentially to ventral retrohippocampal areas (presubiculum, parasubiculum), and CR− cells to dorsal RSC;
     - Kapustina et al. 2024 excluded Calb2-expressing cells from AD;
     - its consistency with Hintiryan 2025's AD.m and AD.l domains.
   - **258464391:**
     - TH→RSP neurons are enriched in AD cluster 47 (and AV clusters 13 and 26);
     - those clusters map to dorsal and ventral anterior thalamus by MERFISH.
4. **Decide on splitting AD.** Weigh the evidence below, then consider
   subtypes of AD (calretinin-positive medial vs calretinin-negative lateral),
   with Calb2 as a marker that names one gene (`docs/marker_gene_ids.md`).
   Discuss before restructuring nodes.

## Evidence already on this branch

- **DE run** `kb/de_runs/de_run_20261206_wmb_th_atn_clusters_2613_2614_2615_2616`:
  - Calb2 is #31 by logFC (3.1) for 2613 vs 2614;
  - for 2614, C1ql2 and Htr2a rank highly against AV and the rest of the thalamus, but not against 2613 (`de_ad_marker_ranks.txt`).
- **Atlas mean Calb2:** 4.85 in 2613, 0.68 in 2614.
- **Annotation transfer:** Kapustina's AD lands on 2614, F1 0.97 (`step5_at.tsv`).
- **Position:** 2613 is dorsomedial to 2614 within sections. It is more medial in 4/4 Yao section-sides and 2/3 ABCA-1; more dorsal in 7/7 (`ad_position/`).
- **AD node:** its axon targets are RSC, postsubiculum and ACC, from tracing of the nucleus as a whole. Its markers Htr2a and C1ql2 now carry DE citations (commit `ecfddbdf`).
- **Hypothesis:**
  - 2614 is calretinin-negative lateral AD, projecting to dorsal RSC;
  - 2613 is calretinin-positive medial AD, projecting to the presubiculum and parasubiculum.

## Not yet done

- **Kapustina 2024's reference list:** the API returns none, so get it from the paper itself.
- **Epi-Retro-Seq data:** snmC-seq with predicted expression. Find the accession in the published version's data-availability section. Then check whether AD cluster 47's predicted expression matches 2614 (low Calb2, plus the genes that separate 2614 from 2613).
- **Slide 1 of `thalamus_example_slides`:** update it once the sources are in the KB (build sources in `slides/thalamus_decks/`).
- **Issue #367, item 9:** this work.
