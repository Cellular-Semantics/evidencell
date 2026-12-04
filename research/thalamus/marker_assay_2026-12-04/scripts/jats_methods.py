"""Europe PMC JATS Methods / reagent-table extractor.

For one paper (PMID, DOI, PMCID or Europe PMC preprint id PPR…):

  1. resolve   PMID/DOI -> PMCID and open-access flags via the Europe PMC
               search API (1 request);
  2. fetch     fullTextXML (1 request) when the paper has a PMC copy;
  3. parse     every <p> with its section path, flagging Methods-like
               sections (section_filter.METHODS_RE), plus every table whose
               caption or header names antibodies / probes / key resources /
               reagents / mouse lines, flattened row by row;
  4. scan      each gene's names (reagent_regex) against Methods paragraphs
               and reagent tables, and (separately) against the rest of the
               body, proposing a marker_type per hit.

Everything is cached under {run_dir}/raw/epmc/ (search JSON, XML, parsed
paragraphs), so re-running costs no requests; every live request is logged
to {run_dir}/raw/epmc/requests.jsonl with a label (the yield log counts it).

Access states it reports (yield-log vocabulary): oa_jats (full text parsed),
no_oa (no PMC copy), plus `supp_only` when a Methods paragraph points to
supplementary tables for reagents ("Table S2", "Supplementary Table").

CLI:
    python jats_methods.py RUN_DIR resolve LABEL PMID:32699410
    python jats_methods.py RUN_DIR scan LABEL PMID:32699410 GENES.yaml Pvalb,Sst [--all-body]
    python jats_methods.py RUN_DIR find LABEL PMID:32699410 "regex" [--methods-only]
    python jats_methods.py RUN_DIR verify PMID:32699410 "exact quote text"
    python jats_methods.py RUN_DIR refs LABEL PMID:35687680 23,24
    python jats_methods.py RUN_DIR search LABEL '"intergeniculate leaflet" AND enkephalin' [--all]

`find` prints whole paragraphs, so a quote can be cut from the exact JATS
text; `verify` checks a quote is a (whitespace-normalised) substring of one
paragraph or table row.
"""
from __future__ import annotations

import argparse
import json
import re
import ssl
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reagent_regex import load_genes, scan  # noqa: E402
from section_filter import METHODS_RE  # noqa: E402

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"
TABLE_RE = re.compile(r"antibod|probe|key resources|reagent|primer|mouse lines|mice|strain|"
                      r"oligonucleotide|RNAscope|resource table", re.I)
NON_METHODS_TOP_RE = re.compile(r"result|discussion|introduction|background|conclusion|abstract", re.I)
SUPP_RE = re.compile(r"\b(?:Supplementa(?:ry|l) (?:Table|Material|Information|File)|Table S\d+|"
                     r"Tables? S\d|Appendix|Extended Data Table)", re.I)

try:
    import certifi
    _CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:  # pragma: no cover
    _CTX = ssl.create_default_context()


def _norm(s: str) -> str:
    return " ".join(s.split())


