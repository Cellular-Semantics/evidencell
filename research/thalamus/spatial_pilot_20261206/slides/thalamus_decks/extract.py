import yaml, json, re, glob, sqlite3, collections
from pathlib import Path
DB = "/Users/do12/Documents/GitHub/evidencell_wt/spatial-pilot-thalamus/kb/taxonomy/CCN20230722/CCN20230722.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
lab = dict(con.execute("select node_id, label from nodes"))
def group(i):
    if i.startswith(("anterior_","anterodorsal","anteromedial","anteroventral")): return "ATN"
    if i.startswith("trn_"): return "TRN"
    if i.startswith("dlgn_"): return "dLGN"
    if i.startswith(("lgv_","vlgn","igl_")): return "LGv/IGL"
    if i.startswith(("apvt","ppvt","pvt")): return "PVT"
    if i.startswith(("po_","caudal_pom","rostral_pom")): return "PO"
    return "Other"
nodes, edges = {}, []
for f in sorted(glob.glob("kb/kb/graphs/thalamus/*.yaml")):
    d = yaml.safe_load(open(f))
    own = Path(f).stem
    for n in d.get("nodes", []):
        if n.get("definition_basis") == "ATLAS_TRANSCRIPTOMIC": continue
        if n["id"] in nodes and n["id"] != own: continue
        cm = n.get("cl_mapping") or {}
        nodes[n["id"]] = {"id": n["id"], "name": n.get("name"), "group": group(n["id"]),
            "markers": [m.get("symbol") or m.get("name_in_source") for m in n.get("defining_markers") or []],
            "neg_markers": [m.get("symbol") or m.get("name_in_source") for m in n.get("negative_markers") or []],
            "nt": (n.get("nt_type") or {}).get("name_in_source"),
            "locations": [l.get("label") for l in n.get("anatomical_location") or [] if l.get("compartment") in (None, "SOMA")],
            "at_sources": [s.get("source_label") for s in n.get("at_source_sets") or []],
            "cl": (cm.get("cl_term") or {}).get("label"), "cl_id": (cm.get("cl_term") or {}).get("id"), "cl_type": cm.get("mapping_type")}
    for e in d.get("edges", []):
        tier = (re.match(r"\[tier:(\w+)\]", e.get("rationale") or "") or [None, None])[1]
        pcs = e.get("property_comparisons") or []
        al = collections.Counter()
        pcd = []
        for pc in pcs:
            p = pc.get("property", ""); a = pc.get("alignment")
            kind = "marker" if p.startswith(("marker_", "negative_marker_")) else p
            al[(kind, a)] += 1
            pcd.append({"property": p, "a": pc.get("node_a_value"), "b": pc.get("node_b_value"), "alignment": a, "notes": pc.get("notes")})
        at = [ev for ev in e.get("evidence") or [] if ev.get("evidence_type") == "ANNOTATION_TRANSFER"]
        atm = None
        for ev in at:
            for m in ev.get("metrics_by_level") or []:
                if m.get("best_target_accession") == e["taxonomy_type"]:
                    atm = {"f1": m.get("f1_score"), "coverage": m.get("coverage"), "purity": m.get("purity"), "src": ev.get("source_cluster_label"), "supports": ev.get("supports"), "run": ev.get("run_ref")}
        edges.append({"node": e["lit_type"], "target": e["taxonomy_type"], "target_label": lab.get(e["taxonomy_type"], e["taxonomy_type"]),
            "rel": e.get("relationship"), "conf": e.get("confidence"), "score": e.get("confidence_score"), "tier": tier,
            "evidence_types": sorted({ev.get("evidence_type") for ev in e.get("evidence") or []}),
            "at": atm, "at_any": [{"src": ev.get("source_cluster_label"), "supports": ev.get("supports")} for ev in at],
            "align": {f"{k}|{a}": v for (k, a), v in al.items()}, "pcs": pcd,
            "caveats": [c.get("description") for c in e.get("caveats") or []],
            "questions": e.get("unresolved_questions") or [], "report": e.get("report_path"),
            "rationale": e.get("rationale")})
json.dump({"nodes": nodes, "edges": edges}, open("data.json", "w"), indent=1, default=str)
print(len(nodes), "nodes", len(edges), "edges")
c = collections.Counter((e["conf"], e["tier"]) for e in edges); print(c)
for g in ["ATN","TRN","dLGN","LGv/IGL","PVT","PO","Other"]:
    ns = [n for n in nodes.values() if n["group"] == g]
    print("\n##", g)
    for n in ns:
        es = [e for e in edges if e["node"] == n["id"] and e["tier"] != "CUT" and e["conf"] not in ("REFUTED",)]
        best = sorted(es, key=lambda e: -(e["score"] or 0))[:3]
        print(f"  {n['id']:48} m={len(n['markers'])} at={n['at_sources']} cl={n['cl_type']} edges={len([e for e in edges if e['node']==n['id']])}",
              [(e["target_label"], e["rel"], e["conf"], e["tier"], e["score"], (e["at"] or {}).get("f1")) for e in best])
