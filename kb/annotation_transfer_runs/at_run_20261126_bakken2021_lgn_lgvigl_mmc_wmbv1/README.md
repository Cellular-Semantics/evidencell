# AT Run: Bakken 2021 mouse LGv/IGL GABAergic clusters (GABA3-6 pooled) → WMBv1 (CCN20230722)

Status: scored, manifest written, run registered (`index.yaml`). Declared as
the `at_source_sets` entry of `lgv_igl_gabaergic_neuron` (SUBSET). No mapping
edges yet; F1 gate review pending.

Shares `mmc_results.csv` with
`../at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1/` (the published-label
run). No new MapMyCells run. That run's README has the full recipe (GEO fetch,
h5ad build, mapping).

**Amended 2026-12-01:** GABA2 removed from the pool (label renamed
"LGv/IGL GABA (GABA2-6)" → "LGv/IGL GABA (GABA3-6)", same run id, re-scored
from the same `mmc_results.csv`). Only 3 of GABA2's 26 cells came from the
LGv dissection, and 24/26 land in WMB 0465 ZI Pax6 Gaba_7 (F1 0.96, purity
1.0), so it is treated as likely zona incerta contamination. Its cells keep their
own label, "GABA2 (excluded; likely ZI)", so they stay in the purity
denominator and their row shows the ZI landing. It is also not declared on
`vlgn_gabaergic_neuron`. See `manifest.yaml` caveat (0); the
GABA2-6 numbers are in git history.

## Why this pool

Bakken et al. 2021 place their mouse GABA2-6 clusters outside dLGN, in IGL and
LGv (Figure 4C; text: "the mouse GABA2-6 types are not found in dLGN but are
located only in the adjacent thalamic nuclei; IGL, LGv, and LP"). The pool
follows that assignment, minus GABA2 (see above). Apart from the GABA2
exclusion, no WMBv1 output was used to choose it. The
label → paper-type key and the cluster × dissection table are in
`planning/content-notes/thalamus_bakken2021_labels.md`.

## Reproduction (from the clone root)

```bash
R=kb/annotation_transfer_runs/at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1
L=kb/annotation_transfer_runs/at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1
.venv/bin/python -I $L/scripts/build_lgvigl_labels.py $R/labels_cluster.json $L/labels_lgvigl.json
just at-score ../$R/mmc_results.csv ../$L/labels_lgvigl.json ../$L/f1_matrix.csv
.venv/bin/python -I $L/scripts/summarise_label_distribution.py \
  $R/mmc_results.csv $L/labels_lgvigl.json $L/label_distribution.tsv --top 4
uv run python -m evidencell.at_metrics migrate $L
just register-at-run
```

`scripts/summarise_label_distribution.py` is vendored unchanged from
`../at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1/scripts/`.

## Results (bootstrap ≥ 0.8)

| Source label | Level | Best WMB target | Coverage | Purity | F1 | Cells |
|---|---|---|---|---|---|---|
| LGv/IGL GABA (GABA3-6) | class | 12 HY GABA | 0.42 | 0.58 | 0.48 | 111 |
| | class | 20 MB GABA | 0.54 | 0.24 | 0.34 | 145 |
| | subclass | 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba | 0.54 | 1.00 | 0.70 | 143 |
| | subclass | 109 LGv-ZI Otx2 Gaba | 0.34 | 1.00 | 0.51 | 90 |
| | subclass | 101 ZI Pax6 Gaba | 0.08 | 0.43 | 0.13 | 20 |
| | supertype | 0840 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba_7 | 0.16 | 1.00 | 0.28 | 41 |

The pool splits mainly across two WMB subclasses (203, 109), each pure within
this dataset; 20 GABA5 cells land in 101 ZI Pax6 Gaba, alongside the
excluded GABA2 cells.

| Source label | Level | Best WMB target | Coverage | Purity | F1 | Cells |
|---|---|---|---|---|---|---|
| GABA2 (excluded; likely ZI) | subclass | 101 ZI Pax6 Gaba | 1.00 | 0.57 | 0.72 | 26 |
| | supertype | 0465 ZI Pax6 Gaba_7 | 0.92 | 1.00 | 0.96 | 24 |

Not declared on any node; recorded so the exclusion's evidence stays in
this run.
See `manifest.yaml` caveats.
