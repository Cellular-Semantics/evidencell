"""Survey fetch (workflows/survey.md Step 1, scripted as in the IGL run): paper
catalogue + snippet_search queries restricted to the ATN report corpus. Raw
responses -> raw/survey_*.json; filtered snippets -> raw_snippets_q{n}.json.
Run from the repo root."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import asta

RUN = asta.RUN_DIR
ids = json.loads(Path("research/thalamus/20261115_thalamus_atn_report_ingest/pdf_corpus_ids.json").read_text())
pids = ",".join(f"CorpusId:{i}" for i in ids)
QUERIES = [
    "anterior thalamic nuclei excitatory glutamatergic projection neurons Slc17a6 vGluT2 marker genes",
    "anterodorsal thalamic nucleus AD neurons head direction cells Htr2a",
    "anteroventral thalamic nucleus AV neurons theta rhythm retrosplenial cortex projection",
    "anteromedial thalamic nucleus AM neurons projection to prefrontal and cingulate cortex",
    "anterior thalamic neurons electrophysiology burst firing T-type calcium current patch clamp",
    "anterior thalamic neuron morphology dendrites axon terminals mammillothalamic tract input",
    "anterior thalamus single-cell transcriptomics cell types spatial transcriptomics nucleus markers",
]
if not (RUN / "paper_catalogue.json").exists():
    d = asta.call("get_paper_batch", {"ids": [f"CorpusId:{i}" for i in ids],
                                       "fields": "title,year,authors,externalIds,venue"}, "survey_paper_batch")
    papers = d if isinstance(d, list) else (d or {}).get("data") or (d or {}).get("result") or d
    (RUN / "paper_catalogue.json").write_text(json.dumps(papers, indent=1, ensure_ascii=False))
for n, q in enumerate(QUERIES, 1):
    out = RUN / f"raw_snippets_q{n}.json"
    if out.exists() and json.loads(out.read_text()):
        continue
    raw = RUN / "raw" / f"survey_q{n}.json"
    if raw.exists():  # re-parse a saved response; no new call
        r = json.loads(raw.read_text())["result"]
        d = r.get("structuredContent") or json.loads(r["content"][0]["text"])
    else:
        d = asta.call("snippet_search", {"query": q, "paper_ids": pids, "limit": 50}, f"survey_q{n}")
    keep = []
    for s in asta.snippets(d):
        sec = (s["section"] or "").lower()
        if s["kind"] == "title" or any(x in sec for x in ("peer review", "reviewer", "references")):
            continue
        keep.append({"query": q, **s})
    out.write_text(json.dumps(keep, indent=1, ensure_ascii=False))
    print(n, len(keep), len({k["corpus_id"] for k in keep}), flush=True)
