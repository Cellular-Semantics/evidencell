"""Shared helpers for the PVT quote check: text normalisation and grading.

Grading follows the PO run (VERBATIM / CLOSE / PARTIAL / NOT_FOUND) but scores
per sentence, as #315 recommends: a whole-quote fuzzy ratio of 0.55-0.69 was
returned for quotes that were not in the paper at all.

- Citations are stripped on both sides before comparing: ASTA rewrites numbered
  citations ("[12]", superscripts) as "(Author et al., Year)".
- A sentence is FOUND when its normalised text is a substring of a snippet's,
  and MATCHED when >= 0.85 of its tokens fall in matching blocks of one snippet.
- VERBATIM: every sentence FOUND. CLOSE: every sentence MATCHED (not all
  FOUND). PARTIAL: some sentence MATCHED. NOT_FOUND: none.
"""
from __future__ import annotations

import difflib
import html
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]          # clone root
RUN = Path(__file__).resolve().parents[1]
SENT_THRESHOLD = 0.85

_CIT_PAREN = re.compile(r"\((?=[^()]*(?:\d{4}|et al))[^()]*\)")
_CIT_BRACK = re.compile(r"\[[\d,\s\-–]+\]")
_CIT_LOOSE = re.compile(r"\(?(?:[A-Z][\w\-]+ (?:et al\.?|and \(?[A-Z][\w\-]+)),? ?\(?\d{4}[a-z]?\)?;?")
_SUP_NUMS = re.compile(r"(?<=[a-z\)\.,])\d+(?:[,–-]\d+)*(?=[\s\.,;]|$)")


def strip_citations(s: str) -> str:
    s = html.unescape(s)
    for _ in range(2):
        s = _CIT_PAREN.sub(" ", s)
    s = _CIT_BRACK.sub(" ", s)
    s = _CIT_LOOSE.sub(" ", s)          # unbalanced leftovers, e.g. "Rice et al., 2013)"
    return s


def tokens(s: str, strip=True) -> list[str]:
    if strip:
        s = strip_citations(s)
    s = unicodedata.normalize("NFKD", s).lower()
    s = re.sub(r"(\w)- (\w)", r"\1-\2", s)  # "sign- trackers": PDF line-break artefact
    return re.findall(r"[a-z0-9]+", s)


def norm(s: str, strip=True) -> str:
    return " ".join(tokens(s, strip))


def sentences(s: str) -> list[str]:
    s = re.sub(r"\s+", " ", s.strip().lstrip(". "))
    parts = re.split(r"(?<=[\.\?\!])\s+(?=[A-Z(])", s)
    out = [p for p in parts if len(tokens(p)) >= 4]
    return out or [s]


def coverage(sent_toks: list[str], snip_toks: list[str]) -> float:
    if not sent_toks:
        return 0.0
    sm = difflib.SequenceMatcher(None, sent_toks, snip_toks, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(sent_toks)


def grade(quote: str, snippets: list[str]) -> dict:
    """Grade quote against a list of snippet texts. Returns verdict + per-sentence detail."""
    snips = [(t, norm(t), tokens(t)) for t in snippets]
    per = []
    for s in sentences(quote):
        n, tk = norm(s), tokens(s)
        found = [i for i, (_, sn, _) in enumerate(snips) if n and n in sn]
        best_i, best_c = None, 0.0
        for i, (_, _, st) in enumerate(snips):
            c = 1.0 if i in found else coverage(tk, st)
            if c > best_c:
                best_i, best_c = i, c
        per.append({"sentence": s, "found": bool(found), "coverage": round(best_c, 3), "snippet_idx": best_i})
    if per and all(p["found"] for p in per):
        v = "VERBATIM"
    elif per and all(p["coverage"] >= SENT_THRESHOLD for p in per):
        v = "CLOSE"
    elif any(p["coverage"] >= SENT_THRESHOLD for p in per):
        v = "PARTIAL"
    else:
        v = "NOT_FOUND"
    whole = norm(quote)
    whole_cov = max((coverage(tokens(quote), st) for _, _, st in snips), default=0.0)
    return {"verdict": v, "whole_quote_coverage": round(whole_cov, 3),
            "whole_quote_substring": any(whole in sn for _, sn, _ in snips), "sentences": per}


def load_store(region="thalamus") -> dict:
    store = {}
    for f in sorted((ROOT / "references" / region / "quotes").glob("*.json")):
        for k, v in json.loads(f.read_text()).items():
            store[k] = v
    return store


def snippet_texts(data) -> list[dict]:
    out = []
    for d in data or []:
        sn = d.get("snippet") or {}
        out.append({"text": sn.get("text", ""), "kind": sn.get("snippetKind"), "section": sn.get("section"),
                    "corpus_id": str((d.get("paper") or {}).get("corpusId")), "title": (d.get("paper") or {}).get("title"),
                    "score": d.get("score")})
    return out
