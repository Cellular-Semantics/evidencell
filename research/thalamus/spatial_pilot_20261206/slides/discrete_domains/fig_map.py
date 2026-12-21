"""Shift maps: every discrete domain in one section and side, with the move it needs."""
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

INK, ACC, TEAL, GREY, MUTED = "#12263A", "#E4572E", "#1B998B", "#D5DBE1", "#8A96A3"
plt.rcParams.update({"font.family": "Arial", "font.size": 11})
DOC = json.load(open("r5_shift.json"))
CASES = [  # dataset, section, side, focus type, title
    ("zhuang-abca-1", "Zhuang-ABCA-1.070", "L", "CS20230722_CLUS_2616", "Shared: one shift fixes the group"),
    ("yao2023-wmb-merfish", "C57BL6J-638850.43", "R", "CS20230722_CLUS_2675", "Not shared: neighbours need other moves"),
]


def draw(ax, dataset, sec, side, focus, title):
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
    group = {focus} | {n["type"] for n in fx.get("shifted_neighbours", [])}
    shares = {focus: fx.get("neighbours_share")}
    for n in fx.get("shifted_neighbours", []):
        shares[n["type"]] = n["share_at_common"] >= r5.SHARE_OF_GAIN
    m = SEC_OF[sec]
    S = SECS[sec]
    xy = ds.native_um[m]
    ax.scatter(xy[:, 0], xy[:, 1], s=1.2, c=GREY, lw=0, rasterized=True)
    gx = S.lo[0] + (np.arange(S.shape[0]) + 0.5) * GRID_UM
    gy = S.lo[1] + (np.arange(S.shape[1]) + 0.5) * GRID_UM
    c0 = np.array(fx["centre_um"])
    near = [t for t, x in entry.items() if np.hypot(*(np.array(x["centre_um"]) - c0)) <= r5.NEIGHBOUR_UM + 150]
    for t in near:
        x = entry[t]
        p = type_profile(ds, SECS, SEC_OF, None, t, names, keep_map=True)
        dom, tt = next((d, tt) for s, _S, d, tt in p["_maps"] if s == sec)
        ml = np.where(ds.has_ccf[m][tt], ds.ccf_um[m][tt][:, 2], np.nan)
        hd = r5.hemisphere_domains(S, dom, S.pix[tt], ml).get(side)
        if hd is None:
            continue
        moved = x["shift_mag_um"] > r5.STILL_UM
        in_group = t in group and moved
        if not in_group:
            ax.contour(gx, gy, hd.T.astype(float), levels=[0.5], colors=["#E3E7EB"], linewidths=1.0, zorder=2)
            continue
        col = TEAL if shares.get(t) else ACC
        lw = 3.0 if t == focus else 1.7
        ax.contour(gx, gy, hd.T.astype(float), levels=[0.5], colors=[col], linewidths=lw, zorder=3)
        c = np.array(x["centre_um"])
        lab = f"{rows[t]['label'].split()[0]} {rows[t]['main_structure']}"
        ax.text(c[0], c[1], lab, fontsize=10 if t != focus else 12, color=col,
                ha="center", va="center", fontweight="bold", zorder=5,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))
        if t == focus:
            vc = np.array(fx["common_shift_um"])
            ax.annotate("", xy=c + vc, xytext=c, zorder=7,
                        arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.6, ls="--", mutation_scale=16))
        if in_group:
            v = np.array(x["shift_um"])
            ax.annotate("", xy=c + v, xytext=c, zorder=6,
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2, mutation_scale=14))
    pad = r5.NEIGHBOUR_UM + 100
    ax.set_xlim(c0[0] - pad, c0[0] + pad)
    ax.set_ylim(c0[1] - pad * 0.85, c0[1] + pad * 0.85)
    h = ds.has_ccf[m]
    if np.corrcoef(xy[h][:, 1], ds.ccf_um[m][h][:, 1])[0, 1] > 0:
        ax.invert_yaxis()  # dorsal up
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title(title, fontsize=14, color=INK, loc="left", fontweight="bold", pad=10)
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    xb = min(x0, x1) + 0.74 * abs(x1 - x0); yb = max(y0, y1) - 0.05 * abs(y1 - y0)
    ax.plot([xb, xb + 200], [yb, yb], c=INK, lw=3)
    ax.text(xb + 100, yb - 0.02 * abs(y1 - y0), "200 µm", ha="center", va="bottom", fontsize=10, color=INK)
    print(dataset, sec, side, "focus", focus, "share", fx.get("neighbours_share"), "common", fx.get("common_shift_um"),
          [(rows[n["type"]]["label"].split()[0], n["share_at_common"]) for n in fx.get("shifted_neighbours", [])])
    del ds


fig, axs = plt.subplots(1, 2, figsize=(12, 5.4), dpi=200)
for ax, case in zip(axs, CASES):
    draw(ax, *case)
fig.tight_layout(pad=1.0, rect=(0, 0, 1, 0.97))
fig.savefig("shift_map.png", facecolor="white")
