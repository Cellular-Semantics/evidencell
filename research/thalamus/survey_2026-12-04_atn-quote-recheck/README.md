# ATN survey, evidence extraction and ASTA quote recheck (2026-12-04)

Nodes: `anterior_thalamic_nucleus_excitatory_neuron` (ATN parent), `anterodorsal_…` (AD),
`anteroventral_…` (AV), `anteromedial_…` (AM). Model run: `../survey_20261201_po/` (#280);
scripts copied from `../survey_2026-12-04_dlgn-quote-recheck/` and adapted.

Asta access: direct JSON-RPC (`scripts/asta.py`), one call at a time; every call in
`calls.jsonl` (107 calls, 0 failures), raw responses in `raw/`.

## Survey + extraction
- `scripts/survey_fetch.py`: 7 queries restricted to the 45 ATN_Glut report papers →
  `raw_snippets_q*.json`. Summaries (`all_summaries.json`, 66 entries / 40 papers) built by a
  sonnet subagent; 2 gap papers rescued from Europe PMC full text (`pmc_fulltext/`), 5 gaps remain.
- Evidence extraction: one opus subagent per node (`extraction_manifest_*.json`,
  `scripts/ee_write_quotes_*.py`). 46 PropertySources written (ATN 9, AD 14, AV 13, AM 10),
  31 distinct new quotes; `scripts/verify_extraction.py` checked each is an exact substring of
  its snippet / full text → VERIFIED.
- Synonym candidates (`synonyms_candidates.json`) are nucleus abbreviations (AD/AV/AM): not added.

## Quote check (`quote_check.json`, one record per quote with every step)
Scope (`inventory.json`, `scripts/qc_inventory.py`): all 81 quotes added by
`20261115_thalamus_atn_report_ingest` (ATN_Glut.pdf) + the 5 `20261111_thalamus_report_ingest`
(THA-M-T1-R1.pdf) quotes the 4 nodes cite.

| step | script | output |
|---|---|---|
| 1 attributed paper (restricted snippet_search, per-sentence grade) | `qc_step1.py`, `qc_lib.py` | `step1_results.json` |
| 2 offline flags | `quote_provenance_20261203/clasca/anachronism_check.py` | `offline/*.tsv` |
| 3 report PDF Evidence block | `qc_step3_pdf.py` (`pdf_text/`) | `step3_pdf.json` |
| 4 true source (open + restricted) | `qc_step4.py`, `run_step4.sh` | `step4_results.json` |
| re-key text | `qc_rekey.py` (+3 hand cuts, noted) / `ingest_fix_candidates.json` | `rekey_candidates.json` |
| apply | `qc_apply.py` | `quote_check.json`, `rekey_map.json` |

Results: 47 VERIFIED; 25 RE_KEYED (old key → PARTIAL, new key = exact indexed text, VERIFIED);
2 INGEST_FIXED (`\x00` for `∼` / `→`); 12 MISATTRIBUTED_SOURCE_NOT_FOUND (the 3 Clascá + 9
Hintiryan quotes already NOT_FOUND by #315; step 3 shows the report itself files them under
those papers; step 4 found no true source in 25 calls). 17 KB citations moved to new keys.
