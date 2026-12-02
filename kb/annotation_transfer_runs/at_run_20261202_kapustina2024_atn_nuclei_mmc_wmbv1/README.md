# AT Run: Kapustina 2024 ATN, per-nucleus labels → WMBv1 (CCN20230722)

Status: scored, manifest written, run registered. `at_source_sets` are
proposed on the AD / AV / AM nodes. F1 gate review is pending (draft PR).

This run re-scores `../at_run_20261117_kapustina2024_atn_mmc_wmbv1/mmc_results.csv`
under DERIVED per-nucleus labels. The labels re-create the paper's clusters
from its own markers. No new MapMyCells run was made.

## Why derived labels

There are no per-cell cluster labels anywhere public:

- GEO:GSE227627 has counts and well metadata only.
- The figshare code (doi:10.6084/m9.figshare.25091150) reads an undeposited
  `clusterRes04.rds`.
- The portal (scrnaseq.janelia.org/atn) serves cluster means only.

## Derivation (`scripts/derive_kapustina2024_nucleus_labels.py`)

1. **QC**, as stated in the paper's STAR Methods: Olig1 = Olig2 = 0,
   Snap25 ≥ 10 counts, mt < 5%, nFeature ≥ 1500. 697 cells pass; the paper
   reports 696.
2. **Clustering**, approximating the paper's Seurat v4 steps: Pearson
   residuals, 2,000 HVG, 10 PCs, k=20, Leiden resolution 0.6, seed 0. This
   gives 7 clusters.
3. **Naming**, from the paper's markers only:

   | Label | Markers |
   |---|---|
   | AD | C1ql2, Slc17a7 |
   | AV | Gjc1, Myo5c |
   | AM | Rreb1, Foxp1 |
   | peri-ATN | Necab1, Calb2 |

   Each cluster takes the marker pair with the highest z-scored module
   score, with a margin of 0.5. Same-named clusters are merged.
4. **Freeze.** `labels_nuclei.json` (sha256 `65785b02…`) was committed (a6761c4)
   before any WMB output was read.

## Validation (no WMB data)

- **Held-out markers**: the paper's 34 additional Xenium-panel markers.
  - 33/34 are highest in the expected label. Khdrbs2 (AM) is highest in AD.
  - 32/34 are also significant at Bonferroni p < 0.05. Ccdc151 is barely
    detected.
  - See `heldout_marker_validation.tsv`.
- **Foxp2** (Discussion: AV-selective) fails. It is highest in AM and
  peri-ATN.
- **Robustness**: `robustness.tsv` covers 100 settings (resolution 0.4–0.8,
  8–15 PCs, 5 seeds).
  - AD is 39–40 cells in every setting.
  - Median ARI is 0.79, and 0.95 at the paper's settings.
  - The AM / peri-ATN boundary is the soft one.

## Results (supertype, bootstrap ≥ 0.8)

| Label | n | Best supertype | Coverage | Purity | F1 |
|---|---|---|---|---|---|
| AD | 39 | 0641 AD Serpinb7 Glut_1 | 0.95 | 0.97 | 0.96 |
| AV | 379 | 0642 AV Col27a1 Glut_1 | 0.96 | 0.98 | 0.97 |
| AM | 150 | 0662 TH Prkcd Grin2c Glut_9 | 0.80 | 0.84 | 0.82 |
| peri-ATN | 129 | 0652 CM-IAD-CL-PCN Sema5b Glut_4 | 0.41 | 0.71 | 0.52 |

`label_distribution.tsv` gives the full per-label spread with WMB MERFISH
nucleus annotation. It was produced by
`../at_run_20261117_kapustina2024_atn_mmc_wmbv1/scripts/summarise_label_distribution.py`
with `--top 6`.

## Reproduction (from the clone root)

```bash
D=annotation_transfer/inputs/datasets/kapustina2024_atn   # GEO files: see the sibling run's README
R=kb/annotation_transfer_runs/at_run_20261117_kapustina2024_atn_mmc_wmbv1
N=kb/annotation_transfer_runs/at_run_20261202_kapustina2024_atn_nuclei_mmc_wmbv1
# scratch env: scanpy==1.13.0 anndata==0.13.4 scikit-learn==1.9.1 leidenalg igraph tabulate
$ENV/bin/python -I $N/scripts/derive_kapustina2024_nucleus_labels.py \
  $D/GSE227627_merged_counts.txt.gz $D/GSE227627_metadata.txt.gz $N
just at-score ../$R/mmc_results.csv ../$N/labels_nuclei.json ../$N/f1_matrix.csv
.venv/bin/python -I $R/scripts/summarise_label_distribution.py \
  $R/mmc_results.csv $N/labels_nuclei.json $N/label_distribution.tsv --top 6
just migrate-at-metrics && just register-at-run
```
