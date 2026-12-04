"""Check each quote added by an evidence_extraction run is an exact substring of
the text it was taken from, and mark it VERIFIED (adapted from the IGL run):
  EMBEDDED_SNIPPET_SEARCH -> a raw survey snippet of its paper (raw_snippets_q*.json)
  EUROPEPMC_FULLTEXT      -> the saved full text pmc_fulltext/{corpus_id}.md
Usage (repo root): verify_extraction.py ADDED_BY [ADDED_BY ...]"""
import glob, json, sys
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
snips: dict[str, list[str]] = {}
for f in sorted(RUN.glob("raw_snippets_q*.json")):
    for s in json.loads(f.read_text()):
        snips.setdefault(s["corpus_id"], []).append(s["text"])
pmc = {p.stem: p.read_text() for p in (RUN / "pmc_fulltext").glob("*.md")}
for p in glob.glob("references/thalamus/quotes/*.json"):
    d = json.loads(Path(p).read_text()); changed = False
    for k, q in d.items():
        if q.get("added_by") not in sys.argv[1:]:
            continue
        cid = k.split("_")[0]
        if q.get("source_method") == "EUROPEPMC_FULLTEXT":
            ok = q["text"] in pmc.get(cid, "")
        else:
            ok = any(q["text"] in t for t in snips.get(cid, []))
        print(k, q.get("source_method"), "EXACT" if ok else "NOT EXACT", q["status"])
        if ok and q["status"] == "PENDING":
            q["status"] = "VERIFIED"; q["verified_against"] = q["source_method"]; changed = True
    if changed:
        Path(p).write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
