"""Spatial pilot, step 1: location-first candidates for nucleus-defined thalamus nodes.

    uv run python research/thalamus/spatial_pilot_20261206/step1_candidates.py

For each node in SCOPE: its soma location, resolved to an MBA structure through
MBAO (an UBERON term via MBAO's logical definitions; a finer MBA term walked up
to the structure level report 5 uses). The discrete clusters whose main
structure is that nucleus are the location-first candidates, with report 5's
verdict in each brain (inputs/r5_shift.json, provenance in inputs/PROVENANCE.md)
and the cluster's NT and parents from the taxonomy DB. Joined with the node's
current mapping edges: which candidates already have an edge (to the cluster or
a parent), and which current edge targets have no nucleus-specific cluster.

Gate per candidate: pass when aligned or registration_corrected in at least one
brain and not across_boundary in the other; pending when only offset_unresolved
or corrected_unverified; fail otherwise. Writes step1_candidates.tsv and
step1_summary.md beside this script. Reads only; writes nothing under kb/.
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

import yaml

from evidencell.taxonomy_db import TaxonomyDB

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DB = ROOT / "kb/taxonomy/CCN20230722/CCN20230722.db"
MBAO = ROOT / "conf/mba/mbao-full.json"
GRAPHS = ROOT / "kb/graphs/thalamus"
BRAINS = ("yao2023-wmb-merfish", "zhuang-abca-1")
PASS = {"aligned", "registration_corrected"}
PENDING = {"offset_unresolved", "corrected_unverified"}

#: Nucleus-defined nodes: the nucleus is part of the definition (see the pilot plan).
SCOPE = [
    "anterodorsal_thalamic_nucleus_excitatory_neuron", "anteroventral_thalamic_nucleus_excitatory_neuron",
    "anteromedial_thalamic_nucleus_excitatory_neuron",
    "trn_gabaergic_neuron", "trn_spp1_core_neuron", "trn_ecel1_shell_neuron",
    "dlgn_relay_neuron", "dlgn_core_relay_neuron", "dlgn_shell_relay_neuron", "dlgn_gabaergic_interneuron",
    "apvt_glutamatergic_neuron", "ppvt_glutamatergic_neuron", "pvt_glutamatergic_neuron",
    "pvt1_gao2023_neuron", "pvt2_gao2023_neuron", "pvt3_gao2023_neuron", "pvt4_gao2023_neuron",
]


def curie(iri: str) -> str:
    tail = iri.rsplit("/", 1)[-1]
    return tail.replace("MBA_", "MBA:").replace("UBERON_", "UBERON:")


def load_mbao():
    g = json.loads(MBAO.read_text())["graphs"][0]
    acr, parent, from_uberon = {}, {}, defaultdict(list)
    for n in g["nodes"]:
        c = curie(n["id"])
        for bp in (n.get("meta") or {}).get("basicPropertyValues", []):
            if bp["pred"].endswith("IAO_0000028"):
                acr[c] = bp["val"]
    for e in g["edges"]:
        if e["pred"] in ("is_a", "http://purl.obolibrary.org/obo/BFO_0000050"):
            s, o = curie(e["sub"]), curie(e["obj"])
            if s.startswith("MBA:") and o.startswith("MBA:"):
                parent.setdefault(s, o)
    for a in g["logicalDefinitionAxioms"]:
        for u in a.get("genusIds", []):
            from_uberon[curie(u)].append(curie(a["definedClassId"]))
    return acr, parent, from_uberon


def nucleus_of(node: dict, acr, parent, from_uberon, structures: set[str]) -> tuple[str | None, list[str]]:
    """The node's soma nucleus as an r5 structure acronym, and how it was reached."""
    trail, hits = [], []
    for loc in node.get("anatomical_location") or []:
        if loc.get("compartment") not in (None, "SOMA"):
            continue
        ids = [loc["id"]]
        if loc["id"].startswith("UBERON:"):
            ids = from_uberon.get(loc["id"], [])
            trail.append(f"{loc['id']} -> {','.join(ids) or 'no MBAO definition'}")
        for m in ids:
            cur = m
            for _ in range(6):
                if acr.get(cur) in structures:
                    hits.append(acr[cur])
                    if cur != m:
                        trail.append(f"{m} ({acr.get(m)}) up to {cur} ({acr[cur]})")
                    break
                cur = parent.get(cur)
                if cur is None:
                    break
    hits = list(dict.fromkeys(hits))
    return (hits[0] if len(hits) == 1 else None), trail + ([f"several: {hits}"] if len(hits) > 1 else [])


