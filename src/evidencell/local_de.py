"""
Within-dataset DE and expression summaries computed locally (#318).

A panel spec (YAML, kept next to the retrieved data under inputs/datasets/)
names a dataset's matrices and per-cell metadata, the cell sets to compare
(LABEL or FILTER over the authors' metadata columns) and the comparisons.
:func:`import_panel` computes them with scanpy and stores two runs in
kb/de_runs/, in the same panel shape as the ``cap degs`` importer:

- a DIFFERENTIAL_EXPRESSION run: Wilcoxon (``rank_genes_groups``) per
  comparison on log1p(CPM), Benjamini-Hochberg adjusted p-values, the top
  ``limit_per_ranking`` genes by score and by log fold change among genes
  with adjusted p <= ``max_pvalue``;
- an EXPRESSION_COMPARISON run: n_cells, n_detected (count > 0) and the sum
  of CPM per cell set, for every gene in the DE lists plus the requested
  genes (the literature markers of the nodes that declare the dataset). REST
  is per foreground, so it can't key expression rows: this run holds only the
  comparisons between explicit cell sets.

Raw output (the per-comparison tables the results are built from, the spec
itself and the cell ids each FILTER resolved to) is stored in each run's
raw/. Runs are immutable; re-running makes new runs.

Spec::

    dataset_accession: GEO:GSE182211
    dataset_name: Bakken 2021 mouse LGN, SMART-seq v4
    taxon: NCBITaxon:10090
    gene_table: CCN20230722          # taxonomy whose gene table resolves names
    matrices:                        # summed (e.g. exon + intron counts)
      - inputs/datasets/GSE182211_bakken2021/GSE182211_mouse_LGN_2021_exon-matrix.csv.gz
    orientation: genes_by_cells      # or cells_by_genes (delimited text only)
    metadata: inputs/datasets/GSE182211_bakken2021/GSE182211_mouse_LGN_2021_metadata.csv.gz
    cell_id_column: sample_name      # null: the metadata's first column
    drop_genes: ["^ERCC-"]           # regexes; matching genes are removed first

Matrices and label tables (paths relative to the repo root, or absolute):

- ``combine: sum`` (default) adds matrices with the same cells and genes;
  ``combine: concat`` stacks matrices of different cells (same genes), e.g.
  Li 2020's TRN / non-TRN / patch TPM files.
- A matrix is a path, read by suffix: ``.csv`` comma-, ``.tsv`` / ``.txt``
  tab-delimited (optionally ``.gz``), ``.h5ad`` (X, or ``layer``), or a mapping
  ``{path, format: mtx, barcodes, genes, gene_column}`` for a 10x triplet
  (``gene_column`` 0-based, default 1: the symbol). A delimited matrix may
  be a mapping too: ``orientation``, ``index_column`` (the column naming
  rows, default the first) and ``drop_columns`` (other label columns, e.g.
  Kapustina 2024's gene_id beside gene_name).
- ``units: counts`` (default), ``tpm`` or ``ln1p_tpm`` (ln(TPM+1), as Li
  2020's GEO "TPM" files are: undone with expm1 first). All are scaled to
  a total of 1e6 per cell before log1p; for TPM that is close to the
  identity. Recorded in each comparison's method. Detection (n_detected)
  is value > 0 in every case.
- ``metadata`` is one table or a list. Each is a path or ``{path,
  cell_id_column, columns, origin, notes}``; tables are joined on cell id.
  Every matrix cell must be in at least one table; a cell missing from a
  table gets an empty value in its columns (which no clause matches).
  Values are read as text, exactly as written. ``origin`` (AUTHOR, DERIVED_GROUPING,
  DERIVED_FROM_EXPRESSION) and ``notes`` say where a table's labels came
  from; they are kept in the stored spec. Expression on a
  DERIVED_FROM_EXPRESSION label is not a test of the genes used to derive
  it.
    scope_exclude:                   # cells left out of the scope (and of REST)
      - {labelset: cluster_label, label: Low Quality}
    rest_description: All other cells of the dataset except "Low Quality".
    cell_sets:
      - {id: lgd, kind: LABEL, labelset: cluster_label, label: LGd}
      - {id: lgd_shell, kind: FILTER, where: [{labelset: cluster_label, label: LGd},
                                              {labelset: dissection_roi, label: dLGN - Shell}]}
    vs_rest: [lgd]                   # each against the rest of the scope
    pairwise: [[lgd_core, lgd_shell]]   # each against each, within a group
    comparisons: []                  # explicit {foreground, background} pairs
    limit_per_ranking: 100
    max_pvalue: 0.01
"""

