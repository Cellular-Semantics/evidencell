"""Re-key candidates qc_rekey.py can't settle on its own.

- INGEST: quotes step 1 graded VERBATIM only because norm() drops the \\x00 the
  ingest left where a glyph was lost ("−", "∼"). Same locate-in-snippet procedure
  as qc_rekey.py; written to ../ingest_fix_candidates.json.
- MID: the stored quote ends mid-sentence ("While TRN neurons are a near
  homogeneous population"); the candidate is extended to that sentence's end in
  the indexed snippet. Merged into ../rekey_candidates.json with "manual".
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from qc_rekey import raw_snippets, locate, letter_words  # noqa: E402
from qc_lib import grade, sentences  # noqa: E402

RUN = Path(__file__).resolve().parent.parent
inv = {q["quote_key"]: q for q in json.loads((RUN / "inventory.json").read_text())}
s1 = json.loads((RUN / "step1_results.json").read_text())
rk = json.loads((RUN / "rekey_candidates.json").read_text())
INGEST = ["15405814_b54e66d7", "282307079_44a45345"]
MID = ["13962500_281f85a8", "255982651_281f85a8"]


def cut(k, extend_to_sentence_end=False):
    quote = inv[k]["text"].replace("\x00", " ")
    for t in raw_snippets(s1[k]["calls"]):
        pos, spans = 0, []
        sents = [x for x in sentences(quote) if len(letter_words(x)) >= 4]
        if extend_to_sentence_end:
            # only the first and last sentence anchor the cut; grade() below
            # checks that everything in between is still there
            sents = [sents[0], sents[-1]]
        for sent in sents:
            sp = locate(sent, t, pos)
            if not sp:
                spans = None
                break
            spans.append(sp)
            pos = sp[1]
        if not spans:
            continue
        e = spans[-1][1]
        if extend_to_sentence_end:
            m = re.match(r"[^.!?]*[.!?]", t[e:])
            e += m.end() if m else 0
        new = t[spans[0][0]:e].strip()
        g = grade(quote, [new])
        if g["verdict"] in ("VERBATIM", "CLOSE") and new in t and "\x00" not in new:
            return new
    return None


fix = {}
for k in INGEST:
    fix[k] = cut(k)
    print(k, "INGEST", (fix[k] or "UNSETTLED")[:300])
(RUN / "ingest_fix_candidates.json").write_text(json.dumps(fix, indent=1, ensure_ascii=False))
for k in MID:
    new = cut(k, extend_to_sentence_end=True)
    rk[k] = {"new_text": new, "ok": new is not None,
             "manual": "stored quote ends mid-sentence; extended to the end of that sentence in the indexed text"}
    print(k, "MID", (new or "UNSETTLED")[-250:])
(RUN / "rekey_candidates.json").write_text(json.dumps(rk, indent=1, ensure_ascii=False))
