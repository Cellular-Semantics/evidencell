"""Text normalisation and grading shared by the quote-check scripts.

Grading is per sentence (the #266 proposal), not a whole-quote fuzzy ratio:
a whole-quote ratio of 0.55-0.69 against an unrelated paragraph of the same
paper is not evidence of presence (quote_provenance_20261203/clasca/README.md).

Per sentence:
  EXACT     normalised sentence is a substring of a normalised snippet
  STRIPPED  equal once in-text citations are removed on both sides
            (ASTA rewrites "[40][41]" as "(Author, year)")
  FUZZY     best coverage >= SENT_THRESHOLD
  MISSING   otherwise

Per quote:
  VERBATIM  every sentence EXACT
  CLOSE     every sentence EXACT/STRIPPED/FUZZY, at least one not EXACT
  PARTIAL   some sentences found (any of the three), some MISSING
  NOT_FOUND no sentence found
"""
from __future__ import annotations

import difflib
import re
import unicodedata

SENT_THRESHOLD = 0.85
MIN_SENT_CHARS = 25  # shorter fragments are merged into the previous sentence

_TRANS = str.maketrans({
    "‘": "'", "’": "'", "“": '"', "”": '"', "–": "-",
    "—": "-", "−": "-", " ": " ", " ": " ", " ": " ",
    "µ": "μ",
})
_AUTHOR_YEAR = re.compile(
    r"\((?:[^()]*?(?:et al\.?|and|&)?[^()]*?,?\s*(?:18|19|20)\d{2}[a-z]?(?:[;,][^()]*?)?)\)")
_NUMBERED = re.compile(r"\[\s*\d+(?:\s*[-,–]\s*\d+)*\s*\]")
_SPLIT = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]?[A-Z0-9])")


def base(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).translate(_TRANS).lower()
    s = re.sub(r"(\w)-\s+(\w)", r"\1\2", s)  # line-break hyphenation
    return s


def norm(s: str) -> str:
    """Case, quote/dash style, whitespace and punctuation-insensitive form."""
    return re.sub(r"[^0-9a-zα-ω]+", " ", base(s)).strip()


def strip_cites(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).translate(_TRANS)
    for _ in range(3):
        s = _AUTHOR_YEAR.sub(" ", s)
    s = _NUMBERED.sub(" ", s)
    return norm(s)


def sentences(text: str) -> list[str]:
    parts = [p.strip() for p in _SPLIT.split(text.strip().lstrip(". ")) if p.strip()]
    out: list[str] = []
    for p in parts:
        if out and len(norm(p)) < MIN_SENT_CHARS:
            out[-1] += " " + p
        else:
            out.append(p)
    return out


def coverage(needle: str, hay: str) -> float:
    """Fraction of needle characters matched, in order, within hay."""
    if not needle:
        return 0.0
    # restrict hay to a window around the longest common block
    sm = difflib.SequenceMatcher(None, needle, hay, autojunk=False)
    m = sm.find_longest_match(0, len(needle), 0, len(hay))
    lo = max(0, m.b - m.a - 50)
    hi = min(len(hay), m.b + (len(needle) - m.a) + 50)
    sm = difflib.SequenceMatcher(None, needle, hay[lo:hi], autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(needle)


def grade_sentence(sent: str, snips: list[str]) -> dict:
    n, s = norm(sent), strip_cites(sent)
    best = {"level": "MISSING", "score": 0.0, "snippet": None}
    for i, t in enumerate(snips):
        nt = norm(t)
        if n and n in nt:
            return {"level": "EXACT", "score": 1.0, "snippet": i}
        st = strip_cites(t)
        if s and s in st:
            best = {"level": "STRIPPED", "score": 1.0, "snippet": i}
            continue
        if best["level"] == "STRIPPED":
            continue
        c = coverage(s, st)
        if c > best["score"]:
            best = {"level": "FUZZY" if c >= SENT_THRESHOLD else "MISSING",
                    "score": round(c, 3), "snippet": i}
    return best


def grade(quote: str, snips: list[str]) -> dict:
    sents = sentences(quote)
    per = [grade_sentence(x, snips) for x in sents]
    found = [p["level"] != "MISSING" for p in per]
    if all(p["level"] == "EXACT" for p in per):
        verdict = "VERBATIM"
    elif all(found):
        verdict = "CLOSE"
    elif any(found):
        verdict = "PARTIAL"
    else:
        verdict = "NOT_FOUND"
    return {"verdict": verdict,
            "sentences": [{"text": x[:120], **p} for x, p in zip(sents, per)],
            "min_score": min((p["score"] for p in per), default=0.0)}
