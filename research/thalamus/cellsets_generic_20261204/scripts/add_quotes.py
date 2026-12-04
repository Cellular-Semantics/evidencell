"""Add grounded quotes to references/{store}/ through write_quote_to_refs().

usage: add_quotes.py STORE CORPUS_ID FULLTEXT GROUNDING_JSON IDX[,IDX...]

Each quote's text must occur verbatim in FULLTEXT (the saved full text the
grounding agent used) or the script stops. Written quotes are marked VERIFIED
against their source_method, which is what that check establishes. Paper
metadata is copied from references/thalamus/papers/{cid}.json.
Prints `index<TAB>quote_key<TAB>supports` per quote.
"""
import json
import sys
from pathlib import Path

from evidencell.references import write_quote_to_refs

store, cid, fulltext, grounding, idxs = sys.argv[1:6]
root = Path(__file__).resolve().parents[4]
region_dir = root / "references" / store
text = Path(fulltext).read_text(encoding="utf-8")
quotes = json.loads(Path(grounding).read_text())["quotes"]
meta = json.loads((root / "references/thalamus/papers" / f"{cid}.json").read_text())
ALIAS = {"SUPPLEMENTARY_PDF": "SUPPLEMENTARY", "Europe PMC": "EUROPEPMC_FULLTEXT", "PDF_FULLTEXT (publisher PDF)": "PDF_FULLTEXT"}
for i in [int(x) for x in idxs.split(",")]:
    q = dict(quotes[i])
    sm = ALIAS.get(q["source_method"], q["source_method"])
    for prefix, value in (("PDF_FULLTEXT", "PDF_FULLTEXT"), ("Europe PMC", "EUROPEPMC_FULLTEXT")):
        if sm.startswith(prefix):
            sm = value
    q["source_method"] = sm
    found = q["text"] in text
    if not found and sm == "PDF_FULLTEXT":   # pdftotext breaks lines inside sentences
        found = " ".join(q["text"].split()) in " ".join(text.split())
    if not found:
        sys.exit(f"quote {i} not found verbatim in {fulltext}: {q['text'][:80]}")
    key = write_quote_to_refs(region_dir, cid, q["text"], q["section"], q["source_method"],
                              added_by="20261204_thalamus_cellsets_generic", paper_meta=meta)
    qfile = region_dir / "quotes" / f"{cid}.json"
    data = json.loads(qfile.read_text())
    data[key]["status"] = "VERIFIED"
    data[key]["verified_against"] = q["source_method"]
    data[key]["claims"] = sorted(set(data[key].get("claims") or []) | {"cell_set_identification"})
    qfile.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"{i}\t{key}\t{q['supports']}")
