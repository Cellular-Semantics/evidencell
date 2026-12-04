#!/usr/bin/env python
"""Step 1: restricted snippet_search on the attributed paper, graded per sentence.

For each quote in ../inventory.json:
  call A: snippet_search(query=quote text, paper_ids=CorpusId:<id>, limit=10)
  if any sentence is still MISSING: call B with the first missing sentence as the
  query (a long quote can span several ~500-word snippets, and call A returns
  only the snippets closest to the whole quote). Graded over A+B snippets.

Resumable: results accumulate in ../step1_results.json; done keys are skipped.
Snippet texts stay in raw/; the results file keeps only matched-snippet indices,
scores, and the best snippet's text for CLOSE/PARTIAL review.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import asta  # noqa: E402
from qc_lib import grade  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent
OUT = RUN_DIR / "step1_results.json"


def main(keys: list[str] | None = None) -> None:
    inv = json.loads((RUN_DIR / "inventory.json").read_text())
    res = json.loads(OUT.read_text()) if OUT.exists() else {}
    for q in inv:
        k = q["quote_key"]
        if (keys and k not in keys) or (not keys and k in res):
            continue
        if q["status_before"] == "NOT_FOUND" and not keys:
            continue  # settled by #315 (quote_provenance_20261203); steps 2-4 only
        pid = f"CorpusId:{q['corpus_id']}"
        calls = []
        sn = asta.snippet_search(q["text"][:1500], tag=f"s1_{k}_a", paper_ids=pid, limit=10)
        calls.append(f"raw/s1_{k}_a.json")
        g = grade(q["text"], [s["text"] for s in sn])
        missing = [s for s in g["sentences"] if s["level"] == "MISSING"]
        if missing:
            full = next(x for x in __import__("qc_lib").sentences(q["text"])
                        if x[:120] == missing[0]["text"])
            sn += asta.snippet_search(full[:800], tag=f"s1_{k}_b", paper_ids=pid, limit=10)
            calls.append(f"raw/s1_{k}_b.json")
            g = grade(q["text"], [s["text"] for s in sn])
        used = sorted({s["snippet"] for s in g["sentences"] if s["snippet"] is not None})
        res[k] = {
            "verdict": g["verdict"],
            "min_sentence_score": g["min_score"],
            "n_snippets": len(sn),
            "sentences": g["sentences"],
            "matched_snippets": [{"i": i, "section": sn[i]["section"], "kind": sn[i]["kind"],
                                  "text": sn[i]["text"]} for i in used]
            if g["verdict"] in ("CLOSE", "PARTIAL") else
            [{"i": i, "section": sn[i]["section"], "kind": sn[i]["kind"]} for i in used],
            "calls": calls,
        }
        OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
        print(k, g["verdict"], g["min_score"], len(sn), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
