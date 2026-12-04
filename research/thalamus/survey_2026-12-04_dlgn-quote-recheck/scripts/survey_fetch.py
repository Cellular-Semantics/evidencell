import sys, json, pickle
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import asta
RUN = Path(__file__).resolve().parent.parent
ids = json.load(open("research/thalamus/20261114_thalamus_report_ingest/pdf_corpus_ids.json"))
pid = ",".join(f"CorpusId:{i}" for i in ids)
Q = {
 "survey_identity": "dLGN local GABAergic interneuron markers Gad1 Sox14 Otx2 Grm5 Hcn3 thalamic interneuron identity",
 "survey_morph": "interneuron dendrites F2 terminals dendrodendritic triad morphology lateral geniculate",
 "survey_ephys": "interneuron electrophysiology T-type calcium HCN firing properties thalamus",
 "survey_dev": "Sox14 Otx2 origin development of thalamic interneurons midbrain lineage",
 "survey_conn": "retinal input to interneurons geniculate connectivity synaptic triad relay cell inhibition",
 "survey_nt": "GABA Gad1 Gad2 GABAergic neurotransmitter interneurons dorsal lateral geniculate",
 "survey_prop": "proportion density percentage of GABAergic interneurons in dLGN species",
}
allr = []
for tag, q in Q.items():
    r = asta.snippet_search(q, tag=tag, paper_ids=pid, limit=50)
    print(tag, len(r), file=sys.stderr)
    for x in r: x["tag"] = tag
    allr += r
json.dump(allr, open(RUN/"raw_merged.json","w"))