from __future__ import annotations

import gzip
import hashlib
import json
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import yaml

from evidencell import de_runs, paths
from evidencell.de_runs import DE, EXPR, RANK_FIELD, REST_ID, DERunError

RANKINGS = ("SCORE", "LOG_FOLD_CHANGE")
# units → how the method names the scaled values
UNITS = {"counts": "CPM", "tpm": "TPM rescaled to 1e6", "ln1p_tpm": "TPM (from ln(TPM+1)) rescaled to 1e6"}
_ID_RE = re.compile(r"^[a-z0-9_]+$")


# ── Spec and data ────────────────────────────────────────────────────────────


def read_spec(path: Path) -> dict:
    spec = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    for key in ("dataset_accession", "matrices", "metadata", "cell_sets"):
        if not spec.get(key):
            raise DERunError(f"{path}: panel spec needs {key!r}.")
    if spec.get("orientation", "genes_by_cells") not in ("genes_by_cells", "cells_by_genes"):
        raise DERunError(f"{path}: orientation must be genes_by_cells or cells_by_genes.")
    if spec.get("combine", "sum") not in ("sum", "concat"):
        raise DERunError(f"{path}: combine must be sum or concat.")
    if spec.get("units", "counts") not in UNITS:
        raise DERunError(f"{path}: units must be one of {sorted(UNITS)}.")
    ids = [cs.get("id") for cs in spec["cell_sets"]]
    bad = [i for i in ids if not (i and _ID_RE.match(i)) or i == REST_ID or "_vs_" in (i or "")]
    if bad or len(set(ids)) != len(ids):
        raise DERunError(f"{path}: cell set ids must be unique, match [a-z0-9_]+, not contain "
                         f"'_vs_' (comparison ids join two of them with it) and not be "
                         f"{REST_ID!r}: {ids}.")
    for cs in spec["cell_sets"]:
        if cs.get("kind") not in ("LABEL", "FILTER"):
            raise DERunError(f"{path}: cell set {cs['id']!r}: kind must be LABEL or FILTER.")
    return spec


def comparisons_of(spec: dict) -> list[tuple[str, str]]:
    """(foreground, background) pairs, background REST_ID for vs-rest."""
    ids = {cs["id"] for cs in spec["cell_sets"]}
    pairs: list[tuple[str, str]] = [(fg, REST_ID) for fg in spec.get("vs_rest") or []]
    for group in spec.get("pairwise") or []:
        pairs += [(a, b) for a in group for b in group if a != b]
    pairs += [(c["foreground"], c["background"]) for c in spec.get("comparisons") or []]
    unknown = sorted({x for p in pairs for x in p if x != REST_ID and x not in ids})
    if unknown:
        raise DERunError(f"comparisons name cell sets the spec doesn't define: {unknown}.")
    if not pairs:
        raise DERunError("the spec defines no comparisons.")
    return list(dict.fromkeys(pairs))


def _sep(path: Path) -> str:
    name = path.name.removesuffix(".gz")
    if name.endswith(".csv"):
        return ","
    if name.endswith((".tsv", ".txt")):
        return "\t"
    raise DERunError(f"{path}: can't tell the delimiter from the suffix (.csv, .tsv, .txt).")


