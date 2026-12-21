"""Where the PVT clusters sit on Gao et al.'s three axes, in CCF µm (both brains)."""
import json
from pathlib import Path
import numpy as np
from cell_positions import scoring
DATA = Path("/Users/do12/Documents/GitHub/evidencell_wt/spatial-cell-positions/conf/spatial")
CL = {"2626": "PVT4", "2624": "PVT3", "2621": "PVT1", "2639": "PVT2"}
out = {}
for b in ("yao2023-wmb-merfish", "zhuang-abca-1"):
    ds = scoring.load_dataset(DATA / "converted" / f"{b}.h5ad", DATA, "cluster")
    t = ds.types.astype(str)
    for c in CL:
        sel = (t == f"CS20230722_CLUS_{c}") & ds.has_ccf
        if sel.sum() < 20:
            continue
        x = ds.ccf_um[sel]
        out.setdefault(c, {})[b] = {"n": int(sel.sum()), "ap": round(float(np.median(x[:, 0]))),
                                    "dv": round(float(np.median(x[:, 1]))),
                                    "ml_from_midline": round(float(np.median(np.abs(x[:, 2] - 5700))))}
    del ds
print(json.dumps(out, indent=1))
json.dump(out, open("pvt_axes.json", "w"), indent=1)
