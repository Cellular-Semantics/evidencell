import json, re
from pathlib import Path
RUN = Path(__file__).resolve().parent.parent
ids = json.load(open("research/thalamus/20261114_thalamus_trn_report_ingest/pdf_corpus_ids.json"))
raw = json.load(open(RUN/"raw_merged.json"))
BAD = re.compile(r"peer review|reviewer|references", re.I)
by = {}
for s in raw:
    if s["kind"] == "title" or BAD.search(s["section"] or ""): continue
    if not s["text"].strip(): continue
    by.setdefault(s["corpus_id"], {})
    # dedupe by text
    by[s["corpus_id"]][s["text"]] = max(s, by[s["corpus_id"]].get(s["text"], s), key=lambda x: x["score"] or 0)
MK = ["Pvalb","parvalbumin","Gad1","Gad2","GAD","Sst","somatostatin","Spp1","Ecel1","Cav3.3","GABA","burst","reticular","TRN","nRT","RTN"]
STRONG = ["Pvalb","parvalbumin","Gad1","Gad2","Sst","somatostatin","Spp1","Ecel1","Cav3.3","burst"]
def sents(t): return [x.strip() for x in re.split(r"(?<=[.!?])\s+", t) if len(x.strip())>30]
def score(x): return sum(x.count(m) for m in MK)
out=[]; gaps=[]
for cid in ids:
    ss = sorted(by.get(cid, {}).values(), key=lambda x:(-(x["score"] or 0), x["section"]=="abstract"))
    if not ss: gaps.append(cid); continue
    ss = ss[:3]
    p = ss[0]
    # primary snippet entry
    for k, s in enumerate(ss):
        t = s["text"]
        ses = sorted(sents(t), key=lambda x:-score(x))[:2]
        ses = [x for x in ses if score(x)>0] or sents(t)[:1]
        assert all(q in t for q in ses)
        has_lgn = bool(re.search(r"reticular|TRN|nRT|RTN|\\bRt\\b", t))
        has_int = bool(re.search(r"GABA|Gad|GAD|inhibit|parvalbumin|Pvalb", t))
        strong = [m for m in STRONG if m in t]
        if has_lgn and has_int and (strong or "GABA" in t): rel="HIGH"
        elif has_int or has_lgn or "thalam" in t.lower(): rel="MODERATE"
        else: rel="LOW"
        found = [m for m in MK if m in t][:5]
        reason = f"Snippet mentions {', '.join(found) if found else 'thalamic context only'}" + (" with TRN anatomy and GABAergic/inhibitory content." if rel=="HIGH" else ".")
        syn=[]
        for m in re.finditer(r"(?:also (?:known|called) as|referred to as|hereafter,? ?(?:termed|called)?|termed)\s+[\"“]?([A-Za-z0-9\- ]{2,40})", t):
            q = next((x for x in sents(t) if m.group(0) in x), None)
            if q and has_lgn: syn.append({"term":m.group(1).strip(),"source_corpus_id":cid,"quote":q,"section":s["section"] or "unknown"})
        out.append({"source_corpus_id":cid,"source_title":s["title"],"source_method":"EMBEDDED_SNIPPET_SEARCH",
          "snippet_kind":s["kind"],"section":s["section"] or "unknown","snippet_score":s["score"],
          "node_relevance":rel,"node_relevance_reason":reason,
          "summary":" ".join(ses)[:500],"quotes":ses,"depth":0,"synonyms_found":syn})
order={"HIGH":0,"MODERATE":1,"LOW":2}
out.sort(key=lambda e:order[e["node_relevance"]])
json.dump(out, open(RUN/"all_summaries.json","w"), indent=1, ensure_ascii=False)
json.dump(gaps, open(RUN/"gap_papers.json","w"))
cat=[]
for cid in ids:
    r=json.load(open(f"references/thalamus/papers/{cid}.json"))
    cat.append({"title":r.get("title"),"year":r.get("year"),"authors":[{"name":a} for a in r.get("authors",[])],
      "externalIds":{"CorpusId":cid,"PubMed":r.get("pmid"),"DOI":r.get("doi")}})
json.dump(cat, open(RUN/"paper_catalogue.json","w"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(out), Counter(e["node_relevance"] for e in out), "gaps", gaps, "syn", sum(len(e["synonyms_found"]) for e in out), "papers", len({e["source_corpus_id"] for e in out}))
