"""Survey step 5: Europe PMC full-text fallback for TRN-relevant gap papers.
Parses the JATS XML in ../pmc/, keeps sentences that name the TRN together with
a marker / GABA / firing term, and adds up to 3 EUROPEPMC_FULLTEXT entries to
all_summaries.json (quotes are exact substrings of the paragraph text)."""
import json, re, xml.etree.ElementTree as ET
from pathlib import Path
RUN = Path(__file__).resolve().parent.parent
GAPS = {"53101971": "PMC6363901", "35643051": "PMC5367149"}
TRN = re.compile(r"reticular|\bTRN\b|\bnRT\b|\bRTN\b")
MK = re.compile(r"parvalbumin|PV\b|Pvalb|somatostatin|GABA|GAD|burst|T-type|Cav3|calbindin")
summ = json.loads((RUN / "all_summaries.json").read_text())
summ = [e for e in summ if e.get("source_method") != "EUROPEPMC_FULLTEXT"]
gaps = json.loads((RUN / "gap_papers.json").read_text())
ok = 0
for cid, pmc in GAPS.items():
    root = ET.parse(RUN / "pmc" / f"{pmc}.xml").getroot()
    title = "".join(root.find(".//article-title").itertext())
    hits = []
    for sec in root.iter("sec"):
        st = sec.find("title")
        stitle = "".join(st.itertext()) if st is not None else "unknown"
        for p in sec.findall("p"):
            txt = re.sub(r"\s+", " ", "".join(p.itertext())).strip()
            for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", txt):
                if TRN.search(s) and MK.search(s) and 40 < len(s) < 500:
                    assert s in txt
                    hits.append((len(MK.findall(s)), stitle, s))
    hits.sort(key=lambda h: -h[0])
    seen = set()
    for n, stitle, s in hits:
        if s in seen:
            continue
        seen.add(s)
        summ.append({"source_corpus_id": cid, "source_title": title, "source_method": "EUROPEPMC_FULLTEXT",
                     "snippet_kind": "body", "section": stitle, "snippet_score": None,
                     "node_relevance": "HIGH" if n >= 2 else "MODERATE",
                     "node_relevance_reason": "Full-text sentence names the TRN with marker/GABA/firing terms.",
                     "summary": s[:500], "quotes": [s], "depth": 0, "synonyms_found": []})
        if len(seen) == 3:
            break
    if seen:
        ok += 1
        gaps = [g for g in gaps if g != cid]
    print(cid, pmc, len(hits), "sentences;", len(seen), "entries")
order = {"HIGH": 0, "MODERATE": 1, "LOW": 2}
summ.sort(key=lambda e: order[e["node_relevance"]])
(RUN / "all_summaries.json").write_text(json.dumps(summ, indent=1, ensure_ascii=False))
(RUN / "gap_papers.json").write_text(json.dumps(gaps))
print("pmc_fallback_success", ok, "remaining gaps", gaps, "entries", len(summ))
