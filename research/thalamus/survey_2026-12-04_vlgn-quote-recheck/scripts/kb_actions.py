#!/usr/bin/env python
"""Add the hand-made KB actions (citations moved off retracted keys, claims
left with no verified source, report statements to regenerate) to
../quote_check.json. Run after qc_apply.py and the KB edits."""
import json
from pathlib import Path

RUN_DIR = Path(__file__).resolve().parent.parent
p = RUN_DIR / "quote_check.json"
d = json.loads(p.read_text())
S, P = "lgv_igl_sox14_gabaergic_neuron", "lgv_igl_gabaergic_neuron"
d["kb_actions"] = {
    "citations_moved": [
        {"old": "247159795_d79097dc", "new": ["247159795_543a9ee7", "247159795_b5f78b2f"], "nodes": [S]},
        {"old": "247159795_0eefb318", "new": ["247159795_fe42d942", "247159795_543a9ee7", "247159795_5d3817a9", "247159795_78658d85"], "nodes": [S, P]},
        {"old": "247159795_aeeef91c", "new": ["247159795_78658d85"], "nodes": [S, P], "note": "Sox14 and nt_type; Gata2 left with no source"},
        {"old": "247159795_61ac7818", "new": ["247159795_194b3620"], "nodes": [S, P], "note": "morphology description rewritten to what Brock 2022 says"},
        {"old": "247159795_fb7a534b", "new": ["247159795_a48b6e0b", "247159795_806081b0", "247159795_b109bdb8"], "nodes": [S, P, "vlgn_gabaergic_neuron"], "note": "retracted by the IGL recheck (#327); citations left for this run"},
        {"old": "247159795_9ed56c01", "new": ["247159795_aaf65bdf (already cited)"], "nodes": [S, P, "vlgn_sc_projecting_gabaergic_neuron (note)"]},
        {"old": "247159795_f4eefc59", "new": ["247159795_aaf65bdf", "247159795_b997a6e5", "247159795_477821bd", "6613291_533d569c", "6613291_e0c63917"], "nodes": [S, P, "lgv_igl_lhb_projecting_gabaergic_neuron (note)"], "note": "SCN re-sourced (few fibers, not dense); OPN and ZI on the pooled node to Swanson 1974 (rat, WEAK)"},
        {"old": "247159795_a2cf4a69", "new": [], "nodes": [S, "vlgne_gabaergic_neuron", "vlgni_gabaergic_neuron", "vlgn_gabaergic_neuron (note)"]},
        {"old": "254404676_a0c5ad08", "new": ["254404676_124c0ce6"], "nodes": [P], "note": "re-keyed by the dLGN recheck (#328), which moved only dLGN-node citations"},
    ],
    "claims_without_verified_source": [
        {"node": S, "claim": "axon targets: pretectal region (MBA:1100), olivary pretectal nucleus (MBA:706), vestibular nuclei (MBA:701), zona incerta (MBA:797), subparaventricular zone (MBA:347), ventrolateral preoptic nucleus (MBA:689), lateral habenula (MBA:186)", "was": ["247159795_9ed56c01", "247159795_f4eefc59"]},
        {"node": S, "claim": "defining marker Gata2", "was": ["247159795_aeeef91c"]},
        {"node": S, "claim": "colocated INTERSPERSED with vlgni_gabaergic_neuron and vlgne_gabaergic_neuron", "was": ["247159795_a2cf4a69"]},
        {"node": P, "claim": "defining marker Gata2 (edges' marker_Gata2 comparisons use it)", "was": ["247159795_aeeef91c"]},
        {"node": P, "claim": "axon targets: vestibular nuclei (MBA:701), subparaventricular zone (MBA:347), ventrolateral preoptic nucleus (MBA:689)", "was": ["247159795_f4eefc59"]},
        {"node": "vlgn_gabaergic_neuron", "claim": "defining marker Gata2", "was": ["247159795_aeeef91c"]},
        {"node": "vlgn_gabaergic_neuron", "claim": "synonym 'LGv GABAergic projection neuron'", "was": ["247159795_fb7a534b"]},
        {"node": "vlgni_gabaergic_neuron", "claim": "Sox14 modifier ENRICHED (marker kept on 247159795_fe42d942, region-level)", "was": ["247159795_a2cf4a69"]},
        {"node": "vlgni_gabaergic_neuron", "claim": "colocated INTERSPERSED with lgv_igl_sox14_gabaergic_neuron", "was": ["247159795_a2cf4a69"]},
        {"node": "vlgne_gabaergic_neuron", "claim": "colocated INTERSPERSED with lgv_igl_sox14_gabaergic_neuron", "was": ["247159795_a2cf4a69"]},
    ],
    "dropped_from_free_text": ["morphology 'sparse local arborization with a main projection extending ventrally' (247159795_61ac7818) on " + S + " and " + P],
    "report_lines_to_regenerate": {
        "reports/thalamus/lgv_igl_gabaergic_neuron_summary.md": {
            "27": "254404676_a0c5ad08 (superseded by 254404676_124c0ce6)",
            "39": "247159795_f4eefc59 (retracted)", "45": "247159795_fb7a534b (retracted)",
            "48": "255502436_f64915a5 (re-keyed to " + next(q["new_key"] for q in d["quotes"] if q["quote_key"] == "255502436_f64915a5") + ")",
            "54": "247159795_0eefb318 (retracted)", "57": "247159795_aeeef91c (retracted; Gata2 rows 17, 55, 86, 100, 106 rest on it)"},
    },
    "not_edited_other_streams": {"254404676_a0c5ad08": ["kb/graphs/thalamus/anterior_thalamic_nucleus_excitatory_neuron.yaml:65,119"]},
}
p.write_text(json.dumps(d, indent=1, ensure_ascii=False))
print("ok")
