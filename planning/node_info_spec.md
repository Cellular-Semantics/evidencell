# node-info: functional spec

Status: draft for review. Describes **what** a node query returns and
guarantees, not how it is stored. It must stay valid whether the store
behind it is today's mix (in-memory KB index + taxonomy SQLite + run
directories) or a later store generated from the LinkML schema.

Principle it implements: any user or agent can get any fact about a node,
at any time, keyed on the node, by a direct link or by calculation on
demand from local data. Nothing is reachable only through a mapping
hypothesis (a lit → reference taxonomy mapping edge), a report or a region
file.

---

## 1. Purpose and users

One way in for every fact about one node.

- **Curators at the CLI**: "what do we know about this cluster / cell type?"
- **Orchestrators** (map-cell-type, gen-report, evidence-extraction):
  fetch node facts instead of reading YAML, edges or run directories.
- **Subagents started with no context**: a single documented command
  whose output is self-describing, so a subagent needs no knowledge of
  file layout.

## 2. Input and output

**Key.** Anything `node_lookup.get_node()` accepts today:

- a lit node id (canonically defined in one `kb/graphs` file);
- an atlas stub id, which equals its `cell_set_accession`;
- a bare taxonomy accession (e.g. `CS20230722_SUBC_254`), resolved
  through the taxonomy store even if no KB file references it.

An unknown key, or a lit id defined in more than one file, is an error
(as `get_node()` does now). It is not an empty result.

**Options.**

- `--facets a,b,…`: return only these facets. Default: every cheap
  facet (§3). Expensive facets (expression, DE) are returned only when
  asked for.
- `--genes g1,g2,…`: genes for the expression facet. Default for a lit
  node: its own marker genes. Default for an atlas node: its metadata
  and marker-set genes.
- `--comparator …`: restricts the DE facet to one comparator.
- `--format yaml|json`: default YAML.
- Batch: several keys, or `--keys-from FILE`. Output is a list in input
  order.

**Output shape.** A stable, documented envelope:

```yaml
key: CS20230722_SUBC_254
kind: atlas            # atlas | lit | cell_set (planned)
id: CS20230722_SUBC_254
taxonomy_id: CCN20230722
facets:
  identity:   {status: OK, value: {...}, provenance: {...}}
  expression: {status: NOT_MEASURED, reason: "...", value: {...}, provenance: {...}}
  ...
```

Every facet has `status`, `value` (may be partial, e.g. some genes
measured), `reason` (required unless the status is `OK`) and `provenance`.
Field names inside `value` follow the LinkML schema slot names wherever a
schema class exists, so the shape survives a change of store.

## 3. Facets

The **Source kind** column uses three kinds:

- **A** = stored assertion (YAML or DB row).
- **C** = computed on demand from pinned local data.
- **R** = looked up in a run store (an analysis that is costly to
  repeat and depends on external data).

### Atlas node

| Facet | Contains | Source kind | Failure states |
|---|---|---|---|
| `identity` | accession, label, taxonomy, rank/level, `n_cells` | A (taxonomy) | STORE_MISSING, STALE |
| `hierarchy` | parent, ancestors to the root, children; leaf descendants on request | A (taxonomy) | STORE_MISSING, STALE |
| `atlas_metadata` | NT type, CL term, metadata marker lists (defining, scoped, TF, MERFISH, neuropeptide), anatomy summary | A (taxonomy) | STORE_MISSING, STALE |
| `marker_sets` | each set's genes (name_in_source, symbol, ncbi_gene_id), method (AUTHOR_COMBO / NS_FOREST), context / context_node, performance (F-beta, precision, recall) | A (taxonomy) | NOT_YET_SUPPORTED until #274 is on main (it is on branch `NS-Forest-markers`) |
| `expression` | per requested gene: mean on this node, plus per-child and per-leaf values on request; gene resolution | C (stats file) | NOT_MEASURED per gene with the gene-identity reason (`NO_ENSEMBL_MAPPING`, `AMBIGUOUS_SYMBOL`, `NO_GENE_ID`, `PIN_NOT_IN_TAXONOMY`, `CONFLICTING_PINS`); STORE_MISSING with `just fetch-mapmycells {taxonomy_id}` |
| `at_landing` | AT results whose target is this node at any level: run id, source dataset, source label, F1 / purity / coverage, and the lit nodes declaring that source | R (AT runs) | NO_RUN (no AT targets this node, which is a valid answer); STORE_MISSING for an unreadable run, naming it |
| `de` | DE results with this node as subject: comparator, method, ranking, genes with logFC / score / p / rank | R (DE runs) | NO_RUN; AMBIGUOUS_RANKING when runs differ in sort_by and none is asked for |
| `mappings_in` | mapping edges targeting this node: lit node, predicate, confidence, tier, edge file | A (KB graphs) | none: an empty list is a valid answer, reported as `OK` with count 0 |

### Lit node

