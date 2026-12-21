# KG store experiments

Exploratory: which standard (LinkML-adjacent) store makes the KB queryable for
curators, orchestrators and agents, and what's missing. Branch
`kg-store-experiments`, from `main` @ `3c9fb33a`.

Options under test: **B′** DuckDB over nested JSON (this round), then **B**
`gen-sqltables`, **A** `linkml-store`, and an RDF (`linkml-convert -t ttl`)
smoke test. Ontology closure comes from the OAK semsql DBs, not from RDF.
A property graph and full RDF were left out: path queries here are short
(taxonomy hierarchy, lit subtypes, one-hop edges).

## B′ — DuckDB, nested, one graph (2026-12-05)

`build_duckdb.py`: YAML → JSONL per collection → `read_json` (full-file type
inference) → one DuckDB file. `bench_duckdb.py`: adds closure, quote-ref
index and FTS, then runs Q1–Q10. DuckDB 2.0.1; macOS laptop.

Run:
```
uv run --no-project --with duckdb --with pyyaml python build_duckdb.py --kb-root ../.. --out <dir>
uv run --no-project --with duckdb python bench_duckdb.py --db <dir>/kb.duckdb --closure copy|attach
```

### What's in the store

| Table | Rows | From |
|---|---|---|
| `nodes` (views `lit_nodes`, `atlas_nodes`) | 192 lit + 7,337 atlas | `kb/graphs` (canonical nodes only) + `kb/taxonomy/*` YAML |
| `edges` | 709 | `kb/graphs` |
| `at_runs` / `at_rows` | 25 / 7,261 | AT run manifests + `at_results.yaml` |
| `de_runs` / `de_comparisons` | 4 / 20 | DE run manifests + `de_results.yaml` (genes nested) |
| `corr_runs`, `datasets`, `graph_files`, `taxonomies` | small | |
| `papers` / `quotes` | 931 / 2,669 | `references/*/papers`, `quotes` |
| `genes` | 32,285 | `kb/taxonomy/*/gene_ids.tsv.gz` |
| `closure` (bench) | `entailed_edge`, `subClassOf` + `part_of` | OAK `uberon.db`, `mba.db`, `cl.db` |

Stubs (709 atlas, 6 lit `reference_stub`) are **dropped**, kept in a `stubs`
table only to check resolution. Lit and atlas nodes share one table (both
are `CellTypeNode`). Joins use `cell_set_accession`, because edges use the
bare accession and taxonomy YAML uses CURIE ids (`WMB:CS20230722_…`).

### Build and refresh

| | Time |
|---|---|
| Cold (taxonomy YAML parse dominates: 28.4 s) | **33 s** |
| KB change, taxonomy layer cached on sha256 | **3.7–4.0 s** (KB parse 1.0 s + DuckDB load 2.7 s) |
| Derived: closure copy / quote-ref index / FTS index | 0.81 / 0.03 / 0.16 s |
| Size: store / + copied closure + FTS | 23 MB / 36.5 MB |

The load time is mostly the `nodes` table (2.2 s; atlas anatomy is about
402k nested records). Splitting the load per layer (taxonomy rows kept in
the DB, only KB rows replaced) should bring a KB refresh to about 1 s;
not tried yet.

### Queries (warm median; all on 7.5k nodes)

