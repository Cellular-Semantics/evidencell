import json, csv, re, collections
d = json.load(open("data.json")); N, E = d["nodes"], d["edges"]
P = "kb/research/thalamus/spatial_pilot_20261206/"
step1 = list(csv.DictReader(open(P+"step1_candidates.tsv"), delimiter="\t"))
step5 = list(csv.DictReader(open(P+"step5_at.tsv"), delimiter="\t"))
trn = list(csv.DictReader(open(P+"step2_trn.tsv"), delimiter="\t"))
pvt = list(csv.DictReader(open(P+"step2_pvt.tsv"), delimiter="\t"))
ORDER = ["ATN","TRN","dLGN","LGv/IGL","PVT","PO","Other"]
REL = {"skos:closeMatch":"close","skos:broadMatch":"broad","skos:narrowMatch":"narrow","skos:exactMatch":"exact","evidencell:UncertainRelationship":"uncertain"}
CONF = {"HIGH":4,"MODERATE":3,"LOW":2,"UNCERTAIN":1,"REFUTED":0,None:-1}
def best_edges(nid):
    es = [e for e in E if e["node"]==nid and e["target"].startswith("CS20230722") and e["tier"]!="CUT" and e["conf"] not in ("REFUTED",)]
    return sorted(es, key=lambda e:(-(CONF[e["conf"]]), -(e["score"] or 0)))
def summ(e):
    m = [p for p in e["pcs"] if p["property"].startswith(("marker_","negative_marker_"))]
    mc = sum(p["alignment"]=="CONSISTENT" for p in m)
    loc = next((p for p in e["pcs"] if p["property"]=="location"), None)
    rf = None
    if loc and loc.get("notes"):
        mm = re.search(r"region_fraction_100um: ([0-9.]+)", loc["notes"]); rf = float(mm.group(1)) if mm else None
    nt = next((p["alignment"] for p in e["pcs"] if p["property"]=="nt_type"), None)
    g = next((r["gate"] for r in step1 if r["node"]==e["node"] and r["cluster"]==e["target"]), None)
    return {"target": e["target"], "label": e["target_label"], "rel": REL.get(e["rel"], e["rel"]), "conf": e["conf"], "tier": e["tier"],
            "markers": f"{mc}/{len(m)}" if m else "none", "marker_detail": [(p["property"], p["b"], p["alignment"]) for p in m],
            "nt": nt, "loc": loc["alignment"] if loc else None, "rf100": rf,
            "at_f1": round(e["at"]["f1"],2) if e["at"] and e["at"]["f1"] is not None else None,
            "at_cov": round(e["at"]["coverage"],2) if e["at"] and e["at"]["coverage"] is not None else None,
            "at_pur": round(e["at"]["purity"],2) if e["at"] and e["at"]["purity"] is not None else None,
            "gate": g, "caveats": e["caveats"], "questions": e["questions"]}
out = {"groups": {}, "counts": {}}
for g in ORDER:
    ns = [n for n in N.values() if n["group"]==g]
    rows = []
    for n in ns:
        be = best_edges(n["id"])
        lit = [e for e in E if e["node"]==n["id"] and not e["target"].startswith("CS20230722")]
        rows.append({"id": n["id"], "name": n["name"], "markers": n["markers"], "neg": n["neg_markers"], "nt": n["nt"],
                     "at_sources": n["at_sources"], "cl": n["cl"], "cl_type": n["cl_type"],
                     "best": [summ(e) for e in be], "lit_parent": [(e["target"], REL.get(e["rel"])) for e in lit],
                     "n_edges": len([e for e in E if e["node"]==n["id"]])})
    out["groups"][g] = rows
allrows = [r for g in ORDER for r in out["groups"][g]]
out["counts"] = {"nodes": len(allrows), "mapped_atlas": sum(1 for r in allrows if r["best"]),
                 "mapped_moderate": sum(1 for r in allrows if r["best"] and r["best"][0]["conf"]=="MODERATE"),
                 "unscored": sum(1 for r in allrows if r["best"] and r["best"][0]["conf"] is None),
                 "lit_only": sum(1 for r in allrows if not r["best"] and r["lit_parent"]),
                 "unmapped": sum(1 for r in allrows if not r["best"] and not r["lit_parent"]),
                 "with_at": sum(1 for r in allrows if r["at_sources"]),
                 "edges": len(E), "edges_by_conf": dict(collections.Counter(str(e["conf"]) for e in E))}
out["step5"] = step5; out["trn"] = trn; out["pvt"] = pvt; out["step1"] = step1
json.dump(out, open("deck_data.json","w"), indent=1)
print(json.dumps(out["counts"], indent=1))
for g in ORDER:
    for r in out["groups"][g]:
        b = r["best"][0] if r["best"] else None
        print(g, r["id"], "|", (b["label"], b["rel"], b["conf"], b["markers"], b["nt"], b["loc"], b["rf100"], b["at_f1"], b["gate"]) if b else ("lit:", r["lit_parent"]))
