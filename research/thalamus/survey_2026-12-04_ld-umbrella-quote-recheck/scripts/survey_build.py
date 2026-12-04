"""Build all_summaries.json from the filtered survey snippets (workflows/survey.md
Steps 1.3-1.6 and 2, scripted as in the dLGN run).

Per paper: up to 3 snippets (highest score first, de-duplicated by text); one
LiteratureSummary per snippet. quotes = 1-2 whole sentences of the snippet that
carry the most node terms (exact substrings). node_relevance is graded per node
and the summary records which node it was graded for (node_hint):
  LD node:       HIGH = names LD + a cell property term; MODERATE = names LD
  umbrella node: HIGH = thalamic projection/relay/excitatory + marker/morphology/
                 ephys term; MODERATE = thalamic + one of those; LOW otherwise
Open-search (ldopen) papers outside both report corpora are kept only if a
snippet names LD.
"""
import json, re
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
LD_IDS = json.loads(Path("research/thalamus/20261128_thalamus_report_ingest/pdf_corpus_ids.json").read_text())
UM_IDS = json.loads(Path("research/thalamus/20261111_thalamus_report_ingest/pdf_corpus_ids.json").read_text())
BAD = re.compile(r"peer review|reviewer|references", re.I)
LD = re.compile(r"\blaterodorsal\b|\blateral dorsal (?:thalamic )?nucle|\bLD(?:VL|DM)?\b|\blateral dorsal thalam", re.I)
LD_CASE = re.compile(r"\bLD(?:VL|DM)?\b")
PROP = ["Slc17a6", "Vglut2", "VGluT2", "glutamat", "excitatory", "projection", "project", "retrosplenial",
        "head direction", "visual cort", "dendrit", "axon", "firing", "burst", "marker", "express",
        "in situ", "Calb", "Pvalb", "Gbx2", "Tcf7l2", "Necab1", "Tnnt1", "Calb2"]
THAL = re.compile(r"thalam", re.I)
UM_CELL = re.compile(r"relay|thalamocortical|projection neuron|excitatory|glutamatergic|principal", re.I)
UM_PROP = ["Slc17a6", "VGLUT2", "Vglut2", "Pvalb", "PVALB", "Calb1", "CALB1", "calbindin", "parvalbumin",
           "Tnnt1", "Necab1", "Calb2", "core", "matrix", "axon", "dendrit", "burst", "tonic", "T-type",
           "morpholog", "gradient", "transcriptom", "single-cell", "MERFISH", "cluster"]


def sents(t):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", t) if len(x.strip()) > 30]


def load():
    rows = []
    for f in sorted(RUN.glob("raw_snippets_*_q*.json")):
        rows += json.loads(f.read_text())
    return rows


def main():
    cat = json.loads((RUN / "paper_catalogue.json").read_text())
    titles = {str(p["externalIds"]["CorpusId"]): p.get("title") for p in cat}
    by = {}
    for s in load():
        if s["kind"] == "title" or BAD.search(s["section"] or "") or not s["text"].strip():
            continue
        d = by.setdefault(s["corpus_id"], {})
        if s["text"] not in d or (s["score"] or 0) > (d[s["text"]]["score"] or 0):
            d[s["text"]] = s
    out, gaps, dropped_open = [], {"ld": [], "um": []}, []
    for cid in sorted(by) + [c for c in set(LD_IDS) | set(UM_IDS) if c not in by]:
        ss = sorted(by.get(cid, {}).values(), key=lambda x: -(x["score"] or 0))
        in_ld, in_um = cid in LD_IDS, cid in UM_IDS
        if not ss:
            if in_ld: gaps["ld"].append(cid)
            if in_um: gaps["um"].append(cid)
            continue
        if not (in_ld or in_um):
            if not any(LD.search(s["text"]) for s in ss):
                dropped_open.append(cid)
                continue
            ss = [s for s in ss if LD.search(s["text"])]
        node = "laterodorsal_thalamic_nucleus_excitatory_neuron" if (in_ld or not in_um) else \
            "thalamic_glutamatergic_projection_neuron"
        for s in ss[:3]:
            t = s["text"]
            if node.startswith("laterodorsal"):
                terms = [m for m in PROP if m.lower() in t.lower()]
                ld_hit = bool(LD.search(t))
                score = lambda x: (3 * bool(LD.search(x))) + sum(m.lower() in x.lower() for m in PROP)
                rel = "HIGH" if ld_hit and terms else ("MODERATE" if ld_hit else ("LOW"))
                reason = (f"Names LD{' with ' + ', '.join(terms[:4]) if terms else ''}." if ld_hit
                          else f"No LD mention; thalamic context ({', '.join(terms[:4]) or 'general'}).")
            else:
                terms = [m for m in UM_PROP if m in t]
                th, cell = bool(THAL.search(t)), bool(UM_CELL.search(t))
                score = lambda x: 2 * bool(UM_CELL.search(x)) + sum(m in x for m in UM_PROP)
                rel = "HIGH" if th and cell and terms else ("MODERATE" if th and (cell or terms) else "LOW")
                reason = (f"Thalamic {'projection/relay/excitatory neurons' if cell else 'context'}"
                          f"{' with ' + ', '.join(terms[:4]) if terms else ''}.")
            ses = sorted(sents(t), key=lambda x: -score(x))[:2]
            ses = [x for x in ses if score(x) > 0] or sents(t)[:1]
            if not ses:
                continue
            assert all(q in t for q in ses)
            syn = []
            for m in re.finditer(r"(?:also (?:known|called) as|referred to as|hereafter,? ?(?:termed|called)?)\s+[\"“]?([A-Za-z0-9\- ]{2,40})", t):
                q = next((x for x in sents(t) if m.group(0) in x), None)
                if q and (LD.search(q) or THAL.search(q)):
                    syn.append({"term": m.group(1).strip(), "source_corpus_id": cid, "quote": q,
                                "section": s["section"] or "unknown"})
            out.append({"source_corpus_id": cid, "source_title": titles.get(cid) or s["title"],
                        "source_method": "EMBEDDED_SNIPPET_SEARCH", "snippet_kind": s["kind"],
                        "section": s["section"] or "unknown", "snippet_score": s["score"],
                        "node_hint": node, "corpus": ("ld_report" if in_ld else "") + ("+" if in_ld and in_um else "")
                        + ("tha_report" if in_um else "") or "ld_open_search",
                        "node_relevance": rel, "node_relevance_reason": reason,
                        "summary": " ".join(ses)[:600], "quotes": ses, "depth": 0, "synonyms_found": syn})
    order = {"HIGH": 0, "MODERATE": 1, "LOW": 2}
    out.sort(key=lambda e: (order[e["node_relevance"]], e["node_hint"]))
    (RUN / "all_summaries.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    (RUN / "gap_papers.json").write_text(json.dumps(gaps, indent=1))
    syn = list({(x["term"].lower(), x["source_corpus_id"]): x for e in out for x in e["synonyms_found"]}.values())
    (RUN / "synonyms_candidates.json").write_text(json.dumps(syn, indent=1, ensure_ascii=False))
    from collections import Counter
    print(len(out), Counter((e["node_hint"][:5], e["node_relevance"]) for e in out))
    print("papers", len({e["source_corpus_id"] for e in out}), "open-search papers kept",
          len({e["source_corpus_id"] for e in out if e["corpus"] == "ld_open_search"}),
          "dropped (no LD mention)", len(dropped_open), "gaps", gaps, "syn", len(syn))


if __name__ == "__main__":
    main()
