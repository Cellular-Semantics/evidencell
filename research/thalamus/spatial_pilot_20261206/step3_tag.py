"""Spatial pilot, step 3: tag the pilot's target edges with what the pilot found.

    uv run python research/thalamus/spatial_pilot_20261206/step3_tag.py

For each (node, cluster) in stage_b/hypotheses.json, adds one caveat of type
OTHER whose description starts with TAG and gives the location gate and report
5 verdicts (step 1), the AT numbers for the node's own source labels (step 5),
the position within the nucleus where measured (step 2) and the marker-based
discovery rank (stage_b/discovery_ranks.json). Edges already tagged are left
alone. Uses the KB's ruamel round trip (kb_io.roundtrip_yaml) so the rest of each file is unchanged; check
the files afterwards with `just qc`.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from evidencell.kb_io import roundtrip_yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TAG = "[pilot:spatial-location]"


def table(name: str) -> list[dict]:
    return list(csv.DictReader((HERE / name).open(), delimiter="\t"))


def main() -> int:
    hyp = json.loads((HERE / "stage_b/hypotheses.json").read_text())
    ranks = json.loads((HERE / "stage_b/discovery_ranks.json").read_text())
    s1 = {(r["node"], r["cluster"]): r for r in table("step1_candidates.tsv")}
    s5 = {(r["node"], r["target"]): r for r in table("step5_at.tsv")}
    trn = {r["cluster"]: r for r in table("step2_trn.tsv")}
    pvt = {r["cluster"]: r for r in table("step2_pvt.tsv")}
    yaml = roundtrip_yaml()  # the KB's own round-trip settings, as emit-stage-b uses
    n_added = 0
    for node, accs in hyp.items():
        f = ROOT / f"kb/graphs/thalamus/{node}.yaml"
        doc = yaml.load(f)
        changed = False
        for e in doc["edges"]:
            t = e["taxonomy_type"]
            if t not in accs:
                continue
            caveats = e.setdefault("caveats", [])
            if any(str(c.get("description", "")).startswith(TAG) for c in caveats):
                continue
            a = s1.get((node, t), {})
            parts = [f"{TAG} Location-first candidate: discrete domain in {a.get('nucleus')}, gate {a.get('gate')} "
                     f"(report 5: Yao {a.get('yao202_verdict')}, purity {a.get('yao202_purity0')}; "
                     f"ABCA-1 {a.get('zhuang_verdict')}, purity {a.get('zhuang_purity0')})."]
            at = s5.get((node, t))
            if at:
                parts.append(f"AT ({at['source_label']}): F1 {float(at['f1']):.2f}, coverage {float(at['coverage']):.2f}, "
                             f"purity {float(at['purity']):.2f}.")
            if t in trn:
                r = trn[t]
                parts.append(f"Depth in the RT sheet (0 rim, 1 middle): Yao {r.get('yao202_depth')}, "
                             f"ABCA-1 {r.get('zhuang_depth')}; Spp1 {r['Spp1']}, Ecel1 {r['Ecel1']}.")
            if t in pvt:
                r = pvt[t]
                parts.append(f"Median CCF AP: Yao {r.get('yao202_ap_um')} µm, ABCA-1 {r.get('zhuang_ap_um')} µm.")
            parts.append(f"Marker-based discovery rank {ranks.get(node, {}).get(t)}. "
                         "Spatial pilot 2026-12-06 (research/thalamus/spatial_pilot_20261206/); "
                         "location also feeds this edge's location comparison, so it is not independent of it.")
            caveats.append({"caveat_type": "OTHER", "description": " ".join(parts)})
            changed = True
            n_added += 1
        if changed:
            yaml.dump(doc, f)
    print(f"added {n_added} caveat(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
