# Annotation transfer: representation and linking — proposal

Status: proposal for discussion (2026-12-01). Not yet an issue.
Line references are to `origin/main` at `6f020a75`.

## Summary

Annotation-transfer (AT) results are reachable as evidence only through
mapping edges, and an edge exists only if the target survived the Stage A
top-K cutoff. The link from a classical node to its AT source is two strings
matched exactly. Together these make AT evidence easy to lose without notice.

Proposal:
1. **Now:** stop gating AT on edges. Read AT from the node, guarantee edges
   for AT-best targets, and make every lookup failure visible.
2. **Next:** make the external cell set a node. Classical node → cell set is
   a curated mapping edge. Cell set → atlas stays as AT results. Lit → atlas
   AT evidence comes from walking that path.

The schema already has most of what step 2 needs (`PRIOR_TRANSCRIPTOMIC`
nodes and chained edges); the KB uses two mechanisms for the same thing.

## 1. Current linking and how it fails

**How it works.** A classical node declares `at_source_sets`
(`dataset_accession` + `source_label` + `correspondence`; schema
`celltype_mapping.yaml:1852`, `AtSourceSet` at `:3323`). The run is
deliberately not recorded on the node, so that re-running AT does not churn
YAML. It is resolved at use time by `resolve_run_for_source`
(`src/evidencell/at_metrics.py:723`).

Then:
- **Discovery** reads AT directly: `at_hits_for_node`
  (`at_metrics.py:1103`, F1 floor 0.2) gives each hit +1 to +3 and exempts it
  from region/NT filters (`taxonomy_db.py:2719`, `:3000`, `:3623`).
- **Cutoff:** candidates are trimmed to top-K (`taxonomy_db.py:3679`; the
  workflow default is K=5, `workflows/map-cell-type.md:203`). An AT hit has
  no guaranteed place.
- **Stage B** writes edges only for survivors, and attaches AT evidence to
  them.
- **Everything downstream reads edges only:** `pool_candidates.py` indexes
  each edge's AT evidence (`:108`, `:121`, `:361`); gen-report picks AT
  source groups from AT evidence on the node's edges
  (`workflows/gen-report.md:656`) and requires paired targets to "exist as
  edges" (`:268`).

**Failure modes.**

