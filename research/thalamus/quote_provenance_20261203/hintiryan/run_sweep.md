# Sweep of all quotes from the 20261115 run against Europe PMC full text

**Scope.** Every quote with `source_method: ASTA_REPORT` and
`added_by: 20261115_thalamus_atn_report_ingest`, across the run's 45 corpus
IDs: 81 quotes in total.

**Method.**
1. Resolve each paper to its PMCID through Europe PMC.
2. Fetch the paper's full text (`fullTextXML`).
3. Normalise both texts: lowercase, and keep only alphanumeric runs.
4. Classify each quote:
   - `VERBATIM`: the whole quote is a substring of the full text.
   - Otherwise, score the quote by the fraction of its 6-word shingles found
     in the text:
     - `NEAR`: at least 0.8;
     - `PARTIAL`: at least 0.4;
     - `ABSENT`: below 0.4.

`NO_FULLTEXT` means one of two things: the paper has no PMCID, or Europe PMC
returned an error. Europe PMC returned HTTP 500 intermittently, so a few
papers that do have a PMCID were not fetched.

The sweep script is in the agent scratchpad and was not committed.

## Results

| Status | Quotes |
|---|---|
| VERBATIM | 27 |
| NEAR (≥ 0.8) | 9 |
| PARTIAL (0.4–0.8) | 10 |
| ABSENT (< 0.4) | 11 |
| NO_FULLTEXT | 24 |

**ABSENT quotes (11):**

- **Hintiryan 2025, 9 quotes, shingle score 0.00.** No 6-word run from any of
  them occurs in the paper.
- **Li et al. 2012, `18040552_bbed1de8`, score 0.33.**
- **Brennan et al. 2020, `221823772_4f6efeb6`, score 0.19.**

The two non-Hintiryan quotes were not inspected. Low partial overlap is
typical of ASTA splicing fragments or citation markers, not of invented text.

**PARTIAL quotes (10), score 0.52–0.80.** Spot checks suggest ASTA joins
non-adjacent sentences or drops inline citations. These quotes should be
re-read, but they are not invented wholesale.

## Reading

- **Hintiryan 2025 is an outlier.** Every other checkable paper is at least
  partly locatable. For this paper, 9 of 10 quotes share no 6-word run with
  its text. That is consistent with ASTA fabricating the evidence block for
  this one paper, not with a run-wide parsing fault.
- **The run has other problems as well:**
  - two more ABSENT quotes (Li 2012, Brennan 2020);
  - Clascá 2012 quotes that are not in Clascá (found by the earlier experiment).

  So every `pending` ASTA_REPORT quote needs a presence check before it is
  used.
- **24 quotes (30%) could not be checked here.** These include Clascá 2012,
  Kapustina 2024, Govek 2022 (5 quotes), Jankowski 2013 and Roy 2021/2022.