def _read_matrix(entry, spec: dict, root: Path):
    """(cells x genes sparse float32 matrix, cell ids, gene names) of one matrix entry."""
    import numpy as np
    import pandas as pd
    from scipy import io, sparse

    entry = {"path": entry} if isinstance(entry, str) else dict(entry)
    path = root / entry["path"]
    if entry.get("format") == "mtx":
        for key in ("barcodes", "genes"):
            if not entry.get(key):
                raise DERunError(f"{path}: an mtx matrix needs {key!r}.")
        x = sparse.csr_matrix(io.mmread(str(path)).T, dtype=np.float32)   # 10x: genes x cells
        cells = pd.read_csv(root / entry["barcodes"], sep="\t", header=None)[0].astype(str)
        genes = pd.read_csv(root / entry["genes"], sep="\t", header=None)
        col = int(entry.get("gene_column", 1))
        names = genes[col if col < genes.shape[1] else 0].astype(str)
        if x.shape != (len(cells), len(names)):
            raise DERunError(f"{path}: matrix {x.shape} doesn't match {len(cells)} barcodes "
                             f"x {len(names)} genes.")
        return x, list(cells), list(names)
    if path.name.endswith(".h5ad"):
        import anndata as ad

        a = ad.read_h5ad(path)
        x = a.layers[entry["layer"]] if entry.get("layer") else a.X
        names = (a.var[entry["gene_column"]] if entry.get("gene_column") else a.var_names)
        return (sparse.csr_matrix(x, dtype=np.float32), list(a.obs_names.astype(str)),
                list(pd.Index(names).astype(str)))
    if entry.get("index_column"):
        df = pd.read_csv(path, sep=_sep(path)).set_index(entry["index_column"])
    else:
        df = pd.read_csv(path, sep=_sep(path), index_col=0)
    df = df.drop(columns=list(entry.get("drop_columns") or []))
    if entry.get("orientation", spec.get("orientation", "genes_by_cells")) == "genes_by_cells":
        df = df.T
    return (sparse.csr_matrix(df.to_numpy(dtype=np.float32)), list(df.index.astype(str)),
            list(df.columns.astype(str)))


def _combine(parts: list, how: str, entries: list):
    """Sum matrices of the same cells and genes, or stack matrices of different cells."""
    from scipy import sparse

    x, cells, genes = parts[0]
    for (px, pcells, pgenes), entry in zip(parts[1:], entries[1:]):
        if pgenes != genes:
            raise DERunError(f"{entry}: genes differ from the first matrix.")
        if how == "sum":
            if pcells != cells:
                raise DERunError(f"{entry}: cells differ from the first matrix.")
            x = x + px
        else:
            if set(pcells) & set(cells):
                raise DERunError(f"{entry}: shares cells with an earlier matrix; "
                                 "concat needs distinct cells.")
            x = sparse.vstack([x, px], format="csr")
            cells = cells + pcells
    return x, cells, genes


def _metadata(spec: dict, root: Path, cells: list[str]):
    """obs for ``cells``: every table joined on cell id, NA where a table lacks a cell."""
    import pandas as pd

    tables = spec["metadata"] if isinstance(spec["metadata"], list) else [spec["metadata"]]
    obs = pd.DataFrame(index=pd.Index(cells, name=None))
    covered = pd.Series(False, index=obs.index)
    for i, table in enumerate(tables):
        table = {"path": table} if isinstance(table, str) else dict(table)
        path = root / table["path"]
        # As text: a numeric column read as numbers turns 3 into "3.0" once
        # the join adds gaps, and "NA" or "None" would be read as missing.
        meta = pd.read_csv(path, sep=_sep(path), dtype=str, keep_default_na=False)
        if i == 0 and spec.get("cell_id_column") and not table.get("cell_id_column"):
            table["cell_id_column"] = spec["cell_id_column"]
        id_col = table.get("cell_id_column") or meta.columns[0]
        meta = meta[meta[id_col].str.strip() != ""]     # blank trailing rows (Kapustina 2024)
        meta = meta.set_index(id_col)
        meta.index = meta.index.astype(str)
        if meta.index.duplicated().any():
            raise DERunError(f"{path}: cell ids repeat in {id_col!r}.")
        if table.get("columns"):
            meta = meta[list(table["columns"])]
        clash = sorted(set(meta.columns) & set(obs.columns))
        if clash:
            raise DERunError(f"{path}: columns {clash} are in an earlier table too.")
        covered |= obs.index.isin(meta.index)
        obs = obs.join(meta, how="left")
    if not covered.all():
        missing = list(obs.index[~covered][:3])
        raise DERunError(f"{int((~covered).sum())} matrix cells are in no metadata table, "
                         f"e.g. {missing}.")
    return obs.fillna("").astype(str)


