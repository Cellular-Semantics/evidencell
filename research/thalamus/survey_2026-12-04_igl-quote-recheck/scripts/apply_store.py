"""Apply quote-check verdicts to references/thalamus (status + new keys).
VERBATIM -> VERIFIED; CLOSE -> old NOT_FOUND, new key (exact indexed text)
VERIFIED; misattributed/source-not-found -> NOT_FOUND. Writes rekey_map.json."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from evidencell.references import write_quote_to_refs

RUN = Path(__file__).resolve().parent.parent
REFS = Path("references/thalamus")
ADDED_BY = "igl_quote_recheck_20261204"
s1 = json.loads((RUN / "step1_results.json").read_text())
rk = json.loads((RUN / "rekey_candidates.json").read_text())
RETRACT = {"247159795_fb7a534b"}


def set_status(key, status):
    cid = key.split("_")[0]
    p = REFS / "quotes" / f"{cid}.json"
    d = json.loads(p.read_text())
    d[key]["status"] = status
    d[key]["verified_against"] = "EMBEDDED_SNIPPET_SEARCH"
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    return d[key]


rekey_map = {}
for k, r in s1.items():
    v = r["grade"]["verdict"]
    if k in RETRACT:
        set_status(k, "NOT_FOUND")
    elif v == "VERBATIM":
        set_status(k, "VERIFIED")
    elif v == "CLOSE":
        old = set_status(k, "NOT_FOUND")
        c = rk[k]
        assert c["check"] == "VERBATIM"
        cid = k.split("_")[0]
        new = write_quote_to_refs(REFS, cid, c["new"], c["section"] or c["kind"] or "unknown",
                                  "EMBEDDED_SNIPPET_SEARCH", ADDED_BY)
        p = REFS / "quotes" / f"{cid}.json"
        d = json.loads(p.read_text())
        d[new]["claims"] = old.get("claims", [])
        d[new]["status"] = "VERIFIED"
        d[new]["verified_against"] = "EMBEDDED_SNIPPET_SEARCH"
        p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
        rekey_map[k] = new
    else:
        raise SystemExit(f"unhandled {k} {v}")
(RUN / "rekey_map.json").write_text(json.dumps(rekey_map, indent=1))
print(rekey_map)
