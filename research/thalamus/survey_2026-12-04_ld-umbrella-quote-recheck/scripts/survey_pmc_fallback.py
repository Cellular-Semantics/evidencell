"""Gap-paper fallback (survey.md Step 1.5): Yao et al. 2023 (CorpusId 257406682)
returned no snippets for the umbrella queries. Its JATS (PMC10719114, fetched with
curl from the Europe PMC REST fullTextXML endpoint into ../pmc/) gives the
TH-EPI-Glut paragraph, appended to all_summaries.json as EUROPEPMC_FULLTEXT.
Run after survey_build.py."""
import json, re, xml.etree.ElementTree as ET
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
root = ET.parse(RUN / "pmc" / "PMC10719114.xml").getroot()
ps = ["".join(p.itertext()) for p in root.iter("p")]
p = next(x for x in ps if x.startswith("The fourth neuronal neighbourhood, TH–EPI-Glut"))
sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", p) if s.strip()]
entry = {"source_corpus_id": "257406682",
         "source_title": "A high-resolution transcriptomic and spatial atlas of cell types in the whole mouse brain",
         "source_method": "EUROPEPMC_FULLTEXT", "snippet_kind": "body", "section": "Results",
         "snippet_score": None, "node_hint": "thalamic_glutamatergic_projection_neuron",
         "corpus": "tha_report", "node_relevance": "HIGH",
         "node_relevance_reason": "Whole-brain atlas: all thalamic glutamatergic subclasses form the TH Glut class.",
         "summary": p, "quotes": [p],  # source_corpus_id later set to 266222435 (fix_yao2023_version.py)  # one paragraph: "Fig." breaks naive sentence splits
         "depth": 0, "synonyms_found": [],
         "fallback": "PMC10719114 JATS via Europe PMC (no snippet_search hits)"}
assert p in ps
s = json.loads((RUN / "all_summaries.json").read_text())
s = [e for e in s if not (e["source_corpus_id"] == "257406682" and e["source_method"] == "EUROPEPMC_FULLTEXT")]
s.insert(0, entry)
(RUN / "all_summaries.json").write_text(json.dumps(s, indent=1, ensure_ascii=False))
g = json.loads((RUN / "gap_papers.json").read_text())
g["pmc_fallback_success"] = ["257406682"]
(RUN / "gap_papers.json").write_text(json.dumps(g, indent=1))
print(entry["quotes"])
