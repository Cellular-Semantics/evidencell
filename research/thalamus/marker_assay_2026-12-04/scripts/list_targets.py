"""List NOT_STATED marker sources for a region (optionally a node subset).

Reads kb/graphs/{region}/*.yaml and references/{region}/, and prints / writes
one row per NOT_STATED MarkerSource: node, field, symbol, ref, quote_key,
quote status, the source's method/scope, the marker's other sources and their
marker_types, and the quote text. Run from the repo root.

    uv run python research/.../scripts/list_targets.py thalamus \
        --nodes trn_gabaergic_neuron,trn_spp1_core_neuron --out targets.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml
from evidencell.references import load_quotes

FIELDS = ("defining_markers", "negative_markers", "neuropeptides")
CLAIM_TYPE = {"defining_markers": "marker", "negative_markers": "negative_marker", "neuropeptides": "neuropeptide"}


def targets(region: str, nodes: list[str] | None) -> list[dict]:
    quotes = load_quotes(Path("references") / region)
    rows = []
    for f in sorted(Path("kb/graphs", region).glob("*.yaml")):
        doc = yaml.safe_load(f.read_text())
        for node in doc.get("nodes") or []:
            if nodes and node["id"] not in nodes:
                continue
            for fld in FIELDS:
                for m in node.get(fld) or []:
                    for s in m.get("sources") or []:
                        if s.get("marker_type") != "NOT_STATED":
                            continue
                        q = quotes.get(s.get("quote_key"), {})
                        rows.append({
                            "file": str(f), "node": node["id"], "field": fld, "claim_type": CLAIM_TYPE[fld],
                            "symbol": m.get("symbol") or m.get("name_in_source"),
                            "ncbi_gene_id": m.get("ncbi_gene_id"),
                            "ref": s.get("ref"), "quote_key": s.get("quote_key"),
                            "quote_status": q.get("status"), "method": s.get("method"),
                            "scope": s.get("scope"),
                            "other_sources": [(x.get("ref"), x.get("marker_type")) for x in m["sources"] if x is not s],
                            "quote": q.get("text", ""),
                        })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("region")
    ap.add_argument("--nodes", default="")
    ap.add_argument("--out")
    a = ap.parse_args()
    rows = targets(a.region, [n for n in a.nodes.split(",") if n] or None)
    for i, r in enumerate(rows, 1):
        print(f"{i:3d} {r['node']} {r['field']} {r['symbol']} {r['ref']} {r['quote_key']}")
    print(f"{len(rows)} NOT_STATED sources")
    if a.out:
        Path(a.out).write_text(json.dumps(rows, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
