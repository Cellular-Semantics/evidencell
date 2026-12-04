"""For CLOSE quotes: cut the exact indexed span from the matched snippet(s).
Span = from the start of the first quoted sentence to the end of the last one
(next sentence-ending '.' after the aligned end). Writes rekey_candidates.json."""
import difflib, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import grade

RUN = Path(__file__).resolve().parent.parent
s1 = json.loads((RUN / "step1_results.json").read_text())
inv = {q["quote_key"]: q for q in json.loads((RUN / "quote_inventory.json").read_text())}


def locate(sent, text):
    """(start, end) char span in raw text best aligned with sentence."""
    sm = difflib.SequenceMatcher(None, sent, text, autojunk=False)
    blocks = [b for b in sm.get_matching_blocks() if b.size >= 6]
    if not blocks:
        return None
    # densest run: blocks whose b position lies within len(sent)*1.3 of the longest block
    m = max(blocks, key=lambda b: b.size)
    anchor = m.b - m.a
    sel = [b for b in blocks if abs((b.b - b.a) - anchor) < 60]
    start = min(b.b - b.a for b in sel[:1]) if sel[0].a < 10 else sel[0].b - sel[0].a
    start = max(0, start)
    end = max(b.b + b.size for b in sel)
    return start, end


out = {}
for k, r in s1.items():
    if r["grade"]["verdict"] != "CLOSE":
        continue
    per = r["grade"]["per_sentence"]
    idxs = {p["snippet_idx"] for p in per}
    if len(idxs) != 1:
        out[k] = {"error": f"sentences in several snippets {idxs}"}
        continue
    sn = r["matched_snippets"][str(idxs.pop())]
    t = sn["text"]
    first = locate(per[0]["sentence"].lstrip(". "), t)
    last = locate(per[-1]["sentence"], t)
    st, en = first[0], last[1]
    # snap start to the sentence start: back up to the char after '. ' if within 5 chars
    m = re.search(r"[A-Z]", t[st:st + 5])
    st = st + (m.start() if m else 0)
    # snap end to the next '.' (sentence end) — allow ')' then '.'
    m = re.search(r"\.(?=\s|$)", t[en - 3:])
    en = en - 3 + m.end() if m else en
    new = t[st:en].strip()
    out[k] = {"old": inv[k]["text"], "new": new, "section": sn["section"], "kind": sn["kind"],
              "check": grade.grade(new, [t])["verdict"]}
(RUN / "rekey_candidates.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
for k, v in out.items():
    print("==", k, v.get("check"), v.get("section"), "\nOLD:", v.get("old"), "\nNEW:", v.get("new"), v.get("error", ""))
