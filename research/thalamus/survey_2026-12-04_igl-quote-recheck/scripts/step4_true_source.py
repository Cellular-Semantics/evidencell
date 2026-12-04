"""Step 4: look for the true source of a misattributed / NOT_FOUND quote.
Call 1: open snippet_search on the exact text. Calls 2..: restricted to
batches of the report's other papers (ids passed on the command line).
Usage: step4_true_source.py QUOTE_KEY ID[,ID...] [ID[,ID...] ...]"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import asta, grade

RUN = asta.RUN
key, batches = sys.argv[1], sys.argv[2:]
inv = {q["quote_key"]: q for q in json.loads((RUN / "quote_inventory.json").read_text())}
q = inv[key]
out_p = RUN / "step4_results.json"
results = json.loads(out_p.read_text()) if out_p.exists() else {}
attempts = []
plan = [("open", "")] + [(f"restricted:{b}", ",".join(f"CorpusId:{i}" for i in b.split(","))) for b in batches]
for n, (kind, pids) in enumerate(plan, 1):
    args = {"query": q["text"][:1000], "limit": 20}
    if pids:
        args["paper_ids"] = pids
    d = asta.call("snippet_search", args, f"s4_{key}_{n}")
    sn = [{"text": s["snippet"]["text"], "corpus_id": str(s["paper"]["corpusId"]), "title": s["paper"].get("title"),
           "section": s["snippet"].get("section")} for s in (d or {}).get("data", []) or []]
    g = grade.grade(q["text"], [s["text"] for s in sn]) if sn else {"verdict": "NOT_FOUND", "min_cov": 0, "mean_cov": 0, "per_sentence": []}
    best = {i: sn[i] for i in {p["snippet_idx"] for p in g["per_sentence"] if p["snippet_idx"] is not None}}
    attempts.append({"call": n, "kind": kind, "ok": d is not None, "n_snippets": len(sn), "verdict": g["verdict"],
                     "min_cov": g["min_cov"], "mean_cov": g["mean_cov"],
                     "best": {str(i): {k: v for k, v in s.items() if k != "text"} | {"text": s["text"][:400]} for i, s in best.items()}})
    print(key, n, kind[:40], g["verdict"], g["min_cov"], g["mean_cov"], [s["corpus_id"] for s in best.values()], flush=True)
    if g["verdict"] in ("VERBATIM", "CLOSE"):
        break
results[key] = attempts
out_p.write_text(json.dumps(results, indent=1, ensure_ascii=False))
