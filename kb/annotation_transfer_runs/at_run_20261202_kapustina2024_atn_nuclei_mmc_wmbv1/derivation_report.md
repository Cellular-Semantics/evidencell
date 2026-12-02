# Kapustina 2024 ATN: derived nucleus labels

DERIVED by `scripts/derive_kapustina2024_nucleus_labels.py` (no WMBv1 output read).

- QC-passed cells: 697 (paper: 696)
- clusters (Leiden res 0.6, 10 PCs, seed 0): 7
- labels: {'AV': 379, 'AM': 150, 'peri-ATN': 129, 'AD': 39}
- labels_nuclei.json sha256 `65785b02e4521ea1d0735890186f3a92dd185a43d4216be494efacbaf5a07311`
- held-out markers: 33/35 highest in the expected label, 32/35 also Bonferroni p < 0.05
- robustness (100 settings): median ARI 0.791, min 0.496; median same-label fraction 0.924

## Cluster naming (published markers only)

|    |   n_cells |    AD |    AV |    AM |   peri-ATN | name     |
|---:|----------:|------:|------:|------:|-----------:|:---------|
|  0 |       150 | -0.49 | -0.68 |  2.24 |       0.53 | AM       |
|  1 |       129 | -0.33 | -1.05 |  0.42 |       2.2  | peri-ATN |
|  2 |       122 | -0.44 |  0.49 | -0.5  |      -0.61 | AV       |
|  3 |       102 | -0.2  |  0.76 | -0.71 |      -0.71 | AV       |
|  4 |        97 | -0.46 |  0.97 | -0.39 |      -0.7  | AV       |
|  5 |        58 | -0.51 |  0.81 | -0.27 |      -0.43 | AV       |
|  6 |        39 |  2.43 | -1.31 | -0.79 |      -0.27 | AD       |
