# AT Run: Bakken 2021 mouse LGN, cluster × dissection → WMBv1 (CCN20230722)

Re-scores `../at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1/mmc_results.csv`
(no new mapping) under author cluster × author dissection labels for LP, GABA3,
GABA5 and GABA6. Thalamus cell-set analysis 2026-12-04, Q2 (LP / LD) and Q4
(LGv/IGL GABA). Results and the batch confound are in `manifest.yaml`.

```bash
C=kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1
R=kb/annotation_transfer_runs/at_run_20261204_bakken2021_lgn_dissection_mmc_wmbv1
.venv/bin/python -I $R/scripts/build_dissection_labels.py \
  inputs/datasets/GSE182211_bakken2021/GSE182211_mouse_LGN_2021_metadata.csv.gz $R/labels_dissection.json
just at-score ../$C/mmc_results.csv ../$R/labels_dissection.json ../$R/f1_matrix.csv
.venv/bin/python -I $R/scripts/summarise_label_distribution.py $C/mmc_results.csv $R/labels_dissection.json $R/label_distribution.tsv --top 6
uv run python -m evidencell.at_metrics migrate $R
just register-at-run
```

`scripts/summarise_label_distribution.py` is vendored unchanged from the cluster run.
