# Misattributed quotes: Clascá et al. 2012 (corpus 23594973), and a store-wide anachronism check

Date: 2026-12-03. Branch: `content/thalamus-marker-provenance`. Read-only investigation.
Nothing in `kb/` or `references/` was changed; fixes are proposed in `proposed_fixes.yaml`.
Feeds issue #266 (sentence-level verification of ASTA quotes at ingest).

Files here:

| File | What |
|---|---|
| `anachronism_check.py` | Deterministic, offline check over every `references/*/quotes/*.json` |
| `anachronistic_quotes.tsv` | Its main output: quotes that cite work published after the attributed paper |
| `other_attribution_flags.tsv` | Its second output: quotes that cite their own attributed paper, and one text filed under several different papers |
| `proposed_fixes.yaml` | Per-key action for all 12 `23594973_*` quotes, with the KB citations to change |

Run it from the worktree root:
`python research/thalamus/quote_provenance_20261203/clasca/anachronism_check.py --root .`

## 1. The 12 quotes filed under Clascá 2012

Clascá, Rubio-Garrido & Jabaudon 2012, "Unveiling the diversity of thalamocortical neuron subtypes", EJN, PMID:22606998.
The paper's full body text is in the Asta snippet index, so it can be checked. Snippet searches restricted to `CorpusId:23594973` return its real text. That text uses its own vocabulary: "C-type", "M-type" and "IL-type" neurons, "Calbindin 28K", "parvalbumin". None of the quotes below appears in it except the abstract.

| Key | Run | Verdict | Why | KB cites |
|---|---|---|---|---|
| bfa534f8 | 20261111 general | **genuine** | Matches the abstract word for word | – |
| ad4db142 | 20261115 ATN | not in paper (medium) | Not found by snippet search | – |
| **a7fbdba3** | 20261115 ATN | **misattributed (certain)** | Cites Jager 2016 and Phillips 2018 | **ATN Slc17a6 (its only source); ATN nt_type** |
| 50164a40 | 20261115 ATN | misattributed | Cites 2013 work (+1 year). It also contradicts the paper, which says "no marker or combination of markers has been shown to identify neurons destined to populate specific thalamic nuclei" | – |
| **c1b76e2f** | 20261114 PVT | **not in paper (high)** | The paper's calcium-binding-protein passage is indexed and different: no "matrix-like", no "PVALB and CALB", no PVT, no Frassoni | **PVT Calb1** (2 other sources remain) |
| 5352af27 | 20261129 PO | misattributed | Cites "Clasca et al., 2012", i.e. itself | – |
| bfbe248f | 20261129 PO | not in paper (medium) | Not found by snippet search; uses "Higher-order nuclei" framing the paper does not use | – |
| 9e2895dd | 20261129 PO | misattributed (certain) | Cites 2014–2017 work, and cites itself | – |
| e6723ea8 | 20261129 PO | misattributed (certain) | Cites Bassetti 2021 | – |
| 70813252 | 20261129 PO | misattributed | Cites itself | – |
| f24f2886 | 20261129 PO | misattributed (certain) | Cites Phillips 2019 and Nagalski 2020 | – |
| c3198976 | 20261129 PO | misattributed (certain) | Cites Bassetti 2021 | – |

Result: 11 of the 12 quotes are not from Clascá 2012. Only the abstract is genuine.

### Root cause: the error is in the ASTA reports; the ingest copied them faithfully

I traced `a7fbdba3` and `c1b76e2f` through the PDFs (`pdftotext -layout`):

- **ATN_Glut.pdf** (run `20261115_thalamus_atn_report_ingest`)
  - The report's prose (development section) paraphrases the passage: "Review of thalamic cell classes notes that neurons in the anterior and mediodorsal nuclei are vGluT2-positive excitatory thalamocortical neurons, despite sometimes expressing low levels of Gad1/Gad2-related markers …". It cites **(Clasca et al., 2012)**.
  - The report's **Evidence** block then lists the verbatim passage under the heading "(Clasca et al., 2012) Unveiling the diversity of thalamocortical neuron subtypes". The same block holds ad4db142 and 50164a40.
