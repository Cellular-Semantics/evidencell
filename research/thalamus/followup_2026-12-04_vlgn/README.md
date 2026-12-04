# vLGN / LGv follow-up (#338, #340), 2026-12-04

Scope: `vlgn_*` and `lgv_igl_*` nodes only (clone evidencell_2).

- **#338:** claims left with NO VERIFIED SOURCE after the vLGN quote recheck (#333).
- **#340:** NOT_STATED marker sources on these nodes.

The per-claim outcome is in `yield.tsv`, which uses the column set shared by all three follow-up jobs.

## Files

| Path | What |
|---|---|
| `yield.tsv` | one row per claim: route, Asta calls, Europe PMC requests, access state, outcome, new reference, marker_type |
| `calls.jsonl`, `raw/<tag>.json` | every Asta call (21: 18 `snippet_search`, 2 `search_paper_by_title`, 1 `get_paper`) with its raw response |
| `epmc_calls.jsonl`, `raw/epmc_<pmid>_{core.json,jats.xml}` | every Europe PMC request (31) |
| `new_quotes.json` | the 5 quotes written (all VERIFIED against the text they were read from) |
| `scripts/` | `asta.py` (from the recheck run), `q.py` (one search, compact print), `epmc.py` (fetch, section-aware JATS grep, search), `write_quotes.py` |

Not in `epmc_calls.jsonl`: one publisher PDF fetch for Delogu et al. 2012 (Asta `openAccessPdf`, cell.com). It returned HTTP 403.

## Method as run

1. **Brock 2022 full text** (PMC9761691) was grepped for every claim, with section paths. It supports none of them.
2. **Citations in the retracted quotes:**
   - Gata2 quote: Delogu 2012 is not indexed and its publisher PDF returns 403. Jager 2021 is OA. Seabrook 2017 and Borghuis 2014 were not reached.
   - Target quote: Morin & Blanchard and Seabrook cover the anatomical IGL/LGv, not Sox14+ cells.
3. **Searches on the assertion:** Asta open and restricted searches, plus Europe PMC JATS of the candidate papers (Jager 2016/2021, Sabbagh 2020, Stebbins 2026, Fratzl 2021, Salay 2021, Bakken 2021).
4. **#340:** a JATS Methods/Results read. Each Cre/GFP line was checked to be tied to the node's own population before setting TRANSGENE_REPORTER.

## Findings for the curator (not written to the KB)

- **Gata2 is not contradicted.** WMBv1 expression is high in the LGv clusters (cohort percentile 0.95–0.99). Jager 2016 (PMID:27929058) has Gata2 only in embryonic pTh-R progenitors. Gata2 could return with a literature source plus DE; atlas expression alone is not enough.
- **Salay 2021: "all labeled vLGN→Re neurons were in fact GABAergic (100% Vgat+ neurons)".** This bears on `lgv_igl_reuniens_projecting_neuron`. It would raise that node's WEAK nt_type, and it sits awkwardly with the CaMKIIα marker from Huang 2020.
- **`vlgni_gabaergic_neuron` Sox14 as a defining marker** now rests on a region-level statement only. Brock 2022 has prethalamic precursors generating "the bulk of the LGv".
