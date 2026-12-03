# Reference resolution report: 20261129_thalamus_po_report_ingest

- Total references (author_keys): 36; corpus IDs in pdf_corpus_ids.json: 36
- Resolved: 36/36. HIGH: 36, MODERATE: 0, UNRESOLVED: 0
- Matching: by normalised title (34 exact), fuzzy title for 2 (Martinez-Garcia 2020 "driving" vs "drive"; Park 2018 title casing; both ratio >0.94 and same first author/year). Groh et al. 2013 appears as 2014 in Europe PMC (print year); the S2/report year 2013 is kept.
- Quotes: 149 passed to write_quote_to_refs; 62 distinct quote keys. 62 new to the store (none existed at HEAD), 87 deduplicated (identical text repeated within extracted_quotes.json, mostly Clasca et al., 2012). Papers 23594973 and 249575101 already existed in the store (paper identity unchanged); other 34 papers are new.
- Extra references (corpus IDs with no author_key): none.

## Method notes
- The Asta MCP was unavailable; `just fetch-reference CorpusId:NNN` (Semantic Scholar graph API, offline-first) was used. The keyless API was heavily rate limited (429), so unresolved IDs were retried with backoff until all 36 resolved.
- fetch-reference returns title/PMID/DOI/year only (no authors). Author lists were taken from Europe PMC (queried by the resolved PMID, or DOI for the one bioRxiv preprint), so names are in Europe PMC fullName form (e.g. "Trageser JC"), not expanded given names.
- Huth et al., 2026 (CorpusId 289677140) has no PMID; ref is the DOI URL (10.64898/2026.06.25.734453).
