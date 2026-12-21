"""Literature search: is AD's projection identity tied to its markers or atlas types?

    uv run python research/thalamus/spatial_pilot_20261206/lit_ad_projection/search.py

The AD node's "projection neuron" rests on tract tracing of the AD nucleus;
no source in the KB pairs a projection label with C1ql2, Htr2a or another
cell-level marker. This asks the Semantic Scholar / ASTA API (key from
ASTA_API_KEY, sent only as a header) three ways, for each query in QUERIES:

- snippets across the full corpus;
- snippets restricted to a targeted set: the seed papers (Kapustina 2024, the
  ATN reviews and tracing papers the AD node cites, Hintiryan 2025, the Htr2a
  paper) and every paper in their reference lists;
- paper search (titles and abstracts) across the full corpus.

Raw responses go to raw/; summary.md keeps the top hits per query and mode.
Nothing here is evidence until a passage is read and its quote verified.
"""

from __future__ import annotations

import json
import time
import urllib.parse
from pathlib import Path

from evidencell.asta_snippets import SNIPPET_URL, _get_json, api_key, search

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
GRAPH = "https://api.semanticscholar.org/graph/v1"
PAUSE = 1.2  # shared key: stay well under the rate limit

SEEDS = {
    "PMID:38427564": "Kapustina et al. 2024, ATN scRNA-seq",
    "PMID:30833890": "review of ATN tract tracing (AD to RSC)",
    "PMID:33069688": "review (AD with postsubiculum / presubiculum)",
    "PMID:32132227": "review, mammalian ATN",
    "PMID:40593635": "Hintiryan et al. 2025, ATN connectional domains",
    "PMID:40957902": "Htr2a paper (AD Htr2a, anterior thalamus to RSC)",
    "PMID:35330554": "DiI retrograde tracing from RSC",
    "PMID:39814996": "viral retrograde tracing from RSP",
    "PMID:35240879": "rabies tracing from ACC",
}

QUERIES = [
    "anterodorsal thalamic nucleus C1ql2 projection neurons",
    "anterodorsal thalamus Htr2a neurons retrosplenial cortex projection",
    "anterodorsal nucleus retrograde tracing combined with in situ hybridization marker",
    "anterodorsal thalamic neurons projecting to postsubiculum molecular identity",
    "anterior thalamic nuclei single-cell RNA-seq retrograde labeling projection target",
    "Retro-seq anterior thalamus retrosplenial cortex projection transcriptome",
    "anterodorsal thalamus head direction cells genetic marker Cre line",
    "Serpinb7 anterodorsal thalamus",
    "anterodorsal thalamic nucleus subdivisions medial lateral projections retrosplenial presubiculum",
    "anterior thalamus projection neuron types spatial transcriptomics MERFISH connectivity",
]


def get(url: str, key: str):
    time.sleep(PAUSE)
    return _get_json(url, key)


def references(pid: str, key: str) -> list[dict]:
    q = urllib.parse.urlencode({"fields": "corpusId,title,year,externalIds", "limit": 1000})
    data = get(f"{GRAPH}/paper/{pid}/references?{q}", key).get("data") or []
    return [r["citedPaper"] for r in data if r.get("citedPaper") and r["citedPaper"].get("corpusId")]


def seed_info(pid: str, key: str) -> dict:
    q = urllib.parse.urlencode({"fields": "corpusId,title,year"})
    return get(f"{GRAPH}/paper/{pid}?{q}", key)


def short(s: dict) -> dict:
    p = s.get("paper") or {}
    sn = s.get("snippet") or {}
    return {"corpusId": p.get("corpusId"), "title": p.get("title"), "score": round(float(s.get("score") or 0), 3),
            "section": (sn.get("snippetKind"), (sn.get("section") or "")[:60]), "text": (sn.get("text") or "")[:420]}


def main() -> int:
    key = api_key()
    RAW.mkdir(parents=True, exist_ok=True)
    seeds, targeted = {}, {}
    for pid, why in SEEDS.items():
        info = seed_info(pid, key)
        seeds[pid] = {"why": why, "corpusId": info.get("corpusId"), "title": info.get("title"), "year": info.get("year")}
        targeted[str(info.get("corpusId"))] = info.get("title")
        refs = references(pid, key)
        seeds[pid]["n_references"] = len(refs)
        for r in refs:
            targeted.setdefault(str(r["corpusId"]), r.get("title"))
    (RAW / "seeds.json").write_text(json.dumps({"seeds": seeds, "targeted_corpus": targeted}, indent=1))
    lines = ["# AD projection identity: literature search", "",
             f"Seeds: {len(seeds)} papers; targeted set {len(targeted)} papers (seeds plus their reference lists).", ""]
    for pid, s in seeds.items():
        lines.append(f"- {pid} ({s['why']}): {s['title']} ({s['year']}), {s['n_references']} references")
    for i, q in enumerate(QUERIES, 1):
        full = get(f"{SNIPPET_URL}?{urllib.parse.urlencode({'query': q, 'limit': 50})}", key).get("data") or []
        time.sleep(PAUSE)
        tgt, _trunc = search(q, list(targeted), key=key, limit=50)
        ps = get(f"{GRAPH}/paper/search?{urllib.parse.urlencode({'query': q, 'limit': 15, 'fields': 'corpusId,title,year,abstract,externalIds'})}", key).get("data") or []
        (RAW / f"q{i:02d}.json").write_text(json.dumps({"query": q, "full_corpus_snippets": full,
                                                         "targeted_snippets": tgt, "paper_search": ps}, indent=1))
        lines += ["", f"## Q{i}: {q}", "", "### Snippets, full corpus"]
        lines += [f"- [{x['corpusId']}] {x['title']} ({x['score']}; {x['section'][0]}): {x['text']}" for x in map(short, full[:6])]
        lines += ["", "### Snippets, targeted set"]
        lines += [f"- [{x['corpusId']}] {x['title']} ({x['score']}; {x['section'][0]}): {x['text']}" for x in map(short, tgt[:6])]
        lines += ["", "### Papers, full corpus"]
        lines += [f"- [{p.get('corpusId')}] {p.get('title')} ({p.get('year')})" for p in ps[:10]]
        print(f"Q{i}: {len(full)} full, {len(tgt)} targeted, {len(ps)} papers", flush=True)
    (HERE / "summary.md").write_text("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
