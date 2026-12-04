# AT Run: Phillips 2019, Motor ∪ Somatosensory within joint clusters 2 and 4 → WMBv1

Pooled companion of `../at_run_20261204_phillips2019_projjoint_mmc_wmbv1/`.
The pool was chosen because the members landed alike there (FROM_RESULTS), so
read these numbers beside the members'. See `manifest.yaml`.

```bash
P=kb/annotation_transfer_runs/at_run_20261115_phillips2019_projection_mmc_wmbv1
M=kb/annotation_transfer_runs/at_run_20261204_phillips2019_projjoint_mmc_wmbv1
R=kb/annotation_transfer_runs/at_run_20261204_phillips2019_projjoint_pooled_mmc_wmbv1
.venv/bin/python -I $R/scripts/build_projjoint_pooled_labels.py $M/labels_projjoint.json $R/labels_projjoint_pooled.json
just at-score ../$P/mmc_results.csv ../$R/labels_projjoint_pooled.json ../$R/f1_matrix.csv
.venv/bin/python -I $R/scripts/summarise_label_distribution.py $P/mmc_results.csv $R/labels_projjoint_pooled.json $R/label_distribution.tsv --top 6
uv run python -m evidencell.at_metrics migrate $R
just register-at-run
```

| Label | Target | Coverage | Purity | F1 | Members' F1 at the same target |
|---|---|---|---|---|---|
| Motor or Somatosensory \| joint 2 | cluster 2663 (PO 0.68) | 0.68 | 0.97 | 0.80 | 0.52 / 0.61 |
| | supertype 0659 | 0.87 | 0.60 | 0.71 | 0.49 / 0.39 |
| Motor or Somatosensory \| joint 4 | cluster 2687 (VM 0.54) | 0.56 | 0.99 | 0.72 | 0.64 / 0.34 |
| | supertype 0666 | 0.84 | 0.76 | 0.80 | 0.73 / 0.24 |
