"""Section images for the thalamus example slides (cell positions, MERFISH)."""
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import ndimage

from cell_positions import scoring

DATA = Path("/Users/do12/Documents/GitHub/evidencell_wt/spatial-cell-positions/conf/spatial")
INK, TEAL, OCHRE, ACC, GREY, LIGHT = "#12263A", "#1B998B", "#B07A1E", "#E4572E", "#D5DBE1", "#9AA5B1"
plt.rcParams.update({"font.family": "Arial", "font.size": 12})
MID = 5700.0


def load(b):
    ds = scoring.load_dataset(DATA / "converted" / f"{b}.h5ad", DATA, "cluster")
    prof = scoring.profile_for(ds, "cluster")
    names = scoring._terms(ds).names_at(ds.parcellation_index, prof.region_level)
    return ds, names


def outline(ax, xy, mask, col, lw=1.6, ls="-"):
    """Outline of where most cells are in `mask` (as registered), smoothed over 30 µm."""
    lo = xy.min(0) - 200
    shape = tuple(np.ceil((xy.max(0) + 200 - lo) / 10).astype(int))
    pix = np.floor((xy - lo) / 10).astype(int)
    a, b = np.zeros(shape), np.zeros(shape)
    np.add.at(a, (pix[mask, 0], pix[mask, 1]), 1)
    np.add.at(b, (pix[:, 0], pix[:, 1]), 1)
    f = ndimage.gaussian_filter(a, 3) / np.maximum(ndimage.gaussian_filter(b, 3), 1e-9)
    gx = lo[0] + (np.arange(shape[0]) + 0.5) * 10
    gy = lo[1] + (np.arange(shape[1]) + 0.5) * 10
    ax.contour(gx, gy, f.T, levels=[0.5], colors=[col], linewidths=lw, linestyles=ls)


def finish(ax, xy_all, box, flip_y, flip_x=False):
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3])
    if flip_y:
        ax.invert_yaxis()
    if flip_x:
        ax.invert_xaxis()
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    x0, x1 = sorted(ax.get_xlim()); y0, y1 = ax.get_ylim()
    xb = x0 + 0.06 * (x1 - x0)
    yb = max(y0, y1) - 0.05 * abs(y1 - y0) if flip_y else min(y0, y1) + 0.05 * abs(y1 - y0)
    if flip_x:
        xb = x1 - 0.06 * (x1 - x0) - 500
    ax.plot([xb, xb + 500], [yb, yb], c=INK, lw=3)
    ax.text(xb + 250, yb + (-1 if flip_y else 1) * 0.035 * abs(y1 - y0), "500 µm", ha="center",
            va="bottom" if flip_y else "bottom", fontsize=11, color=INK)


def dv_flip(ds, m):
    h = ds.has_ccf[m]
    return np.corrcoef(ds.native_um[m][h][:, 1], ds.ccf_um[m][h][:, 1])[0, 1] > 0


# --- 1. TRN: 1604 (Spp1 core) among the Ecel1 RT clusters, Yao
ds, names = load("yao2023-wmb-merfish")
t = ds.types.astype(str)
rt = {f"CS20230722_CLUS_{n}" for n in (1581, 1582, 1583, 1585, 1586, 1587, 1588, 1590, 1591, 1592, 1593, 1598, 1600, 1601, 1602, 1604)}
core = t == "CS20230722_CLUS_1604"
shell = np.isin(t, list(rt - {"CS20230722_CLUS_1604"}))
secs, cnt = np.unique(ds.section[core], return_counts=True)
s = secs[np.argmax(cnt)]
m = np.flatnonzero(ds.section == s)
xy = ds.native_um[m]
side = ds.ccf_um[m][:, 2] > MID
use = side if (core[m] & side).sum() >= (core[m] & ~side).sum() else ~side
sel = (core[m] | shell[m]) & use
c = np.median(xy[sel], 0)
box = (c[0] - 1100, c[0] + 1100, c[1] - 1000, c[1] + 1000)
fig, ax = plt.subplots(figsize=(6.4, 5.8), dpi=220)
ax.scatter(xy[:, 0], xy[:, 1], s=1.5, c=GREY, lw=0, rasterized=True)
ax.scatter(xy[shell[m], 0], xy[shell[m], 1], s=6, c=OCHRE, lw=0, rasterized=True)
ax.scatter(xy[core[m], 0], xy[core[m], 1], s=7, c=TEAL, lw=0, rasterized=True)
outline(ax, xy, names[m] == "RT", INK, lw=1.2, ls="--")
finish(ax, xy, box, dv_flip(ds, m))
fig.tight_layout(pad=0.3); fig.savefig("ex_trn.png", facecolor="white"); plt.close(fig)
print("TRN section", s, "core", int(core[m].sum()), "shell", int(shell[m].sum()))

