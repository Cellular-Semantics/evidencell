"""Mark this run's evidence-extraction quotes VERIFIED against EMBEDDED_SNIPPET_SEARCH.
Each is an exact substring of an indexed snippet in ../all_summaries.json (checked
here), i.e. the paper's own indexed text, as in the dLGN/IGL runs."""
import glob, json
from pathlib import Path
RUN = Path(__file__).resolve().parent.parent
texts = [q for e in json.loads((RUN / "all_summaries.json").read_text()) for q in e["quotes"]]
n = 0
for f in glob.glob("references/thalamus/quotes/*.json"):
    d = json.load(open(f))
    hit = False
    for k, v in d.items():
        if str(v.get("added_by", "")).startswith("evidence_extraction_trn_") and v.get("added_by", "").endswith("_20261204"):
            assert any(v["text"] in t for t in texts), k
            v["status"], v["verified_against"] = "VERIFIED", "EMBEDDED_SNIPPET_SEARCH"
            hit, n = True, n + 1
    if hit:
        Path(f).write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
print("marked", n)
