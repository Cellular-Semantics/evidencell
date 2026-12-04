# AT Run: Phillips 2019, projection × joint cluster → WMBv1 (CCN20230722)

Re-scores the MapMyCells output of
`../at_run_20261115_phillips2019_projection_mmc_wmbv1/` (no new mapping)
under labels that cross two author-deposited columns of GEO:GSE133912:
`Projection` (retrograde target) and `joint_cluster` (the authors' clustering
of all five systems together, Fig 5a). Only Motor- and Somatosensory-projecting
cells in joint clusters 1, 2 and 4 get their own label; all other cells are
"other". Question (thalamus cell-set analysis, 2026-12-04, Q1): do M1- and
S1-projecting cells of the same transcriptomic profile land in different
WMBv1 types?

## Reproduction (from the clone root)

```bash
P=kb/annotation_transfer_runs/at_run_20261115_phillips2019_projection_mmc_wmbv1
R=kb/annotation_transfer_runs/at_run_20261204_phillips2019_projjoint_mmc_wmbv1
.venv/bin/python -I $R/scripts/build_projjoint_labels.py \
  inputs/datasets/GSE133912_phillips2019/GSE133912_thal_singlecell_metadata.csv.gz $R/labels_projjoint.json
just at-score ../$P/mmc_results.csv ../$R/labels_projjoint.json ../$R/f1_matrix.csv
.venv/bin/python -I $R/scripts/summarise_label_distribution.py \
  $P/mmc_results.csv $R/labels_projjoint.json $R/label_distribution.tsv --top 6
uv run python -m evidencell.at_metrics migrate $R
just register-at-run
```

`scripts/summarise_label_distribution.py` is vendored unchanged from the
projection run.

## Results (bootstrap ≥ 0.8; share of each label's cells)

| Label | n | Main supertype | Main clusters (WMB MERFISH nucleus) |
|---|---|---|---|
| Motor \| joint 1 | 63 | 0666 70% | 2686 38% (VAL), 2683 27% (VAL), 2648 27% (VPM/PO) |
| Somatosensory \| joint 1 | 80 | 0654 80% | 2649 34% (VPM), 2648 34% (VPM/PO) |
| Motor \| joint 2 | 157 | 0659 76% | 2663 45% (PO), 2662 20% (LP/PO), 2648 12% |
| Somatosensory \| joint 2 | 133 | 0659 68% | 2663 67% (PO), 2648 20%, 2662 8% |
| Motor \| joint 4 | 190 | 0666 87% | 2687 45% (VM), 2683 18%, 2686 8%, 2695 8% |
| Somatosensory \| joint 4 | 66 | 0666 61% | 2687 49% (VM), 2695 18% |

Joint 2 and joint 4: the two projections land alike. Joint 1: they part
(VAL-like vs VPM-like). Per-label purity at shared targets is split between
the two projections (see manifest caveat 1). The pooled joint-2 and joint-4
sets are scored in `at_run_20261204_phillips2019_projjoint_pooled_mmc_wmbv1`.
