#!/usr/bin/env python
"""Thalamus cleanup audit (2026-12-04).

1. Quote status: every quote_key in kb/graphs/thalamus/ and
   kb/annotation_transfer_runs/ (YAML), looked up in references/thalamus/quotes.
   Keys inside notes / free text are not counted (only `quote_key:` fields).
2. Stale comparisons: edge property_comparisons naming a marker that is no
   longer on the classical node (defining / negative / neuropeptide).
Writes ../audit.json and prints a summary.
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import yaml

RUN = Path(__file__).resolve().parent.parent
QK = re.compile(r'^\s*(?:-\s*)?quote_key:\s*"?(\d+_[0-9a-f]{8})"?\s*$')


def store() -> dict:
    out = {}
    for f in Path("references/thalamus/quotes").glob("*.json"):
        out.update(json.loads(f.read_text()))
    return out


def quote_rows(q: dict) -> list[dict]:
    rows = []
    files = list(Path("kb/graphs/thalamus").glob("*.yaml")) + list(Path("kb/annotation_transfer_runs").rglob("*.yaml"))
    for f in files:
        for i, ln in enumerate(f.read_text().splitlines(), 1):
            m = QK.match(ln)
            if m:
                k = m.group(1)
                v = q.get(k)
                rows.append({"file": str(f), "line": i, "key": k,
                             "status": v.get("status") if v else "MISSING_FROM_STORE",
                             "source_method": v.get("source_method") if v else None,
                             "superseded_by": (v or {}).get("superseded_by")})
    return rows


def stale_comparisons() -> list[dict]:
    out = []
    for f in Path("kb/graphs/thalamus").glob("*.yaml"):
        g = yaml.safe_load(f.read_text())
        nodes = {n["id"]: n for n in g.get("nodes") or []}
        for e in g.get("edges") or []:
            n = nodes.get(e.get("lit_type"))
            if not n:
                continue
            have = {"marker": {m["name_in_source"] for m in n.get("defining_markers") or []},
                    "negative": {m["name_in_source"] for m in n.get("negative_markers") or []},
                    "neuropeptide": {m["name_in_source"] for m in n.get("neuropeptides") or []}}
            for pc in e.get("property_comparisons") or []:
                p = pc.get("property", "")
                for pre, kind in (("negative_marker_", "negative"), ("marker_", "marker"), ("neuropeptide_", "neuropeptide")):
                    if p.startswith(pre) and p[len(pre):] not in have[kind]:
                        out.append({"file": str(f), "edge": e["id"], "property": p})
    return out


def main() -> None:
    q = store()
    rows = quote_rows(q)
    stale = stale_comparisons()
    c = Counter(r["status"] for r in rows)
    print("quote_key fields by status:", dict(c))
    bad = [r for r in rows if r["status"] not in ("VERIFIED", "PARTIAL", "PENDING") or r["superseded_by"]]
    for r in bad:
        print("  BAD", r)
    pend = defaultdict(list)
    for r in rows:
        if r["status"] == "PENDING":
            pend[r["key"].split("_")[0]].append(r)
    print("PENDING by corpus:", {k: len({x['key'] for x in v}) for k, v in pend.items()})
    print("stale comparisons:", len(stale))
    for s in stale:
        print("  STALE", s)
    (RUN / "audit.json").write_text(json.dumps({"quote_rows": rows, "stale": stale}, indent=1))


if __name__ == "__main__":
    main()
