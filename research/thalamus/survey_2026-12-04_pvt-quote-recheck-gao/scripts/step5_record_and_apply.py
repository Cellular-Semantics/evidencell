"""Step 5: write quote_check.json (per quote: steps, calls, verdict, action) and
apply statuses to references/thalamus/quotes/.

Actions:
- VERBATIM (citation-, case-, punctuation- and PDF-hyphenation-insensitive)
  -> VERIFIED, verified_against EMBEDDED_SNIPPET_SEARCH.
- CLOSE / PARTIAL where the prose is verbatim but ASTA rewrote the in-text
  citations -> RE-KEYED to the indexed text (new key, VERIFIED); the old key
  becomes PARTIAL against EMBEDDED_SNIPPET_SEARCH.
- NOT_FOUND + the report files the text under the attributed paper -> ASTA
  misattribution; step 4 found no source -> NOT_FOUND (retracted).
- Already VERIFIED against EUROPEPMC_FULLTEXT and missed by the snippet index
  -> left as it is (the stronger check stands).
Quotes added by this run (extraction and re-keys from Asta snippets; two
Gao sentences from the Europe PMC VOR) are VERIFIED against their own
source_method by origin.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from qc_lib import ROOT, RUN  # noqa: E402

s1 = json.loads((RUN / "step1_results.json").read_text())
s34 = json.loads((RUN / "step34_results.json").read_text())
rekey = json.loads((RUN / "offline" / "rekey_map.json").read_text())
biorxiv = json.loads((RUN / "offline" / "gao_biorxiv_grade.json").read_text())
qdir = ROOT / "references" / "thalamus" / "quotes"
calls = [json.loads(l) for l in (RUN / "raw" / "calls.jsonl").read_text().splitlines()]

NOTES = {
    "264359607_8626b44b": "Asta indexes the bioRxiv text under this corpus ID; #264 found the passage in the preprint "
                          "abstract (PPR453294) but not in the Cell Reports abstract the cited PMID:37862168 indexes "
                          "(preprint: 4 types; paper: 5). Verified against the indexed text; version caveat stands.",
    "264359607_d839d41e": "As 264359607_8626b44b: preprint wording; version caveat stands.",
    "251021326_67fb2422": "Asta's index returned no snippet with this sentence; already VERIFIED against the eLife VOR "
                          "full text (Europe PMC, PMC10014079) by #315. Left VERIFIED (EUROPEPMC_FULLTEXT).",
    "23594973_c1b76e2f": "#315 already set NOT_FOUND and removed the KB citation (PVT Calb1). Re-checked here; "
                         "18 further Asta calls in #315 found no source.",
}

out, actions = {}, {}
for key, r1 in s1.items():
    rec = {"quote_key": key, "corpus_id": r1["corpus_id"], "quote": r1["quote"],
           "step1": {"verdict": r1["verdict"], "n_calls": r1["n_calls"], "calls": r1["calls"],
                     "n_snippets": r1["n_snippets"], "only_abstract_indexed": r1["only_abstract_indexed"],
                     "sentences": r1["sentences"],
                     "best_snippet": (r1.get("best_snippet") or {}).get("text", "")[:600]}}
    if key in s34:
        rec["step2_offline_flags"] = s34[key]["step2_flags"]
        rec["step3"] = {k: v for k, v in s34[key]["step3"].items() if k != "hits"}
        rec["step3"]["pdf_blocks"] = [{k: h[k] for k in ("author_key", "title", "line", "exact")} for h in s34[key]["step3"].get("hits", [])]
        if "step4" in s34[key]:
            rec["step4"] = s34[key]["step4"]
    else:
        rec["step2_offline_flags"] = []
    if key.startswith("251021326_") and key in biorxiv:
        rec["extra_check_biorxiv_v1"] = {"source": "bioRxiv 10.1101/2022.07.19.500649 v1 JATS (raw/epmc/gao_biorxiv_v1.xml)",
                                         **biorxiv[key]}
    if key in rekey:
        verdict, action = "CLOSE", "re-keyed"
        rec["new_key"] = rekey[key]
        rec["note"] = "Prose verbatim; ASTA rewrote the in-text citations (author names / years differ from the paper)."
    elif r1["verdict"] == "VERBATIM":
        verdict, action = "VERBATIM", "verified"
    elif key == "251021326_67fb2422":
        verdict, action = "NOT_FOUND_IN_INDEX", "unchanged (VERIFIED against EUROPEPMC_FULLTEXT)"
    elif key in s34 and s34[key]["step3"].get("class") == "PDF_FILES_UNDER_ATTRIBUTED_PAPER":
        verdict = "NOT_FOUND"
        action = "retracted: ASTA misattribution, source not found"
        if (s34[key].get("step4") or {}).get("true_source_found"):
            action = "re-attributed"
    else:
        raise SystemExit(f"unhandled {key}: {r1['verdict']}")
    rec["verdict"], rec["action"] = verdict, action
    if key in NOTES:
        rec["note"] = (rec.get("note", "") + " " + NOTES[key]).strip()
    out[key] = rec
    actions[key] = (verdict, action)

# quotes added by this run (extraction + re-keys)
added = {}
for f in sorted(qdir.glob("*.json")):
    for k, v in json.loads(f.read_text()).items():
        if str(v.get("added_by", "")).endswith("_20261204") or v.get("added_by") == "quote_recheck_pvt_20261204":
            added[k] = v

# apply
changed = 0
for f in sorted(qdir.glob("*.json")):
    d = json.loads(f.read_text())
    dirty = False
    for k, v in d.items():
        new = None
        if k in actions:
            verdict, action = actions[k]
            if action == "verified" or k in added:
                new = ("VERIFIED", "EMBEDDED_SNIPPET_SEARCH")
            elif action == "re-keyed":
                new = ("PARTIAL", "EMBEDDED_SNIPPET_SEARCH")
            elif action.startswith("retracted"):
                new = ("NOT_FOUND", "EMBEDDED_SNIPPET_SEARCH")
        elif k in added:
            # text taken from the paper itself: verified against its own route
            new = ("VERIFIED", v["source_method"])
        if new and (v.get("status"), v.get("verified_against")) != new:
            v["status"], v["verified_against"] = new
            dirty = True
            changed += 1
    if dirty:
        f.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")

asta_calls = [c for c in calls if c["tool"] in ("snippet_search", "search_paper_by_title", "get_paper_batch")]
summary = {
    "run": "survey_2026-12-04_pvt-quote-recheck-gao",
    "scope": "every quote cited by the 5 PVT nodes, plus every quote added by 20261114_thalamus_pvt_report_ingest",
    "n_quotes": len(out),
    "by_action": {a: sum(1 for r in out.values() if r["action"] == a) for a in sorted({r["action"] for r in out.values()})},
    "added_this_run_verified_by_origin": sorted(added),
    "asta_calls_total": len(asta_calls),
    "asta_calls_by_stage": {s: sum(1 for c in asta_calls if c["purpose"].startswith(s)) for s in
                            ("survey", "paper catalogue", "connectivity", "step1", "step4")},
    "asta_failed_calls": sum(1 for c in calls if not c.get("ok")),
    "store_records_changed": changed,
}
(RUN / "quote_check.json").write_text(json.dumps({"summary": summary, "quotes": out}, indent=1, ensure_ascii=False) + "\n")
print(json.dumps(summary, indent=1))
