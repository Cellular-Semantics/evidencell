"""Asta (Semantic Scholar) JSON-RPC client for marker-assay runs.

One call at a time, one retry on a connection error. Every raw response is
saved to {run_dir}/raw/asta/{label}.json and every call (including failures)
is logged to {run_dir}/raw/asta/calls.jsonl, which is what the yield log
counts.

Library use:
    from asta_client import Asta
    a = Asta(run_dir)
    snippets = a.snippets("Pvalb antibody reticular", label="trn_pvalb_q1",
                          paper_ids=["CorpusId:216071449"], limit=10)

CLI:
    python asta_client.py RUN_DIR snippet LABEL "query" [--paper-ids CorpusId:1,...] [--limit 10] [--methods-only]
    python asta_client.py RUN_DIR paper LABEL CorpusId:123 [--fields title,externalIds,...]
    python asta_client.py RUN_DIR title LABEL "paper title"
    python asta_client.py RUN_DIR count [--label-prefix trn_]

Needs ASTA_API_KEY in the environment.
"""
from __future__ import annotations

import argparse
import json
import os
import ssl
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from section_filter import annotate  # noqa: E402

URL = "https://asta-tools.allen.ai/mcp/v1"

try:
    import certifi
    _CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:  # pragma: no cover
    _CTX = ssl.create_default_context()


def _post(payload: dict) -> dict:
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), method="POST", headers={
        "x-api-key": os.environ["ASTA_API_KEY"],
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=120, context=_CTX) as r:
        body = r.read().decode()
    if body.lstrip().startswith("event:") or "\ndata:" in body or body.startswith("data:"):
        datas = [l[5:].strip() for l in body.splitlines() if l.startswith("data:")]
        body = datas[-1]
    return json.loads(body)


def parse(resp: dict):
    res = resp.get("result") or {}
    sc = res.get("structuredContent")
    if sc:
        return sc.get("result", sc) if isinstance(sc, dict) else sc
    for c in res.get("content", []):
        if c.get("type") == "text":
            try:
                return json.loads(c["text"])
            except Exception:
                return {"text": c["text"]}
    return {"error": resp.get("error")}


class Asta:
    def __init__(self, run_dir: Path | str):
        self.raw = Path(run_dir) / "raw" / "asta"
        self.raw.mkdir(parents=True, exist_ok=True)

    # -- core -----------------------------------------------------------
    def call(self, tool: str, args: dict, label: str, reuse: bool = True):
        """Call a tool once. With reuse=True a saved response for `label` is
        returned without a new call (so re-running a script costs nothing)."""
        out = self.raw / f"{label}.json"
        if reuse and out.exists():
            return parse(json.loads(out.read_text()))
        payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": tool, "arguments": args}}
        err, resp = None, None
        for _ in (1, 2):
            try:
                resp = _post(payload)
                out.write_text(json.dumps(resp, ensure_ascii=False))
                err = None
                break
            except Exception as e:  # noqa: BLE001
                err = repr(e)
                time.sleep(3)
        rec = {"ts": datetime.now(timezone.utc).isoformat(), "label": label, "tool": tool,
               "args": args, "ok": err is None, "error": err}
        with open(self.raw / "calls.jsonl", "a") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return None if err else parse(resp)

    # -- helpers ----------------------------------------------------------
    def snippets(self, query: str, label: str, paper_ids: list[str] | None = None,
                 limit: int = 10) -> list[dict]:
        args = {"query": query, "limit": limit}
        if paper_ids:
            args["paper_ids"] = ",".join(paper_ids)
        res = self.call("snippet_search", args, label)
        if not res:
            return []
        data = res.get("data", res) if isinstance(res, dict) else res
        return [annotate(s) for s in (data or []) if isinstance(s, dict)]

    def paper(self, paper_id: str, label: str, fields: str = "title,year,externalIds,authors,isOpenAccess"):
        return self.call("get_paper", {"paper_id": paper_id, "fields": fields}, label)

    def title(self, title: str, label: str):
        return self.call("search_paper_by_title", {"title": title,
                                                   "fields": "title,year,externalIds,authors"}, label)

    def count(self, prefix: str = "") -> int:
        p = self.raw / "calls.jsonl"
        if not p.exists():
            return 0
        n = 0
        for line in p.read_text().splitlines():
            if json.loads(line)["label"].startswith(prefix):
                n += 1
        return n


def _print_snippets(snips: list[dict], methods_only: bool):
    for s in snips:
        if methods_only and not s["_methods_like"]:
            continue
        p = s.get("paper") or {}
        print(f"--- CorpusId:{p.get('corpusId')} | {p.get('title', '')[:90]}")
        print(f"    kind={s['_kind']} section={s['_section']!r} methods_like={s['_methods_like']}")
        refs = s.get("_ref_corpus_ids")
        if refs:
            print(f"    refMentions: {refs}")
        print("    " + (s.get("snippet", {}).get("text", "") if isinstance(s.get("snippet"), dict)
                       else str(s.get("snippet", "")))[:1500])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snippet"); s.add_argument("label"); s.add_argument("query")
    s.add_argument("--paper-ids", default=""); s.add_argument("--limit", type=int, default=10)
    s.add_argument("--methods-only", action="store_true")
    p = sub.add_parser("paper"); p.add_argument("label"); p.add_argument("paper_id")
    p.add_argument("--fields", default="title,year,externalIds,authors,isOpenAccess")
    t = sub.add_parser("title"); t.add_argument("label"); t.add_argument("title")
    c = sub.add_parser("count"); c.add_argument("--label-prefix", default="")
    a = ap.parse_args(argv)
    asta = Asta(a.run_dir)
    if a.cmd == "snippet":
        ids = [x for x in a.paper_ids.split(",") if x]
        _print_snippets(asta.snippets(a.query, a.label, ids or None, a.limit), a.methods_only)
    elif a.cmd == "paper":
        print(json.dumps(asta.paper(a.paper_id, a.label, a.fields), indent=1)[:4000])
    elif a.cmd == "title":
        print(json.dumps(asta.title(a.title, a.label), indent=1)[:4000])
    elif a.cmd == "count":
        print(asta.count(a.label_prefix))


if __name__ == "__main__":
    main()
