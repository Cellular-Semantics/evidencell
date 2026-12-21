"""Where 2613 sits relative to 2614 within AD, section by section (both brains).

    CELL_POSITIONS_DATA=<data root> uv run --with "cell-positions @ <pkg-cell-positions--v0.4.0>" \
        python research/thalamus/spatial_pilot_20261206/ad_position/ad_position.py

The literature hypothesis: calretinin-positive (Calb2-high, 2613) cells are
medial in AD, calretinin-negative (2614) lateral. CCF registration error
shifts both clusters together within a section, so the difference between
their medians in the same section and hemisphere is robust to it; absolute
positions are not. Per section and side with at least MIN cells of each:
2613 minus 2614 in distance from the midline (negative = 2613 more medial),
in DV (negative = 2613 more dorsal) and AP. Writes ad_position.json.
"""
import json
import os
from pathlib import Path

import numpy as np
from cell_positions import scoring

DATA = Path(os.environ["CELL_POSITIONS_DATA"])
MID, MIN = 5700.0, 15
out = {}
for b in ("yao2023-wmb-merfish", "zhuang-abca-1"):
    ds = scoring.load_dataset(DATA / "converted" / f"{b}.h5ad", DATA, "cluster")
    t = ds.types.astype(str)
    a, c = (t == "CS20230722_CLUS_2613") & ds.has_ccf, (t == "CS20230722_CLUS_2614") & ds.has_ccf
    rows = []
    for s in np.unique(ds.section[a | c]):
        for side, sel in (("L", ds.ccf_um[:, 2] < MID), ("R", ds.ccf_um[:, 2] >= MID)):
            m3, m4 = a & (ds.section == s) & sel, c & (ds.section == s) & sel
            if m3.sum() < MIN or m4.sum() < MIN:
                continue
            x3, x4 = ds.ccf_um[m3], ds.ccf_um[m4]
            rows.append({"section": str(s), "side": side, "n2613": int(m3.sum()), "n2614": int(m4.sum()),
                         "d_midline": round(float(np.median(np.abs(x3[:, 2] - MID)) - np.median(np.abs(x4[:, 2] - MID)))),
                         "d_dv": round(float(np.median(x3[:, 1]) - np.median(x4[:, 1]))),
                         "d_ap": round(float(np.median(x3[:, 0]) - np.median(x4[:, 0])))})
    dm = np.array([r["d_midline"] for r in rows]); dv = np.array([r["d_dv"] for r in rows])
    out[b] = {"sections": rows, "n": len(rows),
              "more_medial": int((dm < 0).sum()), "median_d_midline": float(np.median(dm)) if len(dm) else None,
              "more_dorsal": int((dv < 0).sum()), "median_d_dv": float(np.median(dv)) if len(dv) else None}
    print(b, {k: v for k, v in out[b].items() if k != "sections"})
    for r in rows:
        print("   ", r)
    del ds
Path(__file__).with_name("ad_position.json").write_text(json.dumps(out, indent=1))
