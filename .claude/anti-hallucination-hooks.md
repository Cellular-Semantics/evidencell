# Anti-hallucination hooks — implementation notes

*Current implementation. Updated as hooks are added or extended.*

This document is the reference for anyone modifying hook logic, validation sources, or
the `references.json` ingest path. Orchestrators should link to relevant sections when
giving correction-loop instructions to subagents.

---

## Architecture

```
Agent attempts Edit/Write
        │
        ▼
.claude/hooks/validate_mapping_hook.py   ← PreToolUse hook
        │
        ├─ KB YAML files (kb/**/*.yaml)
        │     → YAML parse validity
        │     → structural integrity (duplicate IDs, dangling edges, placeholder snippets)
        │     → quote_key existence in references.json
        │     → PMID/DOI existence in references.json
        │     → LinkML schema conformance (subprocess; skipped if schema absent)
        │
        ├─ Ingest run files (research/{region}/{run}/ingest_plan.yaml,
        │                    research/{region}/{run}/unplaced/*.yaml)  — #236
        │     → YAML parse validity
        │     → quote_keys existence in references/{region}/
        │     → LinkML conformance against schema/workflow_schema.yaml
        │       (IngestPlan / UnplacedFindings)
        │
        ├─ Report files (reports/{region}/*.md)
        │     → unannotated blockquote detection
        │     → quote_key existence in references.json
        │     → PMID existence in references.json
        │     → ontology CURIEs resolve via OAK (prefixes without data are reported)
        │     → atlas accession existence in sibling KB nodes (if discoverable)
        │
        └─ Verdict sidecars (reports/{region}/*_verdicts.yaml; #310)
              → structure (verdicts list, edge_id + verdict per entry, no duplicates)
              → enum values (confidence, relationship, cardinality, justification,
                caveat_type)
              → every edge_id is an edge in kb/graphs/{region}/
              → every PMID: and quote key mentioned anywhere is in the reference store
                (store absent → listed under "Checks NOT run", not blocked)
              Status: wired end-to-end; tests in tests/test_hook_integration.py
              (test_verdict_sidecar_*). The rationale's claims against edge data
              remain rationale-writeback's check (gen-report Step 4b).
        │
        ▼
Write proceeds if all checks pass; blocked with structured error if any fail.
```

Validation subagents in orchestrators (e.g. `gen-report.md` Step 4) provide a second
layer for LLM-synthesised content: they cross-check [n]/[A] labels, blockquotes, and
accessions against the facts file before the report is accepted.

---

## Validated content types

### Ontology terms (CL, UBERON, NCBITaxon, MBA, …)

**Storage format**
```yaml
name: "CA1 stratum oriens"
id: "UBERON:0014548"
name_in_source: "oriens layer of hippocampus CA1"   # verbatim from source document
```

**Check**
- `name` and `id` are consistent: OAK local DB lookup (`runoak info {id}`) confirms the
  label for `id` matches or is a synonym of `name`.
- `name_in_source` is a known label or synonym for `id` — catches substitution of a
  plausible-sounding name for a different concept.

**Verification source:** OAK semsql DB snapshots for CL and UBERON
(`~/.data/semsql/sqlite/`, managed by pystow), and the NCBITaxon slim
OBO at `conf/oak_dbs/taxslim.obo` (versioned upstream artefact; the
full NCBITaxon semsql DB is ~10 GB, the slim is ~9 MB and covers all
UniProt reference proteomes — sufficient for BICAN species).

