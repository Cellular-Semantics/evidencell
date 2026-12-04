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
             control character (\x00) where the ingest lost a glyph ("∼", "−"); step 3
             (the PDF) and the indexed text give the glyph. Same store/KB treatment as
             RE_KEYED, new text from ingest_fix_candidates.json.
No quote in this run reached NOT_FOUND / misattributed, so nothing is retracted
and step 4 (find the true source) was not triggered.

No step-1 PARTIAL is reclassified in this run (RECLASSIFIED is empty). The one
PARTIAL (Graybiel 1983, OCR column interleave) is overridden to VERIFIED with
the evidence recorded (OVERRIDES).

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
ADDED_BY = "quote_recheck_trn_20261204"

RECLASSIFIED: dict[str, str] = {}
OVERRIDES = {
    "2564943_4769f7e1": {
        "flag": "step 1 PARTIAL (sentence 2 coverage 0.738)",
        "decision": "treated as VERIFIED; the stored text is the paper's, the indexed text is not re-keyable",
        "evidence": [
            "the indexed snippet (CorpusId:2564943, Graybiel & Elde 1983) is the same Introduction "
            "passage with the PDF's two columns interleaved by OCR (lines of the funding footnote are "
            "spliced in).",
            "49 of the stored quote's 66 word 4-grams are in the snippet; all 17 missing 4-grams span a "
            "column seam ('thalamic | mass', 'collat-|erals', 'has a | direct counterpart').",
            "step 3: the report text matches the quote in full under the Graybiel et al., 1983 heading.",
            "no clean indexed string exists to re-key to, so the stored key is kept; it is not cited from KB.",
        ],
    },
}
NODES = ["trn_gabaergic_neuron", "trn_spp1_core_neuron", "trn_ecel1_shell_neuron"]


def main(dry: bool) -> None:
    inv = json.loads((RUN_DIR / "inventory.json").read_text())
    s1 = json.loads((RUN_DIR / "step1_results.json").read_text())
    s3 = json.loads((RUN_DIR / "step3_pdf.json").read_text())
    rk = json.loads((RUN_DIR / "rekey_candidates.json").read_text())
    for k, t in json.loads((RUN_DIR / "ingest_fix_candidates.json").read_text()).items():
        rk[k] = {"new_text": t, "ok": True, "ingest_fix": True}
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
            steps.append({"step": 4, "what": "find true source", "attempts": s4_calls[k],
                          "found_elsewhere": False})
        note = None
        if k in RECLASSIFIED:
            v1, note = "CLOSE", "step-1 PARTIAL reclassified: " + RECLASSIFIED[k]
        if rk.get(k, {}).get("ingest_fix"):
            c = rk[k]
            new_key = compute_quote_key(q["corpus_id"], c["new_text"])
            verdict = "INGEST_FIXED"
            remap[k] = new_key
            note = ("ingest mis-extraction: stored text has \\x00 where the paper (and the report "
                    "PDF) has a glyph ('∼' / '−'); re-keyed to the indexed text")
        elif (v1 == "VERBATIM" and not q["offline_flags"]) or k in OVERRIDES:
            verdict, new_key = "VERIFIED", None
        elif v1 in ("CLOSE",):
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
