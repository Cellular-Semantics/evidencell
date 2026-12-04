import sys, json, pickle
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import asta
RUN = Path(__file__).resolve().parent.parent
ids = json.load(open("research/thalamus/20261114_thalamus_trn_report_ingest/pdf_corpus_ids.json"))
pid = ",".join(f"CorpusId:{i}" for i in ids)
Q = {
 "survey_identity": "thalamic reticular nucleus GABAergic neuron markers Pvalb Gad1 Gad2 Sst parvalbumin TRN identity",
 "survey_corecore": "TRN core shell Spp1 Ecel1 molecular gradient first-order higher-order thalamic nuclei",
 "survey_ephys": "reticular thalamic neuron burst firing T-type calcium Cav3.3 low-threshold spike electrophysiology",
 "survey_morph": "reticular nucleus neuron dendrites morphology axon collaterals sectors topographic projection to thalamus",
 "survey_conn": "TRN inhibition of thalamocortical relay neurons corticothalamic input gap junctions electrical synapses",
 "survey_receptor": "GABA-A receptor subunits alpha3 delta alpha4 reticular nucleus tonic inhibition expression",
 "survey_dev": "development and origin of reticular thalamic neurons prethalamus somatostatin calbindin subsets",
}
allr = []
for tag, q in Q.items():
    r = asta.snippet_search(q, tag=tag, paper_ids=pid, limit=50)
    print(tag, len(r), file=sys.stderr)
    for x in r: x["tag"] = tag
    allr += r
json.dump(allr, open(RUN/"raw_merged.json","w"))
