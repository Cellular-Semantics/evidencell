# Marker-assay upgrade scripts (#340)

Reusable inputs for the `marker-assay-upgrade` skill. Nothing here is
thalamus-specific: region, node list and gene list are arguments. Run every
script from the repo root with `uv run python …/scripts/<name>.py`.
`RUN_DIR` is the run's research directory, e.g.
`research/hypothalamus/marker_assay_<date>/`. Every network call is cached
under `RUN_DIR/raw/`, so re-running a script costs nothing.

| Script | Role | Network |
|---|---|---|
| `list_targets.py` | NOT_STATED `MarkerSource`s for a region / node subset, with quote text and the marker's other sources | none |
| `jats_methods.py` | Europe PMC: PMID/DOI → PMCID, `fullTextXML`, Methods paragraphs + reagent tables + reference list; reagent scan per gene; quote check; OA search | Europe PMC REST |
| `reagent_regex.py` | gene / protein / alias regexes and reagent cues → proposed `marker_type`; the two Asta reagent queries per marker | none |
| `section_filter.py` | Methods-section test for Asta snippets (`snippetKind` + `section`) and JATS headings; `refMentions` corpus IDs for citation hops | none |
| `asta_client.py` | Asta JSON-RPC (`snippet_search`, `get_paper`, `search_paper_by_title`), one call at a time, one retry; raw responses + `calls.jsonl` | Asta |
| `write_quote.py` | writes a quote through `write_quote_to_refs` and marks it VERIFIED **only** if it is verbatim in the cached JATS or in a saved Asta snippet | none |
| `yield_log.py` | the yield TSV (#338/#340 shared format): enforced vocabularies, idempotent `add()`, `summary()` for the PR body | none |

`_run1_quotes.py` and `_run1_yield.py` are this run's records (the quotes
written and the yield rows), not part of the reusable set.

## Inputs

- `genes.yaml` in the run dir: `Symbol: [aliases]`. Put protein names
  (parvalbumin), old symbols (GAD67), abbreviations (PV, ENK) and reporter
  spellings (SOM-tdT). Short all-caps aliases (≤4 chars) match
  case-sensitively as whole words, so `PV` will not hit `upvoted`.
- Environment: `ASTA_API_KEY` (Asta).

## Workflow per NOT_STATED source

```bash
S=research/thalamus/marker_assay_2026-12-04/scripts; R=research/<region>/marker_assay_<date>
uv run python $S/list_targets.py <region> --nodes n1,n2 --out $R/targets.json

# 1. review → primary: the cited reference(s), from JATS when the review is OA
uv run python $S/jats_methods.py $R refs   <label> PMID:35687680 23,24
#    …or from an Asta snippet's refMentions (printed by asta_client snippet)

# 2. JATS Methods / reagent tables of the primary
uv run python $S/jats_methods.py $R scan   <label> PMID:32699410 $R/genes.yaml Sst,Pvalb
uv run python $S/jats_methods.py $R find   <label> PMID:32699410 "SOM|Sst"     # read whole paragraphs

# 3. no OA copy: two restricted Asta reagent-wording searches
uv run python $S/reagent_regex.py $R/genes.yaml Pvalb --queries "thalamic reticular nucleus"
uv run python $S/asta_client.py $R paper   <label> PMID:38701789               # corpus ID
uv run python $S/asta_client.py $R snippet <label> "PV-Cre mice … TRN" --paper-ids CorpusId:269504403

# 4. read, then write the quote (verbatim check is enforced)
uv run python $S/write_quote.py $R <region> <corpus_id> <PMID> --text "…" --section "…" \
    --against EUROPEPMC_FULLTEXT --added-by marker_assay_<date> --claims defining_markers --hint <node>
#    then add a MarkerSource (ref, method, scope, quote_key, marker_type) with the Edit tool

# 5. log
python -c "import sys; sys.path.insert(0,'$S'); from yield_log import add; add('$R/yield.tsv', node=…, …)"
uv run python $S/yield_log.py $R/yield.tsv
```

## Things the scripts do not decide

- **Population tie.** A reagent hit only proposes a `marker_type`. Read the
  passage: the assay must be applied to *that* cell population (the Sst probe
  in PMID:35687680 was used on PHb, not TRN). Methods often name a probe
  whose result is reported only in a supplementary figure; that does not
  count.
- **Assay wording.** `marker_type` is set from the quote's own words. A
  Results sentence about snRNA-seq clusters that never names the assay
  ("Calb1 expression was only found in PVT2edge …") is not enough on its own;
  take a contiguous span that does name it, or leave it.
- **Scope.** Record subset / gradient / species / age in `scope`; flag
  contradictions with the existing scope to the curator.

## Known behaviour

- Europe PMC `fullTextXML` returns HTTP 500 for PMC copies outside the OA
  subset (author manuscripts, old J Neurosci scans). `jats_methods` logs that
  as `no_oa`.
- Europe PMC PDF render and jneurosci.org PDFs return 403 to scripted
  requests; the artl PDF converter returned nothing. Old scanned papers in
  Asta have OCR-garbled Greek letters (δ → "6", α4 → "q"); do not write
  those as quotes.
- `section_filter.METHODS_RE` is deliberately broad; a Results / Discussion /
  Introduction top-level section blocks its subtree in JATS. For Asta, the
  `section` string is a single heading, so Results subsections named after a
  method ("… immunoreactive structures …") can still pass: read them.
- Asta `snippet_search` on a paper with no indexed body returns `data: []`
  (logged as `not_indexed` when nothing at all comes back).
