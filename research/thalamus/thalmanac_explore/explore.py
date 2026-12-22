"""THALMANAC SpaGCN domains vs CCF nuclei vs our per-type discrete domains (Yao 2023, specimen 638850).

    W=~/Documents/GitHub/skills/atlas-skills/.claude/worktrees/spatial-colocation-scoring
    cd $W/analyses/thalamus-colocation && $W/packages/cell-positions/.venv/bin/python -I \
        <this file> <spagcn parquet> <out dir>

Run from the atlas-skills thalamus-colocation analysis directory: it imports that
directory's `common` and `r4_discrete` (our domain calling, branch
spatial-colocation-scoring) and reads its results/r4_discrete.json.

Writes to <out dir>: summary.json, cluster_purity.tsv, nucleus_domain_jaccard.tsv and figures.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

import matplotlib
import numpy as np
import pandas as pd
from scipy import ndimage

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import anndata as ad

from common import is_neuronal, load, profile, read
from r4_discrete import GRID_UM, Section, type_profile
from cell_positions import scoring

PQ, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
RES = "res1pt4"
SECTIONS = ["C57BL6J-638850.33", "C57BL6J-638850.38", "C57BL6J-638850.43"]
MIN_CELLS = 50
INK, ACC, TEAL, BROWN, GREY = "#12263A", "#E4572E", "#1B998B", "#9C6B1E", "#D5DBE1"
plt.rcParams.update({"font.family": "Arial", "font.size": 10})

ds = load("yao2023-wmb-merfish", "cluster")
prof = profile(ds, "cluster")
names = scoring._terms(ds).names_at(ds.parcellation_index, prof.region_level).astype(str)
ids = ad.read_h5ad(ds.path, backed="r").obs_names.to_numpy()
assert len(ids) == len(ds.types)

dom = pd.read_parquet(PQ)
row = pd.Series(np.arange(len(ids)), index=ids)
sub = row.loc[dom.index].to_numpy()          # dataset rows of the SpaGCN cells
d14 = dom[RES].to_numpy()
types = ds.types.astype(str)
label = {t: ds.taxonomy.name_of(t) for t in np.unique(types[sub])}
summary: dict = {"n_spagcn": int(len(sub)), "resolution": RES, "n_domains": int(dom[RES].nunique())}

# --- 1. What is the 38k subset? -------------------------------------------------
secs = np.unique(ds.section[sub])
in_secs = np.isin(ds.section, secs)
struct_counts = pd.Series(names[sub]).value_counts()
th_structs = struct_counts[struct_counts >= 0.005 * len(sub)].index.to_numpy()
pool = np.flatnonzero(in_secs & np.isin(names, th_structs))
in_sub = np.isin(pool, sub)
neur = np.array([is_neuronal(ds.taxonomy.name_of(t)) for t in types[pool]])
summary["subset"] = {
    "sections": [str(s) for s in secs],
    "structures_used": [str(s) for s in th_structs],
    "cells_in_those_structures_and_sections": int(len(pool)),
    "frac_of_them_in_spagcn": round(float(in_sub.mean()), 3),
    "neuronal_frac_in_spagcn": round(float(neur[in_sub].mean()), 3),
    "neuronal_frac_not_in_spagcn": round(float(neur[~in_sub].mean()), 3),
    "spagcn_structures_top": {str(k): int(v) for k, v in struct_counts.head(25).items()},
}

# --- 2. CCF nucleus x SpaGCN domain Jaccard ----------------------------------------
ct = pd.crosstab(pd.Series(names[sub], name="ccf"), pd.Series(d14, name="domain"))
ct = ct.loc[ct.sum(1) >= MIN_CELLS]
jac = ct / (ct.sum(1).to_numpy()[:, None] + ct.sum(0).to_numpy()[None, :] - ct)
best = jac.idxmax(1)
rows_order = jac.max(1).sort_values(ascending=False).index
rows_order = sorted(rows_order, key=lambda r: list(jac.columns).index(best[r]))
cols_order = list(dict.fromkeys([best[r] for r in rows_order])) + [c for c in jac.columns if c not in set(best)]
jac = jac.loc[rows_order, cols_order]
jac.round(3).to_csv(OUT / "nucleus_domain_jaccard.tsv", sep="\t")
summary["nucleus_best_domain"] = {r: {"domain": int(best[r]), "jaccard": round(float(jac.loc[r, best[r]]), 3),
                                      "n_cells": int(ct.loc[r].sum())} for r in rows_order}

fig, ax = plt.subplots(figsize=(11, 8))
im = ax.imshow(jac.to_numpy(), cmap="Blues", vmin=0, vmax=1, aspect="auto")
ax.set_xticks(range(len(cols_order)), [str(c) for c in cols_order], fontsize=8)
ax.set_yticks(range(len(rows_order)), rows_order, fontsize=8)
ax.set_xlabel(f"SpaGCN domain ({RES})"); ax.set_ylabel("CCF structure (registered label)")
ax.set_title("CCF structure vs THALMANAC SpaGCN domain: Jaccard of cell sets", loc="left", fontweight="bold")
fig.colorbar(im, ax=ax, shrink=0.6, label="Jaccard")
fig.tight_layout(); fig.savefig(OUT / "fig1_jaccard.png", dpi=150); plt.close(fig)

# --- 3. Per cluster: confinement to one CCF structure vs one domain ------------------
rows = []
for t in np.unique(types[sub]):
    m = types[sub] == t
    if m.sum() < MIN_CELLS:
        continue
    s = pd.Series(names[sub][m]).value_counts(normalize=True)
    d = pd.Series(d14[m]).value_counts(normalize=True)
    rows.append({"type": t, "label": label[t], "n": int(m.sum()),
                 "ccf_top": s.index[0], "ccf_purity": round(float(s.iloc[0]), 3),
                 "domain_top": int(d.index[0]), "domain_purity": round(float(d.iloc[0]), 3),
                 "gain": round(float(d.iloc[0] - s.iloc[0]), 3)})
cp = pd.DataFrame(rows).sort_values("gain", ascending=False)
cp.to_csv(OUT / "cluster_purity.tsv", sep="\t", index=False)
summary["cluster_purity"] = {"n_clusters": int(len(cp)),
                             "median_ccf_purity": float(cp.ccf_purity.median()),
                             "median_domain_purity": float(cp.domain_purity.median()),
                             "frac_domain_better": round(float((cp.gain > 0).mean()), 3)}

fig, ax = plt.subplots(figsize=(6.5, 6))
ax.scatter(cp.ccf_purity, cp.domain_purity, s=np.clip(cp.n / 15, 8, 80), c=INK, alpha=0.6, lw=0)
ax.plot([0, 1], [0, 1], color=GREY, lw=1, zorder=0)
for _, r in pd.concat([cp.head(1), cp.iloc[[3]], cp.tail(1)]).iterrows():
    ax.annotate(r.label, (r.ccf_purity, r.domain_purity), fontsize=7, xytext=(4, 2), textcoords="offset points")
ax.set_xlabel("share of cluster's cells in its top CCF structure")
ax.set_ylabel(f"share in its top SpaGCN domain ({RES})")
ax.set_title("Which partition confines each thalamic cluster better?", loc="left", fontweight="bold", fontsize=11)
ax.set_xlim(0, 1.02); ax.set_ylim(0, 1.02); ax.set_aspect("equal")
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fig.tight_layout(); fig.savefig(OUT / "fig2_cluster_purity.png", dpi=150); plt.close(fig)


# --- helpers for section maps -----------------------------------------------------------
def grid_for(xy, step=20.0, pad=200.0):
    lo = xy.min(0) - pad
    shape = np.ceil((xy.max(0) + pad - lo) / step).astype(int)
    ij = np.floor((xy - lo) / step).astype(int)
    return lo, shape, ij, step


def label_image(ij, shape, labs, sigma=2.5):
    """Majority label per pixel after Gaussian smoothing of one-hot counts; -1 off tissue."""
    u = np.unique(labs)
    stack = np.zeros((len(u), *shape))
    for k, v in enumerate(u):
        np.add.at(stack[k], (ij[labs == v, 0], ij[labs == v, 1]), 1)
        stack[k] = ndimage.gaussian_filter(stack[k], sigma)
    tot = stack.sum(0)
    img = u[stack.argmax(0)].astype(object)
    img[tot < 0.15 * np.median(tot[tot > 0])] = None
    return img, u


def draw_bounds(ax, img, u, lo, step, color, lw):
    gx = lo[0] + (np.arange(img.shape[0]) + 0.5) * step
    gy = lo[1] + (np.arange(img.shape[1]) + 0.5) * step
    for v in u:
        ax.contour(gx, gy, (img == v).T.astype(float), levels=[0.5], colors=[color], linewidths=lw)


def label_centroids(ax, xy, labs, min_n=30, **kw):
    for v in np.unique(labs):
        m = labs == v
        if m.sum() >= min_n:
            c = np.median(xy[m], 0)
            ax.text(c[0], c[1], str(v), ha="center", va="center", **kw)


def cat_colors(u):
    cmap = plt.get_cmap("tab20")
    cmap2 = plt.get_cmap("tab20b")
    pal = [cmap(i) for i in range(20)] + [cmap2(i) for i in range(20)]
    return {v: pal[k % len(pal)] for k, v in enumerate(u)}


def tidy(ax):
    ax.invert_yaxis(); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_visible(False)


# --- 4. Section maps: domain colours + CCF lines, and CCF colours + domain lines --------------
fig, axes = plt.subplots(len(SECTIONS), 2, figsize=(13, 6.2 * len(SECTIONS)))
dcol = cat_colors(np.unique(d14))
for i, sec in enumerate(SECTIONS):
    m = ds.section[sub] == sec
    rr = sub[m]
    xy = ds.native_um[rr]
    lo, shape, ij, step = grid_for(xy)
    nm = names[rr]; dd = d14[m]
    nimg, nu = label_image(ij, shape, nm)
    dimg, du = label_image(ij, shape, dd)
    ncol = cat_colors(nu)
    a = axes[i, 0]
    a.scatter(xy[:, 0], xy[:, 1], s=3, c=[dcol[v] for v in dd], lw=0, rasterized=True)
    draw_bounds(a, nimg, nu, lo, step, INK, 0.9)
    label_centroids(a, xy, nm, fontsize=7, color=INK, fontweight="bold")
    a.set_title(f"{sec}: colour = SpaGCN domain, lines/labels = CCF structure", loc="left", fontsize=10)
    tidy(a)
    a = axes[i, 1]
    a.scatter(xy[:, 0], xy[:, 1], s=3, c=[ncol[v] for v in nm], lw=0, rasterized=True)
    draw_bounds(a, dimg, du, lo, step, INK, 0.9)
    label_centroids(a, xy, dd, fontsize=8, color=INK, fontweight="bold")
    a.set_title(f"{sec}: colour = CCF structure, lines/labels = SpaGCN domain", loc="left", fontsize=10)
    tidy(a)
fig.tight_layout(); fig.savefig(OUT / "fig3_sections_ccf_vs_spagcn.png", dpi=130); plt.close(fig)

# --- 5. Our discrete domains (r4) vs SpaGCN vs CCF for chosen types ------------------------
r4 = {r["type"]: r for r in read("r4_discrete.json")["rows"] if r.get("kind") == "discrete"}
cand = cp[cp.type.isin(r4)].copy()
cand["main"] = [r4[t]["main_structure"] for t in cand.type]
picks = []
for st in ["MH", "LH", "RT", "AD", "AV", "LGd", "PVT", "VPM", "PF", "RE", "AM", "CM", "SMT", "IAD"]:
    c = cand[cand.main == st].sort_values("n", ascending=False)
    if len(c):
        picks.append(c.iloc[0].type)
picks = picks[:8]
SECS, SEC_OF = {}, {}
for s in secs:
    SEC_OF[s] = np.flatnonzero(ds.section == s)
    SECS[s] = Section(ds.native_um[SEC_OF[s]])

ex = []
ncols = 2
fig, axes = plt.subplots(int(np.ceil(len(picks) / ncols)), ncols, figsize=(12, 5.2 * np.ceil(len(picks) / ncols)))
for ax, t in zip(axes.flat, picks):
    tm = types[sub] == t
    sec = pd.Series(ds.section[sub][tm]).value_counts().index[0]
    r = type_profile(ds, SECS, SEC_OF, None, t, names, keep_map=True)
    mp = next(x for x in r["_maps"] if x[0] == sec)
    _, S, ourdom, tt = mp
    m = SEC_OF[sec]
    xy = ds.native_um[m]
    inspg = np.isin(m, sub)
    spg = pd.Series(d14, index=sub)
    td = spg.reindex(m[tt]).dropna().astype(int)
    topd = int(td.value_counts().index[0])
    main = r4[t]["main_structure"]
    gx = S.lo[0] + (np.arange(S.shape[0]) + 0.5) * GRID_UM
    gy = S.lo[1] + (np.arange(S.shape[1]) + 0.5) * GRID_UM

    xs = xy[inspg]
    lo2, shape2, ij2, step2 = grid_for(xs)
    nimg, _ = label_image(ij2, shape2, names[m][inspg])
    dimg, _ = label_image(ij2, shape2, spg.reindex(m[inspg]).to_numpy().astype(int))
    hx = lo2[0] + (np.arange(shape2[0]) + 0.5) * step2
    hy = lo2[1] + (np.arange(shape2[1]) + 0.5) * step2
    shown = tt & inspg
    ax.scatter(xy[inspg & ~tt, 0], xy[inspg & ~tt, 1], s=2, c=GREY, lw=0, rasterized=True)
    ax.scatter(xy[shown, 0], xy[shown, 1], s=8, c=INK, lw=0, rasterized=True, zorder=3)
    ax.contour(gx, gy, ourdom.T.astype(float), levels=[0.5], colors=[ACC], linewidths=2.2, zorder=4)
    ax.contour(hx, hy, (dimg == topd).T.astype(float), levels=[0.5], colors=[TEAL], linewidths=2.0, zorder=4)
    ax.contour(hx, hy, (nimg == main).T.astype(float), levels=[0.5], colors=[BROWN], linewidths=1.6, linestyles="dashed", zorder=4)
    sel = np.flatnonzero(inspg)
    pad = 400
    c = xy[shown]
    ax.set_xlim(c[:, 0].min() - pad, c[:, 0].max() + pad); ax.set_ylim(c[:, 1].min() - pad, c[:, 1].max() + pad)
    row_ = cp.set_index("type").loc[t]
    ex.append({"type": t, "label": label[t], "section": str(sec), "main_structure": main,
               "spagcn_top_domain": topd, "ccf_purity": float(row_.ccf_purity), "domain_purity": float(row_.domain_purity),
               "r4_frac_in_domain": r4[t]["frac_in_domain"], "r4_domain_purity_vs_ccf": r4[t]["domain_purity"],
               "r4_structure_coverage": r4[t]["structure_coverage"]})
    ax.set_title(f"{label[t]}  ({sec[-2:]})\nin CCF {main}: {row_.ccf_purity:.0%} · in SpaGCN {topd}: {row_.domain_purity:.0%} "
                 f"· in our domain: {r4[t]['frac_in_domain']:.0%}", loc="left", fontsize=9)
    ax.invert_yaxis(); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_visible(False)
for ax in list(axes.flat)[len(picks):]:
    ax.axis("off")
from matplotlib.lines import Line2D
fig.legend(handles=[Line2D([], [], color=ACC, lw=2.2, label="our discrete domain (r4)"),
                    Line2D([], [], color=TEAL, lw=2, label="type's top SpaGCN domain"),
                    Line2D([], [], color=BROWN, lw=1.6, ls="--", label="CCF structure (registered labels)"),
                    Line2D([], [], marker="o", color=INK, lw=0, label="cells of the type")],
           loc="upper center", ncol=4, frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(OUT / "fig4_our_domains_vs_spagcn_ccf.png", dpi=130); plt.close(fig)
summary["examples"] = ex

(OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=str))
print(json.dumps({k: summary[k] for k in ("n_spagcn", "n_domains", "subset", "cluster_purity")}, indent=1))
print(cp.head(15).to_string()); print(cp.tail(8).to_string())
print(json.dumps(ex, indent=1))
