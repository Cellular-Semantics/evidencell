"""Step 1: snippet_search restricted to the attributed paper, per quote.
One call with the whole quote; then one call per sentence still below 0.85
coverage (max 2 extra). Writes step1_results.json."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import asta, grade

RUN = asta.RUN
inv = json.loads((RUN / "quote_inventory.json").read_text())
only = set(sys.argv[1:])
out_p = RUN / "step1_results.json"
results = json.loads(out_p.read_text()) if out_p.exists() else {}


def snippets(d):
    out = []
    for s in (d or {}).get("data", []) or []:
        sn = s.get("snippet") or {}
        out.append({"text": sn.get("text", ""), "section": sn.get("section"), "kind": sn.get("snippetKind"),
                    "corpus_id": str((s.get("paper") or {}).get("corpusId")), "score": s.get("score")})
    return out


for q in inv:
    k = q["quote_key"]
    if (only and k not in only) or (not only and k in results):
        continue
    calls, pool = [], []
    lab = f"s1_{k}"
    d = asta.call("snippet_search", {"query": q["text"][:1000], "paper_ids": f"CorpusId:{q['corpus_id']}", "limit": 10}, lab)
    calls.append({"label": lab, "ok": d is not None, "n": len(snippets(d))})
    pool += snippets(d)
    g = grade.grade(q["text"], [s["text"] for s in pool])
    extra = 0
    for ps in g["per_sentence"]:
        if ps["coverage"] < 0.85 and extra < 2:
            extra += 1
            lab = f"s1_{k}_sent{extra}"
            d = asta.call("snippet_search", {"query": ps["sentence"][:1000], "paper_ids": f"CorpusId:{q['corpus_id']}", "limit": 10}, lab)
            calls.append({"label": lab, "ok": d is not None, "n": len(snippets(d))})
            pool += snippets(d)
    if extra:
        g = grade.grade(q["text"], [s["text"] for s in pool])
    best_idx = {ps["snippet_idx"] for ps in g["per_sentence"] if ps["snippet_idx"] is not None}
    results[k] = {"calls": calls, "n_snippets": len(pool), "grade": g,
                  "matched_snippets": {i: pool[i] for i in sorted(best_idx)}}
    out_p.write_text(json.dumps(results, indent=1, ensure_ascii=False))
    print(k, g["verdict"], g["min_cov"], g["mean_cov"], len(pool), flush=True)
