# Inputs

`r5_shift.json` and `r5_validate.json` were copied from atlas-skills
`analyses/thalamus-colocation/results/`. They were produced by `r5_shift.py` and
`r5_validate.py` at commit `f63be55` on branch `thalamus-shift` (PR #88), with
0 uncommitted changes under `analyses/`.

The runs covered datasets `yao2023-wmb-merfish` and `zhuang-abca-1`, converted
with `cell-positions` 0.4.0. The specs are the ones in `spatial/` of this repo.

Commit `f63be55` (the neighbour test) had not been reviewed when these files were
copied. If PR #88 changes report 5's verdicts, rerun it and copy the results here
again.

## Step 2 data

Step 2 reads the converted h5ad files from the `spatial-cell-positions`
worktree's data root (`conf/spatial/`; rebuild steps in `spatial/README.md`),
passed in as `CELL_POSITIONS_DATA`. It reads expression from
`precomputed_stats_ABC_revision_230821.h5`, through `TaxonomyDB.expression`.