def load_dataset(spec: dict, root: Path | None = None):
    """AnnData of the matrices (summed or stacked), obs = the metadata tables
    joined on cell id, scope exclusions applied."""
    import anndata as ad
    import numpy as np
    import pandas as pd

    root = root or paths.repo_root()
    entries = spec["matrices"]
    x, cells, genes = _combine([_read_matrix(e, spec, root) for e in entries],
                               spec.get("combine", "sum"), entries)
    if len(set(genes)) != len(genes):
        # 10x gene symbols repeat; keep the first of each, as Seurat does.
        first = ~pd.Index(genes).duplicated()
        x, genes = x[:, first], [g for g, k in zip(genes, first) if k]
    keep_genes = np.ones(len(genes), dtype=bool)
    for pattern in spec.get("drop_genes") or []:
        keep_genes &= ~pd.Index(genes).str.match(pattern)
    adata = ad.AnnData(X=x[:, keep_genes], obs=_metadata(spec, root, cells),
                       var=pd.DataFrame(index=pd.Index(genes)[keep_genes]))
    if spec.get("units") == "ln1p_tpm":
        adata.X = adata.X.expm1()
    keep = np.ones(adata.n_obs, dtype=bool)
    for clause in spec.get("scope_exclude") or []:
        keep &= ~_clause_mask(adata, clause)
    return adata[keep].copy()


def _clause_mask(adata, clause: dict):
    col = clause["labelset"]
    if col not in adata.obs:
        raise DERunError(f"metadata has no column {col!r}.")
    mask = (adata.obs[col] == str(clause["label"])).to_numpy()
    if not mask.any():
        raise DERunError(f"no cell has {col} == {clause['label']!r}.")
    return mask


def cell_masks(adata, spec: dict) -> dict:
    """Boolean mask per cell set. A FILTER's clauses intersect; its exclude
    lists other cell sets of the spec, whose cells are removed."""
    import numpy as np

    defs = {cs["id"]: cs for cs in spec["cell_sets"]}
    masks: dict = {}

    def mask_of(sid: str, stack: tuple = ()):
        if sid in masks:
            return masks[sid]
        if sid not in defs:
            raise DERunError(f"exclude names {sid!r}, which the spec doesn't define.")
        if sid in stack:
            raise DERunError(f"exclude cycle: {' → '.join(stack + (sid,))}.")
        cs = defs[sid]
        clauses = ([{"labelset": cs["labelset"], "label": cs["label"]}]
                   if cs["kind"] == "LABEL" else cs.get("where") or [])
        if not clauses:
            raise DERunError(f"cell set {sid!r} has no clauses.")
        mask = np.ones(adata.n_obs, dtype=bool)
        for clause in clauses:
            mask &= _clause_mask(adata, clause)
        for ex in cs.get("exclude") or []:
            mask &= ~mask_of(ex, stack + (sid,))
        if not mask.any():
            raise DERunError(f"cell set {sid!r} is empty.")
        masks[sid] = mask
        return mask

    for sid in defs:
        mask_of(sid)
    return masks


def _with_excludes(spec: dict, ids: set[str]) -> set[str]:
    """ids plus every cell set they exclude, transitively (a run must define them)."""
    defs = {cs["id"]: cs for cs in spec["cell_sets"]}
    out, todo = set(), list(ids)
    while todo:
        sid = todo.pop()
        if sid not in out:
            out.add(sid)
            todo += defs[sid].get("exclude") or []
    return out


# ── KB markers to summarise ──────────────────────────────────────────────────

MARKER_FIELDS = ("defining_markers", "neuropeptides", "negative_markers")


def _marker_names(node: dict, skipped: list[str] | None = None) -> set[str]:
    """Official symbols of a node's classical markers. A marker with no symbol
    names no gene (CLAUDE.md, gene identity): it is never matched by its
    source wording, only listed in ``skipped``."""
    out = set()
    for fld in MARKER_FIELDS:
        for m in node.get(fld) or []:
            m = {"name_in_source": m} if isinstance(m, str) else m
            if m.get("symbol"):
                out.add(m["symbol"])
            elif skipped is not None:
                skipped.append(f"{node.get('id')}: {m.get('name_in_source')!r}")
    return out


def _warn_skipped(skipped: list[str]) -> None:
    if skipped:
        print(f"WARNING: {len(skipped)} marker(s) have no official symbol, so no gene to "
              f"summarise (set it per docs/marker_gene_ids.md): {', '.join(sorted(skipped))}",
              file=sys.stderr)


