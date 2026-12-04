"""Write chosen quotes for anteromedial_thalamic_nucleus_excitatory_neuron evidence extraction.

Quotes are read from all_summaries.json by (entry index, quote index), so the
text is never retyped. Prints index -> quote_key.
"""
import json
from pathlib import Path

from evidencell.references import write_quote_to_refs

RUN = Path("research/thalamus/survey_2026-12-04_atn-quote-recheck")
REGION = Path("references/thalamus")
ADDED_BY = "evidence_extraction_anteromedial_thalamic_nucleus_excitatory_neuron_20261204"

# (summary entry index, quote index)
CHOICES = [
    (30, 0),  # PMID:35240879 anatomical_location ACA AXON_TARGET (AM dense ipsilateral ACC labelling, mouse rabies)
    (7, 0),   # PMID:32964131 anatomical_location ACA AXON_TARGET (AM eGFP anterograde, layers 1, 4-6 Cg1/Cg2, rat)
    (13, 1),  # PMID:7823153 anatomical_location ACA AXON_TARGET (AM projects only to anterior cingulate)
    (45, 0),  # PMID:30833890 anatomical_location ACA AXON_TARGET (AM terminates at ACC only)
    (12, 1),  # PMID:35330554 anatomical_location RSP AXON_TARGET (DiI retrograde, P14 rat, 3 nuclei)
    (23, 1),  # doi 10.1101/2025.06.24.661247 anatomical_location RSP AXON_TARGET (AM and AV to distinct RSC regions)
    (24, 1),  # PMID:25195980 electrophysiology (6% of AM cells theta-rhythmic)
    (15, 2),  # PMID:33309908 electrophysiology (theta-responsive across all three subnuclei; only AV strongly)
    (2, 1),   # PMID:24009563 electrophysiology (no theta-modulated cells in AM, urethane rats)
    (14, 0),  # PMID:32132227 nt_type (ATN glutamatergic thalamocortical neurons; ATN = AV, AD, AM)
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

json.dump(out, open(RUN / "scripts" / "ee_written_keys_anteromedial_thalamic_nucleus_excitatory_neuron.json", "w"), indent=1)

