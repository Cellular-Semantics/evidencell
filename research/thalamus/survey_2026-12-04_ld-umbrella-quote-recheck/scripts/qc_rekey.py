#!/usr/bin/env python
"""For CLOSE quotes: cut the exact indexed text that the quote renders.

For each sentence of the stored quote, locate it in the matched snippet's
original text by its first and last few words (citations removed, any run of
non-word characters allowed between words). If every sentence lands in one
snippet, in order, the replacement text is snippet[start of first : end of
last sentence], extended to the sentence's closing punctuation.

The candidate is accepted only if (a) it is a verbatim substring of the snippet
and (b) every sentence of the stored quote grades EXACT/STRIPPED/FUZZY against
it, i.e. the replacement says what the stored quote says and nothing is lost.
Writes ../rekey_candidates.json; cases it can't settle are listed for reading.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from qc_lib import grade, sentences, strip_cites  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent


def raw_snippets(calls: list[str]) -> list[str]:
    import asta
    out = []
    for c in calls:
        out += [s["text"] for s in asta.snippets(json.loads((RUN_DIR / c).read_text())
                                                  .get("result", {}).get("structuredContent")
                                                  or _content(RUN_DIR / c))]
    return out


def _content(p: Path):
    r = json.loads(p.read_text()).get("result", {})
    for c in r.get("content", []):
        if c.get("type") == "text":
            return json.loads(c["text"])
    return None


def word_rx(words: list[str]) -> str:
    # between words: non-letters, or a whole parenthetical / bracketed citation
    sep = r"(?:\([^()]{0,250}\)|\[[^\]]{0,80}\]|[^a-z])*?"
    return sep.join(re.escape(w) for w in words)


def stitch(snips: list[str]) -> list[str]:
    """Join snippet windows that overlap (the index cuts an abstract into
    overlapping ~500-word windows). Adds A+B[after overlap] for overlaps >= 40 chars."""
    out = []
    for a in snips:
        for b in snips:
            if a is b:
                continue
            for n in range(min(len(a), len(b), 400), 39, -1):
                j = b.find(a[-n:])
                if j != -1:
                    out.append(a + b[j + n:])
                    break
    return out


def letter_words(sent: str) -> list[str]:
    """Letters-only tokens of a sentence with its citations removed. Digits, hyphens
    and line-break hyphenation ("75-80%", "Shh- responsive") fall in the gaps."""
    import unicodedata
    from qc_lib import _AUTHOR_YEAR, _NUMBERED, _TRANS
    t = unicodedata.normalize("NFKC", sent).translate(_TRANS)
    for _ in range(3):
        t = _AUTHOR_YEAR.sub(" ", t)
    t = _NUMBERED.sub(" ", t)
    return re.findall(r"[a-z]+", t.lower())


def locate(sent: str, snip: str, lo: int):
    # numeric tokens are dropped: ASTA mangles numbered citations ("[18,32]48]")
    words = letter_words(sent)
    if len(words) < 4:
        return None
    k = min(6, len(words))
    low = snip.lower()
    from qc_lib import base
    b = base(snip)  # same length? not guaranteed; search on lower() instead
    m1 = re.search(word_rx(words[:k]), low[lo:])
    if not m1:
        return None
    s = lo + m1.start()
    m2 = None
    for m in re.finditer(word_rx(words[-k:]), low[s:]):
        m2 = m
        break
    if not m2:
        return None
    e = s + m2.end()
    tail = re.match(r"[^.!?]{0,80}?[.!?]", snip[e:])  # closing punctuation / trailing citation
    if tail and len(tail.group(0)) <= 80:
        e += tail.end()
    return s, e


def main() -> None:
    inv = {q["quote_key"]: q for q in json.loads((RUN_DIR / "inventory.json").read_text())}
    s1 = json.loads((RUN_DIR / "step1_results.json").read_text())
    out = {}
    for k, r in s1.items():
        if r["verdict"] not in ("CLOSE", "PARTIAL"):
            continue
        quote = inv[k]["text"]
        snips = raw_snippets(r["calls"])
        snips = snips + stitch(list(dict.fromkeys(snips)))
        cand = None
        for t in snips:
            pos, spans = 0, []
            for sent in sentences(quote):
                if len(letter_words(sent)) < 4:
                    continue  # citation-only fragment ("(Krahe et al., 2011)(Piscopo ...)")
                sp = locate(sent, t, pos)
                if not sp:
                    spans = None
                    break
                spans.append(sp)
                pos = sp[1]
            if spans:
                new = t[spans[0][0]:spans[-1][1]].strip()
                core = " ".join(x for x in sentences(quote)
                                if len(letter_words(x)) >= 4)
                g = grade(core, [new])
                if g["verdict"] in ("VERBATIM", "CLOSE") and new in t:
                    cand = new
                    break
        out[k] = {"new_text": cand, "ok": cand is not None}
        print(k, "OK" if cand else "UNSETTLED", (cand or "")[:90])
    (RUN_DIR / "rekey_candidates.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