def main() -> int:
    r5 = json.loads((HERE / "inputs/r5_shift.json").read_text())
    rows = defaultdict(dict)  # type -> brain -> row
    for r in r5["rows"]:
        rows[r["type"]][r["dataset"]] = r
    structures = {r["main_structure"] for r in r5["rows"]}
    acr, parent, from_uberon = load_mbao()
    db = TaxonomyDB(DB)
    nodes, edges = {}, defaultdict(list)
    for f in sorted(GRAPHS.glob("*.yaml")):
        d = yaml.safe_load(f.read_text())
        for n in d.get("nodes", []):
            if n.get("definition_basis") != "ATLAS_TRANSCRIPTOMIC":
                nodes.setdefault(n["id"], n)
        for e in d.get("edges", []):
            edges[e["lit_type"]].append(e)
    out, summary = [], []
    for nid in SCOPE:
        node = nodes[nid]
        nt_node = ((node.get("nt_type") or {}).get("name_in_source") or "").lower()
        nuc, trail = nucleus_of(node, acr, parent, from_uberon, structures)
        targets = {e["taxonomy_type"]: e for e in edges[nid]}
        cands = sorted(t for t, b in rows.items()
                       if any(r["main_structure"] == nuc and r["kind"] == "discrete" for r in b.values()))
        seen_targets = set()
        for t in cands:
            info = db.get_node_by_accession(t) or {}
            parents = [p["cell_set_accession"] for p in db.get_parent_hierarchy(t)]
            v = {b: rows[t].get(b) for b in BRAINS}
            verdicts = {b: (r["verdict"] if r and r["main_structure"] == nuc else ("other_nucleus" if r else "absent"))
                        for b, r in v.items()}
            vs = set(verdicts.values())
            gate = ("pass" if vs & PASS and "across_boundary" not in vs else
                    "pending" if vs & (PASS | PENDING) else "fail")
            linked = [a for a in [t, *parents] if a in targets]
            seen_targets.update(linked)
            e = targets.get(linked[0]) if linked else None
            nt = info.get("nt_type") or ""
            out.append({
                "node": nid, "nucleus": nuc, "cluster": t, "label": info.get("label"), "nt": nt,
                "nt_match": ("glut" in nt.lower() and "glutamat" in nt_node) or ("gaba" in nt.lower() and "gaba" in nt_node),
                "supertype": parents[0] if parents else "", "gate": gate,
                **{f"{b.split('-')[0][:6]}_verdict": verdicts[b] for b in BRAINS},
                **{f"{b.split('-')[0][:6]}_purity0": (v[b] or {}).get("purity0") for b in BRAINS},
                "edge_target": linked[0] if linked else "", "edge_confidence": e.get("confidence") if e else "",
            })
        missing = [(a, e.get("confidence")) for a, e in targets.items() if a not in seen_targets]
        n_pass = sum(1 for r in out if r["node"] == nid and r["gate"] == "pass")
        summary.append((nid, nuc, trail, len(cands), n_pass, missing))
    with (HERE / "step1_candidates.tsv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]), delimiter="\t")
        w.writeheader()
        w.writerows(out)
    lines = ["# Step 1: location-first candidates", "",
             "Generated by `step1_candidates.py` from `inputs/r5_shift.json`; see that script's docstring.", "",
             "| node | nucleus | candidates | pass gate | current edge targets without a nucleus-specific cluster |",
             "|---|---|---|---|---|"]
    for nid, nuc, trail, nc, npass, missing in summary:
        miss = ", ".join(f"{a} ({c})" for a, c in missing) or "-"
        lines.append(f"| {nid} | {nuc or 'unresolved: ' + '; '.join(trail)} | {nc} | {npass} | {miss} |")
    (HERE / "step1_summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
