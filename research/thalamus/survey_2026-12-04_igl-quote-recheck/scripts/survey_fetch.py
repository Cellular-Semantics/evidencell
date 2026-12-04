"""Survey fetch (workflows/survey.md Step 1, scripted): paper catalogue +
snippet_search queries restricted to the IGL report corpus. Raw responses ->
raw/survey_*.json; filtered snippets -> raw_snippets_q{n}.json."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import asta

RUN = asta.RUN
ids = json.loads(Path("research/thalamus/20261112_thalamus_igl_report_ingest/pdf_corpus_ids.json").read_text())
pids = ",".join(f"CorpusId:{i}" for i in ids)
QUERIES = [
    "intergeniculate leaflet IGL GABAergic neurons neuropeptide Y NPY enkephalin ENK",
    "NPY-positive IGL neurons geniculohypothalamic tract suprachiasmatic nucleus SCN projection",
    "enkephalinergic IGL neurons geniculo-geniculate tract contralateral IGL infra-slow oscillation",
    "IGL neuron electrophysiology T-type calcium current A-type potassium current patch clamp",
    "IGL neuron morphology soma dendrites projection neuron",
    "IGL neurons light response firing retinal input circadian rhythm",
]
if not (RUN / "paper_catalogue.json").exists():
    d = asta.call("get_paper_batch", {"ids": [f"CorpusId:{i}" for i in ids],
                                       "fields": "title,year,authors,externalIds,venue"}, "survey_paper_batch")
    papers = d if isinstance(d, list) else (d or {}).get("data") or d
    (RUN / "paper_catalogue.json").write_text(json.dumps(papers, indent=1, ensure_ascii=False))
for n, q in enumerate(QUERIES, 1):
    out = RUN / f"raw_snippets_q{n}.json"
    if out.exists():
        continue
    d = asta.call("snippet_search", {"query": q, "paper_ids": pids, "limit": 50}, f"survey_q{n}")
    keep = []
    for s in (d or {}).get("data", []) or []:
        sn = s["snippet"]; sec = (sn.get("section") or "").lower()
        if sn.get("snippetKind") == "title" or any(x in sec for x in ("peer review", "reviewer", "references")):
            continue
        keep.append({"query": q, "corpus_id": str(s["paper"]["corpusId"]), "title": s["paper"].get("title"),
                     "score": s.get("score"), "kind": sn.get("snippetKind"), "section": sn.get("section"),
                     "text": sn["text"]})
    out.write_text(json.dumps(keep, indent=1, ensure_ascii=False))
    print(n, len(keep), sorted({k["corpus_id"] for k in keep}), flush=True)
