#!/usr/bin/env python
"""Assemble quote_check.json and apply the verdicts to the quote store and
the re-key moves to the KB.

Verdicts (per PENDING quote in ../inventory.json, after steps 1-4):
  VERIFIED          step 1 VERBATIM (indexed text) -> VERIFIED / EMBEDDED_SNIPPET_SEARCH;
                    or, paper absent from the snippet index (0 snippets), VERBATIM
                    against the Europe PMC abstract -> VERIFIED / ABSTRACT_ONLY
  RE_KEYED          step 1 CLOSE (citation rendering / spacing only). Old key NOT_FOUND
                    (its text is not the paper's as written); new key = exact indexed
                    text (rekey_candidates.json), VERIFIED; KB citations moved old -> new
  INGEST_FIXED      stored text differs from the report PDF: 226284065_834809d9 has
                    "bright- light" where the PDF breaks "bright-" across a line and
                    the abstract reads "bright-light". Fixed from the PDF, step 1 redone
                    against the abstract (paper not in the snippet index): VERBATIM.
                    Same store/KB treatment as RE_KEYED.
  MISATTRIBUTED_SOURCE_NOT_FOUND
                    step 1 NOT_FOUND on an indexed paper; absent from the paper's Europe
                    PMC JATS too; step 3: the PDF files it under the attributed paper
                    (ASTA misattribution); step 4 found no source -> NOT_FOUND (retracted).
                    KB citations are moved by hand (see quote_check.json kb_actions).
Replacement quotes (replacement_quotes.json) are written VERIFIED.

Run from the repo root. --dry-run writes quote_check.json only.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

from evidencell.references import compute_quote_key, write_quote_to_refs

RUN_DIR = Path(__file__).resolve().parent.parent
REFS = Path("references/thalamus")
ADDED_BY = "vlgn_quote_recheck_20261204"
NODES = """vlgn_gabaergic_neuron vlgn_local_gabaergic_interneuron vlgn_sc_projecting_gabaergic_neuron
vlgne_gabaergic_neuron vlgni_gabaergic_neuron lgv_igl_gabaergic_neuron
lgv_igl_lhb_projecting_gabaergic_neuron lgv_igl_lpbn_projecting_gabaergic_neuron
lgv_igl_reuniens_projecting_neuron lgv_igl_sox14_gabaergic_neuron""".split()


def load(name):
    p = RUN_DIR / name
    return json.loads(p.read_text()) if p.exists() else {}


def main(dry: bool) -> None:
    inv = [q for q in load("inventory.json") if q["to_check"]]
    skipped = [q for q in load("inventory.json") if not q["to_check"]]
    s1, s3, s4 = load("step1_results.json"), load("step3_pdf.json"), load("step4_results.json")
    ep, pp, rk = load("epmc_results.json"), load("preprint_results.json"), load("rekey_candidates.json")
    abstract = None
    core = json.loads((RUN_DIR / "raw" / "epmc_226284065_core.json").read_text())
    abstract = core["resultList"]["result"][0]["abstractText"]
    fixed = [q for q in inv if q["quote_key"] == "226284065_834809d9"][0]["text"].replace(
        "bright- light", "bright-light")
    assert fixed in abstract
    rk["226284065_834809d9"] = {"new_text": fixed, "ok": True, "ingest_fix": True,
                                "source_method": "ABSTRACT_ONLY", "section": "Abstract"}

    records, remap = [], {}
    for q in inv:
        k = q["quote_key"]
        r = s1[k]
        steps = [{"step": 1, "what": "restricted snippet_search on attributed paper",
                  "calls": r["calls"], "n_snippets": r["n_snippets"], "verdict": r["verdict"],
                  "min_sentence_score": r["min_sentence_score"],
                  "sentence_levels": [s["level"] for s in r["sentences"]]}]
        if k in ep:
            steps[0]["second_text"] = {"what": "Europe PMC " + str(ep[k]["text_source"]),
                                       "raw": f"raw/epmc_{q['corpus_id']}_*",
                                       "verdict": ep[k]["verdict"],
                                       "min_sentence_score": ep[k]["min_sentence_score"]}
        if k in pp:
            steps[0]["third_text"] = {"what": "bioRxiv preprint JATS 10.1101/2022.02.24.481804 v1",
                                      "raw": "raw/biorxiv_brock_v1.xml", "verdict": pp[k]["verdict"],
                                      "min_sentence_score": pp[k]["min_sentence_score"]}
        steps.append({"step": 2, "what": "anachronism_check.py offline flags",
                      "flags": q["offline_flags"]})
        p = s3.get(k, {})
        steps.append({"step": 3, "what": "pdftotext -layout of the report; Evidence-block heading",
                      "pdf": p.get("pdf"), "pdf_text_match": p.get("pdf_text_match"),
                      "pdf_text_match_joined_lines": p.get("pdf_text_match_joined_lines"),
                      "headings": sorted({o["heading"] for o in p.get("occurrences", [])
                                          if o.get("in_evidence_block") and o.get("heading")}),
                      "heading_matches_attributed_paper": not p.get("any_heading_mismatch")})
        if k in s4:
            steps.append({"step": 4, "what": "find true source", "attempts": [
                {kk: a[kk] for kk in ("call", "kind", "raw", "n_snippets")}
                | {"best": {kk: a["best"].get(kk) for kk in ("verdict", "corpus_id", "min_score", "title")}}
                for a in s4[k]], "found": False})
        rec = {"quote_key": k, "corpus_id": q["corpus_id"], "author_key": q["author_key"],
               "year": q["year"], "added_by": q["added_by"], "report_pdf": q["report_pdf"],
               "kb_uses": q["kb_uses"], "steps": steps}
        if k == "226284065_834809d9":
            rec["verdict"] = "INGEST_FIXED"
            rec["note"] = ("stored 'bright- light' joins a PDF line break ('bright-' / 'light', "
                           "vLGN_GABA.txt line 464); the abstract reads 'bright-light'. Paper not in "
                           "the snippet index; fixed text VERBATIM against the Europe PMC abstract")
        elif r["verdict"] == "VERBATIM":
            rec["verdict"] = "VERIFIED"
            rec["verified_against"] = "EMBEDDED_SNIPPET_SEARCH"
        elif r["verdict"] == "NOT_FOUND" and r["n_snippets"] == 0 and ep.get(k, {}).get("verdict") == "VERBATIM":
            rec["verdict"] = "VERIFIED"
            rec["verified_against"] = "ABSTRACT_ONLY"
            rec["note"] = "paper has no text in the Asta snippet index; quote is its abstract"
        elif r["verdict"] == "CLOSE":
            rec["verdict"] = "RE_KEYED"
            if rk[k].get("manual"):
                rec["new_text_note"] = rk[k]["manual"]
        elif r["verdict"] == "NOT_FOUND" and k in s4:
            rec["verdict"] = "MISATTRIBUTED_SOURCE_NOT_FOUND"
            rec["note"] = ("ASTA misattribution: the report PDF files this text under the attributed "
                           "paper, whose indexed text and Europe PMC JATS do not contain it")
            if k.startswith("247159795"):
                rec["note"] += ("; also absent from the bioRxiv preprint (S2 record 247159795 merges "
                                "preprint and J Neurosci versions)")
        else:
            raise SystemExit(f"unhandled {k}: {r['verdict']}")
        if rec["verdict"] in ("RE_KEYED", "INGEST_FIXED"):
            rec["new_key"] = compute_quote_key(q["corpus_id"], rk[k]["new_text"])
            rec["new_text"] = rk[k]["new_text"]
            remap[k] = rec["new_key"]
        records.append(rec)

    repl = load("replacement_quotes.json")
    for lab, v in repl.items():
        v["key"] = compute_quote_key(v["corpus_id"], v["text"])
    calls = [json.loads(x) for x in (RUN_DIR / "calls.jsonl").read_text().splitlines()]
    s4n = sum(len(v) for v in s4.values())
    summary = {
        "run": RUN_DIR.name, "date": "2026-12-04",
        "quotes_in_scope": len(inv) + len(skipped), "quotes_checked": len(inv),
        "already_settled_not_rechecked": {q["quote_key"]: q["status_before"] for q in skipped},
        "counts": dict(Counter(r["verdict"] for r in records)),
        "step4_yield": {"quotes_searched": len(s4), "attempts": s4n, "true_sources_found": 0,
                        "extra_calls": "1 search_papers_by_relevance for a Brock preprint record; "
                                       "bioRxiv JATS fetched outside Asta"},
        "asta_calls": {"total": len(calls), "failed": sum(not c["ok"] for c in calls),
                       "by_tag_prefix": dict(Counter(c["tag"].split("_")[0] for c in calls))},
        "europepmc_biorxiv_requests": len((RUN_DIR / "epmc_calls.jsonl").read_text().splitlines()),
        "replacement_quotes": {lab: v["key"] for lab, v in repl.items()},
    }
    (RUN_DIR / "quote_check.json").write_text(json.dumps(
        {"summary": summary, "quotes": records}, indent=1, ensure_ascii=False))
    print(json.dumps(summary, indent=1))
    if dry:
        return

    def upd(key, **kw):
        path = REFS / "quotes" / f"{key.split('_')[0]}.json"
        d = json.loads(path.read_text())
        d[key].update(kw)
        path.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
        return d[key]

    claims = {q["quote_key"]: q.get("claims") or [] for q in inv}
    for rec in records:
        k = rec["quote_key"]
        if rec["verdict"] == "VERIFIED":
            upd(k, status="VERIFIED", verified_against=rec["verified_against"])
        elif rec["verdict"] == "MISATTRIBUTED_SOURCE_NOT_FOUND":
            upd(k, status="NOT_FOUND", verified_against="EMBEDDED_SNIPPET_SEARCH")
        else:
            c = rk[k]
            sm = c.get("source_method", "EMBEDDED_SNIPPET_SEARCH")
            sec = c.get("section") or next(
                (m.get("section") for m in s1[k].get("matched_snippets", []) if m.get("section")),
                None) or "unknown"
            nk = write_quote_to_refs(REFS, rec["corpus_id"], c["new_text"], sec, sm, ADDED_BY)
            assert nk == rec["new_key"], (nk, rec["new_key"])
            upd(nk, status="VERIFIED", verified_against=sm, claims=claims[k])
            upd(k, status="NOT_FOUND", verified_against=sm)
    for lab, v in repl.items():
        nk = write_quote_to_refs(REFS, v["corpus_id"], v["text"], v["section"], v["source_method"], ADDED_BY)
        assert nk == v["key"]
        upd(nk, status="VERIFIED", verified_against=v["source_method"])

    moved = 0
    for node in NODES:
        f = Path(f"kb/graphs/thalamus/{node}.yaml")
        t = f.read_text()
        for old, new in remap.items():
            t, n = re.subn(rf"\b{old}\b", new, t)
            moved += n
        f.write_text(t)
    print("KB citations moved:", moved)
    (RUN_DIR / "rekey_map.json").write_text(json.dumps(remap, indent=1))


if __name__ == "__main__":
    main("--dry-run" in sys.argv)
