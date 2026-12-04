"""Steps 2-4 for quotes step 1 did not settle as VERBATIM.

Step 2 (offline flags) comes from offline/anachronistic_quotes.tsv and
offline/other_attribution_flags.tsv (anachronism_check.py over the store).
Step 3: locate the quote in its run's report PDF Evidence blocks
(offline/*.txt, pdftotext -layout) and compare the block heading with the
attributed paper (first-author surname + year from the paper store).
Step 4 (NOT_FOUND / PARTIAL / misattributed only, budget <= 5 calls):
  a. open snippet_search on the exact text (no paper filter);
  b. snippet_search restricted to the report's other papers (pdf_corpus_ids);
  c. extra paper ids given on the command line per key (later papers the quote
     cites), via --extra key=CorpusId:1,CorpusId:2.
A hit is a VERBATIM grade against one paper's snippets.

Writes step34_results.json.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import asta_call as asta  # noqa: E402
from qc_lib import ROOT, RUN, grade, load_store, snippet_texts  # noqa: E402
from report_blocks import locate, parse  # noqa: E402

RUNS = {
    "20261114_thalamus_pvt_report_ingest": ("PVT_Glut.txt", "research/thalamus/20261114_thalamus_pvt_report_ingest/pdf_corpus_ids.json"),
    "20261111_thalamus_report_ingest": ("THA-M-T1-R1.txt", "research/thalamus/20261111_thalamus_report_ingest/pdf_corpus_ids.json"),
}

ap = argparse.ArgumentParser()
ap.add_argument("--keys", nargs="*", help="limit to these keys")
ap.add_argument("--extra", action="append", default=[], help="key=CorpusId:..,CorpusId:..")
ap.add_argument("--no-search", action="store_true", help="steps 2-3 only")
args = ap.parse_args()

store = load_store()
s1 = json.loads((RUN / "step1_results.json").read_text())
out_path = RUN / "step34_results.json"
res = json.loads(out_path.read_text()) if out_path.exists() else {}
extra = {e.split("=")[0]: e.split("=")[1] for e in args.extra}

flags = {}
for fn in ("anachronistic_quotes.tsv", "other_attribution_flags.tsv"):
    for r in csv.DictReader((RUN / "offline" / fn).open(), delimiter="\t"):
        flags.setdefault(r["quote_key"], []).append(r.get("flag") or r.get("severity") or "ANACHRONISM")

blocks = {r: parse(RUN / "offline" / t) for r, (t, _) in RUNS.items()}


def paper(cid):
    p = ROOT / "references" / "thalamus" / "papers" / f"{cid}.json"
    return json.loads(p.read_text()) if p.exists() else {}


def first_surname(p):
    a = p.get("authors") or []
    a0 = a[0] if a else ""
    a0 = a0.get("name", "") if isinstance(a0, dict) else a0
    return a0.split()[-1].lower() if a0 else ""


keys = args.keys or [k for k, v in s1.items() if v["verdict"] != "VERBATIM"]
for key in keys:
    q = store[key]
    cid = key.split("_")[0]
    r = res.get(key, {})
    r["step1_verdict"] = s1[key]["verdict"]
    r["step2_flags"] = flags.get(key, [])
    run = q.get("added_by")
    if run in RUNS:
        p = paper(cid)
        hits = locate(q["text"], blocks[run])
        same = [h for h in hits if h["author_key"] in (p.get("author_keys") or [])
                or (str(p.get("year", "")) in h["author_key"]
                    and first_surname(p).split("-")[0][:5] in h["author_key"].lower())]
        r["step3"] = {"report": RUNS[run][0], "hits": hits,
                      "attributed": {"year": p.get("year"), "first_author": first_surname(p), "title": p.get("title")},
                      "text_exact_in_pdf": any(h["exact"] for h in hits),
                      "heading_matches_attributed_paper": bool(same)}
        if not r["step3"]["text_exact_in_pdf"] or not same:
            r["step3"]["class"] = "INGEST_MIS_EXTRACTION"
        else:
            r["step3"]["class"] = "PDF_FILES_UNDER_ATTRIBUTED_PAPER"
    else:
        r["step3"] = {"class": "NOT_FROM_A_REPORT", "added_by": run}
    if not args.no_search and s1[key]["verdict"] in ("NOT_FOUND", "PARTIAL") or key in extra:
        att = r.setdefault("step4", {"attempts": []})
        done = {a["label"] for a in att["attempts"]}
        others = []
        if run in RUNS:
            others = [str(x) for x in json.loads((ROOT / RUNS[run][1]).read_text()) if str(x) != cid]
        plan = [("open", None)]
        if others:
            plan.append(("report_papers", ",".join(f"CorpusId:{x}" for x in others)))
        if key in extra:
            plan.append(("cited_later_papers", extra[key]))
        for label, pids in plan:
            if label in done:
                continue
            a = {"query": " ".join(q["text"].split()[:120]), "limit": 20}
            if pids:
                a["paper_ids"] = pids
            f = RUN / "raw" / "step4" / f"{key}_{label}.json"
            data = asta.load(f) if f.exists() else asta.call("snippet_search", a, f, f"step4 {key} {label}")
            sn = snippet_texts(data)
            by = {}
            for s in sn:
                by.setdefault(s["corpus_id"], []).append(s)
            best = None
            for c2, ss in by.items():
                g = grade(q["text"], [s["text"] for s in ss])
                cand = (["NOT_FOUND", "PARTIAL", "CLOSE", "VERBATIM"].index(g["verdict"]), g["whole_quote_coverage"], c2, ss[0]["title"], g["verdict"])
                if best is None or cand[:2] > best[:2]:
                    best = cand
            att["attempts"].append({"label": label, "file": str(f.relative_to(RUN)), "ok": data is not None,
                                    "n_snippets": len(sn),
                                    "best": None if best is None else {"corpus_id": best[2], "title": best[3], "verdict": best[4], "whole_quote_coverage": best[1]}})
        found = [a for a in att["attempts"] if a.get("best") and a["best"]["verdict"] == "VERBATIM" and a["best"]["corpus_id"] != cid]
        att["true_source_found"] = found[0]["best"] if found else None
    res[key] = r
    out_path.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    s4 = r.get("step4", {})
    print(f"{key:22} s1={r['step1_verdict']:9} flags={r['step2_flags']} s3={r['step3'].get('class')} "
          f"s4={[ (a['label'], (a.get('best') or {}).get('verdict')) for a in s4.get('attempts', [])]}", flush=True)
