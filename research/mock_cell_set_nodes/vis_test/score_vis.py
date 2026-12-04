"""Score Phillips 2019 clusters on Bakken's dissection-anchored LGd-vs-LP signature (#317 mock).

Signature: top 25 genes by score in Bakken lgd_vs_lp and lp_vs_lgd (de_run_20261204_bakken2021_lgn_de).
Score per cell: mean z(log1p CPM) of LGd-up genes minus mean z of LP-up genes, z across all
Phillips cells. Also the within-Visual DE overlap with the signature, and KB dLGN relay markers.
Run from the worktree root; the Phillips matrix is read from the marker-check-318 worktree."""

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from evidencell.local_de import cell_masks, load_dataset, normalise, read_spec

HERE = Path(__file__).resolve().parent
DATA_ROOT = Path("/Users/do12/Documents/GitHub/evidencell_wt/marker-check-318")

sig = yaml.safe_load(open(HERE / "signature.yaml"))
spec = read_spec(HERE / "vis_panel.yaml")
adata = normalise(load_dataset(spec, DATA_ROOT))
X = adata.to_df()
up = [g for g in sig["lgd_up"] if g in X]
down = [g for g in sig["lp_up"] if g in X]
z = (X[up + down] - X[up + down].mean()) / X[up + down].std(ddof=0).replace(0, np.nan)
score = z[up].mean(axis=1) - z[down].mean(axis=1)
obs = adata.obs
out = {"genes_used": {"lgd_up": len(up), "lp_up": len(down)}, "clusters": []}
for cl, idx in obs.groupby("cluster").groups.items():
    s = score.loc[idx]
    out["clusters"].append({"cluster": cl, "projection": obs.loc[idx, "Projection"].iloc[0], "n": len(idx),
                            "mean_score": round(float(s.mean()), 2), "frac_lgd_like": round(float((s > 0).mean()), 2)})
out["clusters"].sort(key=lambda r: -r["mean_score"])

counts = adata.layers["counts"]
markers = {}
for cl in ["Vis_1", "Vis_2", "Vis_3"]:
    m = (obs.cluster == cl).values
    markers[cl] = {g: round(float((np.asarray(counts[m][:, adata.var_names.get_loc(g)].todense() if hasattr(counts, "todense") else counts[m][:, adata.var_names.get_loc(g)]) > 0).mean()), 2)
                   for g in sig["kb_dlgn_relay_markers"] if g in adata.var_names}
out["kb_marker_detection"] = markers

runs = HERE / "runs/de_run_20261204_phillips2019_vis_clusters_de/de_results.yaml"
de = {c["comparison"]: c for c in yaml.safe_load(open(runs))["comparisons"]}
def top(cid, n=50): return [g["name_in_run"] for g in de[cid]["genes"] if g.get("rank_score")][:n]
ov = {}
for cid in ["vis_1_vs_vis_3", "vis_3_vs_vis_1", "vis_1_vs_visual_not_vis_1", "vis_3_vs_visual_not_vis_3", "vis_2_vs_vis_1", "vis_2_vs_vis_3"]:
    if cid not in de:
        continue
    t = set(top(cid))
    ov[cid] = {"lgd_up": sorted(t & set(sig["lgd_up"])), "lp_up": sorted(t & set(sig["lp_up"]))}
out["de_overlap_top50"] = ov
(HERE / "vis_scores.yaml").write_text(yaml.safe_dump(out, sort_keys=False))
print(yaml.safe_dump(out, sort_keys=False))
