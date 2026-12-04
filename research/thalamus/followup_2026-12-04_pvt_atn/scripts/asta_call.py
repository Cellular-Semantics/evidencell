"""Minimal Asta JSON-RPC client. One call at a time; raw response saved to disk.

Usage (library): call(tool, args, out_path) -> parsed dict (or None on failure).
Every call is appended to {run}/raw/calls.jsonl (tool, args, file, ok, n).
"""
import json, os, subprocess, sys, time
from pathlib import Path

URL = "https://asta-tools.allen.ai/mcp/v1"
RUN = Path(__file__).resolve().parents[1]
LOG = RUN / "raw" / "calls.jsonl"


def _post(payload):
    # curl, not urllib: the system Python here lacks a CA bundle.
    r = subprocess.run(["curl", "-sS", "--fail", "--max-time", "120", "-X", "POST", URL,
                        "-H", f"x-api-key: {os.environ['ASTA_API_KEY']}",
                        "-H", "Content-Type: application/json",
                        "-H", "Accept: application/json, text/event-stream",
                        "--data-binary", "@-"],
                       input=json.dumps(payload), capture_output=True, text=True)
    if r.returncode != 0:
        raise ConnectionError(r.stderr.strip())
    t = r.stdout
    if not t.lstrip().startswith("{"):
        t = [l[5:] for l in t.splitlines() if l.startswith("data:")][0]
    return json.loads(t)


def call(tool, args, out_path, purpose=""):
    out_path = Path(out_path)
    if not out_path.is_absolute():
        out_path = RUN / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": tool, "arguments": args}}
    resp, err = None, None
    for attempt in range(2):
        try:
            resp = _post(payload)
            break
        except Exception as e:  # retry once on connection errors
            err = repr(e)
            time.sleep(3)
    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "tool": tool, "args": args,
           "file": str(out_path.relative_to(RUN)), "purpose": purpose}
    if resp is None:
        rec.update(ok=False, error=err)
        LOG.open("a").write(json.dumps(rec) + "\n")
        return None
    out_path.write_text(json.dumps(resp))
    data = parse(resp)
    rec.update(ok=data is not None, n=len(data) if data is not None else None)
    if data is None:
        rec["error"] = json.dumps(resp)[:300]
    LOG.open("a").write(json.dumps(rec) + "\n")
    return data


def parse(resp):
    """List of {score, paper, snippet} from a snippet_search response, else None."""
    try:
        items = [json.loads(c["text"]) for c in resp["result"]["content"]]
    except Exception:
        return None
    if len(items) != 1:  # batch tools return one content item per record
        return items
    d = items[0]
    if isinstance(d, dict) and "data" in d:
        return d["data"]
    return d if isinstance(d, list) else [d]


def load(path):
    return parse(json.loads(Path(path).read_text()))
