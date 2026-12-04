"""Europe PMC helpers: PMID -> PMCID, fullTextXML fetch, sentence search. Logs requests to raw/epmc/requests.jsonl."""
import json, re, subprocess, sys, time
from pathlib import Path
RUN = Path(__file__).resolve().parents[1]
LOG = RUN / "raw" / "epmc" / "requests.jsonl"
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"

def _get(url, purpose):
    r = subprocess.run(["curl", "-sS", "--max-time", "120", "-w", "\n%{http_code}", url], capture_output=True, text=True)
    body, _, code = r.stdout.rpartition("\n")
    LOG.open("a").write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "url": url, "code": code, "purpose": purpose}) + "\n")
    return code, body

def search(query, purpose=""):
    import urllib.parse
    code, body = _get(f"{BASE}/search?query={urllib.parse.quote(query)}&format=json&resultType=core&pageSize=25", purpose)
    return json.loads(body) if code == "200" else None

def pmcid(pmid, purpose=""):
    d = search(f"EXT_ID:{pmid} AND SRC:MED", purpose or f"pmcid {pmid}")
    r = (d or {}).get("resultList", {}).get("result", [])
    return (r[0].get("pmcid"), r[0]) if r else (None, None)

def fulltext(pmc, purpose=""):
    out = RUN / "raw" / "epmc" / f"{pmc}.xml"
    if out.exists():
        return out.read_text()
    code, body = _get(f"{BASE}/{pmc}/fullTextXML", purpose or f"fulltext {pmc}")
    if code == "200" and body.strip().startswith("<"):
        out.write_text(body); return body
    return None

def paragraphs(xml):
    """(section title path, paragraph text) for body + back paragraphs and table cells."""
    import xml.etree.ElementTree as ET
    root = ET.fromstring(xml)
    res = []
    def walk(el, path):
        for ch in el:
            tag = ch.tag
            if tag == "sec":
                t = ch.find("title")
                walk(ch, path + [("".join(t.itertext()).strip() if t is not None else "")])
            elif tag in ("p", "td", "th", "caption"):
                res.append((" > ".join(path), " ".join("".join(ch.itertext()).split())))
                if tag != "td": walk(ch, path)
            else:
                walk(ch, path)
    for part in ("front/article-meta/abstract", "body", "back"):
        el = root.find(part) if "/" not in part else root.find(part)
        if el is not None: walk(el, [part.split("/")[-1]])
    return res

def grep(xml, pattern, flags=re.I):
    rx = re.compile(pattern, flags)
    return [(s, p) for s, p in paragraphs(xml) if rx.search(p)]
