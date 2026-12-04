#!/usr/bin/env python
"""Step 4: look for the true source of a misattributed / NOT_FOUND quote.

Plan per quote (budget ~5 Asta calls), stopping at the first VERBATIM/CLOSE:
  1  open snippet_search on the exact text (limit 20)
  2+ snippet_search restricted to batches of the same report's other papers
     (20261125_thalamus_lgv_report_ingest/pdf_corpus_ids.json), and any extra
     corpus ids passed with --extra (e.g. a preprint found by call 1, or later
     papers the quote itself cites)
Graded per sentence (qc_lib.grade), per corpus id. Results accumulate in
../step4_results.json. Usage: qc_step4.py KEY [--open-only] [--extra ID,ID]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import asta  # noqa: E402
from qc_lib import grade  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent
OUT = RUN_DIR / "step4_results.json"
REPORT_IDS = json.loads((RUN_DIR.parent / "20261125_thalamus_lgv_report_ingest" /
                         "pdf_corpus_ids.json").read_text())


def attempt(q: dict, n: int, kind: str, pids: list[str]) -> dict:
    args_pids = ",".join(f"CorpusId:{i}" for i in pids)
    sn = asta.snippet_search(q["text"][:1000], tag=f"s4_{q['quote_key']}_{n}",
                             paper_ids=args_pids, limit=20)
    by_paper: dict[str, list[str]] = {}
    for s in sn:
        by_paper.setdefault(s["corpus_id"], []).append(s["text"])
    best = {"verdict": "NOT_FOUND", "corpus_id": None, "min_score": 0.0}
    rank = {"VERBATIM": 3, "CLOSE": 2, "PARTIAL": 1, "NOT_FOUND": 0}
    for cid, texts in by_paper.items():
        g = grade(q["text"], texts)
        key = (rank[g["verdict"]], g["min_score"])
        if key > (rank[best["verdict"]], best["min_score"]):
            best = {"verdict": g["verdict"], "corpus_id": cid, "min_score": g["min_score"],
                    "title": next(s["title"] for s in sn if s["corpus_id"] == cid),
                    "sentences": g["sentences"]}
    rec = {"call": n, "kind": kind, "raw": f"raw/s4_{q['quote_key']}_{n}.json",
           "n_snippets": len(sn), "papers_returned": sorted(by_paper), "best": best}
    print(q["quote_key"], n, kind, len(sn), best["verdict"], best["corpus_id"],
          best["min_score"], (best.get("title") or "")[:60], flush=True)
    return rec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("key")
    ap.add_argument("--open-only", action="store_true")
    ap.add_argument("--extra", default="")
    a = ap.parse_args()
    inv = {q["quote_key"]: q for q in json.loads((RUN_DIR / "inventory.json").read_text())}
    q = inv[a.key]
    res = json.loads(OUT.read_text()) if OUT.exists() else {}
    tries = res.get(a.key, [])
    n = len(tries)
    plan = []
    if not any(t["kind"] == "open" for t in tries):
        plan.append(("open", []))
    if not a.open_only:
        if a.extra:
            plan.append((f"restricted:extra", a.extra.split(",")))
        else:
            others = [i for i in REPORT_IDS if i != q["corpus_id"]]
            for b in range(0, len(others), 9):
                plan.append((f"restricted:report_papers[{b}:{b + 9}]", others[b:b + 9]))
    for kind, pids in plan:
        n += 1
        r = attempt(q, n, kind, pids)
        tries.append(r)
        res[a.key] = tries
        OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
        if r["best"]["verdict"] in ("VERBATIM", "CLOSE") and r["best"]["corpus_id"] != q["corpus_id"]:
            break


if __name__ == "__main__":
    main()
