# Spatial datasets (spatial-cell-positions)

WMB (`CCN20230722`) MERFISH datasets converted for the
`spatial-cell-positions` plugin (atlas-skills, pinned in `plugins.toml`).
One directory per dataset:

- `spec.json`: the conversion spec, copied unchanged from
  `atlas-skills/datasets/<id>/spec.json` at tag `spatial-cell-positions--v0.3.0` (unchanged at v0.4.0 and v0.5.0).
  Every assumption in it carries its evidence.
- `manifest.json`: written by `cell-positions convert` (source files with
  size and MD5, counts, coverage, CCF reference). Never edit by hand; the
  plugin's hook denies it.
- `qc.json`: written by `cell-positions qc` (split-half self-recovery).

| id | source |
|---|---|
| `yao2023-wmb-merfish` | Yao et al. 2023, MERFISH-C57BL6J-638850 (coronal) |
| `zhuang-abca-1` | Zhang et al. 2023, Zhuang-ABCA-1 (coronal) |
| `zhuang-abca-2` | Zhuang-ABCA-2 (coronal) |
| `zhuang-abca-3` | Zhuang-ABCA-3 (sagittal) |
| `zhuang-abca-4` | Zhuang-ABCA-4 (sagittal) |

The data root is `conf/spatial/` (gitignored), set as `CELL_POSITIONS_DATA`
in `.claude/settings.json`. Source tables sit there at their ABC Atlas S3
relative paths; converted h5ad files in `conf/spatial/converted/<id>.h5ad`.

## Rebuild

From the worktree root, with `cell-positions` standing for
`uvx --from "cell-positions @ https://github.com/Cellular-Semantics/atlas-skills/archive/refs/tags/pkg-cell-positions--v0.5.0.tar.gz#subdirectory=packages/cell-positions" cell-positions`:

```sh
export CELL_POSITIONS_DATA=conf/spatial
cell-positions fetch --spec spatial/<id>/spec.json   # add --mirror DIR to link an existing cache
cell-positions convert spatial/<id>/spec.json
cell-positions validate conf/spatial/converted/<id>.h5ad
cell-positions qc conf/spatial/converted/<id>.h5ad --out spatial/<id>/qc.json
```

`--mirror` links files from another cache in the same layout when their size
matches the release manifest (Brain_Cell_KG's
`src/scripts/cell_counts/resources/aba_cache/` is one). Linked files are
symlinks: if the mirror moves, fetch again without `--mirror`.

The source notes (Yao's 15 cells at CCF origin; Zhuang cells absent from the
CCF file, 8.1% of ABCA-1 and 13.9% of ABCA-2) and the reference round-trip
and self-recovery values are in atlas-skills `datasets/README.md`.
