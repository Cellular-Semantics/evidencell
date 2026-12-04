"""Write chosen quotes for anterior_thalamic_nucleus_excitatory_neuron evidence extraction.

Quotes are read from all_summaries.json by (entry index, quote index), so the
text is never retyped. Prints index -> quote_key.
"""
import json
from pathlib import Path

from evidencell.references import write_quote_to_refs

RUN = Path("research/thalamus/survey_2026-12-04_atn-quote-recheck")
REGION = Path("references/thalamus")
ADDED_BY = "evidence_extraction_anterior_thalamic_nucleus_excitatory_neuron_20261204"

# (summary entry index, quote index)
CHOICES = [
    (14, 0),  # PMID:32132227 nt_type
    (51, 0),  # PMID:35687680 Slc17a6 TRANSCRIPT
    (8, 0),   # PMID:33069688 anatomical_location RSP AXON_TARGET
    (23, 0),  # doi 10.1101/2025.06.24.661247 anatomical_location RSP AXON_TARGET
    (12, 1),  # PMID:35330554 anatomical_location RSP AXON_TARGET
    (35, 0),  # PMID:35240879 anatomical_location ACA AXON_TARGET
    (31, 0),  # PMID:7823153 electrophysiology
    (15, 2),  # PMID:33309908 electrophysiology
    (29, 1),  # PMID:33737105 electrophysiology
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
    out.append({"entry": i, "quote": j, "corpus_id": cid, "quote_key": key})
    print(i, j, cid, key)

json.dump(out, open(RUN / "scripts" / "ee_written_keys_anterior_thalamic_nucleus_excitatory_neuron.json", "w"), indent=1)
