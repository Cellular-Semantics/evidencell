#!/usr/bin/env python
"""Assemble quote_check.json and apply the verdicts to the store and the KB.

Verdicts (per quote, after steps 1-4):
  VERIFIED   step 1 VERBATIM, no unexplained offline flag
             -> status VERIFIED, verified_against EMBEDDED_SNIPPET_SEARCH
  RE_KEYED   step 1 CLOSE (citation rendering / spacing only); the stored text is
             not the paper's as written
             -> old key PARTIAL (verified_against EMBEDDED_SNIPPET_SEARCH);
                new key = the exact indexed text (rekey_candidates.json), VERIFIED,
                source_method EMBEDDED_SNIPPET_SEARCH, claims copied;
                KB quote_key citations moved old -> new (same paper, same ref)
  INGEST_FIXED step 1 VERBATIM only under normalisation, but the stored text has a
             control character (\x00) where the ingest lost a glyph ("∼", "+"); step 3
             (the PDF) and the indexed text give the glyph. Same store/KB treatment as
             RE_KEYED, new text from ingest_fix_candidates.json.
  MISATTRIBUTED_SOURCE_NOT_FOUND  already NOT_FOUND (#315); the report PDF files it under the
             attributed paper (ASTA misattribution, not ingest); step 4 found no true source
             -> status stays NOT_FOUND; KB citations were already moved off by #315.

Copied from the dLGN run (survey_2026-12-04_dlgn-quote-recheck); RECLASSIFIED/OVERRIDES are empty here.

Run from the repo root. --dry-run prints the plan only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from evidencell.references import compute_quote_key, write_quote_to_refs  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent
REFS = Path("references/thalamus")
ADDED_BY = "quote_recheck_atn_20261204"

RECLASSIFIED: dict[str, str] = {}
OVERRIDES: dict[str, dict] = {}
# Quotes already NOT_FOUND before this run (#315, research/thalamus/quote_provenance_20261203/):
# step 1 is not repeated; their earlier check is cited instead.
PRIOR_315 = {
    "23594973": "Clascá 2012 full body text is indexed; restricted snippet searches return its real text "
                "and not this passage (quote_provenance_20261203/clasca/README.md)",
    "279797062": "Europe PMC JATS full text of PMC12216302 read in full: passage absent "
                 "(quote_provenance_20261203/hintiryan/README.md)",
}
NODES = """anterior_thalamic_nucleus_excitatory_neuron anterodorsal_thalamic_nucleus_excitatory_neuron
anteroventral_thalamic_nucleus_excitatory_neuron anteromedial_thalamic_nucleus_excitatory_neuron""".split()


def main(dry: bool) -> None:
    inv = json.loads((RUN_DIR / "inventory.json").read_text())
    s1 = json.loads((RUN_DIR / "step1_results.json").read_text())
    s3 = json.loads((RUN_DIR / "step3_pdf.json").read_text())
    rk = json.loads((RUN_DIR / "rekey_candidates.json").read_text())
    for k, t in json.loads((RUN_DIR / "ingest_fix_candidates.json").read_text()).items():
        rk[k] = {"new_text": t, "ok": True, "ingest_fix": True}
    s4_path = RUN_DIR / "step4_results.json"
    s4 = json.loads(s4_path.read_text()) if s4_path.exists() else {}
    calls = [json.loads(x) for x in (RUN_DIR / "calls.jsonl").read_text().splitlines()]
    s4_calls = {}
    for c in calls:
        if c["tag"].startswith("s4_"):
            k = c["tag"][3:].rsplit("_", 1)[0]
            s4_calls.setdefault(k, []).append({"query": c["args"]["query"], "raw": c["raw"],
                                              "ok": c["ok"]})

    records, remap = [], {}
    for q in inv:
        k = q["quote_key"]
        if q["status_before"] == "NOT_FOUND":
            r, v1 = {}, "NOT_FOUND"
            steps = [{"step": 1, "what": "not repeated: NOT_FOUND before this run (#315)",
                      "verdict": "NOT_FOUND", "prior_check": PRIOR_315[q["corpus_id"]]}]
        else:
            r = s1[k]
            v1 = r["verdict"]
            steps = [{"step": 1, "what": "restricted snippet_search on attributed paper",
                      "calls": r["calls"], "verdict": v1,
                      "min_sentence_score": r["min_sentence_score"],
                      "sentence_levels": [s["level"] for s in r["sentences"]]}]
        steps.append({"step": 2, "what": "anachronism_check.py offline flags",
                      "flags": q["offline_flags"]})
        p = s3.get(k, {})
        steps.append({"step": 3, "what": "pdftotext -layout of the report; Evidence-block heading",
                      "run": "all quotes (offline)", "pdf": p.get("pdf"),
                      "pdf_text_match": p.get("pdf_text_match"),
                      "pdf_text_match_joined_lines": p.get("pdf_text_match_joined_lines"),
                      "headings": sorted({o["heading"] for o in p.get("occurrences", [])
                                          if o.get("in_evidence_block") and o.get("heading")})})
        if k in s4_calls:
            att = s4.get(k, [])
            found = [a for a in att if a["verdict"] in ("VERBATIM", "CLOSE") and not a["self_hit"]]
            steps.append({"step": 4, "what": "find true source", "attempts": att,
                          "found_elsewhere": bool(found)})
        note = None
        if k in RECLASSIFIED:
            v1, note = "CLOSE", "step-1 PARTIAL reclassified: " + RECLASSIFIED[k]
        if v1 == "NOT_FOUND":
            if any(a["verdict"] in ("VERBATIM", "CLOSE") and not a["self_hit"] for a in s4.get(k, [])):
                raise SystemExit(f"{k}: step 4 found a source; re-attribution not scripted")
            verdict, new_key = "MISATTRIBUTED_SOURCE_NOT_FOUND", None
            note = ("ASTA misattribution: the report PDF files this text under the attributed paper's "
                    "Evidence heading (step 3), so the ingest copied it faithfully; the paper does not "
                    "contain it (step 1 / #315) and step 4 found no true source. Stays NOT_FOUND; "
                    "KB citations were moved off it in #315.")
        elif rk.get(k, {}).get("ingest_fix"):
            c = rk[k]
            new_key = compute_quote_key(q["corpus_id"], c["new_text"])
            verdict = "INGEST_FIXED"
            remap[k] = new_key
            note = ("ingest mis-extraction: stored text has \\x00 where the paper has a glyph "
                    "('∼' in 15007845, '→' in 258464391; the report PDF's text layer drops it too); "
                    "re-keyed to the indexed text")
        elif v1 == "VERBATIM" and not q["offline_flags"]:
            verdict, new_key = "VERIFIED", None
        elif v1 in ("CLOSE",) or k in OVERRIDES:
            c = rk[k]
            assert c["ok"], k
            new_key = compute_quote_key(q["corpus_id"], c["new_text"])
            verdict = "RE_KEYED"
            remap[k] = new_key
        else:
            raise SystemExit(f"unhandled verdict for {k}: {v1} {q['offline_flags']}")
        rec = {"quote_key": k, "corpus_id": q["corpus_id"], "author_key": q["author_key"],
               "added_by": q["added_by"], "kb_uses": q["kb_uses"], "steps": steps,
               "verdict": verdict, "new_key": new_key}
        if note:
            rec["note"] = note
        if k in OVERRIDES:
            rec["override"] = OVERRIDES[k]
        if new_key:
            rec["new_text_source"] = ("two overlapping index windows of the abstract"
                                      if rk[k].get("in_stitched_windows") else "one indexed snippet")
            if rk[k].get("manual"):
                rec["new_text_note"] = rk[k]["manual"]
        records.append(rec)

    (RUN_DIR / "quote_check.json").write_text(json.dumps(records, indent=1, ensure_ascii=False))
    from collections import Counter
    print(Counter(r["verdict"] for r in records))
    if dry:
        return

    # --- reference store ---
    by_key = {q["quote_key"]: q for q in inv}
    for rec in records:
        k, cid = rec["quote_key"], rec["corpus_id"]
        if rec["verdict"] == "MISATTRIBUTED_SOURCE_NOT_FOUND":
            continue  # already NOT_FOUND in the store
        path = REFS / "quotes" / f"{cid}.json"
        if rec["verdict"] in ("RE_KEYED", "INGEST_FIXED"):
            old = json.loads(path.read_text())[k]
            sec = next((m.get("section") for m in s1[k].get("matched_snippets", [])
                        if m.get("section")), None) or old.get("section")
            nk = write_quote_to_refs(REFS, cid, rk[k]["new_text"], sec,
                                     "EMBEDDED_SNIPPET_SEARCH", ADDED_BY)
            assert nk == rec["new_key"], (nk, rec["new_key"])
        d = json.loads(path.read_text())
        if rec["verdict"] == "VERIFIED":
            d[k]["status"] = "VERIFIED"
            d[k]["verified_against"] = "EMBEDDED_SNIPPET_SEARCH"
        else:
            d[k]["status"] = "PARTIAL"
            d[k]["verified_against"] = "EMBEDDED_SNIPPET_SEARCH"
            n = d[rec["new_key"]]
            if n.get("added_by") == ADDED_BY:
                n["claims"] = sorted(set(n.get("claims") or []) | set(by_key[k].get("claims") or []))
            n["status"] = "VERIFIED"
            n["verified_against"] = "EMBEDDED_SNIPPET_SEARCH"
        path.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")

    # --- KB citations ---
    moved = 0
    for node in NODES:
        f = Path(f"kb/graphs/thalamus/{node}.yaml")
        t = f.read_text()
        for old, new in remap.items():
            # quote_key fields and bare mentions in notes (keys are unique hashes)
            t, n = re.subn(rf"\b{old}\b", new, t)
            moved += n
        f.write_text(t)
    print("KB citations moved:", moved)
    (RUN_DIR / "rekey_map.json").write_text(json.dumps(remap, indent=1))


if __name__ == "__main__":
    main("--dry-run" in sys.argv)
