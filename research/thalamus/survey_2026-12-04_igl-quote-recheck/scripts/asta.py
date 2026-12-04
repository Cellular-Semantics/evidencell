"""Minimal Asta JSON-RPC client. Every call's raw response is saved under raw/,
and logged to raw/calls.jsonl (one line per call, incl. failures)."""
import json, os, ssl, time, urllib.request
import certifi
from datetime import datetime, timezone
from pathlib import Path

URL = "https://asta-tools.allen.ai/mcp/v1"
RUN = Path(__file__).resolve().parent.parent
RAW = RUN / "raw"
RAW.mkdir(exist_ok=True)
_CTX = ssl.create_default_context(cafile=certifi.where())


def _post(payload):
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


def call(tool, args, label):
    """Call an Asta tool once (retry once on connection error). Returns parsed
    result data (dict) or None on failure. Raw response saved to raw/{label}.json."""
    payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": tool, "arguments": args}}
    out = RAW / f"{label}.json"
    err = None
    for attempt in (1, 2):
        try:
            resp = _post(payload)
            out.write_text(json.dumps(resp, ensure_ascii=False))
            err = None
            break
        except Exception as e:  # noqa
            err = repr(e)
            time.sleep(3)
    rec = {"ts": datetime.now(timezone.utc).isoformat(), "label": label, "tool": tool,
           "args": args, "ok": err is None, "error": err}
    with open(RAW / "calls.jsonl", "a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    if err:
        return None
    return parse(resp)


def parse(resp):
    res = resp.get("result") or {}
    if "structuredContent" in res and res["structuredContent"]:
        sc = res["structuredContent"]
        return sc.get("result", sc) if isinstance(sc, dict) else sc
    for c in res.get("content", []):
        if c.get("type") == "text":
            try:
                return json.loads(c["text"])
            except Exception:
                return {"text": c["text"]}
    return {"error": resp.get("error")}


def load(label):
    return parse(json.loads((RAW / f"{label}.json").read_text()))


if __name__ == "__main__":
    print(json.dumps(_post({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})))