def declared_markers(dataset: str) -> list[str]:
    """Markers of every node that declares ``dataset`` in at_source_sets."""
    from evidencell.kb_index import get_index

    out: set[str] = set()
    skipped: list[str] = []
    for records in get_index().nodes.values():
        for record in records:
            if not record.is_stub and any(e.get("dataset_accession") == dataset
                                          for e in record.node.get("at_source_sets") or []):
                out |= _marker_names(record.node, skipped)
    _warn_skipped(skipped)
    return sorted(out)


def region_markers(region: str) -> list[str]:
    """Markers of every classical node of a kb/graphs region, so a run can show
    each type's markers on every other type's cell sets."""
    from evidencell.kb_index import get_index

    index = get_index()
    if region not in index.by_region:
        raise DERunError(f"no kb/graphs region {region!r}.")
    out: set[str] = set()
    skipped: list[str] = []
    for node_id in index.by_region[region]:
        for record in index.nodes.get(node_id) or []:
            if not record.is_stub:
                out |= _marker_names(record.node, skipped)
    _warn_skipped(skipped)
    return sorted(out)


# ── Computation ──────────────────────────────────────────────────────────────


def normalise(adata):
    """log1p(CPM) in X; CPM in layers['cpm']; counts in layers['counts']."""
    import scanpy as sc

    adata.layers["counts"] = adata.X.copy()
    sc.pp.normalize_total(adata, target_sum=1e6)
    adata.layers["cpm"] = adata.X.copy()
    sc.pp.log1p(adata)
    return adata


def de_table(adata, fg_mask, bg_mask) -> list[dict]:
    """Every gene's Wilcoxon result for fg vs bg, as rows (genes detected in
    either set only)."""
    import anndata as ad
    import numpy as np
    import pandas as pd
    import scanpy as sc

    sel = fg_mask | bg_mask
    # Only log1p values and the genes detected here: copying the whole object
    # would copy its count and CPM layers too (GBs on a 20k-nucleus dataset).
    detected = np.asarray((adata.layers["counts"][sel] > 0).sum(axis=0)).ravel() > 0
    sub = ad.AnnData(X=adata.X[sel][:, detected],
                     obs=pd.DataFrame({"_grp": pd.Categorical(
                         np.where(fg_mask[sel], "fg", "bg"))},
                         index=adata.obs_names[sel]),
                     var=pd.DataFrame(index=adata.var_names[detected]))
    sub.uns["log1p"] = {"base": None}
    sc.tl.rank_genes_groups(sub, "_grp", groups=["fg"], reference="bg", method="wilcoxon",
                            tie_correct=True, n_genes=sub.n_vars)
    df = sc.get.rank_genes_groups_df(sub, group="fg")
    return [{"gene": r.names, "score": float(r.scores),
             "log_fold_change": float(r.logfoldchanges), "p_value": float(r.pvals_adj)}
            for r in df.itertuples()]


def mirror(table: list[dict]) -> list[dict]:
    """bg vs fg from fg vs bg: Wilcoxon score and log fold change change sign,
    the adjusted p is the same."""
    return [{**r, "score": -r["score"], "log_fold_change": -r["log_fold_change"]}
            for r in table]


def top_rows(table: list[dict], limit: int, max_pvalue: float) -> list[dict]:
    """Union of the top ``limit`` by score and by log fold change among rows
    passing ``max_pvalue``, with 1-based ranks (null when not in a top list).
    Only genes higher in the foreground are ranked (positive score for SCORE,
    positive log fold change for LOG_FOLD_CHANGE), so a short list is never
    padded with genes that are lower in it."""
    passing = [r for r in table if r["p_value"] <= max_pvalue]
    merged: dict[str, dict] = {}
    for ranking, key in (("SCORE", "score"), ("LOG_FOLD_CHANGE", "log_fold_change")):
        up = [r for r in passing if r[key] > 0]
        order = sorted(up, key=lambda r: (-r[key], r["gene"]))[:limit]
        for rank, r in enumerate(order, start=1):
            merged.setdefault(r["gene"], dict(r))[RANK_FIELD[ranking]] = rank
    for row in merged.values():
        for rk in RANKINGS:
            row.setdefault(RANK_FIELD[rk], None)
    return sorted(merged.values(), key=lambda g: tuple(
        (g[RANK_FIELD[rk]] is None, g[RANK_FIELD[rk]] or 0) for rk in RANKINGS) + (g["gene"],))


