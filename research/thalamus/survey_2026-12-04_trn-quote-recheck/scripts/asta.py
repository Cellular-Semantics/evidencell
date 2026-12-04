#!/usr/bin/env python
"""Direct Asta JSON-RPC client (no MCP session). One call at a time.

Every call is appended to ../calls.jsonl (tool, args, raw file, ok/error) so the
run's call count is exact. Raw responses go to ../raw/{tag}.json.

Usage as a library:
    from asta import snippet_search
    res = snippet_search(query, paper_ids="CorpusId:123", limit=10, tag="qc_123_abcd")

CLI:
    python asta.py snippet_search --query "..." [--paper-ids ...] [--limit N] --tag TAG
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import ssl
import time
import urllib.request
from pathlib import Path

URL = "https://asta-tools.allen.ai/mcp/v1"
try:
    import certifi
    _CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:  # system trust store
    _CTX = ssl.create_default_context()
RUN_DIR = Path(__file__).resolve().parent.parent
RAW = RUN_DIR / "raw"
LOG = RUN_DIR / "calls.jsonl"


def _post(payload: dict) -> dict:
    req = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode(),
        headers={
            "x-api-key": os.environ["ASTA_API_KEY"],
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120, context=_CTX) as r:
        body = r.read().decode()
    for line in body.splitlines():
        if line.startswith("data: "):
            return json.loads(line[6:])
    return json.loads(body)


def call(tool: str, args: dict, tag: str) -> dict | None:
    """Call an Asta tool; retry once on connection error. Returns parsed result or None."""
    RAW.mkdir(parents=True, exist_ok=True)
    payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": tool, "arguments": args}}
    err = None
    for attempt in (1, 2):
        try:
            resp = _post(payload)
            break
        except Exception as e:  # noqa: BLE001 - log and retry once
            err = f"{type(e).__name__}: {e}"
            resp = None
            if attempt == 1:
                time.sleep(3)
    out = RAW / f"{tag}.json"
    result = None
    if resp is not None:
        out.write_text(json.dumps(resp, ensure_ascii=False))
        res = resp.get("result") or {}
        if "structuredContent" in res:
            result = res["structuredContent"]
        else:
            for c in res.get("content", []):
                if c.get("type") == "text":
                    try:
                        result = json.loads(c["text"])
                    except json.JSONDecodeError:
                        result = {"text": c["text"]}
        if resp.get("error"):
            err = json.dumps(resp["error"])[:300]
    with LOG.open("a") as f:
        f.write(json.dumps({"ts": dt.datetime.now(dt.timezone.utc).isoformat(),
                            "tool": tool, "args": args, "tag": tag,
                            "raw": str(out.relative_to(RUN_DIR)) if resp else None,
                            "ok": resp is not None and not resp.get("error"),
                            "error": err}) + "\n")
    return result


def snippets(result: dict | None) -> list[dict]:
    """Flatten a snippet_search result to [{corpus_id,title,text,section,kind,score}]."""
    if not result:
        return []
    data = result.get("data") or result.get("result") or []
    if isinstance(data, dict):
        data = data.get("data", [])
    out = []
    for d in data:
        p = d.get("paper", {})
        s = d.get("snippet", {})
        ann = (s.get("annotations") or {})
        sec = None
        for a in ann.get("sections") or []:
            sec = a.get("attributes", {}).get("section") or sec
        out.append({
            "corpus_id": str(p.get("corpusId", "")),
            "title": p.get("title"),
            "text": s.get("text", ""),
            "section": s.get("section") or sec,
            "kind": s.get("snippetKind"),
            "score": d.get("score"),
        })
    return out


def snippet_search(query: str, tag: str, paper_ids: str = "", limit: int = 10) -> list[dict]:
    args = {"query": query, "limit": limit}
    if paper_ids:
        args["paper_ids"] = paper_ids
    return snippets(call("snippet_search", args, tag))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tool")
    ap.add_argument("--query", required=True)
    ap.add_argument("--paper-ids", default="")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    res = snippet_search(a.query, a.tag, a.paper_ids, a.limit)
    print(json.dumps([{k: (v[:200] if k == "text" else v) for k, v in r.items()} for r in res], indent=1))