**Status:** Implemented end-to-end as of the term-validation-bindings work.
The pre-edit hook calls `evidencell.validate.validate_terms`, which
subprocess-invokes `linkml-term-validator validate` against
`conf/oak_config.yaml`. The schema declares LinkML `bindings:` on every
OntologyTerm-ranged slot (`cl_term`, `cl_terms`, `parent_cl_term`,
`species`, `source_species`, `target_species`, `anatomical_location`,
`anatomical_region`, `projection_target`, `brain_region`) pointing at
dynamic enums (`CLClassTerm`, `NCBITaxonClassTerm`, `AnatomyTerm`)
whose `reachable_from` queries drive both range-check (term must descend
from the declared root) and label round-trip (data's `label` must match
OAK's canonical) — both checks are exercised by the BindingValidationPlugin
in progressive (lazy) mode, so no upfront enum expansion is needed.
Adapters route by the value's prefix (`CL` → CL semsql DB; `NCBITaxon` →
local `taxslim.obo`; `MBA` / `DHBA` / `HOMBA` → local file adapters under
`conf/oak_dbs/`). Fresh clones without resources are soft-skipped — the
hook prints `[term check skipped: OAK semsql DB missing for {names}; run
`just fetch-oak-dbs` to enable]` and lets the write through.
`EVIDENCELL_SKIP_TERM_CHECK=1` provides an explicit emergency bypass and
logs to stderr.

