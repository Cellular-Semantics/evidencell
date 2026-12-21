"""Registration-shift case maps: each shifted domain as registered (dashed) and moved by the group's common shift (solid).

Registered nuclei are filled underneath, so the fit is visible without per-domain arrows; one arrow
shows the common shift, to scale. Writes case_<n>.png and cases.json (purities for the native charts).
"""
import json
import sys
from pathlib import Path

A = Path("/Users/do12/Documents/GitHub/skills/atlas-skills/.claude/worktrees/spatial-colocation-scoring/analyses/thalamus-colocation")
sys.path.insert(0, str(A))
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from common import load, profile
from r4_discrete import GRID_UM, Section, type_profile
from scipy import ndimage

import r5_shift as r5
from cell_positions import scoring

HERE = Path(__file__).parent
INK, ACC, TEAL, GREY, MUTED = "#12263A", "#E4572E", "#1B998B", "#D5DBE1", "#8A96A3"
NUC_FILL = ["#DCE6F0", "#F1E4CC", "#E0EEDC", "#EEDDE6", "#E6E1F2", "#F2E6DA"]
plt.rcParams.update({"font.family": "Arial", "font.size": 12})
DOC = json.load(open(A / "results" / "r5_shift.json"))
CASES = [  # dataset, section, side, focus type
    ("zhuang-abca-1", "Zhuang-ABCA-1.070", "L", "CS20230722_CLUS_2616"),
    ("yao2023-wmb-merfish", "C57BL6J-638850.43", "R", "CS20230722_CLUS_2675"),
]
HALO = [pe.withStroke(linewidth=4, foreground="white")]


def short(row):
    return f"{row['label'].split()[0]} {row['main_structure']}"


def share_fill(S, xy_pix, mask):
    """Share of cells carrying a registered label, smoothed over 30 µm, on the section grid."""
    a = np.zeros(S.shape)
    b = np.zeros(S.shape)
    np.add.at(a, (xy_pix[mask, 0], xy_pix[mask, 1]), 1)
    np.add.at(b, (xy_pix[:, 0], xy_pix[:, 1]), 1)
    return ndimage.gaussian_filter(a, 3) / np.maximum(ndimage.gaussian_filter(b, 3), 1e-9)


