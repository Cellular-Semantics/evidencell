#!/usr/bin/env python
"""Europe PMC access for the vLGN follow-up (#338 / #340).

fetch PMID [PMID ...]  -> raw/epmc_{pmid}_core.json and, when a PMCID exists,
                          raw/epmc_{pmid}_jats.xml. Every request is logged to
                          ../epmc_calls.jsonl (not Asta calls).
grep PMID REGEX        -> paragraphs (with the enclosing section titles and
                          table/figure captions) whose text matches REGEX.

Library: paras(pmid) -> [(section_path, text)] for body paragraphs, table
cells/captions, figure captions and the abstract.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import ssl
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    import certifi
    _CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    _CTX = ssl.create_default_context()
RUN_DIR = Path(__file__).resolve().parent.parent
RAW = RUN_DIR / "raw"
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"


def _get(url: str) -> bytes | None:
    err = None
    for _ in (1, 2):
        try:
            with urllib.request.urlopen(url, timeout=60, context=_CTX) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
    print("ERR", url, err)
    return None


def _log(url: str, out: Path | None, purpose: str) -> None:
    with (RUN_DIR / "epmc_calls.jsonl").open("a") as f:
        f.write(json.dumps({"ts": dt.datetime.now(dt.timezone.utc).isoformat(), "url": url,
                            "purpose": purpose,
                            "raw": str(out.relative_to(RUN_DIR)) if out else None}) + "\n")


def fetch(pmid: str, purpose: str = "") -> dict:
    RAW.mkdir(exist_ok=True)
    q = urllib.parse.quote(f"EXT_ID:{pmid} AND SRC:MED")
    url = f"{BASE}/search?query={q}&resultType=core&format=json"
    b = _get(url)
    out = RAW / f"epmc_{pmid}_core.json" if b else None
    if b:
        out.write_bytes(b)
    _log(url, out, purpose)
    res = ((json.loads(b).get("resultList") or {}).get("result") or []) if b else []
    r = res[0] if res else {}
    info = {"pmid": pmid, "pmcid": r.get("pmcid"), "title": r.get("title"),
            "isOpenAccess": r.get("isOpenAccess"), "abstract": bool(r.get("abstractText")),
            "jats_bytes": None}
    if r.get("pmcid"):
        url = f"{BASE}/{r['pmcid']}/fullTextXML"
        b = _get(url)
        out = RAW / f"epmc_{pmid}_jats.xml" if b else None
        if b:
            out.write_bytes(b)
        _log(url, out, purpose)
        info["jats_bytes"] = len(b) if b else None
    print(json.dumps(info))
    return info


def _txt(el) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def paras(pmid: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    jx = RAW / f"epmc_{pmid}_jats.xml"
    if jx.exists() and jx.stat().st_size > 1000:
        root = ET.fromstring(jx.read_bytes())

        def walk(el, path):
            tag = el.tag
            if tag == "sec":
                t = el.find("title")
                path = path + [_txt(t) if t is not None else "?"]
            if tag in ("p", "caption", "td", "th"):
                t = _txt(el)
                if t:
                    out.append((" > ".join(path) or tag, t))
                return
            for c in el:
                walk(c, path)

        for part, lab in (("front", "Abstract"), ("body", ""), ("back", "Back")):
            for p in root.iter(part):
                walk(p, [lab] if lab else [])
    core = RAW / f"epmc_{pmid}_core.json"
    if core.exists():
        res = (json.loads(core.read_text()).get("resultList") or {}).get("result") or []
        ab = res[0].get("abstractText") if res else None
        if ab:
            out.append(("EPMC abstract", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", ab)).strip()))
    return out


def grep(pmid: str, pattern: str, width: int = 0) -> list[tuple[str, str]]:
    rx = re.compile(pattern, re.I)
    hits = [(s, t) for s, t in paras(pmid) if rx.search(t)]
    for s, t in hits:
        print(f"[{s}]\n  {t if not width else t[:width]}\n")
    return hits


if __name__ == "__main__":
    cmd, *a = sys.argv[1:]
    if cmd == "fetch":
        for p in a:
            fetch(p, "cli")
    elif cmd == "grep":
        grep(a[0], a[1], int(a[2]) if len(a) > 2 else 0)


def search(query: str, n: int = 15, purpose: str = "") -> list[dict]:
    url = f"{BASE}/search?query={urllib.parse.quote(query)}&resultType=lite&format=json&pageSize={n}"
    b = _get(url)
    tag = re.sub(r"\W+", "_", query)[:60]
    out = RAW / f"epmc_search_{tag}.json" if b else None
    if b:
        out.write_bytes(b)
    _log(url, out, purpose or "search")
    res = ((json.loads(b).get("resultList") or {}).get("result") or []) if b else []
    for r in res:
        print(r.get("pmid"), r.get("pmcid"), r.get("pubYear"), r.get("authorString", "")[:40], "|", r.get("title"))
    return res


if __name__ == "__main__" and sys.argv[1] == "search":
    search(sys.argv[2], purpose=sys.argv[3] if len(sys.argv) > 3 else "search")
