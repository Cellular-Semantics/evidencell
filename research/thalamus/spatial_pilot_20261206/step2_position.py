"""Spatial pilot, step 2: position of candidate clusters within their nucleus.

    CELL_POSITIONS_DATA=<data root> uv run --with "cell-positions @ <pkg-cell-positions--v0.4.0 tarball>" \
        python research/thalamus/spatial_pilot_20261206/step2_position.py

Sub-zone nodes are defined by position within a nucleus. Two descriptors,
both measured on the cells themselves:

- TRN core / shell (Li et al. 2020: Spp1 core, Ecel1 shell). In each section
  the RT outline is drawn from the RT candidate clusters' own cells (their
  share of all cells, smoothed over 50 µm, at least half its typical value):
  no CCF registration involved. Each cluster's cells get a depth from that
  outline's edge, normalised by the local half-thickness (the largest depth
  within 200 µm), 0 at the rim and 1 on the midline of the sheet. Spp1 and
  Ecel1 mean expression per cluster (TaxonomyDB.expression) is the check
  that does not use position.
- aPVT / pPVT. The median CCF anterior-posterior position of each PVT
  candidate cluster's cells, in each brain. At this scale (the PVT spans
  about 2 mm) registration error is small.

dLGN core / shell is not measured: one cluster (2650) covers both, and AT
puts both source labels on it (step 5), so no cluster-level candidate can
separate them. Writes step2_trn.tsv, step2_pvt.tsv and step2_summary.md.
"""

from __future__ import annotations

import csv
import os
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import ndimage

from cell_positions import scoring
from evidencell.taxonomy_db import TaxonomyDB

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = Path(os.environ["CELL_POSITIONS_DATA"])
BRAINS = ("yao2023-wmb-merfish", "zhuang-abca-1")
GRID, SIGMA, HALF_WIN = 10.0, 50.0, 200.0
MIN_SECTION = 30
RIM, CORE = 0.33, 0.67


def candidates(node: str, gates=("pass", "pending")) -> dict[str, str]:
    out = {}
    for r in csv.DictReader((HERE / "step1_candidates.tsv").open(), delimiter="\t"):
        if r["node"] == node and r["gate"] in gates:
            out[r["cluster"]] = r["label"]
    return out


def depth_by_cluster(ds, group: set[str]) -> dict[str, list[float]]:
    types = ds.types.astype(str)
    in_group = np.isin(types, list(group))
    out = defaultdict(list)
    for s in np.unique(ds.section[in_group]):
        m = np.flatnonzero(ds.section == s)
        g = in_group[m]
        if g.sum() < MIN_SECTION:
            continue
        xy = ds.native_um[m]
        lo = xy.min(0) - 300
        shape = tuple(np.ceil((xy.max(0) + 300 - lo) / GRID).astype(int))
        pix = np.floor((xy - lo) / GRID).astype(int)

        def smooth(mask):
            img = np.zeros(shape)
            np.add.at(img, (pix[mask, 0], pix[mask, 1]), 1.0)
            return ndimage.gaussian_filter(img, SIGMA / GRID)

        allc, grp = smooth(np.ones(len(m), bool)), smooth(g)
        tissue = allc >= 0.05 * np.median(allc[allc > 0])
        share = np.where(tissue, grp / np.maximum(allc, 1e-9), 0)
        ref = np.median(share[pix[g, 0], pix[g, 1]])
        mask = tissue & (share >= 0.5 * ref)
        lab, nc = ndimage.label(mask)
        per = np.bincount(lab[pix[g, 0], pix[g, 1]], minlength=nc + 1)
        mask = np.isin(lab, np.flatnonzero(per >= 20)[np.flatnonzero(per >= 20) > 0])
        if not mask.any():
            continue
        d = ndimage.distance_transform_edt(mask) * GRID
        dmax = ndimage.maximum_filter(d, size=int(2 * HALF_WIN / GRID) + 1)
        dn = np.where(dmax > 0, d / np.maximum(dmax, 1e-9), 0)
        dc = dn[pix[:, 0], pix[:, 1]]
        inside = mask[pix[:, 0], pix[:, 1]]
        for t in group:
            sel = (types[m] == t) & inside
            out[t].extend(dc[sel].tolist())
    return out


