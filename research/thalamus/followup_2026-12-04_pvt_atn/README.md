# PVT + ATN follow-up (#338 / #340), 2026-12-04

Clone evidencell_6, branch `content/thalamus-pvt-atn-followup`.
Per-claim results are in `yield.tsv`. New quotes are listed in `quotes_written.json`.

## Layout

- `scripts/asta_call.py`: Asta JSON-RPC client, copied from the PVT recheck run. Every call is logged to `raw/calls.jsonl`.
- `scripts/epmc.py`: Europe PMC helpers (search, `fullTextXML`, paragraph walker). Requests are logged to `raw/epmc/requests.jsonl`.
- `scripts/write_quotes.py`: finds each quote verbatim in a JATS paragraph, writes it with `write_quote_to_refs`, then sets it VERIFIED against EUROPEPMC_FULLTEXT.
- `raw/asta/*.json`: raw snippet_search responses.
- `raw/epmc/*.xml`: JATS full texts.
- `raw/*_hits.txt`: grep extracts used for reading.
- `raw/kapustina2024_excerpts.txt`: the lines used from the Kapustina 2024 VOR PDF (pdftotext). The full text is not committed. The PDF was supplied by the user and is kept, gitignored, in clone evidencell_3 (`inputs/papers/open_access/`). It was read there and not modified.

## Cost

- **Asta:** 14 calls (1 `get_paper_batch` + 13 `snippet_search`), all successful.
- **Europe PMC:** 39 requests (3 returned HTTP 500 for full text).
- **Blocked:** one attempt to fetch the Kapustina 2024 publisher page, refused by the session's permission policy.
- `yield.tsv` gives per-claim counts. Many calls served several claims, so the column sums are larger than these totals.

## Outcomes

| Claim | Outcome | Source |
|---|---|---|
| Gal neuropeptide, umbrella | restored | Gao 2020 RNAscope (PMID:31932767); Curtis 2021 Allen ISH (PMID:33584216) |
| Gad1 negative, umbrella / aPVT / pPVT | restored | Curtis 2021, "Gad1, is not detectable in the PVT" (Allen ISH, assay stated in its methods) |
| Gad2 negative, umbrella / aPVT | contradicted, left removed | Curtis 2021: Gad2 present in the dorsolateral part of the most anterior PVT |
| Gad2 negative, pPVT | not found, left removed | – |
| aPVT → IL | restored, support WEAK | Gao 2020: Type II neurons predominate in aPVT and mainly target IL |
| aPVT → PL | contradicted, left removed | Gao 2023 VOR: PL connectivity "restricted to the ventral edge of the pPVT" |
| aPVT → orbital, gustatory | not found, left removed | – |
| pPVT → TeA, auditory | contradicted, left removed | Gao 2023 VOR: "the aPVT (but not the pPVT)" projects to auditory/visual areas incl. TeA |
| pPVT → perirhinal, entorhinal | not found, left removed | Vertes & Hoover 2008 abstract gives entorhinal for whole PVT only |
| Crh / apvt_crh_neuron (#340) | NOT_STATED → TRANSCRIPT | Curtis 2021, Allen ISH (mouse) |
| C1ql2 / AV | contradicted, left removed | Kapustina 2024, Roy 2022: C1ql2 is an AD marker |
| Rspo2, Tnnt1 / AM | not found, left removed | – |

## Access notes

- **Li & Kirouac 2008** (PMID:18022956) and **Vertes & Hoover 2008** (PMID:18311787): not in the Asta snippet index (0 snippets even with a paper restriction) and not OA. Only the Europe PMC abstracts were read.
- **Kapustina 2024:** Europe PMC has no full text, no preprint was found, and Asta indexes only the abstract. The STAR Protocols companion (PMC12528884) has no ATN content.
- **Gao 2023 eLife VOR** (PMC10014079): no Gad / GABA / Slc17a6 / galanin mention at all. The bioRxiv v1 used Gal as the PVT3 marker; the VOR uses Npffr1.