def expression_rows(adata, mask, genes: list[str]) -> list[dict]:
    import numpy as np

    idx = [adata.var_names.get_loc(g) for g in genes]
    counts = adata.layers["counts"][mask][:, idx]
    cpm = adata.layers["cpm"][mask][:, idx]
    n_det = np.asarray((counts > 0).sum(axis=0)).ravel()
    sums = np.asarray(cpm.sum(axis=0)).ravel()
    n = int(mask.sum())
    return [{"gene": g, "n_cells": n, "n_detected": int(d), "sum_expr": round(float(s), 3)}
            for g, d, s in zip(genes, n_det, sums)]


# ── Import ───────────────────────────────────────────────────────────────────


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run_cell_sets(spec, masks, adata, used: set[str], tmp: Path) -> tuple[list[dict], list[Path]]:
    out, files = [], []
    for cs in spec["cell_sets"]:
        if cs["id"] not in used:
            continue
        n = int(masks[cs["id"]].sum())
        if cs["kind"] == "LABEL":
            out.append({"id": cs["id"], "kind": "LABEL", "labelset": cs["labelset"],
                        "label": str(cs["label"]), "n_cells": n})
        else:
            f = tmp / f"cells_{cs['id']}.txt"
            f.write_text("\n".join(adata.obs_names[masks[cs["id"]]]) + "\n", encoding="utf-8")
            files.append(f)
            out.append({"id": cs["id"], "kind": "FILTER",
                        "where": [{"labelset": c["labelset"], "label": str(c["label"])}
                                  for c in cs["where"]],
                        **({"exclude": list(cs["exclude"])} if cs.get("exclude") else {}),
                        "resolved": {"file": f"raw/{f.name}", "sha256": _sha(f), "n_cells": n},
                        "n_cells": n})
    return out, files


def _gene_fields(names: list[str], spec: dict, translator: bool) -> tuple[dict, list[dict]]:
    genes = de_runs.resolve_run_genes(sorted(set(names)), taxonomy_id=spec.get("gene_table"),
                                      taxon=spec.get("taxon"), translator=translator)
    unresolved = sorted(({"name_in_run": n, "reason": g.reason}
                         for n, g in genes.items() if not g.fields.get("ncbi_gene_id")),
                        key=lambda u: u["name_in_run"])
    return {n: g.fields for n, g in genes.items()}, unresolved


