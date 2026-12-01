"""Verify KB-cited quotes against Europe PMC full text / abstract."""
import subprocess, json, re, glob, sys, os, time, html, unicodedata, urllib.request, urllib.parse
repo, outdir = sys.argv[1], sys.argv[2]
os.chdir(repo)
keys = {}
for f in sorted(glob.glob("kb/graphs/thalamus/*pvt*.yaml")):
    for k in re.findall(r'quote_key: *"?([0-9]+_[0-9a-f]+)', open(f).read()):
        keys.setdefault(k, set()).add(os.path.basename(f)[:-5])

def get(url):
    for i in range(2):
        r = subprocess.run(["curl", "-sf", "-m", "60", url], capture_output=True)
        if r.returncode == 0 and r.stdout: return r.stdout.decode("utf-8", "replace")
        time.sleep(2)
    return None

def alnum(s):
    s = unicodedata.normalize("NFKD", html.unescape(s)).lower()
    return re.sub(r"[^a-z0-9]", "", s)
def words(s):
    s = unicodedata.normalize("NFKD", html.unescape(s)).lower()
    return re.findall(r"[a-z0-9]+", s)

def fetch(corpus):
    p = json.load(open(f"references/thalamus/papers/{corpus}.json"))
    q = f"EXT_ID:{p['pmid']} AND SRC:MED" if p.get("pmid") else f'DOI:"{p.get("doi")}"'
    js = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode({"query": q, "resultType": "core", "format": "json"}))
    r = (json.loads(js)["resultList"]["result"] or [{}])[0] if js else {}
    pmcid, abstract = r.get("pmcid"), re.sub(r"<[^>]+>", " ", r.get("abstractText", "") or "")
    full = None
    if pmcid and r.get("inEPMC") == "Y":
        x = get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML")
        if x and "<body" in x:
            full = re.sub(r"<[^>]+>", " ", x)
            open(f"{outdir}/{corpus}_{pmcid}.txt", "w").write(full)
    return corpus, dict(pmid=p.get("pmid"), doi=p.get("doi"), title=p.get("title"), pmcid=pmcid, full=full, abstract=abstract,
                        pubtitle=r.get("title"), inEPMC=r.get("inEPMC"), oa=r.get("isOpenAccess"))
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(8) as ex:
    src = dict(ex.map(fetch, sorted({k.split("_")[0] for k in keys})))

rows = []
for k, nodes in sorted(keys.items()):
    corpus = k.split("_")[0]
    qd = json.load(open(f"references/thalamus/quotes/{corpus}.json"))[k]
    t = qd["text"]; s = src[corpus]
    best = None
    for name, body in (("fulltext", s["full"]), ("abstract", s["abstract"])):
        if not body: continue
        exact = alnum(t) in alnum(body)
        w, bw = words(t), " ".join(words(body))
        win = [" ".join(w[i:i+8]) for i in range(max(1, len(w)-7))]
        cov = sum(x in bw for x in win) / len(win)
        cand = (exact, cov, name)
        if best is None or cand[:2] > best[:2]: best = cand
    rows.append(dict(key=k, nodes=sorted(nodes), status=qd.get("status"), pmid=s["pmid"], pmcid=s["pmcid"],
                     have_full=bool(s["full"]), have_abs=bool(s["abstract"]),
                     exact=best[0] if best else None, cov=round(best[1], 2) if best else None, where=best[2] if best else None))
json.dump(dict(rows=rows, papers={c: {k: v for k, v in d.items() if k not in ("full", "abstract")} for c, d in src.items()}),
          open(f"{outdir}/result.json", "w"), indent=1)
for r in rows:
    print(f"{r['key']:22} pmid={r['pmid']} pmc={r['pmcid'] or '-':11} epmc={src[r['key'].split('_')[0]]['inEPMC']} full={int(r['have_full'])} abs={int(r['have_abs'])} exact={r['exact']} cov={r['cov']} via={r['where']}")
