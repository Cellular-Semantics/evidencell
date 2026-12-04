# Differential expression as marker evidence: current state

Status note, as of 2026-12-02 (DE runs v2, #302). It records what is
possible now and what we learned building it. It is not a reference: field
meanings are in the schema (`DifferentialExpressionRun`, `RunCellSet`,
`CellSetSpec`, `MarkerSource`), how to fetch DE is in the skills, and how to
use DE in a workflow is in that workflow.

## What exists

- **Run store** `kb/de_runs/{run_id}/`: one run is a panel, cell sets from
  one scope and every comparison between them (`manifest.yaml`), the gene
  list of each comparison with a rank column per ranking fetched
  (`de_results.yaml`, one line per gene), and every tool call verbatim
  (`raw/`). Recipes `just import-de-run`, `just de-lookup`,
  `just de-refresh-genes`, `just check-de-runs` (`src/evidencell/de_runs.py`).
- **Cell sets are typed** (LABEL, FILTER, CELL_IDS, REST) with run-local
  ids. FILTER and CELL_IDS are in the schema for cap_skills#11 (DE on
  arbitrary cell sets); the cap importer writes LABEL and REST only, until
  cap-client supports more. A FILTER clause on tissue carries its UBERON
  term and matches on it; which CAP field exposes the term is not yet
  checked.
- **Expression comparison runs** (kind `EXPRESSION_COMPARISON`,
  `expr_results.yaml`: n_cells / n_detected / sum_expr per cell set and
  gene) are in the schema for cap_skills#12. The local importer writes
  them; CAP doesn't yet.
- **Local importer** (#318, `src/evidencell/local_de.py`, `just de-local`):
  a panel spec next to a retrieved dataset (`inputs/datasets/{dir}/de_panel.yaml`)
  names its matrices, per-cell metadata, LABEL and FILTER cell sets (FILTER
  with `exclude`) and comparisons. scanpy Wilcoxon on log1p(CPM), BH p,
  top N by score and by log fold change → a DE run; n_cells / n_detected /
  sum of CPM for every DE gene plus the markers of the declaring nodes → an
  expression run (explicit comparisons only: REST differs per foreground, so
  it can't key expression rows). Raw tables, the spec and FILTER cell ids
  go in `raw/`. Matrices may be delimited text, 10x mtx or h5ad, summed or
  stacked; labels may come from several tables joined on cell id, each
  with its origin (author or derived from expression); TPM is accepted.
  `--region-markers REGION` summarises every classical marker of a region.
- **CAP importer**: several `cap degs` outputs (cap-tools plugin) → one
  panel run. Every comparison must be fetched by every ranking used, with
  one labelset, limit, max p-value and seed, so a null rank means "not in
  that ranking's top list". A gene's values must agree across fetches and a
  comparison has one method, else the import is refused.
- **Gene ids**: the taxonomy's gene table (exact name, then CAP's Ensembl
  suffix on duplicated symbols, "Kctd16-51401" → ENSMUSG00000051401), then
  Translator (NodeNormalization for an Ensembl id with no NCBI record,
  Name Resolver for an unsettled name). Each row says where its ids came
  from; the manifest lists unresolved genes with a reason. CAP returning
  Ensembl ids directly is requested in cap_skills#16.
- **Marker citation**: `MarkerSource` with `evidence_type:
  DIFFERENTIAL_EXPRESSION`, `cell_set`, `comparator_set` (absent = the
  rest of the dataset) and `de_ranking`. The hook checks it resolves to a
  row ranked under that ranking, that comparator prose links only the
  comparator's accessions, and that no marker rests on DE alone.
- **Runs are never edited by hand**: the hook blocks every write under
  `kb/de_runs/`. Only `raw/` is hashed, so a hand-edited result would pass
  the run check; the importer and `refresh-genes` are the only writers.
- **Workflow use**: gen-report pass 1 step 3c (separating sibling
  candidates). Not a Stage B input.

## Observed so far

- WMBv1 on CAP is 16 partition datasets (project 803, datasets
  2361–2376), each with `class` / `subclass` / `supertype` / `cluster`
  labelsets whose labels match the taxonomy labels exactly. "All other
  cells" in one of them is the rest of that partition: say so in the REST
  cell set's description.
- Score and log fold change surface different genes (WMB cerebellar 314 vs
  315: Gabra6 rank 7 by score, 24 by logFC; ATN trial #295: Htr2a only by
  logFC, C1ql2 rank 1 by score but 10 by logFC). A citation records its
  ranking for this reason.
- The #295 trial (18 v1 runs) imports as one panel run of 9 comparisons in
  about 3,300 lines of YAML, against about 50,000 before.

## Next sources and open points

- Re-import #295's ATN runs as one panel run when that PR is reworked.
- Other sources: pseudo-DE from MapMyCells cluster means. It needs an
  importer; the run shape stays the same.
- Trial runs (PR #331, not merged): Bakken 2021 LGN and Phillips 2019
  projection systems. In Phillips, projection is confounded with library
  batch (each of Visual and Somatosensory comes from one batch); the spec
  adds within-batch comparisons. Check batch against labels before trusting
  vs-rest DE on any retrieved dataset.
- Pooled cell sets (e.g. the ATN parent spanning three supertypes) need
  FILTER/CELL_IDS support in cap-client (cap_skills#11) or a local DE
  importer.
- When cell sets become nodes (`planning/at_linking_proposal.md`), a
  cell-set node can reference its runs directly; spec lookup stays as the
  fallback and for atlas cell sets.