| | Query | Rows | Warm | SQL lines |
|---|---|---|---|---|
| Q1a | lit node + its edges and targets | 1 | 7 ms | 8 |
| Q1b | atlas node: hierarchy, markers, top regions, incoming edges | 1 | 16 ms | 9 |
| Q2a | lit nodes with defining marker NCBIGene:20604 | 14 | 5 ms | 4 |
| Q2b | atlas nodes with Sst metadata marker (via `genes`) | 3 | 25 ms | 5 |
| Q3a | everything citing a PMID (JSON containment) | 8 | 18 ms | 3 |
| Q3b | every quote from a paper + what cites it | 91 | 1 ms | 6 |
| Q4 | reverse: edges + AT rows (→ lit via `at_source_sets`) + DE runs on a supertype | 17 | 6 ms | 13 |
| Q5 | lit nodes in hippocampal formation (UBERON + MBA→UBERON closure) | 5 | 8 ms (copy) / 258 ms (attach) | 10 |
| Q5b | lit nodes whose CL anchor ⊑ interneuron | 35 | 2 ms / 69 ms | 5 |
| Q6 | AT-best target with no edge from the lit node | 148 | 3 ms | 14 |
| Q7 | per edge: lit vs atlas marker overlap | 648 | 6 ms | 8 |
| Q8 | BM25 full-text over lit node text + quotes | 15 | 11 ms | 5 |
| Q9 | rollup: edges anywhere under a subclass | 39 | 2 ms | 7 |
| Q10 | DG atlas supertypes (MERFISH) vs lit nodes in DG, edge status | 13 | 125 ms | 17 |

Speed is not a constraint for any option at this scale. What differs is
build cost, query-writing cost and fit.

### Findings

**Works well**
- Type inference turns every nested property into a typed STRUCT / LIST. No
  JSON fallback on any KB table.
- Polymorphic `edges.evidence` becomes one wide struct (the union of subclass
  fields), so **#161 doesn't block this route**.
- Dropping stubs is clean. Every edge resolves, except
  `CS20250428_GROUP_0016` (HMBA BG, taxonomy not ingested). The
  `n_cells` the Lugaro stub carries is the only stub field lost.
- **Atlas→atlas edges resolve for free**: 49 edges in
  `wmb_to_ctx_annotation_transfer.yaml` (WMB → CTX-HPF).
- **MBA closure comes from semsql.** `mba.db` also bridges to UBERON
  (`MBA:726 subClassOf UBERON:0001885`), so one query covers nodes annotated
  in either ontology.
- **One store, one key.** Reverse lookups (Q4), gap queries (Q6) and
  hierarchy rollups (Q9) are a few lines of SQL. Today each is a bespoke
  loader.

**Data issues the load exposed**
- Taxonomy metadata keys differ in case (`CLASS: 3` in CS202106160 vs
  `class: 34` in CCN20230722). DuckDB struct field names are
  case-insensitive, so `taxonomies` fell back to a JSON column.
- 76 quote keys and 64 papers sit in more than one region's store. The
  copies are identical (content-hashed), so they deduplicate safely, but the
  stores are per region, not global.
- Lit nodes carry anatomy as UBERON (157) and MBA (157) entries, with one
  DHBA entry.

**Friction**
- DuckDB 2.0 removed the `x -> expr` lambda syntax (now `lambda x: expr`),
  and a scalar subquery returning several rows is now an error. Most SQL
  examples online, and LLM habits, use the old form, so agent prompts need
  the new one.
- The extensions (`sqlite`, `fts`) download on first use (about 14 s, then
  cached in `~/.duckdb`). That's a first-run network dependency; pre-install
  or pin them in a build step.
- "What cites X" through the typed columns means listing 10+ nested
  `sources` paths. A generic `to_json(...) LIKE` scan (Q3a) or the
  regex-built `quote_refs` table (Q3b) is simpler but sits outside the
  schema. A schema-driven "all `PropertySource`s" view could be generated
  from the LinkML schema (every slot with range `PropertySource` /
  `MarkerSource`).
- Inferred types follow the data, not the schema: a slot no record uses is
  absent, and enum or range constraints are not carried over. Validation
  stays upstream (hook / CI). The store could be built with DDL generated
  from the schema for a stable column set.
- Expression is deliberately not in the store (it's computed on demand from
  HDF5). Q7 compares metadata markers only.

**Not yet tested**
- Agent usability: can a fresh subagent, given a schema digest and a few
  examples, write correct SQL for Q1–Q10?
- A per-layer incremental load; cell-set nodes (#317 layout, none on
  `main` yet).
- Options A, B and the RDF smoke test.
