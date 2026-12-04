#!/usr/bin/env python
"""Step 4: look for the true source of a misattributed / NOT_FOUND quote.

Plan per quote (budget ~5 calls, stop at the first VERBATIM/CLOSE hit):
  call 1  open snippet_search on the exact quote text (no paper filter)
  call 2+ restricted to batches of corpus ids given on the command line
          (the report's other papers; later papers the quote cites)
Each call is graded per sentence (qc_lib.grade) against the returned snippets;
the per-paper best grade is kept so a hit in any one paper is visible.

Usage (repo root): qc_step4.py QUOTE_KEY [ID,ID,... ...]
Results accumulate in ../step4_results.json; calls are logged in ../calls.jsonl.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import asta  # noqa: E402
from qc_lib import grade  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent
OUT = RUN_DIR / "step4_results.json"


def main(key: str, batches: list[str]) -> None:
    inv = {q["quote_key"]: q for q in json.loads((RUN_DIR / "inventory.json").read_text())}
    q = inv[key]
    res = json.loads(OUT.read_text()) if OUT.exists() else {}
    attempts = res.get(key, [])
    plan = [("open", "")] + [(f"restricted:{len(b.split(','))} papers",
                              ",".join(f"CorpusId:{i}" for i in b.split(","))) for b in batches]
    for kind, pids in plan[len(attempts):]:
        n = len(attempts) + 1
        sn = asta.snippet_search(q["text"][:1000], tag=f"s4_{key}_{n}", paper_ids=pids, limit=20)
        by_paper: dict[str, list[str]] = {}
        for s in sn:
            by_paper.setdefault(s["corpus_id"], []).append(s["text"])
        best = None
        for cid, texts in by_paper.items():
            g = grade(q["text"], texts)
            rank = ("NOT_FOUND", "PARTIAL", "CLOSE", "VERBATIM").index(g["verdict"])
            found = sum(s["level"] != "MISSING" for s in g["sentences"])
            if best is None or (rank, found) > (best["_rank"], best["sentences_found"]):
                best = {"_rank": rank, "corpus_id": cid,
                        "title": next(s["title"] for s in sn if s["corpus_id"] == cid),
                        "verdict": g["verdict"], "sentences_found": found,
                        "sentences": len(g["sentences"])}
        verdict = best["verdict"] if best else "NOT_FOUND"
        if best:
            best.pop("_rank")
        attempts.append({"call": n, "kind": kind, "raw": f"raw/s4_{key}_{n}.json",
                         "n_snippets": len(sn), "papers_returned": len(by_paper),
                         "verdict": verdict, "best_paper": best,
                         "self_hit": bool(best and best["corpus_id"] == q["corpus_id"])})
        print(key, n, kind, verdict, best and (best["corpus_id"], best["sentences_found"],
                                               best["sentences"]), flush=True)
        res[key] = attempts
        OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
        if verdict in ("VERBATIM", "CLOSE") and best["corpus_id"] != q["corpus_id"]:
            break


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