- **PVT_Glut.pdf** (run `20261114_thalamus_pvt_report_ingest`)
  - The prose reads "PVALB and CALB/CALB1 are weakly expressed overall in matrix-like thalamic nuclei such as PVT … (Clasca et al., 2012)".
  - The Evidence block lists the "Higher-order, matrix-like nuclei …" passage under the Clascá heading.
- **How the ingest resolved it.** `extracted_quotes.json` keys the quotes by the report's author_key "Clasca et al., 2012". `reference_list.json` holds that key with the correct title. Corpus 23594973 is the paper the PDF links to (`pdf_corpus_ids.json`). The ingest matched the two on year + first-author surname + title, rated HIGH, 45/45 and 31/31 resolved.
  - The resolution step was correct: the author_key does mean Clascá 2012.
  - What was wrong is ASTA's binding of the evidence text to that paper.
- The PO run (`20261129`, PO_excitatory.pdf, not in `inputs/deepsearch/`) shows the same pattern in `extracted_quotes.json`.

**Mechanism (inferred).** The passages read as text from later papers that cite Clascá 2012:

- 3 of the 7 PO quotes contain "(Clasca et al., 2012)" themselves.
- The others cite work from 2013–2021.

ASTA appears to file a snippet from a citing paper under the paper it cites. It then writes its synthesis prose from that misfiled text, so the report's prose carries the same wrong citation. The ingest validates neither.

`23594973_c1b76e2f` has no anachronism. Proving it misattributed needed the negative search against the indexed full text. An anachronism or self-citation check alone would have missed it.

### True sources: none found verbatim

| Searched with | Result |
|---|---|
| Asta snippet search, open and restricted to 12 candidate thalamus papers in the store (Huerga-Gómez 2023, Giudice 2024, Roy 2022, Govek 2022, Kapustina 2024, Gao 2023, Marcuse 2025, Huth 2026 …); 18 Asta calls in all | Nothing |
| Europe PMC full-text search on distinctive phrases | Nothing |
| Web search on verbatim sentences | Nothing |
| Semantic Scholar citation contexts of Clascá 2012 (189 citing papers) | Nothing |

- Casas-Torremocha et al. 2022 (Clascá lab, PMC9581568) fits the PO quotes' citation set. Its JATS full text is not available from Europe PMC, so it could not be checked.
- The sources are probably paywalled reviews from 2019–2022 of thalamic neuron types and development.
- **No REATTRIBUTE is proposed.**
  - `a7fbdba3` → **REPLACE** Slc17a6 on the ATN node with a primary source. The candidate is Herzog et al. 2001, ISH, "VGLUT2 transcript is strongly expressed in all thalamus nuclei (except the reticular nucleus)…". It is not yet in the store.
  - `c1b76e2f` → **RETRACT**. Calb1 on PVT already has Gao et al. 2023 (`251021326_67fb2422`) and a human snRNA-seq source.
  - The rest → RETRACT. None of them is cited from the KB.

Side finding: the remaining ATN nt_type source `279797062_9833fcee` ("all 13 projection-defined ATN cell types are glutamatergic", Hintiryan 2025) is suspect too. The Europe PMC JATS of PMC12216302 contains no "glutamatergic", "Slc17a6" or "Vglut2". This is consistent with #266's finding that 9 of the 10 Hintiryan quotes are not in that paper.

## 2. Store-wide check (`anachronism_check.py`)

**What it reads.** All 2141 quotes in `references/*/quotes/`, plus paper years from `references/*/papers/` (every paper has a year).

**How it flags.**

- In-text author-year citations are extracted with a regex: `Surname[ et al.| and Surname], YYYY[a-z][, YYYY…]`, and also `Surname et al. (YYYY)`.
- A quote is **anachronistic** if it cites a year later than the attributed paper's year:
  - **CERTAIN**: two or more years later.
  - **PROBABLE**: one year later. This could be an in-press citation or an online/print year mismatch.

### Anachronistic quotes: 27 of 2141 (24 CERTAIN, 3 PROBABLE)

All 27 are `ASTA_REPORT` quotes. There are 1691 ASTA_REPORT quotes in all, counting both spellings of source_method. Every other source_method has 0.