| # | Failure | Evidence |
|---|---|---|
| F1 | AT-best target below top-K gets no edge, so no AT evidence downstream | Commit `2f9c52f` (TRN Ecel1 shell): AT-best cluster/supertype/subclass targets were "all below the top-5"; added via hand-built `discovery_candidates_rank*_at_additions.json` and hypothesis-mode emission |
| F2 | The prescribed fix doesn't fix F1 | gen-report says to run `just emit-stage-b GRAPH NODE TAXONOMY RANK 5` (`gen-report.md:275`); that re-emits the top 5, so a target below the cutoff still gets no edge |
| F3 | Exact string match | `dataset_accession` must equal the manifest's `source_dataset_accession`, and `source_label` must equal an `at_results.yaml` row (`at_metrics.py:723–800`). A label variant gives no AT; discovery prints a stderr warning and continues |
| F4 | Silent skips | Unparseable manifests and runs without `at_results.yaml` are skipped with no message (`at_metrics.py:765`, `:782`; again at `:829`, `:841`). "No run" can mean "run exists but unreadable" |
| F5 | Refresh never creates edges | `refresh_kb` (`at_metrics.py:1198`) updates AT payloads on existing edges; a run landing after mapping leaves `NO_EVIDENCE` edges, and new AT-best targets get no edge |
| F6 | Rank-specific hits | A hit only scores against candidates at the queried rank; finding the AT-best target at every rank needs one discovery run per rank |
| F7 | Coverage | `kb_index_plan.md:242` recorded only 2 of 52 cell types with AT evidence declaring `at_source_sets`, and 6 MapMyCells results with no run record (#185). Possibly stale; today 15 graph files mention `at_source_sets` and 25 run directories exist |

**Two mechanisms for one idea.** The schema already models external cell sets
as nodes: `definition_basis: PRIOR_TRANSCRIPTOMIC` (`:263`) with
`prior_dataset_accession`, `prior_cluster_label`, `prior_reference`
(`:1898–1906`), and `MappingEdge` documents the chain
`classical_lugaro → pli3_osorno → CS20230722_SUPT_1145` (`:3056`). The
cerebellum graphs use it (11 `PRIOR_TRANSCRIPTOMIC` nodes, e.g.
`mli1_kozareva` with `classical_basket → mli1_kozareva` as
`evidencell:CrossCuttingMatch`). `at_source_sets` (#126) is a second, weaker
version of the same link.

## 2. Proposal: cell sets as nodes

**Cell set node.** An external annotated cell set becomes a node (extend the
existing `PRIOR_TRANSCRIPTOMIC` node rather than add a class). Record what is
needed to find the cells again:
- dataset: URL and accession (CELLxGENE, CAP, GEO, SCP…)
- labelset / obs column and the value (today's `source_label`)
- `n_cells`, species, describing publication (`prior_reference`)

It can carry its own properties like any node: markers and DE from the source
dataset (see #284), CL mapping.

**Classical node → cell set: a real mapping edge.** A curated, quote-backed
correspondence is a mapping assertion. `CorrespondenceType` (`:550`) maps
onto the existing `MappingRelationship` (`:362`) values:

| `CorrespondenceType` | `MappingRelationship` |
|---|---|
| EXACT | `skos:exactMatch` |
| PARTIAL | `evidencell:PartialOverlapMatch` (or `skos:closeMatch` when nearly identical) |
| SUPERSET (cell set broader) | `skos:broadMatch` |
| SUBSET (cell set narrower) | `skos:narrowMatch` |

The edge carries literature evidence (the quote that justified the
correspondence). Stage B, property comparisons and gen-report verdicts do not
apply; the edge should be marked as a correspondence edge (or recognised by
its endpoint's `definition_basis`) so those pipelines skip it.

**Cell set → atlas: stays as AT results.** F1/purity/coverage rows per level
are measurements produced by a run, many per cell set. They are not
promoted to edges. The cell set node is the key the resolver looks them up
by; the run is still not recorded on the node.

**Lit → atlas AT evidence by walking the path.** classical node → cell set
(edge) → AT results (resolved). Every consumer (discovery, Stage B, pooling,
gen-report, node-info) gets the same answer, regardless of which atlas
candidates have edges.

**Where cell-set nodes live.**
- *Preferred:* a dataset-level store (e.g. `kb/datasets/{dataset}/` with the
  dataset record and its cell sets). One cell set can serve several classical
  types across regions; pooling becomes "two lit types map to the same cell
  set". `kb/datasets/` exists but holds only bulk datasets so far
  (`BulkDataset`).
- *Alternative:* in `kb/graphs` next to the classical node, as the cerebellum
  graphs do today. Simpler, but duplicates the node when a second classical
  type uses the same cell set, which is the case we most need to see.

## 3. Short-term fixes (no new model needed; can ship first)

Status (2026-12): 3, 4 and 5 done in #288's PR (`src/evidencell/at_runs.py`:
loud run catalogue, consistency check in the hook and `qc-content`,
`at-coverage` statuses, `just at-landing`). 1 done on branch
`at-best-edges`: per declared source, every target at ranks 0–1 with
coverage ≥ 0.7 and purity ≥ 0.5 (at most one per rank, so a nested pair)
is kept below the top-K cut and emitted (`at_metrics.at_best_targets`).
Needs the node's `at_source_sets` (#185 backfill). 2 is next.

1. **Guarantee AT-best edges.** Stage B emits the union of top-K and, per
   rank, the AT-best target (optionally every target above an F1 threshold).
   Makes the TRN workaround the default; fixes F1/F2, and with a refresh hook
   F5.
2. **Read AT from the node, not edges.** `pool-candidates` and gen-report
   (figure source groups, paired targets) use node → `at_source_sets` →
   resolver. Edges keep per-target evidence but stop being the only way in.
3. **Loud resolver.** Unreadable manifests / missing `at_results.yaml` are
   reported (or raise), never `continue`d silently. Fixes F4.
4. **Sharper `at-coverage`.** Separate "dataset matched, label not found"
   (likely a string mismatch, F3) from "no run" and from "run on another
   taxonomy".
5. **Reverse index.** atlas accession → (run, source label, F1) built from
   all `at_results.yaml`. Answers "what AT lands on cluster X?" without
   edges; needed for node-info and for pooling.

## 4. Migration

- Each `at_source_sets` entry becomes a cell-set node (created once per
  dataset + label, shared) plus a correspondence edge carrying the entry's
  `correspondence` (as relationship) and `sources` (as evidence). Mechanical;
  a script can do it and report collisions (same dataset + label from
  several classical nodes — exactly the pooling signal).
- Existing cerebellum `PRIOR_TRANSCRIPTOMIC` nodes move to the dataset store
  or stay in place, depending on the location decision; their edges are
  already in the target shape.
- `AnnotationTransferEvidence` on lit → atlas edges stays valid. It becomes
  derived (filled from the path) rather than the place AT lives; existing
  items are kept and refreshed.
- During transition the resolver accepts both forms (cell-set node or
  `at_source_sets`), and `at_source_sets` is deprecated, not deleted, until
  the KB sweep is done.

### Run references on cell-set nodes (when cell-set nodes exist)

The cell-set node is the analysed cell set, so it references its runs
directly rather than relying on a lookup by label:

- `run_refs`: one entry per AT run (and, later, DE run) on this cell set,
  each with its target taxonomy. Several runs are listed explicitly, so
  choosing between them is visible data rather than "latest wins".
- Validated on write. The hook's existing `check_run_refs` (the run is in
  the index) gains a cross-check: the run's source dataset equals the
  node's `dataset_accession`, and the node's label appears in the run's
  result rows. A wrong run or a misspelt label fails when written, instead
  of the run silently not being found.
- Adding a run means adding a line to the cell-set node: honest
  provenance, not churn. Lit nodes still never carry run ids.
- Reverse lookups (which runs land on atlas node X) stay as an index
  derived from run results; taxonomy YAML is flushed on re-ingest, so
  atlas nodes cannot hold references.

**Until then**, the current mechanism is the route, and it remains the
fallback afterwards: `at_source_sets` → `resolve_run_for_source`, matching
dataset, target taxonomy and source label (with the short-term fixes in
§3: unreadable runs reported, "label not matched" separated from "no run").

## 5. Relation to the node-access principles and the LinkML store

- *Any node fact reachable from the node:* AT is reachable from the classical
  node (via the cell set) and from the atlas node (reverse index), with no
  mapping hypothesis required.
- *Stable things linked, versioned things looked up:* dataset, labelset,
  label and the curated correspondence are linked; AT runs stay looked up.
- *Mapping hypotheses consume evidence, don't own it:* fixes 1–2 above, then
  the path model. The lit → cell set edge is a correspondence link (curated,
  stable), not a hypothesis, so reaching AT through it is the intended path.
- *Loud failures:* fixes 3–4.
- *LinkML-generated store (longer term):* cell-set nodes, correspondence
  edges and `AnnotationTransferResultSet` are all schema instances, so a
  store generated from the schema gets them without bespoke code. Nothing
  here depends on that store; the short-term fixes work on today's files.

## 6. Open questions

1. Dataset store layout: one file per dataset with its cell sets, or one per
   cell set? How does it relate to `BulkDataset`?
2. Is PARTIAL better as `PartialOverlapMatch` or `closeMatch` by default?
3. How are correspondence edges marked so Stage B / gen-report skip them:
   endpoint `definition_basis`, a new edge field, or a separate edge list?
4. Should cell sets be identified by a CURIE-like key (dataset + labelset +
   value) that runs can be checked against, replacing exact string match?
5. Allen-to-Allen AT (e.g. HMBA BG → WMBv1) has CCN accessions on both
   sides; does it use the same path, with the source taxonomy node as the
   "cell set"?
6. F1 threshold for guaranteed edges in fix 1: AT-best only, or all above a
   floor?
