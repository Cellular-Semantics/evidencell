"""Sentence-level matching of a quote against source text (#266).

Self-contained on purpose: standard library only, no evidencell imports, so
it can move into the atlas-skills report-verification plugin (atlas-skills#82)
unchanged. `verify_quotes` supplies the texts and records the verdicts.

Why sentence level. Deep-research reports often join sentences or fragments
from different passages of one paper ("... neurons. The cells ..."), so a
whole-quote match fails on many genuine quotes. Each sentence is matched on
its own; a quote whose sentences all match, but in separate passages, is
`spliced` — still found in the paper, but joined into a statement the paper
may not make.

Citations. In-text citations are removed from both sides first: a report
writes "(Hoover et al., 2007)" where the paper's JATS has a number or a
differently joined list, and a citation carries no claim of its own.

Scoring. Text is reduced to lowercase word tokens (punctuation dropped,
ligatures and line-break hyphenation undone, so PDF-extracted text compares
fairly with JATS). A sentence's score is the fraction of its words matched,
in order, within the best-aligned window of the source: one changed or
missing word costs one word, not the rest of the sentence. 1.0 is verbatim.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from difflib import SequenceMatcher

# A sentence at or above this score is found. Chosen to pass small
# extraction noise (a dropped word, a split ligature) but not a paraphrase.
PASS_SCORE = 0.85
# Fragments shorter than this, after splitting, are dropped: "Fig. 2B" and
# the like carry no checkable claim and match anywhere.
MIN_SENTENCE_CHARS = 25
# Two consecutive sentences matched further apart than this (in characters
# of the source) are separate passages: the quote is spliced.
SPLICE_GAP_CHARS = 400

VERIFIED = "VERIFIED"
PARTIAL = "PARTIAL"
NOT_FOUND = "NOT_FOUND"

_LIGATURES = {"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl"}
# Abbreviations after which ". " does not end a sentence.
_ABBREV = re.compile(
    r"(?:\b(?:et al|e\.g|i\.e|cf|vs|ca|approx|fig|figs|ref|refs|no|sp|spp|"
    r"dr|prof|st|jr|resp|incl|var)|\b[A-Z])\.$", re.IGNORECASE)
_SPLIT = re.compile(r"(?<=[.;!?])\s+|\s*(?:\.\.\.|…)\s*")
_WORD = re.compile(r"[a-z0-9]+")
# In-text citations: "(Hoover et al., 2007)", "(Van Groen and Wyss, 1990b,c;
# ...)", "[12]", "[3-5]". A report and a JATS file render these differently
# (names vs numbers, joined or not), and they carry no claim, so both sides
# drop them before matching.
_CITATION = re.compile(
    r"\([^()]*?(?:et al|[A-Z][a-z]+)[^()]*?\b(?:19|20)\d{2}[a-z]?\b[^()]*\)"
    r"|\[\s*\d+(?:\s*[-–,]\s*\d+)*\s*\]")


def normalise(text: str) -> str:
    """Lowercase, undo ligatures and line-break hyphenation, collapse space."""
    for lig, rep in _LIGATURES.items():
        text = text.replace(lig, rep)
    text = re.sub(r"(\w)[-­‐]\s*\n\s*(\w)", r"\1\2", text)
    text = text.replace("­", "")
    return " ".join(text.lower().split())


# A citation whose bracket is never closed, as reports sometimes write
# ("(Alexander et al., 2020;(Sit et al., 2022)"): author, year, separator.
_OPEN_CITATION = re.compile(
    r"\((?:[A-Z][\w'\-]+|[a-z]+ [A-Z][\w'\-]+)[^()]*?\b(?:19|20)\d{2}[a-z]?\b\s*[;,]?")


def strip_citations(text: str) -> str:
    """Remove in-text citations, innermost first, until none are left, so a
    citation list that nests others ("(A, 1977; (B, 1993) see Fig. 2)") goes
    as a whole; then any citation left with its bracket unclosed."""
    while True:
        out = _CITATION.sub(" ", text)
        if out == text:
            return _OPEN_CITATION.sub(" ", out)
        text = out


def words(text: str) -> list[str]:
    return _WORD.findall(normalise(strip_citations(text)))


def split_sentences(quote: str, min_chars: int = MIN_SENTENCE_CHARS) -> list[str]:
    """Split a quote into checkable sentences.

    Citations are removed first, so a citation list's own semicolons never
    split a sentence. Then splits after `.`, `;`, `!`, `?` and at ellipses,
    except after common abbreviations and single initials. Fragments under
    `min_chars` are dropped, unless that would leave nothing, in which case
    the whole quote is one sentence.
    """
    quote = " ".join(strip_citations(quote).split())
    parts: list[str] = []
    buf = ""
    for piece in _SPLIT.split(quote):
        if not piece:
            continue
        buf = f"{buf} {piece}".strip() if buf else piece.strip()
        if _ABBREV.search(buf):
            continue
        parts.append(buf)
        buf = ""
    if buf:
        parts.append(buf)
    kept = [p for p in (s.strip(" .;") for s in parts) if len(p) >= min_chars]
    return kept or [quote.strip()]


@dataclass
class Passage:
    """A stretch of source text, and where it sits in the whole source.

    `offset` is the character position of `text` in the source document, so
    sentences matched in different passages can be placed relative to each
    other. `source` names the document (a corpus ID, say) so a match in a
    different paper is never mistaken for an adjacent one.
    """
    text: str
    offset: int = 0
    source: str = ""
    label: str = ""


@dataclass
class _Indexed:
    passage: Passage
    tokens: list[str]
    starts: list[int]        # char offset (in normalised text) of each token


def _index(p: Passage) -> _Indexed:
    norm = normalise(strip_citations(p.text))
    toks, starts = [], []
    for m in _WORD.finditer(norm):
        toks.append(m.group())
        starts.append(m.start())
    return _Indexed(p, toks, starts)


@dataclass
class SentenceMatch:
    sentence: str
    score: float
    source: str = ""
    label: str = ""
    position: int | None = None      # char position in the source document
    matched_text: str = ""

    @property
    def found(self) -> bool:
        return self.score >= PASS_SCORE


def _best_in(sent: list[str], ix: _Indexed) -> tuple[float, int]:
    """Best score of `sent` in one passage, and the token index it starts at."""
    if not sent or not ix.tokens:
        return 0.0, 0
    sm = SequenceMatcher(None, sent, ix.tokens, autojunk=False)
    anchor = sm.find_longest_match(0, len(sent), 0, len(ix.tokens))
    if anchor.size == 0:
        return 0.0, 0
    # Window around the anchor wide enough for the whole sentence with slack.
    lo = max(0, anchor.b - anchor.a - len(sent) // 4)
    hi = min(len(ix.tokens), anchor.b + (len(sent) - anchor.a) + len(sent) // 4 + 1)
    window = ix.tokens[lo:hi]
    blocks = SequenceMatcher(None, sent, window, autojunk=False).get_matching_blocks()
    matched = sum(b.size for b in blocks)
    first = next((b.b for b in blocks if b.size), 0)
    return matched / len(sent), lo + first


def match_sentence(sentence: str, passages: Sequence[_Indexed]) -> SentenceMatch:
    sent = words(sentence)
    best = SentenceMatch(sentence, 0.0)
    for ix in passages:
        score, tok = _best_in(sent, ix)
        if score > best.score:
            pos = ix.starts[tok] if ix.starts else 0
            end_tok = min(len(ix.tokens), tok + len(sent))
            best = SentenceMatch(
                sentence, round(score, 3), ix.passage.source, ix.passage.label,
                ix.passage.offset + pos,
                " ".join(ix.tokens[tok:end_tok]),
            )
    return best


@dataclass
class QuoteMatch:
    """The verdict for one quote against one body of source text."""
    sentences: list[SentenceMatch] = field(default_factory=list)

    @property
    def status(self) -> str:
        found = [s.found for s in self.sentences]
        if found and all(found):
            return VERIFIED
        return PARTIAL if any(found) else NOT_FOUND

    @property
    def spliced(self) -> bool:
        """Found sentences sit in separate passages of the source.

        Separate means another document, out of order, or more than
        `SPLICE_GAP_CHARS` after the previous found sentence.
        """
        hits = [s for s in self.sentences if s.found and s.position is not None]
        for prev, cur in zip(hits, hits[1:], strict=False):
            if cur.source != prev.source:
                return True
            gap = cur.position - prev.position  # type: ignore[operator]
            if gap < 0 or gap - len(prev.matched_text) > SPLICE_GAP_CHARS:
                return True
        return False

    @property
    def misses(self) -> list[str]:
        return [s.sentence for s in self.sentences if not s.found]


def match_quote(quote: str, passages: Iterable[Passage]) -> QuoteMatch:
    """Match each sentence of `quote` against `passages`, best passage wins."""
    indexed = [_index(p) for p in passages]
    return QuoteMatch([match_sentence(s, indexed) for s in split_sentences(quote)])


def merge(*results: QuoteMatch) -> QuoteMatch:
    """Per sentence, keep the best match across several checks of one quote.

    For combining a snippet check with a full-text check of the same paper:
    a sentence found by either is found. All results must come from the same
    quote (same sentence split).
    """
    out = []
    for group in zip(*(r.sentences for r in results), strict=True):
        out.append(max(group, key=lambda s: s.score))
    return QuoteMatch(out)
