"""Check each quote added by an evidence_extraction run is an exact substring
of a raw survey snippet of its paper; mark it VERIFIED against
EMBEDDED_SNIPPET_SEARCH. Usage: verify_extraction.py ADDED_BY"""
import glob, json, sys
from pathlib import Path
RUN = Path(__file__).resolve().parent.parent
added_by = sys.argv[1]
snips = {}
for f in sorted(RUN.glob("raw_snippets_q*.json")):
    for s in json.loads(f.read_text()):
        snips.setdefault(s["corpus_id"], []).append(s["text"])
for p in glob.glob("references/thalamus/quotes/*.json"):
    d = json.loads(Path(p).read_text()); changed = False
    for k, q in d.items():
        if q["added_by"] != added_by:
            continue
        ok = any(q["text"] in t for t in snips.get(k.split("_")[0], []))
        print(k, "EXACT" if ok else "NOT EXACT", q["status"])
        if ok and q["status"] == "PENDING":
            q["status"] = "VERIFIED"; q["verified_against"] = "EMBEDDED_SNIPPET_SEARCH"; changed = True
    if changed:
        Path(p).write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