def import_panel(
    spec_path: Path,
    *,
    run_id: str,
    genes: list[str] | None = None,
    root: Path | None = None,
    runs_root: Path | None = None,
    translator: bool = True,
    notes: str | None = None,
    oak_config_path: Path | None = None,
) -> tuple[Path, Path | None]:
    """Compute a panel spec and store it as two runs: ``{run_id}_de`` (DE)
    and ``{run_id}_expr`` (expression summaries). ``genes`` are always given
    expression rows (names as the matrix writes them; names it lacks are
    reported and skipped). A spec with no comparison between explicit cell
    sets (vs-rest only) gets no expression run: its path is None. Both runs
    are written, or neither."""

    spec_path = Path(spec_path)
    spec = read_spec(spec_path)
    runs_root = runs_root or paths.de_runs_dir()
    de_id, expr_id = f"{run_id}_de", f"{run_id}_expr"
    for rid in (de_id, expr_id):
        if not re.fullmatch(r"de_run_[0-9]{8}_[a-z0-9_]+", rid):
            raise DERunError(f"run id {rid!r} must match de_run_<YYYYMMDD>_<what>.")
        if (runs_root / rid).exists():
            raise DERunError(f"{runs_root / rid} exists. Runs are immutable.")
    pairs = comparisons_of(spec)
    if any(bg == REST_ID for _, bg in pairs) and not (spec.get("rest_description") or "").strip():
        raise DERunError("the spec compares against the rest: give rest_description.")
    limit = int(spec.get("limit_per_ranking", 100))
    max_p = float(spec.get("max_pvalue", 0.01))
    expr_pairs = [(fg, bg) for fg, bg in pairs if bg != REST_ID]
    if not expr_pairs:
        print("NOTE: no comparison between explicit cell sets, so no expression run "
              "(REST differs per foreground and can't key expression rows).", file=sys.stderr)

    adata = normalise(load_dataset(spec, root))
    masks = cell_masks(adata, spec)
    from importlib.metadata import version

    tool = f"evidencell local_de (scanpy {version('scanpy')} rank_genes_groups wilcoxon)"
    retrieved = datetime.now(timezone.utc).isoformat(timespec="seconds")
    scope = {"dataset_accession": spec["dataset_accession"], "n_cells": int(adata.n_obs)}
    if spec.get("dataset_name"):
        scope["dataset_name"] = spec["dataset_name"]
    units = UNITS[spec.get("units", "counts")]
    method = f"wilcoxon, log1p({units}), BH-adjusted p (scanpy rank_genes_groups, tie_correct)"

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        spec_copy = tmp / "panel_spec.yaml"
        spec_copy.write_bytes(spec_path.read_bytes())

        # DE. A pair's mirror (b vs a after a vs b) is derived, not recomputed.
        raw_de, results, comparisons, de_genes = [spec_copy], [], [], set()
        tables: dict[tuple[str, str], list[dict]] = {}
        for fg, bg in pairs:
            cid = f"{fg}_vs_{bg}"
            bg_mask = ~masks[fg] if bg == REST_ID else masks[bg]
            if bg != REST_ID and (masks[fg] & masks[bg]).any():
                raise DERunError(f"{cid}: foreground and background share cells.")
            if (bg, fg) in tables:
                table = mirror(tables[(bg, fg)])
            else:
                table = de_table(adata, masks[fg], bg_mask)
            tables[(fg, bg)] = table
            rows = top_rows(table, limit, max_p)
            raw = tmp / f"de_{cid}.json.gz"
            with gzip.open(raw, "wt", encoding="utf-8") as fh:
                json.dump({"comparison": cid, "method": method, "limit_per_ranking": limit,
                           "max_pvalue": max_p, "rows": rows}, fh)
            raw_de.append(raw)
            comparisons.append({"id": cid, "foreground": fg, "background": bg})
            results.append((cid, rows))
            de_genes |= {r["gene"] for r in rows}
        used = _with_excludes(spec, {x for p in pairs for x in p if x != REST_ID})
        sets, cell_files = _run_cell_sets(spec, masks, adata, used, tmp)
        if any(bg == REST_ID for _, bg in pairs):
            sets.append({"id": REST_ID, "kind": "REST",
                         "description": spec["rest_description"].strip()})
        tables.clear()
        fields, unresolved = _gene_fields(sorted(de_genes), spec, translator)
        gene_note = (f"Genes resolved with the {spec['gene_table']} gene table."
                     if spec.get("gene_table") else None)
        de_manifest = {
            "id": de_id, "record_type": "DifferentialExpressionRun", "kind": DE, "tool": tool,
            "scope": scope, "cell_sets": sets, "design": de_runs._design(comparisons),
            "comparisons": comparisons,
            "parameters": {"rankings_fetched": list(RANKINGS), "limit_per_ranking": limit,
                           "max_pvalue": max_p},
            "raw_calls": [{"file": f"raw/{f.name}", "sha256": _sha(f)}
                          for f in raw_de + cell_files],
            "genes_unresolved": unresolved or None,
            "retrieved_at": retrieved,
            "notes": " ".join(n for n in (notes, gene_note) if n) or None,
        }
        de_results = {"run_id": de_id, "comparisons": [
            {"comparison": cid, "method": method, "fellback": False,
             "genes": [{"name_in_run": r["gene"], **fields[r["gene"]],
                        **{k: r[k] for k in ("log_fold_change", "score", "p_value")},
                        **{RANK_FIELD[rk]: r[RANK_FIELD[rk]] for rk in RANKINGS}}
                       for r in rows]}
            for cid, rows in results]}

        out_runs = [(de_manifest, de_results, raw_de + cell_files)]
        if expr_pairs:
            out_runs.append(_expression_run(
                adata, masks, spec, expr_pairs, de_genes, genes, tmp, spec_copy,
                expr_id, de_id, tool, scope, retrieved, notes, gene_note, translator))

        written: list[Path] = []
        try:
            for manifest, res, files in out_runs:
                manifest = {k: v for k, v in manifest.items() if v is not None}
                problems = de_runs.check_run(manifest, res)
                links, unchecked = de_runs.check_run_links(
                    manifest, oak_config_path or de_runs._oak_config())
                if unchecked:
                    print(f"WARNING: links not checked: {unchecked}", file=sys.stderr)
                if problems or links:
                    raise DERunError(f"run {manifest['id']} fails its checks:\n  "
                                     + "\n  ".join(problems + links))
                written.append(de_runs.write_run(runs_root, manifest, res, files))
        except BaseException:
            # Both runs or neither: a lone DE run would block re-use of the run id.
            for d in written:
                shutil.rmtree(d, ignore_errors=True)
            raise
    return written[0], (written[1] if len(written) > 1 else None)


