"""Targeted snippet search for the AD calretinin / Epi-Retro-Seq claims → all_summaries.json.

    uv run python research/thalamus/spatial_pilot_20261206/ad_extraction/build_summaries.py

Each query is restricted to one paper. Passages are the API's text, unedited;
the extraction subagent picks quotes as substrings of them.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from evidencell.asta_snippets import api_key, search

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"

PAPERS = {
    "282314049": "Granularity of thalamic head direction cells",
    "258464391": "Brain-wide Correspondence Between Neuronal Epigenomics and Long-Distance Projections",
}

# (corpus id, query, the claim it checks, the text the passage must contain)
CLAIMS = [
    ("282314049", "calretinin positive cells medial anterodorsal nucleus mediolateral gradient Calb2 Kapustina",
     "CR+ cells medial and CR- lateral in ADn; Calb2 cells previously excluded from ADn (Kapustina 2024)",
     "Calb2-expressing cells (for CR) have previously been excluded"),
    ("282314049", "juxtacellular labeling immunohistochemistry HD cells medial ADn expressed CR lateral CR- projections presubiculum parasubiculum",
     "medial HD cells CR+, lateral CR-; CR+ project to ventral retrohippocampal areas, CR- to dorsal RSC; fits Hintiryan 2025",
     "In terms of projections, we found that the CR+ subpopulation"),
    ("282314049", "retrograde AAV presubiculum parasubiculum labeled cells medial ADn CR+ C1ql2-Cre dorsal retrosplenial lateral",
     "retrograde tracing: ventral retrohippocampal injections label medial mainly CR+ ADn cells; C1ql2-Cre RSC/PrS injections label lateral mainly CR- cells",
     "We injected ventral retrohippocampal regions"),
    ("282314049", "Kapustina excluded all Calb2-expressing cells from the ADn CR first marker two subpopulations",
     "Kapustina 2024 excluded all Calb2 cells from ADn; CR+ ADn cells exist",
     "excluded all Calb2-expressing cells from the ADn"),
    ("282314049", "CR+ and CR- represent distinct subpopulations of ADn cells intrinsic properties",
     "CR+ vs CR- intrinsic and in vivo firing differences",
     "represent distinct subpopulations of ADn cells"),
    ("282314049", "type III tortuosa HD cells CR+ dorsomedial ADn descending axons",
     "type I/II mainly CR-; type III CR+ dorsomedial with distinct projection",
     "Type III cells were CR+"),
    ("282314049", "CR+ cells lower maximal firing rate narrower tuning widths compared to CR- cells",
     "in vivo: CR+ HD cells have lower firing rates and narrower tuning than CR- cells",
     "CR+ cells also had narrower tuning widths"),
    ("258464391", "TH RSP neurons uniquely enriched in clusters 13 26 47 anteroventral anterodorsal",
     "TH->RSP neurons enriched in AD cluster 47 and AV clusters 13, 26",
     "uniquely enriched in clusters 13, 26 and 47"),
    ("258464391", "MERFISH map AD cluster 47 AV cluster 26 dorsal ventral anterior thalamus",
     "clusters 47 and 26 map by MERFISH to dorsal and ventral anterior thalamus",
     "AD cluster 47 and AV cluster 26"),
]


def main() -> None:
    key = api_key()
    RAW.mkdir(exist_ok=True)
    entries, seen = [], set()
    for i, (cid, q, claim, must) in enumerate(CLAIMS):
        hits, _ = search(q, [cid], key=key, limit=10)
        (RAW / f"c{i:02d}_{cid}.json").write_text(json.dumps({"query": q, "hits": hits}, indent=1))
        match = [h for h in hits if must in h["snippet"]["text"]]
        if not match:
            print(f"NOT FOUND: {cid} — {claim}")
            continue
        h = match[0]
        text = h["snippet"]["text"]
        if (cid, text) in seen:
            print(f"dup passage for: {claim}")
        seen.add((cid, text))
        entries.append({
            "source_corpus_id": cid,
            "source_title": PAPERS[cid],
            "source_method": "EMBEDDED_SNIPPET_SEARCH",
            "snippet_kind": h["snippet"].get("snippetKind"),
            "section": h["snippet"].get("section") or "unknown",
            "snippet_score": round(h.get("score", 0), 3),
            "node_relevance": "HIGH",
            "node_relevance_reason": claim,
            "summary": claim,
            "quotes": [text],
            "depth": 0,
        })
        time.sleep(1.2)
    (HERE / "all_summaries.json").write_text(json.dumps(entries, indent=1, ensure_ascii=False))
    print(f"{len(entries)} entries")


if __name__ == "__main__":
    main()