| Facet | Contains | Source kind | Failure states |
|---|---|---|---|
| `identity` | id, name, definition, definition_basis, species, region, defining file | A | — |
| `cl_mapping` | CL term, match type (EXACT / BROAD / RELATED), proposed term | A | `OK` with null if unset |
| `markers` | each marker: name_in_source, symbol, ncbi_gene_id, category, modifier, and each source (ref, method, scope, comparator, evidence_type, quote text resolved from quote_key) | A + reference store | dangling quote_key or ref reported per source (`STORE_MISSING` naming the key) |
| `properties` | NT type, anatomical location, electrophysiology, morphology, each with sources resolved as above | A | as above |
| `at_sources` | declared `at_source_sets` (dataset, source label, correspondence, sources); resolvable cell-set link when present | A | — |
| `at_results` | for each declared source: the resolved run and its rows (target, level, F1, purity, coverage), **independent of edges** | R | per source: NO_RUN (dataset has no run on this taxonomy), LABEL_NOT_MATCHED (a run exists for the dataset but has no row for that label; lists close labels), NO_RUN_ON_TAXONOMY (runs exist on other taxonomies) |
| `de` | DE from linked source datasets, where held | R | NO_RUN; NOT_YET_SUPPORTED |
| `mappings_out` | outgoing edges: target, predicate, confidence, tier, caveats, property-comparison summary, report path if present | A | — |
| `expression` | for the node's marker genes: values on each mapped or requested atlas target | C | as for atlas |

### External cell set node (planned)

Per the AT representation proposal, cell sets from external datasets
become nodes: dataset link, labelset or metadata column, value, cell count,
linked lit nodes, AT results, DE. `kind: cell_set`. Until then the key is
rejected with NOT_YET_SUPPORTED.

## 4. Guarantees

1. **No silent empties.** Every requested facet returns `OK` with a value,
   or one of these statuses with a reason:

   - `NOT_MEASURED`: the thing exists but can't be measured (gene identity).
   - `NO_RUN`: no analysis covers this node.
   - `LABEL_NOT_MATCHED`: a run exists but the declared label is not in it.
   - `AMBIGUOUS_RANKING`: DE runs for the same cell set and comparator
     differ in ranking (logFC vs score) and the request named none. The
     reason lists the runs; the caller picks one.
   - `STORE_MISSING`: a required store or file is absent or unreadable. The
     reason names it and gives the command to fetch or build it.
   - `STALE`: the store is older than its sources. The reason names the
     rebuild command.
   - `NOT_YET_SUPPORTED`: the facet is specified but not implemented.

   An empty list is returned as `OK` only when emptiness is itself the
   answer (e.g. no incoming edges).
2. **Provenance on every fact:**
   - stored assertions name the file (and node path);
   - computed values name the input file and its stamp (e.g. the stats
     filename and sha256 prefix);
   - run lookups name the run id and results file;
   - DB-backed values name the DB and its build stamp.
3. **Read-only.** node-info never writes KB content, but it may fill
   caches (e.g. the expression cache). Filling a cache does not change any
   returned value.
4. **Deterministic.** The same key, options and stores always give the
   same output. When several runs match, the choice rule is stated
   (latest by run id), and the alternatives are listed in `provenance`.
5. **Fresh or flagged.** A value is never served from a store older than
   its source files without `STALE`. Lit facets reflect the current files
   at the time of the call.

## 5. Performance requirements

Current baseline: the KB index cold-builds in ~2.2 s per process (129
graph files). The taxonomy DB is persistent. Expression for an uncached
gene reads one HDF5 column.

- Single node, default facets, warm stores: ≤ 1 s at the CLI.
- Single node, cold (first call after an edit): ≤ 3 s.
- Batch: cost per node after the first ≤ 50 ms for default facets, so
  a region sweep (≈ 100 nodes) runs in seconds.
- Expensive facets (`expression`, `de`) may exceed these. Their cost is
  stated in `--help`.

## 6. Out of scope

- Writes of any kind: KB edits, verdicts, new runs.
- Running new analyses: no MapMyCells, no CAP calls. A missing DE result
  is NO_RUN, not a trigger.
- Synthesis, ranking or scoring (find-candidates, gen-report).
- Cross-node queries beyond one hop (e.g. "all nodes sharing a target").
  These belong to a separate query surface built on the same store.

## 7. Conformance

- **Fixture set:** a small committed list of nodes covering each kind and
  each status:
  - a lit node with resolved AT;
  - one with LABEL_NOT_MATCHED;
  - one with no `at_source_sets`;
  - an atlas cluster with AT landing;
  - an atlas node with a NOT_MEASURED gene (e.g. a retired symbol);
  - a taxonomy with no DB (STORE_MISSING);
  - an unknown key (error).

  Expected statuses are committed and checked in tests.
- **Completeness check:** `node-info --check` over the whole KB (or a
  region) reports every facet that does not resolve, grouped by status.
  Usable in CI as a non-blocking report first, then as a gate for
  specific statuses (e.g. `LABEL_NOT_MATCHED`, unreadable runs).
- **Shape check:** output validates against a published JSON Schema for
  the envelope. Facet values validate against the LinkML classes where
  they exist.

## 8. Implementation notes (non-normative)

Pieces available today on main:

- `kb_index.get_index()`: per-process index of lit nodes and edges
  (mtime-stamped).
- `node_lookup.get_node()`: key resolution, kind, defining and stub
  files, atlas DB row. Fails closed.
- `TaxonomyDB.expression()`: on-demand expression with gene-identity
  reasons.
- `TaxonomyDB.get_marker_sets()`: on `NS-Forest-markers` (#274).
- `at_metrics.resolve_run_for_source()` and `load_result_set()`:
  forward AT. A reverse (target → runs) index does not exist yet. Today
  the resolver skips unreadable runs silently, which this spec forbids.
- DE run store: `kb/de_runs/` with `de_runs.lookup()` (#284, branch `de-marker-evidence`), keyed by cell set + comparator + ranking.

The spec must hold if these are replaced by a store generated from the
LinkML schema (e.g. linkml-store / DuckDB, with taxonomy loaded the same
way). Facet names, statuses and the envelope are the contract; the
storage tiers are not.
