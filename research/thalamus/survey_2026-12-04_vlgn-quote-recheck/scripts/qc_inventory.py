#!/usr/bin/env python
"""Build the quote-check inventory for the vLGN / LGv recheck.

Scope (task brief, 2026-12-04):
  - every quote added_by 20261125_thalamus_lgv_report_ingest (vLGN_GABA.pdf)
  - quotes added_by 20261111_thalamus_report_ingest (THA-M-T1-R1.pdf) that the
    10 vLGN/LGv nodes cite
  - any other report-derived quote the 10 nodes cite
Quotes already settled (status != PENDING; e.g. by the dLGN #328 / IGL #327
rechecks) are listed with in_scope=false and not re-checked.

Writes ../inventory.json: one record per quote with paper metadata, KB uses and
the anachronism / self-citation flags from anachronism_check.py.
Run from the repo root: uv run python research/.../scripts/qc_inventory.py
"""
from __future__ import annotations

import csv
import glob
import json
import re
from pathlib import Path

ROOT = Path(".")
RUN_DIR = Path(__file__).resolve().parent.parent
NODES = """vlgn_gabaergic_neuron vlgn_local_gabaergic_interneuron vlgn_sc_projecting_gabaergic_neuron
vlgne_gabaergic_neuron vlgni_gabaergic_neuron lgv_igl_gabaergic_neuron
lgv_igl_lhb_projecting_gabaergic_neuron lgv_igl_lpbn_projecting_gabaergic_neuron
lgv_igl_reuniens_projecting_neuron lgv_igl_sox14_gabaergic_neuron""".split()
RUNS = {
    "20261125_thalamus_lgv_report_ingest": ("inputs/deepsearch/vLGN_GABA.pdf", "all"),
    "20261111_thalamus_report_ingest": ("inputs/deepsearch/THA-M-T1-R1.pdf", "cited"),
}
REPORT_METHODS = {"DEEPSEARCH_REPORT", "ASTA_REPORT"}


def kb_uses() -> dict[str, list[str]]:
    uses: dict[str, list[str]] = {}
    for n in NODES:
        lines = (ROOT / f"kb/graphs/thalamus/{n}.yaml").read_text().splitlines()
        for i, line in enumerate(lines, 1):
            for m in re.finditer(r"\b(\d{3,10}_[0-9a-f]{8})\b", line):
                uses.setdefault(m.group(1), []).append(f"{n}:{i}")
    return uses


def main() -> None:
    quotes, papers = {}, {}
    for f in glob.glob("references/thalamus/quotes/*.json"):
        for k, v in json.load(open(f)).items():
            quotes[k] = v
    for f in glob.glob("references/thalamus/papers/*.json"):
        p = json.load(open(f))
        papers[str(p["corpus_id"])] = p
    uses = kb_uses()
    missing = sorted(k for k in uses if k not in quotes)
    if missing:
        print("KB keys not in thalamus store:", missing)
    flags: dict[str, list[str]] = {}
    off = RUN_DIR / "offline"
    for row in csv.DictReader(open(off / "anachronistic_quotes.tsv"), delimiter="\t"):
        flags.setdefault(row["quote_key"], []).append(
            f"ANACHRONISM_{row['severity']}: {row['late_citations']}")
    for row in csv.DictReader(open(off / "other_attribution_flags.tsv"), delimiter="\t"):
        flags.setdefault(row["quote_key"], []).append(row.get("flag") or "OTHER_FLAG")

    inv = []
    for k, q in sorted(quotes.items()):
        run = q.get("added_by")
        in_scope = (run in RUNS and (RUNS[run][1] == "all" or k in uses)) or (
            k in uses and q.get("source_method") in REPORT_METHODS)
        if not in_scope:
            continue
        cid = k.split("_")[0]
        p = papers.get(cid, {})
        inv.append({
            "quote_key": k,
            "corpus_id": cid,
            "author_key": (p.get("author_keys") or [None])[0],
            "year": p.get("year"),
            "title": p.get("title"),
            "pmid": p.get("pmid"),
            "added_by": run,
            "report_pdf": RUNS.get(run, (None,))[0],
            "status_before": q.get("status"),
            "to_check": q.get("status") == "PENDING",
            "section": q.get("section"),
            "claims": q.get("claims"),
            "kb_uses": uses.get(k, []),
            "offline_flags": flags.get(k, []),
            "text": q["text"],
        })
    (RUN_DIR / "inventory.json").write_text(json.dumps(inv, indent=1, ensure_ascii=False))
    from collections import Counter
    print(Counter((r["added_by"], r["status_before"], bool(r["kb_uses"])) for r in inv))
    print("to check:", sum(r["to_check"] for r in inv),
          "flagged:", [r["quote_key"] for r in inv if r["offline_flags"]])


if __name__ == "__main__":
    main()
