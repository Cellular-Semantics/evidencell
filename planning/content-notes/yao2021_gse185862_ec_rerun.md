# Yao 2021 (GEO:GSE185862) AT: re-run including entorhinal cells

Status: open (2026-12-01, from #288).

## Why

Seven hippocampus AT evidence items carried Yao 2021 SSv4 figures from an AT
session whose output was never stored. Commit b35d7c5c (2026-04-27) describes
it as 12,915 cells. The stored run `at_run_20260508_yao2021_hpf_ssv4_mmc_wmbv1`
has 6,398 cells and almost no entorhinal cells (its only ENT label,
`L2/3 IT ENTl`, has 2 cells).

The consistency check added in #288 found them: the labels aren't in the run,
or the per-level F1 differs from it.

## What was done

| Node | Edge | Action |
|---|---|---|
| ec_layer3_pyramidal_cell_hippocampus | → SUPT_0036 (HIGH), → SUPT_0037 | edges removed; node note added |
| ec_layer2_stellate_cell_hippocampus | → SUPT_0042 | edge removed; node note added |
| ec_layer2_pyramidal_cell_hippocampus | → SUPT_0052 | edge removed; node note added |
| subicular_pyramidal_cell_hippocampus | → SUPT_0096 | refreshed from the stored run: 33 cells, subclass F1 0.930, no SUPT_0096 row; supports SUPPORT → PARTIAL |
| dg_semilunar_granule_cell_hippocampus | → SUPT_0137 | refreshed: F1 0.946 (was 0.935) |
| hpc_glu_dopa_receptor_pyramidal_hippocampus | → SUPT_0069 | refreshed: n=1590, F1 0.790 (was n=1704, 0.744) |

The six affected summary reports carry a notice at the top. The atlas stubs
SUPT_0036, SUPT_0037 and SUPT_0042 are kept because those reports cite them.

## To do

1. Retrieve GSE185862 SSv4 with the entorhinal subclasses (`L3 IT ENT`,
   `L2 IT ENTl`, `L2 IT ENTm`, …) and run `workflows/annotation-transfer.md`.
   Store it as a new run; don't overwrite the existing one.
2. Declare the sources in `at_source_sets` on the three EC nodes (and on
   subicular for `SUB-ProS`) with the run's exact labels.
3. Re-map the EC nodes (`map-cell-type`) and regenerate the six reports
   (`gen-report`). The confidence of the subicular → SUPT_0096 edge needs
   re-judging in that pass.
