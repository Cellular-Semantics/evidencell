# PVT survey, evidence extraction and ASTA quote recheck (2026-12-04)

Nodes: `pvt_glutamatergic_neuron`, `apvt_glutamatergic_neuron`, `ppvt_glutamatergic_neuron`,
`apvt_crh_neuron`, `apvt_gck_neuron`. Model run: `../survey_20261201_po/`.

## Files

| File | What |
|---|---|
| `corpus_ids.json`, `paper_catalogue.json` | PVT_Glut report corpus (31) + 2 papers the nodes cite |
| `all_summaries.json`, `gap_papers.json`, `synonyms_candidates.json`, `run_*.json` | survey (`workflows/survey.md`, 6 queries x limit 50) |
| `extraction_manifest_{node}.json` | evidence extraction per node (`workflows/evidence-extraction.md`) |
| `quote_check.json` | per quote: steps 1-4, calls, verdict, action (the record) |
| `quote_recheck_log.json` | per quote: verdict / action / new key / which nodes cited it on main (PO format) |
| `raw/` | every Asta response (`calls.jsonl` logs each call), Europe PMC / bioRxiv downloads |
| `offline/` | report text (`pdftotext -layout`), anachronism check output, Gao VOR / preprint text and grades |
| `scripts/` | `asta_call.py` (client), `qc_lib.py` (grading), `step1_attributed.py`, `report_blocks.py`, `step34_report_and_source.py`, `step5_record_and_apply.py` |

## Scope

66 quotes: every quote the 5 nodes cited on main (36) plus every quote added by
`20261114_thalamus_pvt_report_ingest` (56); 9 of the cited ones come from
`20261111_thalamus_report_ingest` (THA-M-T1-R1.pdf).

## Method

1. **Attributed paper.** `snippet_search` restricted to the quote's corpus ID (quote text, then
   each unfound sentence). Graded per sentence (#315: whole-quote ratios mislead). Citations
   are stripped before comparing, because ASTA rewrites them; PDF line-break hyphenation
   ("sign- trackers") is normalised.
2. **Offline flags.** `quote_provenance_20261203/clasca/anachronism_check.py`: no quote in scope flagged.
3. **Back to the report.** All 65 report-derived quotes are verbatim in their PDF's Evidence
   blocks, under the heading of the attributed paper: no ingest mis-extractions.
4. **True source** (NOT_FOUND only): open search on the exact text, search over the report's
   other papers, and (Gao quotes) the papers the quote cites (Phillips 2019, Gao 2020).

## Results

| action | n |
|---|---|
| verified (VERBATIM) | 52 |
| re-keyed (prose verbatim, ASTA rewrote the citations) | 4 |
| retracted: ASTA misattribution, source not found | 9 (8 Gao 2023 + Clascá `c1b76e2f`) |
| unchanged (`251021326_67fb2422`, already VERIFIED vs Europe PMC VOR; not returned by the snippet index) | 1 |

- **Gao 2023 preprint excluded as origin.** The bioRxiv v1 JATS (10.1101/2022.07.19.500649)
  was downloaded this time; none of the 8 retracted Gao quotes is in it either (best sentence
  coverage 0.27-0.63; `offline/gao_biorxiv_grade.json`). They also contradict the VOR.
- **Step 4 yield:** 0 sources found for 9 quotes, 29 calls (26 snippet searches + 3 title look-ups).
- **Version caveat:** `264359607_8626b44b` / `_d839d41e` verify against Asta's text for Shima et
  al., which is the bioRxiv wording; #264 found them absent from the Cell Reports abstract.
- Asta calls: 137 in all, 0 failures (`raw/calls.jsonl`).
