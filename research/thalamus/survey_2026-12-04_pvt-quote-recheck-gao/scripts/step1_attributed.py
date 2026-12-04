"""Step 1: snippet_search restricted to each quote's attributed paper, then grade.

One call with the quote text (first 120 words); if the quote is not VERBATIM,
up to 3 more calls, one per sentence not yet found, and a regrade over all
snippets returned. Raw responses: raw/step1/{key}_{n}.json. Resumable: a key
whose raw files exist is regraded from disk, not re-called.

Writes step1_results.json: key -> {calls, verdict, sentences, best snippet}.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import asta_call as asta  # noqa: E402
from qc_lib import RUN, grade, load_store, sentences, snippet_texts, tokens  # noqa: E402

store = load_store()
scope = json.loads((RUN / "offline" / "scope_keys.json").read_text())
out_path = RUN / "step1_results.json"
results = json.loads(out_path.read_text()) if out_path.exists() else {}


def q_text(s, n=120):
    return " ".join(s.split()[:n])


for key in scope:
    q = store[key]["text"]
    cid = key.split("_")[0]
    rawdir = RUN / "raw" / "step1"
    calls, snips = [], []

    def run(n, query, purpose):
        p = rawdir / f"{key}_{n}.json"
        if p.exists():
            data = asta.load(p)
        else:
            data = asta.call("snippet_search", {"query": query, "paper_ids": f"CorpusId:{cid}", "limit": 10},
                             p, f"step1 {key} {purpose}")
        calls.append({"file": str(p.relative_to(RUN)), "query": query, "purpose": purpose,
                      "ok": data is not None, "n": len(data) if data else 0})
        if data:
            for s in snippet_texts(data):
                if s["text"] not in [x["text"] for x in snips]:
                    snips.append(s)

    run(0, q_text(q), "whole quote")
    g = grade(q, [s["text"] for s in snips])
    n = 1
    if g["verdict"] != "VERBATIM":
        for sent in g["sentences"]:
            if n > 3:
                break
            if not sent["found"] and len(sentences(q)) > 1:
                run(n, q_text(sent["sentence"], 80), "sentence")
                n += 1
        g = grade(q, [s["text"] for s in snips])
    best_i = max((s["snippet_idx"] for s in g["sentences"] if s["snippet_idx"] is not None),
                 key=lambda i: sum(1 for s in g["sentences"] if s["snippet_idx"] == i), default=None)
    results[key] = {"corpus_id": cid, "quote": q, "n_calls": len(calls), "calls": calls,
                    "n_snippets": len(snips), "only_abstract_indexed": bool(snips) and all(s["kind"] == "abstract" for s in snips),
                    **g, "best_snippet": snips[best_i] if best_i is not None else None,
                    "matched_snippets": {str(s["snippet_idx"]): snips[s["snippet_idx"]] for s in g["sentences"]
                                         if s["snippet_idx"] is not None and s["coverage"] >= 0.85}}
    out_path.write_text(json.dumps(results, indent=1, ensure_ascii=False))
    print(f"{key:22} {g['verdict']:9} calls={len(calls)} snips={len(snips)} "
          f"sent={[s['coverage'] for s in g['sentences']]}", flush=True)