def _safe(pid: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", pid)


class EPMC:
    def __init__(self, run_dir: Path | str):
        self.dir = Path(run_dir) / "raw" / "epmc"
        self.dir.mkdir(parents=True, exist_ok=True)

    def _get(self, url: str, label: str) -> bytes:
        rec = {"ts": datetime.now(timezone.utc).isoformat(), "label": label, "url": url}
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "evidencell"}),
                                        timeout=60, context=_CTX) as r:
                body = r.read()
            rec["ok"], rec["status"] = True, 200
        except urllib.error.HTTPError as e:
            body, rec["ok"], rec["status"] = b"", False, e.code
        except Exception as e:  # noqa: BLE001
            body, rec["ok"], rec["status"] = b"", False, repr(e)
        with open(self.dir / "requests.jsonl", "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        return body

    # -- resolve ----------------------------------------------------------
    def resolve(self, pid: str, label: str) -> dict:
        cache = self.dir / f"{_safe(pid)}.search.json"
        if cache.exists():
            return json.loads(cache.read_text())
        p = pid.strip()
        if p.upper().startswith("PMID:"):
            q = f"EXT_ID:{p[5:]} AND SRC:MED"
        elif p.upper().startswith("PMC"):
            q = f"PMCID:{p.upper()}"
        elif p.upper().startswith("PPR"):
            q = f"EXT_ID:{p.upper()} AND SRC:PPR"
        else:
            doi = re.sub(r"^(?:doi:|https?://(?:dx\.)?doi\.org/)", "", p, flags=re.I)
            q = f'DOI:"{doi}"'
        url = f"{BASE}/search?query={urllib.parse.quote(q)}&format=json&resultType=core&pageSize=5"
        body = self._get(url, label)
        res = (json.loads(body).get("resultList", {}).get("result", []) if body else [])
        r = res[0] if res else {}
        out = {"query": q, "found": bool(r), "pmid": r.get("pmid"), "pmcid": r.get("pmcid"),
               "id": r.get("id"), "source": r.get("source"), "doi": r.get("doi"),
               "title": r.get("title"), "year": r.get("pubYear"),
               "isOpenAccess": r.get("isOpenAccess"), "inEPMC": r.get("inEPMC"),
               "hasPDF": r.get("hasPDF"), "fullTextIdList": r.get("fullTextIdList"),
               "abstract": r.get("abstractText")}
        cache.write_text(json.dumps(out, indent=1))
        return out

    def search(self, query: str, label: str, oa_only: bool = True, n: int = 15) -> list[dict]:
        """Europe PMC search (1 request); OA_ONLY restricts to papers with JATS."""
        q = f"({query}) AND OPEN_ACCESS:y" if oa_only else query
        url = f"{BASE}/search?query={urllib.parse.quote(q)}&format=json&resultType=lite&pageSize={n}"
        body = self._get(url, label)
        res = json.loads(body).get("resultList", {}).get("result", []) if body else []
        (self.dir / f"search_{_safe(label)}.json").write_text(json.dumps(res, indent=1))
        return [{k: r.get(k) for k in ("pmid", "pmcid", "pubYear", "title", "isOpenAccess")} for r in res]

    # -- fetch + parse ------------------------------------------------------
    def fulltext(self, pid: str, label: str) -> dict | None:
        """Parsed paragraphs + tables, or None when there is no PMC copy."""
        parsed = self.dir / f"{_safe(pid)}.parsed.json"
        if parsed.exists():
            return json.loads(parsed.read_text())
        meta = self.resolve(pid, label)
        ftid = meta.get("pmcid") or (meta.get("id") if (meta.get("source") == "PPR"
                                                        and meta.get("inEPMC") == "Y") else None)
        if not ftid or meta.get("inEPMC") != "Y":
            return None
        xml = self.dir / f"{_safe(pid)}.xml"
        if not xml.exists():
            body = self._get(f"{BASE}/{ftid}/fullTextXML", label)
            if not body:
                return None
            xml.write_bytes(body)
        out = parse_jats(xml.read_bytes())
        out["fulltext_id"] = ftid
        parsed.write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return out


def _text(el) -> str:
    return _norm("".join(el.itertext()))


def parse_jats(xml: bytes) -> dict:
    root = ET.fromstring(xml)
    paras: list[dict] = []
    tables: list[dict] = []

    def walk(el, path: list[str], methods: bool, blocked: bool = False):
        for ch in el:
            tag = ch.tag.split("}")[-1]
            if tag == "sec":
                t = ch.find("title")
                title = _text(t) if t is not None else ""
                st = (ch.get("sec-type") or "")
                # A Results / Discussion / Introduction subtree is never Methods,
                # whatever its subsection headings say ("... immunoreactive ...").
                b = blocked or (not [p for p in path if p not in ("back",)]
                                and bool(NON_METHODS_TOP_RE.search(title + " " + st)))
                m = not b and (methods or bool(METHODS_RE.search(title)) or "method" in st.lower())
                walk(ch, path + [title], m, b)
                continue
            elif tag == "p":
                paras.append({"path": " > ".join(p for p in path if p), "methods_like": methods,
                              "text": _text(ch)})
            elif tag == "table-wrap":
                cap = ch.find("caption")
                lab = ch.find("label")
                caption = _norm(((_text(lab) + " ") if lab is not None else "") + (_text(cap) if cap is not None else ""))
                rows = [" | ".join(_text(c) for c in tr) for tr in ch.iter() if tr.tag.split("}")[-1] == "tr"]
                head = " ".join(rows[:2])
                tables.append({"path": " > ".join(p for p in path if p), "caption": caption,
                               "reagent_table": bool(TABLE_RE.search(caption) or TABLE_RE.search(head)),
                               "rows": rows})
            elif tag in ("body", "back", "boxed-text", "list", "list-item", "fig", "app", "app-group"):
                if tag == "fig":
                    cap = ch.find("caption")
                    if cap is not None:
                        paras.append({"path": " > ".join(p for p in path if p) + " > [figure caption]",
                                      "methods_like": False, "text": _text(cap)})
                    continue
                walk(ch, path + ([tag] if tag in ("back", "app") else []), methods, blocked)
            else:
                walk(ch, path, methods, blocked)

    body = root.find(".//body")
    if body is not None:
        walk(body, [], False)
    back = root.find(".//back")
    if back is not None:
        walk(back, ["back"], False)
    abstract = root.find(".//abstract")
    refs = []
    for ref in root.iter():
        if ref.tag.split("}")[-1] != "ref":
            continue
        ids = {}
        for pid in ref.iter():
            if pid.tag.split("}")[-1] == "pub-id" and pid.get("pub-id-type"):
                ids[pid.get("pub-id-type")] = _norm(pid.text or "")
        lab = ref.find("label")
        refs.append({"id": ref.get("id"), "label": _text(lab) if lab is not None else "",
                     "text": _text(ref)[:400], **ids})
    return {"abstract": _text(abstract) if abstract is not None else "",
            "paragraphs": paras, "tables": tables, "refs": refs}


def scan_paper(ft: dict, genes: dict[str, list[str]], symbols: list[str], all_body: bool = False) -> dict:
    out: dict = {"methods": [], "tables": [], "body": [], "supp_pointers": []}
    for p in ft["paragraphs"]:
        if p["methods_like"] and SUPP_RE.search(p["text"]):
            out["supp_pointers"].append({"path": p["path"], "match": SUPP_RE.search(p["text"]).group(0)})
        for g in symbols:
            hits = scan(p["text"], g, genes.get(g, []))
            if not hits:
                continue
            bucket = "methods" if p["methods_like"] else "body"
            if bucket == "body" and not all_body:
                continue
            for h in hits:
                out[bucket].append({"gene": g, "marker_type": h.marker_type, "cue": h.cue,
                                    "path": p["path"], "context": h.context})
    for t in ft["tables"]:
        for r in t["rows"]:
            for g in symbols:
                hits = scan(r, g, genes.get(g, []), window=400)
                for h in hits:
                    out["tables"].append({"gene": g, "marker_type": h.marker_type, "cue": h.cue,
                                          "caption": t["caption"][:120], "reagent_table": t["reagent_table"],
                                          "row": r[:400]})
    return out


def access_state(meta: dict, ft: dict | None, scanned: dict | None) -> str:
    if not meta.get("found"):
        return "not_indexed"
    if ft is None:
        return "no_oa"
    st = "oa_jats"
    if scanned and scanned["supp_pointers"] and not (scanned["methods"] or scanned["tables"]):
        st += "+supp_only"
    return st


def verify(ft: dict, quote: str) -> str | None:
    """Return the paragraph path containing the quote, else None."""
    q = _norm(quote)
    for p in ft["paragraphs"]:
        if q in p["text"]:
            return p["path"] or "(body)"
    for t in ft["tables"]:
        for r in t["rows"]:
            if q in r:
                return f"table: {t['caption'][:60]}"
    if q in ft.get("abstract", ""):
        return "Abstract"
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve"); r.add_argument("label"); r.add_argument("pid")
    s = sub.add_parser("scan"); s.add_argument("label"); s.add_argument("pid"); s.add_argument("genes_yaml")
    s.add_argument("symbols"); s.add_argument("--all-body", action="store_true")
    f = sub.add_parser("find"); f.add_argument("label"); f.add_argument("pid"); f.add_argument("regex")
    f.add_argument("--methods-only", action="store_true")
    v = sub.add_parser("verify"); v.add_argument("pid"); v.add_argument("quote")
    se = sub.add_parser("search"); se.add_argument("label"); se.add_argument("query")
    se.add_argument("--all", action="store_true", help="include non-OA papers")
    rf = sub.add_parser("refs"); rf.add_argument("label"); rf.add_argument("pid")
    rf.add_argument("labels", help="comma-separated reference labels or ids, e.g. 4,23,24; empty = all")
    a = ap.parse_args(argv)
    e = EPMC(a.run_dir)
    if a.cmd == "resolve":
        m = e.resolve(a.pid, a.label)
        m = {k: v for k, v in m.items() if k != "abstract"}
        print(json.dumps(m, indent=1))
    elif a.cmd == "scan":
        meta = e.resolve(a.pid, a.label)
        ft = e.fulltext(a.pid, a.label)
        sc = scan_paper(ft, load_genes(a.genes_yaml), a.symbols.split(","), a.all_body) if ft else None
        print(json.dumps({"pid": a.pid, "title": meta.get("title"), "pmcid": meta.get("pmcid"),
                          "access_state": access_state(meta, ft, sc), "hits": sc}, indent=1, ensure_ascii=False))
    elif a.cmd == "find":
        e.resolve(a.pid, a.label)
        ft = e.fulltext(a.pid, a.label)
        if not ft:
            print("no full text"); return
        rx = re.compile(a.regex, re.I)
        for p in ft["paragraphs"]:
            if a.methods_only and not p["methods_like"]:
                continue
            if rx.search(p["text"]):
                print(f"=== [{'M' if p['methods_like'] else ' '}] {p['path']}\n{p['text']}\n")
        for t in ft["tables"]:
            for row in t["rows"]:
                if rx.search(row):
                    print(f"=== [T] {t['caption'][:80]}\n{row}\n")
    elif a.cmd == "search":
        for r in e.search(a.query, a.label, oa_only=not a.all):
            print(r["pmid"], r["pmcid"], r["pubYear"], r["isOpenAccess"], (r["title"] or "")[:110])
    elif a.cmd == "refs":
        e.resolve(a.pid, a.label)
        ft = e.fulltext(a.pid, a.label)
        if not ft:
            print("no full text"); return
        want = {x for x in a.labels.split(",") if x}
        for r in ft.get("refs", []):
            if not want or r["label"].strip(".[]") in want or r["id"] in want or (not r["label"] and re.sub(r"\D", "", r["id"] or "") in want):
                print(json.dumps(r, ensure_ascii=False))
    elif a.cmd == "verify":
        ft = e.fulltext(a.pid, "verify")
        print(verify(ft, a.quote) if ft else "no full text")


if __name__ == "__main__":
    main()
