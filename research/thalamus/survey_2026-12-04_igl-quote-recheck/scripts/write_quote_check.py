"""Assemble quote_check.json: per quote, the steps run, calls, and verdict."""
import json
from pathlib import Path
RUN = Path(__file__).resolve().parent.parent
inv = json.loads((RUN / "quote_inventory.json").read_text())
s1 = json.loads((RUN / "step1_results.json").read_text())
s4 = json.loads((RUN / "step4_results.json").read_text())
rk = json.loads((RUN / "rekey_map.json").read_text())
REPL = {"247159795_fb7a534b": "247159795_806081b0"}
out = []
for q in inv:
    k = q["quote_key"]; r = s1[k]; v = r["grade"]["verdict"]
    e = {k2: q[k2] for k2 in ("quote_key", "corpus_id", "author_key", "year", "pmid", "added_by", "report_pdf", "cited_by")}
    e["steps"] = {
        "1_attributed_paper": {"verdict": v, "min_sentence_coverage": r["grade"]["min_cov"],
                               "calls": r["calls"], "per_sentence": r["grade"]["per_sentence"]},
        "2_offline_flags": {"anachronism": None, "self_citation": None, "multi_attribution": None,
                            "note": "anachronism_check.py run over the whole store; no flag on this key"},
    }
    if v == "VERBATIM":
        e["verdict"] = "VERIFIED"; e["action"] = "verified"
    elif v == "CLOSE":
        e["verdict"] = "VERIFIED_REKEYED"; e["action"] = "re-keyed"; e["new_key"] = rk[k]
        e["old_key_status"] = "NOT_FOUND"
        e["note"] = ("Report text differs from the indexed paper text only in in-text citation format "
                     "(the report rewrote numbered / author-year citations) or a hyphen glyph; "
                     "new key holds the exact indexed text.")
    else:
        e["steps"]["3_report_pdf"] = {
            "classification": "ASTA_MISATTRIBUTION",
            "detail": "vLGN_GABA.pdf Evidence block lists this exact text under the heading "
                      "'(Brock et al., 2022) A Role for Thalamic Projection GABAergic Neurons in Circadian "
                      "Responses to Light' (pdftotext lines ~357-363 and ~571-577); the ingest copied it "
                      "faithfully. Brock 2022's Introduction is indexed (3 restricted calls, 30 snippets) "
                      "and opens differently ('GABAergic projection neurons are present at the rostroventral "
                      "edges of the mouse thalamus ...')."}
        e["steps"]["4_true_source"] = {"attempts": s4.get(k, []), "found": False}
        e["verdict"] = "MISATTRIBUTED_SOURCE_NOT_FOUND"; e["action"] = "retracted (status NOT_FOUND)"
        e["kb_replacement"] = {"igl_gabaergic_neuron subtype_of[lgv_igl_gabaergic_neuron]": REPL[k],
                               "note": "247159795_806081b0 is an already-VERIFIED Brock 2022 sentence (EMBEDDED_SNIPPET_SEARCH), "
                                       "also returned by this run's step-1 call"}
        e["other_kb_citers_not_edited"] = ["kb/graphs/thalamus/lgv_igl_gabaergic_neuron.yaml",
                                           "kb/graphs/thalamus/lgv_igl_sox14_gabaergic_neuron.yaml",
                                           "kb/graphs/thalamus/vlgn_gabaergic_neuron.yaml",
                                           "reports/thalamus/lgv_igl_gabaergic_neuron_summary.md"]
    out.append(e)
calls = sum(1 for _ in open(RUN / "raw" / "calls.jsonl"))
summary = {"run": "survey_2026-12-04_igl-quote-recheck", "date": "2026-12-04", "quotes_checked": len(out),
           "counts": {v: sum(1 for e in out if e["verdict"] == v) for v in sorted({e["verdict"] for e in out})},
           "step4_yield": {"quotes_searched": 1, "calls": len(s4.get("247159795_fb7a534b", [])), "true_sources_found": 0},
           "asta_calls_so_far": calls}
(RUN / "quote_check.json").write_text(json.dumps({"summary": summary, "quotes": out}, indent=1, ensure_ascii=False))
print(json.dumps(summary, indent=1))