| added_by run | CERTAIN | PROBABLE | quotes in run |
|---|---|---|---|
| 20260427_hippocampus_glutamatergic_report_ingest_v2 | 17 | 2 | 81 |
| 20261129_thalamus_po_report_ingest | 4 | 0 | 62 |
| 20261115_thalamus_atn_report_ingest | 1 | 1 | 81 |
| 20261114_thalamus_report_ingest | 1 | 0 | 65 |
| asta_ingest_trilaminar_20260911 (hippocampus region) | 1 | 0 | 34 |

By region: hippocampus 18 + 2 of 500 quotes; thalamus 6 + 1 of 693 quotes. Other regions: 0.

KB citations: **8 of the 27 keys are cited from KB YAML.** That is 7 hippocampus keys plus `23594973_a7fbdba3`, which is cited twice.

### Secondary flags (same pass, `other_attribution_flags.tsv`)

- **SELF_CITATION: 84 quotes.** The quote cites its own attributed paper by first-author surname and year. A paper does not cite itself that way.
  - **Every one of the 81 quotes from `20260427_hippocampus_glutamatergic_report_ingest_v2` is flagged.**
    - That run ingested Playwright-extracted *report prose* (`source: playwright_extracted_text`) rather than the PDF's Evidence blocks.
    - Its "quotes" are therefore ASTA's own synthesis sentences, e.g. "… form discrete cell clusters (Naumann et al., 2015)". Each sentence is filed under the paper it cites.
    - This is a separate failure mode: report prose stored as a verbatim quote. The whole run's quote set should be treated as unverified. **25 of its keys are cited from 8 hippocampus KB files.**
  - The other 3 are the PO Clascá quotes.
- **MULTI_ATTRIBUTION: 17 keys (7 distinct texts), all from the same hippocampus run.** The identical text is filed under up to 5 different papers. Example: `*_9b25e78b` is filed under Varga 2010, Fuchs 2016, Ohara 2019, Ohara 2021 and Zutshi 2018. Duplicate S2 records of one paper (same title) are not counted.

Union of all three flags: **91 quotes, 26 of them cited from KB YAML**: 25 hippocampus keys plus ATN `a7fbdba3`.

### Limits of the check (why it cannot replace #266's sentence check)

- It sees only author-year citations. Numbered citations ("[46]", superscripts) and quotes with no citation pass unflagged.
- It flags 2 of the 3 Clascá keys that are cited from the KB: `a7fbdba3` by anachronism, `c1b76e2f` not at all. Across all 12 Clascá keys it flags 8 (anachronism or self-citation); `ad4db142`, `bfbe248f` and `c1b76e2f` need the full-text check.
- The Hintiryan 2025 case in #266 (a 2026 report quoting recent work) cannot be anachronistic by construction.
- It is a cheap, high-precision pre-filter. Every CERTAIN hit inspected here was a real misattribution: the 5 Clascá hits, Krosigk 1999 citing 2004 work, and the hippocampus samples. Not all 24 were inspected one by one.

## 3. Recommendations for #266

1. **Add the offline pre-checks to ingest, before any API call.** All three are deterministic, take milliseconds and need no network:
   - (a) anachronism, with CERTAIN hits blocking;
   - (b) self-citation of the attributed paper;
   - (c) one text filed under several corpus IDs with different titles.

   Hits go straight to NOT_FOUND / misattributed, with no snippet budget spent. They also work for papers with no indexed body text, the UNCHECKABLE case.
2. **Reject prose-as-quote at the source.** A run whose quotes are mostly SELF_CITATION, e.g. above 50%, is ingesting report prose, not evidence. Stop the run. The hippocampus v2 run (81/81) should be re-ingested from its PDF Evidence blocks, or its quotes re-verified. Start with the 25 KB-cited keys.
3. **Keep the sentence-level full-text check for the rest.** c1b76e2f (PVT Calb1) has no internal tell and was caught only by checking against Clascá's indexed full text. The PO run's own fuzzy verifier (`survey_20261201_po/asta_quote_verification.json`) rated 4 of these misattributed quotes "PARTIAL" (0.55–0.69) against unrelated Clascá paragraphs. Whole-quote fuzzy ratios in that range are not evidence of presence. Use the per-sentence threshold (≥ 0.85) proposed in #266.
4. **Back-fill order:** the 26 KB-cited flagged keys first, then all 1691 ASTA_REPORT quotes.
5. **The report's prose inherits the misattribution.** Any downstream use of ASTA synthesis text, e.g. as `notes`, should not carry its citations forward unverified.
