"""Survey fetch (workflows/survey.md Step 1, scripted; direct Asta JSON-RPC).

Three query sets, one call at a time:
  ld_q*   restricted to the LD_excitatory report corpus (20261128 ingest)
  um_q*   restricted to the THA-M-T1-R1 report corpus (20261111 ingest)
  ldopen_q*  open (unrestricted) LD-specific searches, the targeted LD
             literature search #276 recommended; their papers join the LD corpus
Raw responses -> raw/survey_*.json; filtered snippets -> raw_snippets_{set}.json
(title snippets and peer-review / reviewer / references sections dropped).
Paper metadata for every paper seen -> paper_catalogue.json (get_paper_batch).
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import asta

RUN = asta.RUN_DIR
LD_IDS = json.loads(Path("research/thalamus/20261128_thalamus_report_ingest/pdf_corpus_ids.json").read_text())
UM_IDS = json.loads(Path("research/thalamus/20261111_thalamus_report_ingest/pdf_corpus_ids.json").read_text())
SETS = {
    "ld": (LD_IDS, [
        "laterodorsal thalamic nucleus LD neurons projections retrosplenial cortex visual cortex",
        "lateral dorsal nucleus thalamus excitatory neurons Slc17a6 Vglut2 gene expression markers",
        "laterodorsal nucleus head direction cells firing electrophysiology",
        "thalamic nuclei development Gbx2 Tcf7l2 Sox2 excitatory neuron lineage laterodorsal",
        "LD thalamic neuron morphology dendrites axon terminals cortical layers",
        "anterior thalamic nuclei and laterodorsal nucleus limbic connectivity hippocampus",
    ]),
    "um": (UM_IDS, [
        "thalamocortical relay neurons glutamatergic Slc17a6 Vglut2 excitatory thalamus",
        "thalamic neuron transcriptomic gradient markers Pvalb Calb1 Tnnt1 Necab1 Calb2",
        "core matrix thalamocortical projection single neuron reconstruction axon morphology",
        "thalamic relay neuron electrophysiology burst tonic firing T-type calcium",
        "thalamus single-cell RNA-seq spatial transcriptomics cell types nuclei clusters",
        "thalamic projection neuron dendrites soma bushy radiate morphology",
    ]),
    "ldopen": ([], [
        "laterodorsal thalamic nucleus neurons mouse",
        "lateral dorsal nucleus of the thalamus head direction cells",
        "laterodorsal thalamus projection to retrosplenial cortex",
        "laterodorsal thalamic nucleus gene expression marker in situ hybridization",
        "laterodorsal thalamic nucleus neuron electrophysiology firing properties",
        "laterodorsal thalamus spatial navigation lesion",
    ]),
}


def main():
    seen = set(LD_IDS) | set(UM_IDS)
    for name, (ids, queries) in SETS.items():
        pids = ",".join(f"CorpusId:{i}" for i in ids)
        for n, q in enumerate(queries, 1):
            out = RUN / f"raw_snippets_{name}_q{n}.json"
            if out.exists():
                seen |= {s["corpus_id"] for s in json.loads(out.read_text())}
                continue
            args = {"query": q, "limit": 50 if pids else 30}
            if pids:
                args["paper_ids"] = pids
            raw = RUN / "raw" / f"survey_{name}_q{n}.json"
            if raw.exists():  # already fetched: re-filter the saved response, no new call
                d = json.loads(raw.read_text())["result"].get("structuredContent")
            else:
                d = asta.call("snippet_search", args, f"survey_{name}_q{n}")
            d = (d or {}).get("result", d) or {}  # payload sits under structuredContent.result
            keep = []
            for s in d.get("data", []) or []:
                sn = s["snippet"]; sec = (sn.get("section") or "").lower()
                if sn.get("snippetKind") == "title" or any(x in sec for x in ("peer review", "reviewer", "references")):
                    continue
                keep.append({"set": name, "query": q, "corpus_id": str(s["paper"]["corpusId"]),
                             "title": s["paper"].get("title"), "score": s.get("score"),
                             "kind": sn.get("snippetKind"), "section": sn.get("section"), "text": sn["text"]})
            out.write_text(json.dumps(keep, indent=1, ensure_ascii=False))
            seen |= {k["corpus_id"] for k in keep}
            print(name, n, len(keep), len({k["corpus_id"] for k in keep}), flush=True)
    cat_p = RUN / "paper_catalogue.json"
    if not cat_p.exists():
        ids = sorted(seen)
        d = asta.call("get_paper_batch", {"ids": [f"CorpusId:{i}" for i in ids],
                                           "fields": "title,year,authors,externalIds,venue"}, "survey_paper_batch")
        papers = d if isinstance(d, list) else (d or {}).get("data") or (d or {}).get("result") or d
        cat_p.write_text(json.dumps(papers, indent=1, ensure_ascii=False))
        print("catalogue", len(papers) if isinstance(papers, list) else type(papers))


if __name__ == "__main__":
    main()