def draw(n, dataset, sec, side, focus):
    ds = load(dataset, "cluster")
    prof = profile(ds, "cluster")
    names = scoring._terms(ds).names_at(ds.parcellation_index, prof.region_level)
    SECS, SEC_OF = {}, {}
    for s in np.unique(ds.section):
        SEC_OF[s] = np.flatnonzero(ds.section == s)
        SECS[s] = Section(ds.native_um[SEC_OF[s]])
    rows = {r["type"]: r for r in DOC["rows"] if r["dataset"] == dataset and r["kind"] == "discrete"}
    entry = {t: next((x for x in r["sections"] if x["section"] == sec and x["hemisphere"] == side), None)
             for t, r in rows.items()}
    entry = {t: x for t, x in entry.items() if x is not None}
    fx = entry[focus]
    v = np.array(fx["common_shift_um"], float)
    members = [(focus, fx["share_at_common"])] + [(g["type"], g["share_at_common"]) for g in fx["shifted_neighbours"]]
    m = SEC_OF[sec]
    S = SECS[sec]
    xy = ds.native_um[m]
    gx = S.lo[0] + (np.arange(S.shape[0]) + 0.5) * GRID_UM
    gy = S.lo[1] + (np.arange(S.shape[1]) + 0.5) * GRID_UM
    cs = np.array([entry[t]["centre_um"] for t, _ in members])
    c0 = cs.mean(0)
    half = max(np.abs(cs - c0).max() + 330, 520)

    h = ds.has_ccf[m]
    dorsal_down = np.corrcoef(xy[h][:, 1], ds.ccf_um[m][h][:, 1])[0, 1] > 0
    medial_left = np.corrcoef(xy[h][:, 0], np.abs(ds.ccf_um[m][h][:, 2] - 5700.0))[0, 1] > 0
    inview = (np.abs(xy[:, 0] - c0[0]) < half * 1.2) & (np.abs(xy[:, 1] - c0[1]) < half * 1.2)
    nucs = list(dict.fromkeys(rows[t]["main_structure"] for t, _ in members))
    # Every registered CCF structure with cells in view: boundary and label. The group's nuclei are tinted.
    vn, vc = np.unique(names[m][inview].astype(str), return_counts=True)
    allst = [st for st, k in zip(vn, vc) if k >= 40 and st not in ("", "unassigned", "nan")]
    fills = {st: share_fill(S, S.pix, names[m] == st) for st in set(allst) | set(nucs)}
    gxx, gyy = np.meshgrid(gx, gy, indexing="ij")
    win = (np.abs(gxx - c0[0]) < half * 0.94) & (np.abs(gyy - c0[1]) < half * 0.94)

    def anchor(st):
        """The point inside the structure (within view) farthest from its edge."""
        d = ndimage.distance_transform_edt((fills[st] >= 0.5) & win)
        if d.max() < 4:
            return None
        i, j = np.unravel_index(np.argmax(d), d.shape)
        return gx[i], gy[j]
    doms, out = {}, []
    for t, share in members:
        x = entry[t]
        p = type_profile(ds, SECS, SEC_OF, None, t, names, keep_map=True)
        dom, tt = next((d, tt) for s, _S, d, tt in p["_maps"] if s == sec)
        ml = np.where(ds.has_ccf[m][tt], ds.ccf_um[m][tt][:, 2], np.nan)
        doms[t] = r5.hemisphere_domains(S, dom, S.pix[tt], ml).get(side)
        p0, own = x["purity0"], x["purity"]
        out.append({"type": t, "label": short(rows[t]), "focus": t == focus, "passes": bool(share >= r5.SHARE_OF_GAIN),
                    "purity_registered": round(p0, 3), "purity_common": round(p0 + share * (own - p0), 3),
                    "purity_own": round(own, 3), "share_of_gain": round(share, 3),
                    "own_shift_um": [float(a) for a in x["shift_um"]]})

    fig, axs = plt.subplots(1, 2, figsize=(11.0, 5.6), dpi=220)
    for ax, mv in zip(axs, (np.zeros(2), v)):
        ax.scatter(xy[inview, 0], xy[inview, 1], s=1.0, c=GREY, lw=0, rasterized=True, zorder=0)
        for i, st in enumerate(nucs):
            ax.contourf(gx, gy, fills[st].T, levels=[0.5, 2], colors=[NUC_FILL[i % len(NUC_FILL)]], zorder=1)
        for st in fills:
            ax.contour(gx, gy, fills[st].T, levels=[0.5], colors=["#5E6B78" if st in nucs else "#A3AEB9"],
                       linewidths=1.3 if st in nucs else 0.8, zorder=2)
        for o in out:
            col = TEAL if o["passes"] else ACC
            ax.contour(gx + mv[0], gy + mv[1], doms[o["type"]].T.astype(float), levels=[0.5], colors=[col],
                       linewidths=3.4 if o["focus"] else 1.5, zorder=4 if o["focus"] else 3,
                       alpha=1.0 if o["focus"] else 0.75)
        for st in fills:  # CCF names on top, haloed, fixed: the atlas does not move
            q = anchor(st)
            if q is None or "unassigned" in st or (st[:1].islower() and st not in nucs):  # fibre tracts: outline only
                continue
            big = st in nucs
            ax.text(q[0], q[1], st, fontsize=16 if big else 10.5, color="#3D4F61" if big else "#7D8A97",
                    ha="center", va="center", fontweight="bold" if big else "normal", zorder=5, path_effects=HALO)
        ax.set_xlim(c0[0] - half, c0[0] + half)
        ax.set_ylim(c0[1] - half, c0[1] + half)
        if dorsal_down:
            ax.invert_yaxis()  # dorsal up
        ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
    # Labels for the focus domain only, so the eye finds it in both panels.
    for ax, mv in zip(axs, (np.zeros(2), v)):
        dd = ndimage.distance_transform_edt(doms[focus])
        i, j = np.unravel_index(np.argmax(dd), dd.shape)
        c = np.array([gx[i], gy[j]]) + mv + np.array([0, 60 if dorsal_down else -60])
        ax.text(c[0], c[1], rows[focus]["label"].split()[0], fontsize=13, color=TEAL if out[0]["passes"] else ACC,
                ha="center", va="center", fontweight="bold", zorder=6, path_effects=HALO)
    T = axs[0].transAxes
    axs[0].annotate("", xy=(0.05, 0.95), xytext=(0.05, 0.83), xycoords=T, textcoords=T,
                    arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.6), zorder=8)
    axs[0].add_patch(plt.Rectangle((0.0, 0.76), 0.24, 0.24, transform=T, fc="white", ec="none", alpha=0.85, zorder=7))
    axs[0].text(0.05, 0.98, "D", transform=T, zorder=8, ha="center", va="center", fontsize=11, color=MUTED, fontweight="bold")
    mx = (0.05 - 0.12) if medial_left else (0.05 + 0.12)
    axs[0].annotate("", xy=(mx, 0.83), xytext=(0.05, 0.83), xycoords=T, textcoords=T,
                    arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.6), zorder=8)
    axs[0].text(mx + (-0.03 if medial_left else 0.03), 0.83, "M", transform=T, zorder=8, ha="center", va="center", fontsize=11,
                color=MUTED, fontweight="bold")
    W = 2 * half
    axs[1].plot([0.93 - 200 / W, 0.93], [0.04, 0.04], transform=axs[1].transAxes, c=INK, lw=3, zorder=8)
    axs[1].text(0.93 - 100 / W, 0.065, "200 µm", transform=axs[1].transAxes, ha="center", va="bottom", fontsize=11,
                color=INK)
    fig.tight_layout(pad=0.3, w_pad=1.5)
    fig.savefig(HERE / f"case_{n}.png", facecolor="white")
    plt.close(fig)

    # Shift key: every group member's own best shift from one origin, the common shift in ink; to scale.
    fig, ax = plt.subplots(figsize=(3.6, 3.6), dpi=220)
    for rr, ls in ((r5.MAX_SHIFT_UM, "-"), (100, ":")):
        ax.add_patch(plt.Circle((0, 0), rr, fill=False, ec="#C9D1D9", lw=1.0, ls=ls))
    ax.text(r5.MAX_SHIFT_UM * 0.72, -r5.MAX_SHIFT_UM * 0.72 - 8, "250 µm", ha="left", va="top", fontsize=11, color=MUTED)
    ax.text(100 * 0.72 + 4, -100 * 0.72 - 4, "100", ha="left", va="top", fontsize=10, color=MUTED)
    flip = -1 if dorsal_down else 1  # screen up = dorsal
    for o in sorted(out, key=lambda o: o["focus"]):
        u = np.array(o["own_shift_um"]) * np.array([1, flip])
        col = TEAL if o["passes"] else ACC
        ax.annotate("", xy=u, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.25",
                    color=col, lw=2.6 if o["focus"] else 1.5, shrinkA=0, shrinkB=0, alpha=1 if o["focus"] else 0.85))
    vc = v * np.array([1, flip])
    ax.annotate("", xy=vc, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>,head_length=0.7,head_width=0.35", color=INK,
                lw=3.4, shrinkA=0, shrinkB=0, path_effects=[pe.withStroke(linewidth=6, foreground="white")]))
    ax.plot(0, 0, "o", c=INK, ms=4)
    L = r5.MAX_SHIFT_UM + 8
    ax.set_xlim(-L, L); ax.set_ylim(-L - 25, L)
    ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout(pad=0.1)
    fig.savefig(HERE / f"key_{n}.png", facecolor="white", transparent=False)
    plt.close(fig)
    mag = float(np.hypot(*v))
    print(dataset, sec, side, focus, "common", v.tolist(), round(mag), [(o["label"], o["share_of_gain"]) for o in out])
    del ds
    return {"dataset": dataset, "section": sec, "side": side, "common_shift_um": round(mag),
            "neighbours_share": bool(fx["neighbours_share"]), "members": out}


res = [draw(i + 1, *c) for i, c in enumerate(CASES)]
(HERE / "cases.json").write_text(json.dumps(res, indent=1))
