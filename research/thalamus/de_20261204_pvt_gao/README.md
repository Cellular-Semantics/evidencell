# DE for the Gao 2023 PVT nodes on WMBv1 (2026-12-04)

Two panel runs on CAP dataset 2365 (WMBv1 Thalamic excitatory neurons partition), cap-client 0.4.0,
`--limit 100 --max-pvalue 0.01 --seed 42`, both rankings (SCORE, LOG_FOLD_CHANGE):

| run | cell sets | comparisons |
|---|---|---|
| `kb/de_runs/de_run_20261204_wmb_th_supertype_0644_vs_0645` | supertypes 0644, 0645 (best AT targets of pPVT-biased / aPVT-biased) | 0644↔0645 (PAIRWISE) |
| `kb/de_runs/de_run_20261204_wmb_th_pvt_clusters_2621_2639_2624_2626` | clusters 2621, 2639, 2624, 2626 (best AT targets of PVT1-4) | all 12 pairs + each vs rest of the partition (PAIRWISE_AND_REST) |

Vs-rest: 2621 precomputed; 2639, 2624, 2626 on-demand (CAP had no precomputed DE). Never compare
logFC across methods. 2639 sits in subclass CM-IAD-CL-PCN Sema5b Glut, not PVT-PT Ntrk1 Glut.

`marker_ranks.md` lists every literature marker of the PVT nodes that appears in any comparison.

## What was cited (DE MarkerSources, only on markers with a literature source)

- pPVT: Esr1 and Col12a1, 0644 vs 0645 (logFC ranks 26, 16).
- PVT1: Esr1 vs rest (logFC 68) and vs 2624 (logFC 55); Drd2 vs 2624 (logFC 14).
- PVT2: Col12a1 vs rest (score 2) and vs 2621 (score 3); Pde3a vs 2626 (logFC 41); Calb1 vs 2621 (score 12).
- PVT3: Insrr vs rest (logFC 76) and vs 2639 (logFC 20).
- PVT4: Hcrtr1 vs rest (logFC 57); Npsr1 vs 2621 (logFC 20).

## Findings for the mapping follow-up

- Supertype direction agrees with the literature: pPVT markers (Esr1, Col12a1, Drd2, Pde3a) are up in
  0644; aPVT-cluster markers (Npsr1, Hcrtr1) up in 0645.
- Col12a1 is the strongest literature marker in the panel (2639 vs rest, rank 2 by score) but it is
  also up in 2621 vs 2624 (logFC rank 5), so 2621 and 2639 both carry it.
- Esr1 does not separate 2621 from 2639 (in neither direction's list).
- Insrr and Npsr1 are up in both 2624 and 2626 vs 2621/2639; nothing in the literature sets separates
  2624 from 2626 (2624 vs 2626 lists no PVT marker). PVT3/PVT4 may not be cleanly distinguishable at
  the WMB cluster level.
- Npffr1 is in no list. Hcrtr1 appears only vs rest and vs 2621. Check both with
  `cap-gene-expression` (pct detected) before reading their absence.
