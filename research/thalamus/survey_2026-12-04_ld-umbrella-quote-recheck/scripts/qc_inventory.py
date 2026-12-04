#!/usr/bin/env python
"""Build the quote-check inventory for the LD + umbrella recheck.

Scope (task brief, 2026-12-04):
  - every quote added_by 20261128_thalamus_report_ingest (LD_excitatory.pdf)
  - every quote added_by 20261111_thalamus_report_ingest (THA-M-T1-R1.pdf) still
    PENDING, whichever node cites it (uncited ones too), EXCEPT keys cited by a
    TRN or ATN node file on main (checked by the TRN / ATN sibling jobs)
  - any other DEEPSEARCH_REPORT quote the two nodes cite that is not yet checked
    (status PENDING)

Writes ../inventory.json: one record per quote with paper metadata, KB uses
(all thalamus graph files) and the anachronism / self-citation flags from
anachronism_check.py (offline/*.tsv).
Run from the repo root.
"""
from __future__ import annotations

import csv
import glob
import json
import re
from pathlib import Path

ROOT = Path(".")
RUN_DIR = Path(__file__).resolve().parent.parent
NODES = ["laterodorsal_thalamic_nucleus_excitatory_neuron",
         "thalamic_glutamatergic_projection_neuron"]
SIBLING = re.compile(r"^(trn_|anterior_|anterodorsal_|anteromedial_|anteroventral_)")
RUNS = {
    "20261128_thalamus_report_ingest": ("inputs/deepsearch/LD_excitatory.pdf", "all"),
    "20261111_thalamus_report_ingest": ("inputs/deepsearch/THA-M-T1-R1.pdf", "pending"),
    # cited by the LD node only through its ingest's reuse of ATN quotes
    "20261115_thalamus_atn_report_ingest": ("inputs/deepsearch/ATN_Glut.pdf", "cited"),
}
KEY = re.compile(r"\b(\d{4,}_[0-9a-f]{8})\b")


def kb_uses() -> dict[str, list[str]]:
    uses: dict[str, list[str]] = {}
    for f in sorted(glob.glob("kb/graphs/thalamus/*.yaml")):
        n = Path(f).stem
        for i, line in enumerate(Path(f).read_text().splitlines(), 1):
            for k in KEY.findall(line):
                uses.setdefault(k, []).append(f"{n}:{i}")
    return uses


def report_uses() -> dict[str, list[str]]:
    uses: dict[str, list[str]] = {}
    for f in sorted(glob.glob("reports/thalamus/*.md")):
        for k in set(KEY.findall(Path(f).read_text())):
            uses.setdefault(k, []).append(Path(f).name)
    return uses


def main() -> None:
    quotes, papers = {}, {}
    for f in glob.glob("references/thalamus/quotes/*.json"):
        quotes.update(json.load(open(f)))
    for f in glob.glob("references/thalamus/papers/*.json"):
        p = json.load(open(f))
        papers[str(p["corpus_id"])] = p
    uses, rep = kb_uses(), report_uses()
    flags: dict[str, list[str]] = {}
    off = RUN_DIR / "offline"
    for row in csv.DictReader(open(off / "anachronistic_quotes.tsv"), delimiter="\t"):
        flags.setdefault(row["quote_key"], []).append(
            f"ANACHRONISM_{row['severity']}: {row['late_citations']}")
    for row in csv.DictReader(open(off / "other_attribution_flags.tsv"), delimiter="\t"):
        flags.setdefault(row["quote_key"], []).append(
            f"{row.get('flag') or 'OTHER_FLAG'}: {row.get('detail', '')}".strip(": "))

    inv, skipped_sibling = [], []
    for k, q in sorted(quotes.items()):
        run = q.get("added_by")
        u = uses.get(k, [])
        nodes_citing = sorted({x.split(":")[0] for x in u})
        ours = any(n in NODES for n in nodes_citing)
        if run == "20261128_thalamus_report_ingest":
            in_scope = True
        elif run == "20261111_thalamus_report_ingest" and q.get("status") == "PENDING":
            if any(SIBLING.match(n) for n in nodes_citing):
                skipped_sibling.append({"quote_key": k, "cited_by": nodes_citing})
                in_scope = False
            else:
                in_scope = True
        else:
            in_scope = ours and q.get("source_method") == "DEEPSEARCH_REPORT" \
                and q.get("status") == "PENDING"
        if not in_scope:
            continue
        cid = k.split("_")[0]
        p = papers.get(cid, {})
        inv.append({
            "quote_key": k,
            "corpus_id": cid,
            "author_key": (p.get("author_keys") or [None])[0],
            "year": p.get("year"),
            "pmid": p.get("pmid"),
            "title": p.get("title"),
            "added_by": run,
            "report_pdf": RUNS.get(run, (q.get("source_document"),))[0],
            "status_before": q.get("status"),
            "section": q.get("section"),
            "claims": q.get("claims"),
            "kb_uses": u,
            "report_uses": rep.get(k, []),
            "offline_flags": flags.get(k, []),
            "text": q["text"],
        })
    (RUN_DIR / "inventory.json").write_text(json.dumps(inv, indent=1, ensure_ascii=False))
    (RUN_DIR / "inventory_skipped_sibling.json").write_text(json.dumps(skipped_sibling, indent=1))
    by_run: dict[str, list[int]] = {}
    for r in inv:
        c = by_run.setdefault(r["added_by"], [0, 0, 0])
        c[0] += 1
        c[1] += bool(r["kb_uses"])
        c[2] += bool(r["offline_flags"])
    for run, (n, cited, fl) in by_run.items():
        print(f"{run}: {n} quotes, {cited} KB-cited, {fl} offline-flagged")
    print("total", len(inv), "skipped (TRN/ATN sibling)", len(skipped_sibling))


if __name__ == "__main__":
    main()
