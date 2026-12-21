import sys, json
from pathlib import Path
A = Path("/Users/do12/Documents/GitHub/skills/atlas-skills/.claude/worktrees/spatial-colocation-scoring/analyses/thalamus-colocation")
sys.path.insert(0, str(A))
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import load, profile
from r4_discrete import GRID_UM, Section, type_profile
import r5_shift as r5
from cell_positions import scoring
OUT = Path(sys.argv[1])
INK, ACC, TEAL, GREY, NUC = "#12263A", "#E4572E", "#1B998B", "#C9D1D9", "#F6D8A8"
plt.rcParams.update({"font.family": "Arial", "font.size": 11})

ds = load("yao2023-wmb-merfish", "cluster")
prof = profile(ds, "cluster")
names = scoring._terms(ds).names_at(ds.parcellation_index, prof.region_level)

SECS, SEC_OF = {}, {}
for _s in np.unique(ds.section):
    SEC_OF[_s] = np.flatnonzero(ds.section == _s)
    SECS[_s] = Section(ds.native_um[SEC_OF[_s]])

def setup(t, sec):
    r = type_profile(ds, SECS, SEC_OF, None, t, names, keep_map=True)
    for s, S2, dom, tt in r["_maps"]:
        if s == sec:
            return SEC_OF[sec], S2, dom, tt, r
    raise SystemExit("section not found")

def panel(ax, m, S, dom, tt, main, hdom, k=None, title="", pur=None, box=None, dv_flip=True):
    from scipy import ndimage
    xy = ds.native_um[m]
    is_main = names[m] == main
    ax.scatter(xy[~tt, 0], xy[~tt, 1], s=2, c=GREY, lw=0, rasterized=True)
    ax.scatter(xy[is_main & ~tt, 0], xy[is_main & ~tt, 1], s=3, c=NUC, lw=0, rasterized=True)
    ax.scatter(xy[tt, 0], xy[tt, 1], s=9, c=INK, lw=0, rasterized=True, zorder=3)
    gx = S.lo[0] + (np.arange(S.shape[0]) + 0.5) * GRID_UM
    gy = S.lo[1] + (np.arange(S.shape[1]) + 0.5) * GRID_UM
    # The nucleus as registered: where most cells are painted with it.
    frac = ndimage.gaussian_filter(r5.count_image(S, is_main), 3) / np.maximum(ndimage.gaussian_filter(r5.count_image(S, np.ones(len(m), bool)), 3), 1e-9)
    nuc = (frac >= 0.5) & S.tissue
    ax.contour(gx, gy, hdom.T.astype(float), levels=[0.5], colors=[ACC], linewidths=2.4, zorder=4)
    if k is None:
        ax.contour(gx, gy, nuc.T.astype(float), levels=[0.5], colors=["#B07A1E"], linewidths=2, zorder=4)
    else:
        v = r5.SHIFTS[k]
        ax.contour(gx, gy, nuc.T.astype(float), levels=[0.5], colors=["#B07A1E"], linewidths=1.6, linestyles="dashed", alpha=0.7, zorder=4)
        ax.contour(gx - v[0], gy - v[1], nuc.T.astype(float), levels=[0.5], colors=[TEAL], linewidths=2.6, zorder=5)
        ys, xs = np.nonzero(hdom)
        c = np.array([gx[ys].max() + 60, gy[xs].mean() - 0.5 * (-v[1])])
        ax.annotate("", xy=c - v, xytext=c, arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=2.6, mutation_scale=18), zorder=6)
    if box:
        ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3])
    if dv_flip:
        ax.invert_yaxis()
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_visible(False)
    if title: ax.set_title(title, fontsize=14, color=INK, loc="left", fontweight="bold", pad=10)
    if pur is not None:
        ax.text(0.02, 0.03, f"purity {pur:.2f}", transform=ax.transAxes, fontsize=14, color=INK, fontweight="bold")
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    xb = min(x0, x1) + 0.72 * abs(x1 - x0); yb = max(y0, y1) - 0.06 * abs(y1 - y0)
    ax.plot([xb, xb + 200], [yb, yb], c=INK, lw=3); ax.text(xb + 100, yb - 0.025 * abs(y1 - y0), "200 µm", ha="center", va="bottom", fontsize=11, color=INK)

def bbox(hdom, S, pad):
    ys, xs = np.nonzero(hdom)
    x = S.lo[0] + (ys + 0.5) * GRID_UM; y = S.lo[1] + (xs + 0.5) * GRID_UM
    cx, cy = x.mean(), y.mean()
    return (cx - pad, cx + pad, cy - pad * 0.8, cy + pad * 0.8)

def dv_sign(m):
    h = ds.has_ccf[m]
    return np.corrcoef(ds.native_um[m][h][:, 1], ds.ccf_um[m][h][:, 1])[0, 1]

def hemi(m, S, dom, tt, which):
    ml = np.where(ds.has_ccf[m][tt], ds.ccf_um[m][tt][:, 2], np.nan)
    return r5.hemisphere_domains(S, dom, S.pix[tt], ml)[which]

# --- shift example: 2675 AM, Yao section .43 right hemisphere
t, sec, main = "CS20230722_CLUS_2675", "C57BL6J-638850.43", "AM"
m, S, dom, tt, r = setup(t, sec)
hd = hemi(m, S, dom, tt, "R")
img_main = r5.count_image(S, names[m] == main); img_all = r5.count_image(S, np.ones(len(m), bool))
M, Aall = r5.scan(img_main, hd), r5.scan(img_all, hd)
k, pur = r5.own_shift(M, Aall)
flip = dv_sign(m) > 0
box = bbox(hd, S, 700)
fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), dpi=200)
panel(axs[0], m, S, dom, tt, main, hd, None, "AM as registered", pur[r5.ZERO], box, flip)
panel(axs[1], m, S, dom, tt, main, hd, k, f"AM moved {r5.MAG[k]:.0f} µm", pur[k], box, flip)
fig.tight_layout(pad=1.2, rect=(0, 0, 1, 0.94)); fig.savefig(OUT / "shift_2675.png", facecolor="white"); plt.close(fig)
print("shift", r5.SHIFTS[k], r5.MAG[k], round(float(pur[r5.ZERO]),3), round(float(pur[k]),3), "flip", flip)

# --- concept: 2614 AD, the section with most of its cells
t2 = "CS20230722_CLUS_2614"
secs, cnt = np.unique(ds.section[ds.types.astype(str) == t2], return_counts=True)
sec2 = secs[np.argmax(cnt)]
m2, S2, dom2, tt2, r2 = setup(t2, sec2)
flip2 = dv_sign(m2) > 0
hd2 = dom2
fig, ax = plt.subplots(figsize=(6.2, 4.6), dpi=200)
# whole-thalamus context crop
xy = ds.native_um[m2][tt2]
cx, cy = np.median(xy[:, 0]), np.median(xy[:, 1])
panel(ax, m2, S2, dom2, tt2, "AD", hd2, None, "", None, (cx - 1300, cx + 1300, cy - 1000, cy + 1000), flip2)
fig.tight_layout(); fig.savefig(OUT / "concept_2614.png", facecolor="white"); plt.close(fig)
print("concept", sec2, r2["domain_purity"], r2["frac_in_domain"], r2["contrast"], r2["contrast_unbounded"])
json.dump({"profile_2614": r2["profile"] if "profile" in r2 else None}, open(OUT / "profile_2614.json", "w"))
