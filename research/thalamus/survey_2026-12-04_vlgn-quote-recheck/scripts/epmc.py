#!/usr/bin/env python
"""Fetch a paper's Europe PMC record (abstract) and, if open access, its JATS
full text. Raw responses go to ../raw/epmc_{corpus_id}_{core|jats}.{json|xml};
every request is logged to ../epmc_calls.jsonl (not Asta calls).

Usage: epmc.py CORPUS_ID PMID [CORPUS_ID PMID ...]
"""
from __future__ import annotations

import datetime as dt
import json
import ssl
import sys
import urllib.parse
import urllib.request
from pathlib import Path

try:
    import certifi
    _CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    _CTX = ssl.create_default_context()
RUN_DIR = Path(__file__).resolve().parent.parent
RAW = RUN_DIR / "raw"
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"


def get(url: str) -> bytes | None:
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(url, timeout=60, context=_CTX) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
    print("ERR", url, err)
    return None


def log(url: str, out: Path | None) -> None:
    with (RUN_DIR / "epmc_calls.jsonl").open("a") as f:
        f.write(json.dumps({"ts": dt.datetime.now(dt.timezone.utc).isoformat(), "url": url,
                            "raw": str(out.relative_to(RUN_DIR)) if out else None}) + "\n")


def fetch(cid: str, pmid: str) -> None:
    q = urllib.parse.quote(f"EXT_ID:{pmid} AND SRC:MED")
    url = f"{BASE}/search?query={q}&resultType=core&format=json"
    b = get(url)
    out = RAW / f"epmc_{cid}_core.json" if b else None
    if b:
        out.write_bytes(b)
    log(url, out)
    if not b:
        return
    res = (json.loads(b).get("resultList") or {}).get("result") or []
    r = res[0] if res else {}
    pmcid = r.get("pmcid")
    print(cid, pmid, pmcid, r.get("isOpenAccess"), r.get("inEPMC"), bool(r.get("abstractText")))
    if pmcid:
        url = f"{BASE}/{pmcid}/fullTextXML"
        b = get(url)
        out = RAW / f"epmc_{cid}_jats.xml" if b else None
        if b:
            out.write_bytes(b)
        log(url, out)
        print("  jats", len(b) if b else None)


if __name__ == "__main__":
    a = sys.argv[1:]
    for cid, pmid in zip(a[::2], a[1::2]):
        fetch(cid, pmid)