def _expression_run(adata, masks, spec, expr_pairs, de_genes, genes, tmp, spec_copy,
                    expr_id, de_id, tool, scope, retrieved, notes, gene_note, translator):
    """The EXPRESSION_COMPARISON run's (manifest, results, files)."""
    expr_dir = tmp / "expr"
    expr_dir.mkdir()
    wanted = sorted(de_genes | set(genes or []))
    absent = [g for g in wanted if g not in adata.var_names]
    if absent:
        print(f"WARNING: not in the matrix, no expression rows: {absent}", file=sys.stderr)
    wanted = [g for g in wanted if g in adata.var_names]
    expr_sets = sorted({x for p in expr_pairs for x in p})
    rows = []
    for sid in expr_sets:
        rows += [{"cell_set": sid, **r} for r in expression_rows(adata, masks[sid], wanted)]
    raw_expr = expr_dir / "expression.json.gz"
    with gzip.open(raw_expr, "wt", encoding="utf-8") as fh:
        json.dump({"normalisation": "sum_expr is the sum of values scaled to 1e6 per cell",
                   "rows": rows}, fh)
    e_sets, e_files = _run_cell_sets(spec, masks, adata, _with_excludes(spec, set(expr_sets)),
                                     expr_dir)
    e_fields, e_unres = _gene_fields(wanted, spec, translator)
    e_cmp = [{"id": f"{fg}_vs_{bg}", "foreground": fg, "background": bg}
             for fg, bg in expr_pairs]
    expr_manifest = {
        "id": expr_id, "record_type": "DifferentialExpressionRun", "kind": EXPR,
        "tool": tool.replace(" rank_genes_groups wilcoxon", ""), "scope": scope,
        "cell_sets": e_sets, "design": de_runs._design(e_cmp), "comparisons": e_cmp,
        "raw_calls": [{"file": f"raw/{f.name}", "sha256": _sha(f)}
                      for f in [spec_copy, raw_expr] + e_files],
        "genes_unresolved": e_unres or None, "retrieved_at": retrieved,
        "notes": " ".join(n for n in (
            notes, "sum_expr is the sum of the scaled values (per million) over the set's "
            "cells; n_detected counts cells with a value > 0. Genes: the DE lists of "
            f"{de_id} plus the requested markers.", gene_note) if n),
    }
    expr_results = {"run_id": expr_id, "rows": [
        {"cell_set": r["cell_set"], "name_in_run": r["gene"], **e_fields[r["gene"]],
         "n_cells": r["n_cells"], "n_detected": r["n_detected"], "sum_expr": r["sum_expr"]}
        for r in rows]}
    return expr_manifest, expr_results, [spec_copy, raw_expr] + e_files


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="local_de", description=__doc__.split("\n\n")[0])
    ap.add_argument("spec", type=Path)
    ap.add_argument("--run-id", required=True,
                    help="de_run_<YYYYMMDD>_<what>; _de and _expr are appended")
    ap.add_argument("--genes", default="", help="comma-separated genes always summarised")
    ap.add_argument("--region-markers", action="append", default=[], metavar="REGION",
                    help="also summarise every marker of the region's classical nodes "
                         "(repeatable), e.g. thalamus")
    ap.add_argument("--no-kb-markers", action="store_true",
                    help="don't add the markers of the nodes that declare the dataset")
    ap.add_argument("--notes")
    ap.add_argument("--no-translator", action="store_true")
    a = ap.parse_args(argv)
    genes = [g.strip() for g in a.genes.split(",") if g.strip()]
    try:
        if not a.no_kb_markers:
            genes += declared_markers(read_spec(a.spec)["dataset_accession"])
        for region in a.region_markers:
            genes += region_markers(region)
        de_dir, expr_dir = import_panel(
            a.spec, run_id=a.run_id, notes=a.notes, translator=not a.no_translator,
            genes=genes)
    except DERunError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(de_dir)
    if expr_dir:
        print(expr_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
