"""The Yao 2023 fallback text (survey_pmc_fallback.py) is from the Nature paper's
JATS (PMC10719114, PMID:38092916, CorpusId 266222435), but the umbrella extraction
filed it under CorpusId 257406682, the bioRxiv preprint (PMID:37034735), whose
wording may differ. Re-file it under the Nature corpus ID (paper record from the
get_paper call raw/survey_yao2023_nature_lookup.json), drop the misfiled key
(added in this branch, cited only by the entry being fixed), and correct the
summary entry. The KB entry is edited separately (ref + quote_key)."""
import json
from pathlib import Path
from evidencell.references import write_quote_to_refs

RUN = Path(__file__).resolve().parent.parent
REFS = Path("references/thalamus")
OLD = "257406682_46ad6e85"
res = json.loads((RUN / "raw/survey_yao2023_nature_lookup.json").read_text())["result"]
meta = res.get("structuredContent") or json.loads(res["content"][0]["text"])
qp = REFS / "quotes" / "257406682.json"
d = json.loads(qp.read_text())
old = d.pop(OLD)
qp.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
new = write_quote_to_refs(REFS, "266222435", old["text"], old["section"], "EUROPEPMC_FULLTEXT",
                          old["added_by"], paper_meta=meta)
np_ = REFS / "quotes" / "266222435.json"
n = json.loads(np_.read_text())
n[new]["status"] = "VERIFIED"  # text cut verbatim from the JATS it is checked against
n[new]["verified_against"] = "EUROPEPMC_FULLTEXT"
np_.write_text(json.dumps(n, indent=2, ensure_ascii=False) + "\n")
s = json.loads((RUN / "all_summaries.json").read_text())
for e in s:
    if e.get("fallback"):
        e["source_corpus_id"] = "266222435"
        e["fallback"] += ("; filed under CorpusId 266222435 (Nature, PMID:38092916), the published "
                          "version of gap paper 257406682 (bioRxiv), since the text is the Nature JATS")
(RUN / "all_summaries.json").write_text(json.dumps(s, indent=1, ensure_ascii=False))
print(new, json.loads((REFS / "papers" / "266222435.json").read_text()).get("pmid"))
