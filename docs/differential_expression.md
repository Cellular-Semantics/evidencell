# Differential expression as marker evidence

Differentially expressed genes (DEGs) are ordinary marker evidence: a gene
that separates a cell set from a stated comparator in a single-cell dataset.
This page covers where DE comes from, where it is stored, how a marker cites
it and how to read it.

## Where DE comes from

The `cap-tools` plugin (`cap-degs` skill; activate with `uv run cs-plugin sync`)
pulls DE that CAP (celltype.info) computes for the cell sets of a hosted
dataset. Read the skill before using a result.

**WMBv1 on CAP is 16 partition datasets**, not one atlas (project 803,
datasets 2361–2376: cerebellar neurons, thalamic excitatory neurons,
non_neuronal, …). Each has `class`, `subclass`, `supertype` and `cluster`
labelsets whose labels match the taxonomy labels exactly (e.g.
`314 CB Granule Glut`). So CAP's default comparator, "all other cells",
means the other cells **of that partition**, not of the whole atlas. Find a
partition with `cap datasets --name "Whole Mouse Brain"`.

## Where DE is stored: `kb/de_runs/{run_id}/`

A run is an immutable snapshot, like an annotation-transfer run: CAP
results depend on the server, the computation path and the seed, so they
can't be recomputed on demand.

```
kb/de_runs/{run_id}/
  manifest.yaml       DifferentialExpressionRun: dataset, labelset, taxonomy, tool,
                      sort_by, limit, max_pvalue, seed, date, missing cell sets
  de_results.yaml     DifferentialExpressionResultSet: one row per (cell set,
                      comparator, gene) with rank, logFC, score, p, computation
  raw/cap_degs.json   the tool output, verbatim
```

```sh
cap degs https://celltype.info/project/803/dataset/2364 --labelset subclass \
  --only "314 CB Granule Glut" --vs "315 DCO UBC Glut" --sort-by score --limit 50 > degs.json
just import-de-run degs.json --run-id de_run_20261201_wmb_cb_subclass_314_vs_315_score \
  --dataset https://celltype.info/project/803/dataset/2364 \
  --dataset-name "Whole Mouse Brain Taxonomy, Cerebellar neurons" \
  --dataset-scope "WMBv1 cerebellar neurons partition" \
  --taxonomy-id CCN20230722 --tool "cap-client 0.4.0 (cap degs)"
just de-lookup --accession CS20230722_SUBC_314 --vs CS20230722_SUBC_315 --sort-by SCORE
```

- `--taxonomy-id` resolves every label to a taxonomy accession (an unknown
  label stops the import) and gene names to NCBI gene IDs where one gene
  matches.
- Importing never overwrites a run. A new retrieval is a new run id
  (`de_run_<YYYYMMDD>_<dataset>_<what>`).
- Nothing is written to `kb/taxonomy/`, so re-ingesting or rebuilding a
  taxonomy cannot remove DE.
- `de-lookup` reports `NO_RUN` when no run holds the cell set and
  comparator. It refuses to choose when runs differ in ranking: pass
  `--sort-by`.

## How a marker cites DE

On a classical node, DE from the source study's own dataset is a
`MarkerSource` like any other, next to literature sources for the same
gene:

```yaml
- name_in_source: Gabra6
  ncbi_gene_id: NCBIGene:14399
  symbol: Gabra6
  sources:
    - marker_type: TRANSCRIPT
      method: "in situ hybridisation"
      scope: "adult mouse cerebellum"
      comparator: "other cerebellar cortical neurons"
      quote_key: "..."
      ref: "PMID:..."
    - marker_type: TRANSCRIPT
      evidence_type: DIFFERENTIAL_EXPRESSION
      method: "CAP differential expression"
      dataset_accession: "https://celltype.info/project/.../dataset/..."
      labelset: "cell_type"
      source_label: "Granule cells"
      comparator: "other cells of [Purkinje cell](CL:0000121) ..."
      scope: "adult mouse cerebellum, <study> scRNA-seq"
      ref: "https://doi.org/..."
```

- The numbers are not copied onto the node. `dataset_accession`,
  `labelset`, `source_label` and `comparator` are the key a run is looked
  up by, so a new run never churns KB YAML.
- `ref` is the dataset's publication.
- `scope` is the sample: species, age, region, dataset.
- `comparator` is what the gene separates the type from. It applies to
  literature markers too, whenever the source states it, and stays empty
  when the source doesn't say.

**Identifier links.** Write identifiers in `comparator` as Markdown links,
`[name](ID)`. The pre-edit hook checks each atlas accession against the
taxonomy (the name must match the node's label) and each ontology term
against OAK (the name must match the label or a synonym, plural allowed).
URLs are accepted unchecked, and an ID the hook can't look up is listed
under "Checks NOT run". Examples:
`other cells of subclass [315 DCO UBC Glut](CS20230722_SUBC_315)`,
`other [interneurons](CL:0000099) in [CA1](UBERON:0003881)`.

Atlas-side DE (an atlas node against a sibling) is not stored on the atlas
node. It lives in the run store and is read with `de-lookup` where it is
used.

## How to read DE

- **The comparator decides what DE means.** Against all other cells, DE
  mostly shows lineage. To separate close types, compare them with each
  other (`--vs`), in both directions.
- **Absent from a DE list is not shown absent.** Lists are ranked and
  truncated. Gabra6 separates granule cells from UBCs (rank 7 by score),
  but by logFC it sits at rank 24, behind a block of near-ceiling
  artefacts. Check expression with `TaxonomyDB.expression()` before
  treating a missing gene as evidence against.
- **Say which ranking a list came from.** By logFC and by score can tell
  different stories. Near-ceiling logFC values (~26–30) are low-expression
  artefacts: read the tier below the jump, and cross-check with `score`.
- **Never compare logFC across `computation` values** (PRECOMPUTED vs
  ON_DEMAND): on-demand values run to ~30 where precomputed ones top out
  near 9.
- DE does not feed Stage B scoring. `TaxonomyDB.expression()` stays the
  source of atlas expression values.