**Historical bug (pre-PR fix worth recording):** until the term-validation-bindings
PR, `_semsql_db_path` looked under `~/.data/semsql/sqlite/` while
modern oaklib caches under `~/.data/oaklib/`. The path mismatch meant
`oak_dbs_available()` always reported the CL and UBERON DBs as missing,
the soft-skip branch fired on every hook invocation, and term validation
never actually ran via the hook — even when the DBs were present. The
fix is at [src/evidencell/validate.py:440](../src/evidencell/validate.py#L440).
The integration tests in `tests/test_hook_integration.py` (the
`test_term_check_rejects_bad_curie` parametrised suite) now run the real
validator against a deliberately-hallucinated CURIE per ontology and
assert exit 2, locking the regression.

CI runs the same check via the `kb-validate` job in
`.github/workflows/ci.yml` with the OAK cache restored from `actions/cache@v4`
keyed on `conf/oak_config.yaml`, plus `just fetch-oak-dbs` for the file
adapters that aren't cached.

---

### Gene symbols and IDs

**Storage format** (#244)
```yaml
name_in_source: "CB"               # as the source writes it — never checked
symbol: "Calb1"                    # the gene's official symbol
ncbi_gene_id: "NCBIGene:12307"     # species-specific NCBI Gene CURIE
```

**Check** (`gene_identity.check_marker_gene_ids`, hook step 3c), for every
GeneDescriptor on a node (`nodes[*]`) in a `kb/graphs` file. Markers on edge
evidence (`edges[*].evidence[*]`) are **not checked**: a gene on an edge
should be checked for consistency with the two nodes it links (taxonomy DB
node and graph node), which — with cross-species mapping — is future work.
- `symbol` and `ncbi_gene_id` are both set or both absent;
- the ID exists in Translator NodeNormalization as an NCBI gene (an ID that
  NodeNorm answers with another NCBIGene ID — merged or replaced — is
  rejected naming the replacement);
- its taxon is the node's `species` (or the graph's), or a descendant of it
  (a human gene on a Primates node, a mouse gene on a Murinae node) — via
  the NCBITaxon slim;
- `symbol` equals the gene's official symbol (its NodeNormalization label)
  exactly. Catches a plausible ID for the wrong gene; the free-text
  `name_in_source` carries the source's wording and is not checked.

**Verification source:** Translator NodeNormalization + Name Resolver,
cached in `conf/gene_id_cache.json` (gitignored) and seeded offline from the
committed `kb/taxonomy/*/gene_ids.tsv.gz`. Only genes that were found are
cached; an ID NodeNorm doesn't know is looked up again on the next edit, so
a passing Translator gap never becomes a lasting block.

**Soft skip:** an uncached ID with Translator unreachable, a taxon
comparison without `conf/oak_dbs/taxslim.obo`, a marker on a node with no
species (and no graph species), or a gene NodeNorm gives no taxon, is
allowed and listed under "Checks NOT run". Bypass:
`EVIDENCELL_SKIP_GENE_CHECK=1`.

**Status:** Implemented end-to-end (#216; official-symbol rule #244). Tests:
`tests/test_gene_identity.py` (unit, offline cache),
`tests/test_hook_integration.py` (through the hook: seeded-cache blocks, a
stub NodeNorm that knows no IDs (blocked, not cached), a symbol without an
ID, offline soft skip, and live NodeNorm rejection of a
hallucinated ID and of a mouse gene on a Primates node, marked
`integration`).

---

### Antibody RRIDs

**Storage format** (#244), on a marker's evidence:
```yaml
sources:
  - marker_type: PROTEIN
    antibody:
      name_in_source: "anti-NeuN clone A60"   # as the source names it — not checked
      rrid: "RRID:AB_2298772"                 # optional
```

**Check** (`rrid.check_antibody_rrids`, hook step 3d): every `rrid` on a
`MarkerSource.antibody` — on node and edge-evidence markers — must resolve
in the Antibody Registry.

**Verification source:** SciCrunch resolver
(`https://scicrunch.org/resolver/{RRID}.json`); RRIDs it knows are cached in
`conf/rrid_cache.json` (gitignored), unknown ones are looked up again.

**Soft skip:** an uncached RRID with the resolver unreachable is allowed and
listed under "Checks NOT run". Bypass: `EVIDENCELL_SKIP_RRID_CHECK=1`.

**Status:** Implemented end-to-end (#244). Tests: `tests/test_rrid.py`
(unit), `tests/test_hook_integration.py` (through the hook: cached block,
bypass, offline soft skip, live pass/block against SciCrunch, marked
`integration`).

---

### Publication IDs (PMID, DOI, corpus_id)

**Storage format (references.json)**
```json
{
  "corpus_id": "201041756",
  "pmid": "31420995",
  "doi": "10.1111/ejn.14606",
  "authors": ["Winterer J", "…"],
  "year": 2019,
  "title": "Single-cell RNA-Seq characterization of anatomically identified OLM interneurons…",
  "journal": "Eur J Neurosci"
}
```

**Check**
- Stored metadata (author, year, title) is consistent with the PMID/DOI.
- A PMID that resolves to a different paper than the stored author/year is a hallucinated
  citation.

**Verification source:** Local `references.json` for cross-field consistency; Europe PMC
API for initial ingest validation.

**Status:** Metadata storage implemented. Hook consistency check — *not yet implemented*.
Initial ingest validation done manually or via `just add-ref` (planned).

---

### Verbatim quotes

**Storage format**
```yaml
# In KB YAML (marker source or edge evidence):
quote_key: 201041756_bd56f851

# In references.json:
{
  "corpus_id": "201041756",
  "quotes": {
    "201041756_bd56f851": {
      "text": "as well as expression of Chrna2, which has been used as a marker for hippocampal OLM interneurons",
      "section": "Results 3.3",
      "claims": ["chrna2_positive"]
    }
  }
}
```

The key format is `{corpus_id}_{hash8}` where `hash8` is the first 8 hex characters of
the SHA-256 of the normalised quote text. This makes keys content-addressed: a modified
quote produces a different key and fails the lookup.

**Check**
- `quote_key` exists in `references.json[corpus_id].quotes`.
- The referenced `text` field is present (non-empty).
- For report synthesis: `render.py` raises `KeyError` on a missing key, preventing the
  report from being written with a fabricated quote.

**Verification source:** Local `references.json` — sufficient because the provenance chain
is YAML → `references.json` → report with no LLM in the loop at render time.

**Status:** Implemented. Hook checks key existence before write; `render.py` raises on
missing key at render time.

---

### subtype_of parents

**Check** (`check_subtype_parents`, #183)
- Every `subtype_of[].parent` is a canonical (non-stub) node, either in the
  document being written or in another `kb/graphs` file (via the KB index).
- The parent is not an atlas node (atlas hierarchy lives in the taxonomy) and
  not the child itself.
- The on-disk copy of the file being written does not count; the new content
  replaces it. A NEW parent's file must therefore be written before its
  children's.

**Status:** Implemented in the hook and in the `qc-content` sweep.

### Identifier links in free text (`[name](ID)`)

**Check** (`check_identifier_links`)
- Applies to `MarkerSource.comparator` (the field list is
  `_LINKED_TEXT_FIELDS` in `validate.py`).
- Each `[name](ID)` must parse; text that looks like a broken link
  (`[x](y]`) is an error.
- An atlas accession (`CS20230722_SUBC_315`, `CS202106160_42`, or prefixed
  `WMB:CS20230722_SUBC_315`) must resolve through `node_lookup.get_node()`
  to an atlas node, and the name must match the node's label. Any ID that
  is not a URL or an ontology CURIE is looked up this way.
- An ontology CURIE must resolve through the OAK adapter for its prefix in
  `conf/oak_config.yaml`, and the name must match the label or a synonym
  (case-insensitive, plural "s" allowed). A prefix absent from the config
  (e.g. PMID) is an error.
- URLs are accepted unchecked.

This catches a real ID attached to the wrong name, e.g. "Purkinje cells"
linked to `CL:0000540` (neuron).

**Soft skip:** no taxonomy DB, no OAK config, or no OAK data for a prefix →
listed under "Checks NOT run".

**Status:** Implemented in the hook. Not yet in the `qc-content` sweep.

### Differential expression sources and runs (#302)

**MarkerSource check** (`de_runs.check_de_sources`), on graph files:
- A source with `evidence_type: DIFFERENTIAL_EXPRESSION` or
  `EXPRESSION_COMPARISON` must resolve: its `cell_set` and
  `comparator_set` (absent = the rest of `cell_set`'s dataset) match a
  comparison in a stored run (`de_runs.lookup`, by canonical spec, latest
  run wins). Statuses that block: `MISSING_FIELDS` (no `cell_set`, or a DE
  source with no `de_ranking`), `NO_RUN`, `MISMATCH` (an `accession` on a
  spec that isn't the run's), `NO_GENE_ID` (the marker has no
  `ncbi_gene_id` to find its row by), `GENE_NOT_IN_ROWS`, `NOT_RANKED` (the
  gene has no rank under `de_ranking`).
- An atlas accession linked in the source's `comparator` prose must be one
  of the comparator cell set's. A prefixed accession (`WMB:CS…`) is checked
  without its prefix; only a prefix listed in `conf/oak_config.yaml` (an
  ontology term) is exempt.
- A stored run that fails its checks makes every source that consults it
  an error, never a crash (the hook fails closed).
- **DE never alone**: a marker whose sources are all DE /
  expression comparison is blocked.
- `cell_set`, `comparator_set`, `de_ranking` on any other source are errors.

**No hand edits to `kb/de_runs/**`**: the hook blocks every Write/Edit
there. Runs are written by the importer and `refresh-genes` only. Only
`raw/` is hashed, so an internally consistent hand edit to the results (a
changed value or rank) would pass the run check below.

**Run check** (`de_runs.check_run`), in the importer before it writes, in
`refresh-genes`, in `just check-de-runs`, and in `qc-content`:
- schema conformance; unique cell set and comparison ids;
- every `foreground`, `background` and `exclude` names a cell set of the
  run; no `exclude` cycle;
- kind-specific fields (LABEL: labelset + label; FILTER: where + resolved;
  CELL_IDS: cells; REST: description);
- REST is never a foreground, and only in a single-dataset scope;
- the results hold exactly the manifest's comparisons; ranks only for
  rankings fetched, no duplicates; `genes_unresolved` lists exactly the
  genes with no `ncbi_gene_id`;
- stored files (raw calls, cell id lists) exist and match their sha256.

`[name](ID)` links in cell set descriptions are checked as above
(`check_run_links`), and an atlas node must also belong to the run's
taxonomy: in the importer, `just check-de-runs` and `qc-content`. A link
that can't be looked up is printed as a warning, not passed.

**Status:** Implemented in the hook (step 3g and the `kb/de_runs/` block),
the importer, `just check-de-runs`, and the `qc-content` sweep (checks
`de_source`, `de_run`).

### Annotation-transfer evidence against stored runs

**Check** (`at_runs.check_at_consistency`, #288)
- An `ANNOTATION_TRANSFER` evidence item with a `run_ref`: the run exists;
  its `source_dataset_accession` matches the item's; when the run has several
  result files and no `at_results.yaml`, the item names one
  (`f1_source_relpath`); `source_cluster_label` is a label in that file.
- An item with no `run_ref` is checked against every run of its dataset.
  When the dataset has no stored run, it is a warning (imported results that
  can't be traced to a run), not an error.
- An `at_source_sets` entry: when its dataset has runs, one of them has
  exactly `source_label`, since the run lookup matches exactly.
- Severity: ERROR for a missing run, a dataset mismatch, an unstated
  variant, a label not in the run, or no dataset at all. WARN for a label
  with a trailing note (`DG (Yao 2021 subclass)` for the run's `DG`), a
  combined label (`A + B`, `A / B`, every part in the run), and items with
  no stored run. The closest run labels are listed with each error.
- A run that can't be read (no manifest, unparseable YAML, no result file)
  is an error, never skipped.

**In the hook, only findings the edit introduces block.** Findings already
in the file on disk are counted, not blocking, so an unrelated edit to a
file with a known backlog goes through. The `qc-content` sweep reports all
of them; existing ones are in its baseline.

**Status:** Implemented in the hook and in the `qc-content` sweep.

---

## Markdown report annotation standard

Reports in `reports/{region}/*.md` embed machine-readable annotations so the hook can
validate identifiers without parsing prose. The principle: IDs that are reader-relevant
appear as visible bracket notation; content-addressed hashes that carry no meaning
to a reader appear as hidden HTML comments.

### Summary

| Content | Visible in report | Hidden | Hook parses |
|---|---|---|---|
| Blockquote source | `> — Author et al. Year, §section · [n]` attribution line | `<!-- quote_key: X -->` | HTML comment regex |
| Ontology terms | `Name [PREFIX:ID]` | — | `\[[A-Z]+:\d+\]` |
| Atlas accessions | `Name [CS…ID]` | — | `\[CS[A-Z0-9_]+\]` |
| PMIDs | reference table rows with PubMed links | — | pubmed URL regex |
| Gene symbols | symbol in text/table | — | (future: gene_index.json lookup) |

### Blockquote pattern

Every blockquote block must carry one of two attribution forms:

**(a) Verbatim-quote path** — for `LiteratureEvidence.snippet` text:

```markdown
> verbatim quote text
> — Winterer et al. 2019, Results §3.3 · [1] <!-- quote_key: 201041756_aabb1234 -->
```

- `<!-- quote_key: X -->` is for the hook: `parse_md_annotations()` extracts X
  and validates it exists in `references/{region}/references.json`. The quote
  text must match its content-hashed entry in references.json (anti-hallucination
  guarantee for verbatim-quote provenance).

**(b) Numbered-ref path** — for authored-prose evidence narratives (e.g.
`BulkCorrelationEvidence.explanation`, computed analyses):

```markdown
> Knoedler 2022 Esr1+ TRAP-seq pooled VMH female-receptive vs BNST female-receptive.
> SUPT_0563 takes 3 of top-4 child-cluster positions by δ.
> — Knoedler et al. 2022 · [3]
```

- The attribution line cites a numbered reference `[N]`.
- The hook accepts the block if `[N]` matches a row in the report's References
  table (`| [N] | ... |`).
- No `quote_key` is required because the text is authored prose, not verbatim
  from the cited paper. The trade-off: the hook does NOT validate the text
  content; the renderer is responsible for grounding it in the underlying
  YAML `explanation` field. This is the cost of supporting evidence narratives
  for non-LITERATURE evidence types alongside the existing verbatim-quote path.

A blockquote with neither form (no quote_key, no recognised numbered ref) is
flagged as unannotated and blocks the write.

`render.py` emits attribution form (a) automatically for programmatic
drill-down output of LITERATURE quotes. For synthesis-agent-authored
summaries, the workflow rules in `gen-report.md` instruct the LLM to use form
(a) for verbatim quotes and form (b) for authored evidence narratives that
cite a publication via `run_ref → manifest → dataset.source_pmid`.

### Ontology and accession brackets

`render.py` automatically appends brackets where IDs are available:
- Anatomical location: `CA1 stratum oriens [UBERON:0014548]`
- Atlas cluster: `0769 Sst Gaba_3 [CS20230722_CLUS_0769]`

The hook extracts these with `parse_md_annotations()` and checks:
- CURIEs resolve through the OAK adapter configured for their prefix in
  `conf/oak_config.yaml` — the same adapters that validate KB YAML, so terms
  are checked against the live ontology rather than a snapshot. Availability
  is decided per prefix, and a prefix whose data is absent is **reported**,
  not silently skipped. `EVIDENCELL_SKIP_TERM_CHECK=1` bypasses this, as it
  does for KB YAML.
- Accessions against sibling KB YAML nodes (silently skipped if not discoverable)

Prefixes absent from `conf/oak_config.yaml` are not ontologies and are not
checked here — the CURIE pattern `[A-Z]+:\d+` matches `PMID:12345678` as
readily as `CL:0000540`.

**Known gap:** the CURIE pattern requires square brackets and an uppercase
prefix, so a CURIE written outside brackets, or a mixed-case prefix such as
`NCBITaxon`, is still not extracted — and therefore not checked. Identifier
extraction from reports is incomplete more broadly: most PMID mentions and
all DOI mentions are missed. That bounds what "report CURIEs are validated"
currently means.

---

## Contamination rules for validated stores

These rules apply during any agentic curation or synthesis session:

**Reference store (`references/{region}/papers/*.json` + `quotes/*.json`)**
- READ freely from any agent or tool.
- ADD quotes and papers only through `references.write_quote_to_refs()`, which derives
  the key from the text and is idempotent.
- The pre-edit hook validates each file against its own schema class (issue #168):
  - `quotes/{cid}.json` — every value must be a valid `Quote` and every key must equal
    `compute_quote_key(cid, text)`. Against the on-disk file: no key may be dropped and
    no surviving key's `text` may change. Editing `claims`, `status`, or hints on an
    existing quote is allowed. A missing or invalid `papers/{cid}.json` is a **warning,
    not a block**: the quotes are not loaded by `load_store()` until the paper record
    is repaired (`just fetch-reference CorpusId:{cid}`), and `just qc-content` reports
    the orphan as an error until then.
  - `papers/{cid}.json` — must validate as a `Paper`; `corpus_id` must match the file
    stem. Identity fields (`corpus_id`, `title`, `year`, `authors`, `doi`, `pmid`) may be
    filled when previously absent but never changed once set.
- During report synthesis (`render.py`, `gen-report.md` orchestrator), the store must
  not be modified. If a quote key is missing, the correct fix is to add the quote
  through ingest, then re-run `just gen-facts`.

**OAK local DB snapshots**
- READ freely.
- Do not update the local ontology DB in the same session as KB writes. A mid-session
  update could change term labels and invalidate checks already performed.

**`kb/graphs/` (canonical KB)**
- Never write directly. Graduate from `kb/graphs/` via `just qc` then curator approval.

---

## Adding new validation checks

When adding a new validated content type:

1. Define the storage format in `schema/evidencell.yaml`
2. Implement the check function in `src/evidencell/validate.py`
3. Register the check in `.claude/hooks/validate_mapping_hook.py`
4. Add a test to `tests/test_hook_integration.py`:
   - valid input → hook exits 0
   - invalid input (bad ID, missing quote key, etc.) → hook exits 2 with structured error
5. Add the content type to the table in `CLAUDE_dev.md` § Anti-hallucination mechanisms
6. Update the Status line in this document

---

## Correction loop protocol (for curation orchestrators)

When a hook rejects a write, the correction loop is:

1. Read the structured error output from the hook (JSON on stderr).
2. Identify the failing field and the check that failed.
3. Fix the source content (YAML field, quote key, ID) — do not edit the validated store.
4. Re-attempt the write. The hook will re-run automatically.
5. If the fix requires adding a new entry to `references.json` (missing quote key),
   add it through the validated ingest path and re-run `just gen-facts` to update the
   facts file before retrying synthesis.

Limit correction attempts to 2 before escalating to the curator. Repeated failures
usually indicate a data quality issue upstream, not a transient error.
