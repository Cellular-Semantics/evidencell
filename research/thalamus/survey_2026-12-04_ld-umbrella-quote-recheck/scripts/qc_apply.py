#!/usr/bin/env python
"""Assemble quote_check.json and apply the verdicts to the store and the two nodes.

Verdicts (per quote, after steps 1-4):
  VERIFIED      step 1 VERBATIM (every sentence EXACT under normalisation), or CLOSE
                where the stored text equals the indexed text once whitespace is
                ignored (line-break spaces, "anterior- posterior"), and no glyph loss
                -> status VERIFIED, verified_against EMBEDDED_SNIPPET_SEARCH
  RE_KEYED      step 1 CLOSE for any other reason (ASTA rewrote / appended in-text
                citations, stray fragment, text split by a figure legend)
                -> old key PARTIAL (verified_against EMBEDDED_SNIPPET_SEARCH);
                   new key = exact indexed text (rekey_candidates.json), VERIFIED,
                   source_method EMBEDDED_SNIPPET_SEARCH, claims copied;
                   citations on the two nodes moved old -> new
  INGEST_FIXED  stored text has \\x00 where the ingest lost a glyph ('∼', '→', 'ff');
                step 3 confirms the report PDF has the glyph. Same treatment as
                RE_KEYED, new text from ingest_fix_candidates.json.
Old keys of re-keyed quotes get PARTIAL, as on main (dLGN run) and in the ATN
sibling job, so shared keys carry the same verdict in both branches.
No quote reached NOT_FOUND / misattributed: nothing is retracted, step 4 ran on none.

Run from the repo root. --dry-run writes quote_check.json and prints the plan only.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from evidencell.references import compute_quote_key, write_quote_to_refs  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent
REFS = Path("references/thalamus")
ADDED_BY = "quote_recheck_ld_umbrella_20261204"
NODES = ["laterodorsal_thalamic_nucleus_excitatory_neuron", "thalamic_glutamatergic_projection_neuron"]
SIBLING = {  # verdicts the sibling jobs gave the same keys (read from their clones, 2026-12-04)
    "67007873_77302731": "evidencell_5 (ATN), uncommitted working tree seen 2026-12-04 ~12:30, later reverted there: PARTIAL, re-keyed to 67007873_c4f9a97f (ATN subnucleus sentences only; "
                         "our new key keeps the LD-adjacency sentence the LD node cites)",
    "8320008_654be176": "evidencell_5 (ATN), uncommitted working tree seen 2026-12-04 ~12:30, later reverted there: PARTIAL, re-keyed to 8320008_8be68754 (same text, same key)",
    "249575101_ea195978": "evidencell_5 (ATN), uncommitted working tree seen 2026-12-04 ~12:30, later reverted there: PARTIAL, re-keyed; its store holds 249575101_0ebb083e (same text, same key)",
    "195769026_571ce35a": "evidencell_5 (ATN), uncommitted working tree seen 2026-12-04 ~12:30, later reverted there: VERIFIED",
    "264359607_8626b44b": "evidencell_4 (PVT): VERIFIED (whitespace-only difference)",
    "12701386_00a5d63e": "evidencell_1 (vLGN): VERIFIED",
    "261125104_c81e4ce7": "evidencell_1 (vLGN): VERIFIED",
}


def ws_equal(a: str, b: str) -> bool:
    return re.sub(r"\s", "", a.lstrip(".")) == re.sub(r"\s", "", b)


def main(dry: bool) -> None:
    inv = json.loads((RUN_DIR / "inventory.json").read_text())
    s1 = json.loads((RUN_DIR / "step1_results.json").read_text())
    s3 = json.loads((RUN_DIR / "step3_pdf.json").read_text())
    rk = json.loads((RUN_DIR / "rekey_candidates.json").read_text())
    fx = json.loads((RUN_DIR / "ingest_fix_candidates.json").read_text())
    calls = [json.loads(x) for x in (RUN_DIR / "calls.jsonl").read_text().splitlines()]
    s1_calls = sum(1 for c in calls if c["tag"].startswith("s1_"))

    records, remap = [], {}
    for q in inv:
        k = q["quote_key"]
        r = s1[k]
        v1 = r["verdict"]
        p = s3.get(k, {})
        steps = [
            {"step": 1, "what": "restricted snippet_search on attributed paper (CorpusId:%s)" % q["corpus_id"],
             "calls": r["calls"], "verdict": v1, "min_sentence_score": r["min_sentence_score"],
             "sentence_levels": [s["level"] for s in r["sentences"]]},
            {"step": 2, "what": "anachronism_check.py offline flags (offline/*.tsv)",
             "flags": q["offline_flags"]},
            {"step": 3, "what": "pdftotext -layout of the report; Evidence-block heading",
             "run": "all quotes (offline)", "pdf": p.get("pdf"),
             "pdf_text_match": p.get("pdf_text_match"),
             "pdf_text_match_joined_lines": p.get("pdf_text_match_joined_lines"),
             "headings": sorted({o["heading"] for o in p.get("occurrences", [])
                                 if o.get("in_evidence_block") and o.get("heading")}),
             "classification": "filed under the attributed paper; no ASTA misattribution"},
        ]
        note, new_text = None, None
        assert not q["offline_flags"], k
        if "\x00" in q["text"]:
            verdict, new_text = "INGEST_FIXED", fx.get(k) or rk[k]["new_text"]
            assert "\x00" not in new_text
            note = ("ingest mis-extraction: stored text has \\x00 where the paper and the report PDF "
                    "have a glyph; re-keyed to the indexed text, which has it")
            steps[2]["classification"] = "ingest mis-extraction (glyph lost); heading matches attributed paper"
        elif v1 == "VERBATIM":
            verdict = "VERIFIED"
        elif v1 == "CLOSE" and ws_equal(q["text"], rk[k]["new_text"]):
            verdict = "VERIFIED"
            note = "step-1 CLOSE only through whitespace (line-break spaces); text as written"
        elif v1 == "CLOSE":
            assert rk[k]["ok"], k
            verdict, new_text = "RE_KEYED", rk[k]["new_text"]
            note = rk[k].get("manual") or ("ASTA rendering differs from the paper (in-text citations "
                                           "rewritten / appended, or stray fragment); re-keyed to the "
                                           "exact indexed text")
        else:
            raise SystemExit(f"unhandled verdict for {k}: {v1}")
        new_key = compute_quote_key(q["corpus_id"], new_text) if new_text else None
        if new_key:
            remap[k] = new_key
        rec = {"quote_key": k, "corpus_id": q["corpus_id"], "author_key": q["author_key"],
               "year": q["year"], "added_by": q["added_by"], "report_pdf": q["report_pdf"],
               "kb_uses": q["kb_uses"], "report_uses": q["report_uses"], "steps": steps,
               "step4": "not run (no ASTA misattribution or NOT_FOUND)",
               "verdict": verdict, "old_key_status": "VERIFIED" if verdict == "VERIFIED" else "PARTIAL",
               "new_key": new_key}
        if note:
            rec["note"] = note
        if k in SIBLING:
            rec["sibling_verdict"] = SIBLING[k]
        records.append(rec)

    counts = Counter(r["verdict"] for r in records)
    summary = {"run": RUN_DIR.name, "date": "2026-12-04", "quotes_checked": len(records),
               "counts": dict(counts),
               "by_ingest": {run: dict(Counter(r["verdict"] for r in records if r["added_by"] == run))
                             for run in sorted({r["added_by"] for r in records})},
               "step1_calls": s1_calls,
               "step4_yield": {"quotes_searched": 0, "calls": 0, "true_sources_found": 0},
               "retracted": 0,
               "skipped_sibling_scope": json.loads((RUN_DIR / "inventory_skipped_sibling.json").read_text())}
    (RUN_DIR / "quote_check.json").write_text(json.dumps({"summary": summary, "quotes": records},
                                                         indent=1, ensure_ascii=False))
    print(json.dumps(summary["counts"]), summary["by_ingest"])
    if dry:
        for r in records:
            if r["new_key"]:
                print(r["quote_key"], r["verdict"], "->", r["new_key"], r["kb_uses"][:3])
        return

    # --- reference store ---
    by_key = {q["quote_key"]: q for q in inv}
    for rec in records:
        k, cid = rec["quote_key"], rec["corpus_id"]
        path = REFS / "quotes" / f"{cid}.json"
        if rec["new_key"]:
            old = json.loads(path.read_text())[k]
            sec = next((m.get("section") for m in s1[k].get("matched_snippets", [])
                        if m.get("section")), None) or old.get("section") or "unknown"
            text = fx.get(k) if rec["verdict"] == "INGEST_FIXED" and k in fx else rk[k]["new_text"]
            nk = write_quote_to_refs(REFS, cid, text, sec, "EMBEDDED_SNIPPET_SEARCH", ADDED_BY)
            assert nk == rec["new_key"], (nk, rec["new_key"])
        d = json.loads(path.read_text())
        d[k]["status"] = rec["old_key_status"]
        d[k]["verified_against"] = "EMBEDDED_SNIPPET_SEARCH"
        if rec["new_key"]:
            n = d[rec["new_key"]]
            n["claims"] = sorted(set(n.get("claims") or []) | set(by_key[k].get("claims") or []))
            n["status"] = "VERIFIED"
            n["verified_against"] = "EMBEDDED_SNIPPET_SEARCH"
        path.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")

    # --- KB citations on the two nodes only (sibling jobs own the other nodes) ---
    moved = Counter()
    for node in NODES:
        f = Path(f"kb/graphs/thalamus/{node}.yaml")
        t = f.read_text()
        for old, new in remap.items():
            t, n = re.subn(rf"\b{old}\b", new, t)  # quote_key fields and bare mentions in notes
            moved[node] += n
        f.write_text(t)
    print("KB citations moved:", dict(moved))
    (RUN_DIR / "rekey_map.json").write_text(json.dumps(remap, indent=1))


if __name__ == "__main__":
    main("--dry-run" in sys.argv)
