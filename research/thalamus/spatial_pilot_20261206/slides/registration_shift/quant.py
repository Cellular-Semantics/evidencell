"""Two-brain check of the one-brain shift verdicts: numbers for the native charts (quant.json)."""
import json
import statistics as st
from collections import Counter
from pathlib import Path

IN = Path("/Users/do12/Documents/GitHub/evidencell_wt/spatial-pilot-thalamus/research/thalamus/spatial_pilot_20261206/inputs")
v = json.load(open(IN / "r5_validate.json"))
s = json.load(open(IN / "r5_shift.json"))
by = {(r["dataset"], r["type"]): r for r in s["rows"]}
SHIFTED = {"registration_corrected", "offset_unresolved", "corrected_unverified"}
rows = []
for x in v["rows"]:
    r = by[(x["dataset"], x["type"])]
    inf = r["neighbour_informative"]
    rows.append({**x, "agree_frac": (r["neighbour_agree"] / inf) if inf else None, "informative": inf})
sh = [r for r in rows if r["verdict"] in SHIFTED]
conf = Counter((r["reference"], r["verdict"]) for r in rows)
bins = [("none pass", lambda f: f == 0), ("under half", lambda f: 0 < f < 0.5), ("half or more", lambda f: 0.5 <= f < 1),
        ("all pass", lambda f: f == 1)]
hist = {ref: [sum(1 for r in sh if r["reference"] == ref and r["agree_frac"] is not None and fn(r["agree_frac"]))
              for _, fn in bins] for ref in ("registration", "persistent")}
pur = {ref: {"before": st.median(r["purity0"] for r in sh if r["reference"] == ref),
             "after": st.median(r["purity_shifted"] for r in sh if r["reference"] == ref),
             "n": sum(1 for r in sh if r["reference"] == ref)} for ref in ("registration", "persistent")}
verd = Counter((r["dataset"], r["verdict"]) for r in s["rows"] if r["kind"] == "discrete")
out = {"confusion": {f"{a}|{b}": n for (a, b), n in conf.items()}, "bins": [b for b, _ in bins], "hist": hist,
       "purity": pur, "n_pairs": v["n_pairs"],
       "slope": [{"ref": r["reference"], "label": r["label"], "dataset": r["dataset"], "p0": r["purity0"],
                  "p1": r["purity_shifted"], "verdict": r["verdict"]} for r in sh],
       "verdicts": {f"{d}|{k}": n for (d, k), n in verd.items()}}
Path("quant.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: out[k] for k in ("confusion", "hist", "purity", "verdicts")}, indent=1))
print("no-neighbour rows", [(r["label"], r["reference"], r["verdict"]) for r in sh if r["agree_frac"] is None])