def main() -> int:
    db = TaxonomyDB(ROOT / "kb/taxonomy/CCN20230722/CCN20230722.db")
    trn = candidates("trn_gabaergic_neuron")
    pvt = candidates("pvt_glutamatergic_neuron", gates=("pass", "pending", "fail"))
    pvt["CS20230722_CLUS_2639"] = "2639 CM-IAD-CL-PCN Sema5b Glut_2"  # AT-best for PVT2 (step 5)
    ex = db.expression(["Spp1", "Ecel1"], accessions=list(trn))
    trn_rows = {t: {"cluster": t, "label": lab, "Spp1": round(ex.for_node(t).get("Spp1", float("nan")), 2),
                    "Ecel1": round(ex.for_node(t).get("Ecel1", float("nan")), 2)} for t, lab in trn.items()}
    pvt_rows = {t: {"cluster": t, "label": lab} for t, lab in pvt.items()}
    for b in BRAINS:
        ds = scoring.load_dataset(DATA / "converted" / f"{b}.h5ad", DATA, "cluster")
        short = b.split("-")[0][:6]
        dep = depth_by_cluster(ds, set(trn))
        for t, v in dep.items():
            v = np.array(v)
            trn_rows[t].update({f"{short}_n": len(v),
                                f"{short}_depth": round(float(np.median(v)), 2) if len(v) else None,
                                f"{short}_rim": round(float(np.mean(v < RIM)), 2) if len(v) else None})
        types = ds.types.astype(str)
        for t in pvt:
            sel = (types == t) & ds.has_ccf
            pvt_rows[t][f"{short}_n"] = int(sel.sum())
            pvt_rows[t][f"{short}_ap_um"] = round(float(np.median(ds.ccf_um[sel, 0])), 0) if sel.sum() >= 20 else None
        del ds
    lines = ["# Step 2: position within the nucleus", "",
             "Generated by `step2_position.py`; see its docstring for the measures.", "",
             "## TRN: depth in the RT sheet (0 rim, 1 middle) against Spp1 / Ecel1", "",
             "| cluster | Spp1 | Ecel1 | depth Yao | rim share Yao | depth ABCA-1 | rim share ABCA-1 |", "|---|---|---|---|---|---|---|"]
    for r in sorted(trn_rows.values(), key=lambda r: -(r.get("yao202_depth") or -1)):
        lines.append(f"| {r['label']} | {r['Spp1']} | {r['Ecel1']} | {r.get('yao202_depth')} | {r.get('yao202_rim')} | "
                     f"{r.get('zhuang_depth')} | {r.get('zhuang_rim')} |")
    lines += ["", "## PVT: median CCF anterior-posterior position (µm, larger = more posterior)", "",
              "| cluster | AP Yao (n) | AP ABCA-1 (n) |", "|---|---|---|"]
    for r in sorted(pvt_rows.values(), key=lambda r: r.get("yao202_ap_um") or 1e9):
        lines.append(f"| {r['label']} | {r.get('yao202_ap_um')} ({r.get('yao202_n')}) | {r.get('zhuang_ap_um')} ({r.get('zhuang_n')}) |")
    if ex.not_measured:
        lines += ["", f"Not measured: {ex.not_measured}"]
    lines += ["", f"Expression from {ex.source_file}."]
    for name, rows in (("step2_trn.tsv", trn_rows), ("step2_pvt.tsv", pvt_rows)):
        rows = list(rows.values())
        keys = list(dict.fromkeys(k for r in rows for k in r))
        with (HERE / name).open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=keys, delimiter="\t")
            w.writeheader()
            w.writerows(rows)
    (HERE / "step2_summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
