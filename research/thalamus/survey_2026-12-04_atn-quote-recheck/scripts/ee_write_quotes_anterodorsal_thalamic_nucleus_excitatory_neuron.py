"""Write chosen quotes for anterodorsal_thalamic_nucleus_excitatory_neuron evidence extraction.

Quotes are read from all_summaries.json by (entry index, quote index), so the
text is never retyped. Prints index -> quote_key.
"""
import json
from pathlib import Path

from evidencell.references import write_quote_to_refs

RUN = Path("research/thalamus/survey_2026-12-04_atn-quote-recheck")
REGION = Path("references/thalamus")
ADDED_BY = "evidence_extraction_anterodorsal_thalamic_nucleus_excitatory_neuron_20261204"

# (summary entry index, quote index)
CHOICES = [
    (9, 0),   # PMID:24009563 electrophysiology (HD cells in AD)
    (6, 0),   # PMID:33069688 anatomical_location POST AXON_TARGET
    (45, 0),  # PMID:30833890 anatomical_location RSP AXON_TARGET
    (12, 1),  # PMID:35330554 anatomical_location RSP AXON_TARGET
    (31, 1),  # PMID:7823153 electrophysiology
    (14, 0),  # PMID:32132227 nt_type
    (15, 0),  # PMID:33309908 electrophysiology
    (23, 0),  # doi 10.1101/2025.06.24.661247 anatomical_location RSP AXON_TARGET
    (30, 1),  # PMID:35240879 anatomical_location ACA AXON_TARGET
    (32, 1),  # PMID:32964131 morphology (axon route)
    (37, 0),  # PMID:39814996 anatomical_location RSP AXON_TARGET
    (41, 0),  # PMID:33737105 electrophysiology (HD system node)
    (48, 0),  # PMID:37031198 electrophysiology (mouse ADN HD neurons)
    (53, 0),  # PMID:34170817 morphology (ADAV axon lamination in RSG L1)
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

json.dump(out, open(RUN / "scripts" / "ee_written_keys_anterodorsal_thalamic_nucleus_excitatory_neuron.json", "w"), indent=1)
