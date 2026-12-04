#!/usr/bin/env python
"""Build the quote-check inventory for the ATN recheck (copied from the dLGN run).

Scope (task brief, 2026-12-04):
  - every quote added_by 20261115_thalamus_atn_report_ingest (ATN_Glut.pdf)
  - quotes added_by 20261111_thalamus_report_ingest (THA-M-T1-R1.pdf) that the
    4 ATN nodes cite
  - any other DEEPSEARCH_REPORT quote the 4 nodes cite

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
NODES = """anterior_thalamic_nucleus_excitatory_neuron anterodorsal_thalamic_nucleus_excitatory_neuron
anteroventral_thalamic_nucleus_excitatory_neuron anteromedial_thalamic_nucleus_excitatory_neuron""".split()
RUNS = {
    "20261115_thalamus_atn_report_ingest": ("inputs/deepsearch/ATN_Glut.pdf", "all"),
    "20261111_thalamus_report_ingest": ("inputs/deepsearch/THA-M-T1-R1.pdf", "cited"),
}


def kb_uses() -> dict[str, list[str]]:
    uses: dict[str, list[str]] = {}
    for n in NODES:
        lines = (ROOT / f"kb/graphs/thalamus/{n}.yaml").read_text().splitlines()
        for i, line in enumerate(lines, 1):
            m = re.search(r"quote_key:\s*[\"']?(\w+)", line)
            if m:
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
            k in uses and q.get("source_method") == "DEEPSEARCH_REPORT")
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
            "added_by": run,
            "report_pdf": RUNS.get(run, (None,))[0],
            "status_before": q.get("status"),
            "section": q.get("section"),
            "claims": q.get("claims"),
            "kb_uses": uses.get(k, []),
            "offline_flags": flags.get(k, []),
            "text": q["text"],
        })
    (RUN_DIR / "inventory.json").write_text(json.dumps(inv, indent=1, ensure_ascii=False))
    by_run: dict[str, list[int]] = {}
    for r in inv:
        c = by_run.setdefault(r["added_by"], [0, 0, 0])
        c[0] += 1
        c[1] += bool(r["kb_uses"])
        c[2] += bool(r["offline_flags"])
    for run, (n, cited, fl) in by_run.items():
        print(f"{run}: {n} quotes, {cited} KB-cited, {fl} offline-flagged")
    print("total", len(inv))


if __name__ == "__main__":
    main()
