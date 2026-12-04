"""Write chosen quotes for dlgn_gabaergic_interneuron evidence extraction.

Quotes are read from all_summaries.json by (entry index, quote index), so the
text is never retyped. Prints index -> quote_key and the stored record status.
"""
import json
from pathlib import Path

from evidencell.references import write_quote_to_refs

RUN = Path("research/thalamus/survey_2026-12-04_dlgn-quote-recheck")
REGION = Path("references/thalamus")
ADDED_BY = "evidence_extraction_dlgn_gabaergic_interneuron_20261204"

# (summary entry index, quote index)
CHOICES = [
    (0, 1),   # PMID:19755110 electrophysiology
    (9, 0),   # PMID:25011644 Gad1 PROTEIN
    (15, 0),  # PMID:21127903 anatomical_location
    (26, 1),  # PMID:22396424 morphology
    (30, 0),  # PMID:31964831 Gad1 TRANSGENE_REPORTER
    (34, 0),  # PMID:20034053 morphology
    (36, 0),  # PMID:36342840 Gad1 TRANSCRIPT
    (40, 0),  # PMID:35687680 anatomical_location
    (48, 0),  # PMID:38917805 electrophysiology
    (58, 0),  # PMID:40228897 nt_type
    (80, 1),  # PMID:8987843 Grm5 PROTEIN
    (70, 0),  # PMID:8815875 anatomical_location
]

summaries = json.load(open(RUN / "all_summaries.json"))
cat = json.load(open(RUN / "paper_catalogue.json"))
papers = cat if isinstance(cat, list) else cat.get("result", [])

out = []
for i, j in CHOICES:
    e = summaries[i]
    cid = e["source_corpus_id"]
    meta = {}
    for p in papers:
        if str((p.get("externalIds") or {}).get("CorpusId", "")) == cid:
            meta = p
            break
    key = write_quote_to_refs(
        region_dir=REGION,
        corpus_id=cid,
        quote_text=e["quotes"][j],
        section=e["section"],
        source_method=e["source_method"],
        added_by=ADDED_BY,
        paper_meta=meta,
    )
    qf = json.load(open(REGION / "quotes" / f"{cid}.json"))
    recs = qf if isinstance(qf, list) else qf.get("quotes", qf)
    rec = recs.get(key) if isinstance(recs, dict) else next(
        (r for r in recs if r.get("quote_key") == key or r.get("key") == key), None)
    status = (rec or {}).get("status"), (rec or {}).get("verified_against")
    out.append({"entry": i, "quote": j, "corpus_id": cid, "quote_key": key,
                "status": status})
    print(i, j, cid, key, status)

json.dump(out, open(RUN / "scripts" / "ee_written_keys_dlgn_gabaergic_interneuron.json", "w"), indent=1)
