# Differential expression as marker evidence: current state

Status note, as of 2026-12-01. It records what is possible now and what we
learned building it. It is not a reference: field meanings are in the
schema (`MarkerSource`, `DifferentialExpressionRun`,
`DifferentialExpressionResultSet`), how to fetch DE is in the skills, and
how to use DE in a workflow is in that workflow.

## What exists

- **Run store** `kb/de_runs/{run_id}/` (manifest, `de_results.yaml`, raw
  tool output), source-neutral. Recipes `just import-de-run`, `just de-lookup`
  (`src/evidencell/de_runs.py`).
- **One importer**: `cap degs` output from the `cap-tools` plugin (#277).
  Find a dataset with the `cap-datasets` skill; fetch DE with `cap-degs`,
  whose interpretation notes apply to every use.
- **Marker citation**: `MarkerSource` with `evidence_type:
  DIFFERENTIAL_EXPRESSION` and a `comparator`; the pre-edit hook checks
  `[name](ID)` links in comparators.
- **Workflow use**: gen-report pass 1 step 3c (separating sibling
  candidates). Not a Stage B input.

## Observed so far

- WMBv1 on CAP is 16 partition datasets (project 803, datasets
  2361–2376), each with `class` / `subclass` / `supertype` / `cluster`
  labelsets whose labels match the taxonomy labels exactly. "All other
  cells" in one of them is the rest of that partition. Recorded per run in
  `dataset_scope`.
- Example runs: WMB cerebellar subclass 314 Granule vs 315 UBC, ranked by
  log fold change and by score. Gabra6 separates them at rank 7 by score but
  sits at rank 24 by log fold change, behind a block of near-ceiling values:
  the ranking used changes what a short list shows.

## Next sources and open points

- Other sources: DE computed locally (e.g. Seurat or scanpy on a dataset
  retrieved for annotation transfer), and pseudo-DE from MapMyCells cluster
  means (draft in `evidencell_wt/deg_marker_scoring_ticket.md`). Each needs
  an importer; the run shape stays the same.
- Cell sets of non-taxonomy datasets are identified by dataset, labelset and
  label. When cell sets become nodes (`planning/at_linking_proposal.md` on
  #286), a cell-set node references its DE runs directly, validated on
  write (the run's dataset and the node's label match), as for AT runs.
  Until then `de_runs.lookup` by cell set and comparator is the route; it
  stays as the fallback, and is always the route for atlas cell sets,
  whose taxonomy YAML is flushed on re-ingest.
- No content yet cites DE from a source study's own dataset.