# --- 3. dLGN interneurons: supertype 0872 in LGd and in SC, Yao (two sections, same scale)
del ds
ds, names = load("yao2023-wmb-merfish")
dsup = scoring.load_dataset(DATA / "converted" / "yao2023-wmb-merfish.h5ad", DATA, "supertype")
is0872 = dsup.types.astype(str) == "CS20230722_SUPT_0872"
del dsup
is_sc = np.char.startswith(names.astype(str), "SC")
fig, axs = plt.subplots(1, 2, figsize=(10.5, 5.0), dpi=220)
for ax, (where, lab, col) in zip(axs, ((names == "LGd", "LGd", INK), (is_sc, "SC", OCHRE))):
    hit = is0872 & where
    secs, cnt = np.unique(ds.section[hit], return_counts=True)
    s = secs[np.argmax(cnt)]
    m = np.flatnonzero(ds.section == s)
    xy = ds.native_um[m]
    side = ds.ccf_um[m][:, 2] > MID
    use = side if (hit[m] & side).sum() >= (hit[m] & ~side).sum() else ~side
    c = np.median(xy[use & where[m]], 0)
    box = (c[0] - 1100, c[0] + 1100, c[1] - 1000, c[1] + 1000)
    ax.scatter(xy[:, 0], xy[:, 1], s=1.2, c=GREY, lw=0, rasterized=True)
    ax.scatter(xy[is0872[m], 0], xy[is0872[m], 1], s=11, c=TEAL, lw=0, rasterized=True)
    outline(ax, xy, where[m], col, lw=1.8)
    finish(ax, xy, box, dv_flip(ds, m))
    print("dLGN panel", lab, s, int(hit[m].sum()), int(is0872[m].sum()))
fig.tight_layout(pad=0.6); fig.savefig("ex_dlgn.png", facecolor="white"); plt.close(fig)
del ds

# --- 2. PVT front to back: a side view built from Yao's coronal sections (CCF AP x DV near the midline)
ds, names = load("yao2023-wmb-merfish")
t = ds.types.astype(str)
h = ds.has_ccf & (np.abs(ds.ccf_um[:, 2] - MID) <= 250)
ant = h & np.isin(t, ["CS20230722_CLUS_2624", "CS20230722_CLUS_2626"])
post = h & (t == "CS20230722_CLUS_2621")
edge = h & (t == "CS20230722_CLUS_2639")
ap, dv = ds.ccf_um[:, 0], ds.ccf_um[:, 1]
pts = np.c_[ap[ant | post], dv[ant | post]]
c = np.median(pts, 0)
box = (c[0] - 1900, c[0] + 1900, c[1] - 1300, c[1] + 1300)
inbox = h & (ap > box[0]) & (ap < box[1]) & (dv > box[2]) & (dv < box[3])
fig, ax = plt.subplots(figsize=(7.0, 5.0), dpi=220)
ax.scatter(ap[inbox], dv[inbox], s=1.2, c=GREY, lw=0, rasterized=True)
ax.scatter(ap[ant], dv[ant], s=9, c=OCHRE, lw=0, rasterized=True)
ax.scatter(ap[post], dv[post], s=9, c=TEAL, lw=0, rasterized=True)
ax.scatter(ap[edge], dv[edge], s=9, c=ACC, lw=0, rasterized=True)
ax.set_xlim(box[0], box[1]); ax.set_ylim(box[3], box[2])  # anterior left, dorsal up (CCF DV grows ventrally)
ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values():
    sp.set_visible(False)
ax.annotate("", xy=(box[0] + 250, box[3] - 150), xytext=(box[0] + 1050, box[3] - 150),
            arrowprops=dict(arrowstyle="-|>", color=INK, lw=2))
ax.text(box[0] + 650, box[3] - 260, "anterior", ha="center", va="bottom", fontsize=12, color=INK)
ax.annotate("", xy=(box[0] + 150, box[2] + 250), xytext=(box[0] + 150, box[2] + 1050),
            arrowprops=dict(arrowstyle="-|>", color=INK, lw=2))
ax.text(box[0] + 260, box[2] + 650, "dorsal", ha="left", va="center", fontsize=12, color=INK, rotation=90)
ax.plot([box[1] - 750, box[1] - 250], [box[3] - 150, box[3] - 150], c=INK, lw=3)
ax.text(box[1] - 500, box[3] - 260, "500 µm", ha="center", va="bottom", fontsize=11, color=INK)
fig.tight_layout(pad=0.3); fig.savefig("ex_pvt.png", facecolor="white"); plt.close(fig)
print("PVT side view: anterior", int(ant.sum()), "posterior", int(post.sum()),
      "median AP ant", round(float(np.median(ap[ant])), 0), "post", round(float(np.median(ap[post])), 0))
