import sys, json
from collections import Counter
from pathlib import Path
A = Path("/Users/do12/Documents/GitHub/skills/atlas-skills/.claude/worktrees/spatial-colocation-scoring/analyses/thalamus-colocation")
sys.path.insert(0, str(A))
import numpy as np
from common import load, profile
from r4_discrete import GRID_UM, Section, type_profile
import r5_shift as r5
from cell_positions import scoring
ds = load("yao2023-wmb-merfish", "cluster")
prof = profile(ds, "cluster")
names = scoring._terms(ds).names_at(ds.parcellation_index, prof.region_level)
SECS, SEC_OF = {}, {}
for s in np.unique(ds.section):
    SEC_OF[s] = np.flatnonzero(ds.section == s); SECS[s] = Section(ds.native_um[SEC_OF[s]])
SEC, HEMI, REF = "C57BL6J-638850.43", "R", "CS20230722_CLUS_2675"
doc = json.load(open("r5_shift.json"))
cands = [r for r in doc["rows"] if r["dataset"].startswith("yao") and r["kind"] == "discrete"
         and any(x["section"] == SEC and x["hemisphere"] == HEMI for x in r["sections"])]
m = SEC_OF[SEC]; S = SECS[SEC]
reg = ds.has_ccf[m]
all_img = r5.count_image(S, reg)
V = np.array([0.0, -190.0]); kV = int(np.argmin(np.hypot(*(r5.SHIFTS - V).T)))
out = []
ref_c = None
for r in sorted(cands, key=lambda r: r["type"] != REF):
    t, st = r["type"], r["main_structure"]
    p = type_profile(ds, SECS, SEC_OF, None, t, names, keep_map=True)
    dom, tt = next((d, tt) for s, _S, d, tt in p["_maps"] if s == SEC)
    ml = np.where(ds.has_ccf[m][tt], ds.ccf_um[m][tt][:, 2], np.nan)
    hd = r5.hemisphere_domains(S, dom, S.pix[tt], ml).get(HEMI)
    if hd is None or not hd.any():
        continue
    M = r5.scan(r5.count_image(S, reg & (names[m] == st)), hd); Aa = r5.scan(all_img, hd)
    k, _tie, pur = r5.own_shift(M, Aa)
    ys, xs = np.nonzero(hd); c = S.lo + (np.array([ys.mean(), xs.mean()]) + 0.5) * GRID_UM
    if t == REF:
        ref_c = c
        # registered labels of the cells inside the domain, as is and after the shift
        cells = S.pix
        inside = hd[cells[:, 0], cells[:, 1]] & reg
        print("labels inside 2675 domain as registered:", Counter(names[m][inside]).most_common(6))
    d = float(np.hypot(*(c - ref_c)))
    out.append((d, r["label"], st, float(pur[r5.ZERO]), float(pur[kV]), float(r5.MAG[k]), r5.SHIFTS[k].tolist()))
print(f"{'dist':>5}  {'type':32} {'nuc':5} {'p0':>5} {'p@2675shift':>11} {'own shift':>9}")
for d, lab, st, p0, pv, mk, v in sorted(out):
    print(f"{d:5.0f}  {lab[:32]:32} {st:5} {p0:5.2f} {pv:11.2f} {mk:6.0f} {v}")
