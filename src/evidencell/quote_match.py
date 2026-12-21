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

Scoring. Text is reduced to lowercase word tokens (punctuation and control
characters dropped, ligatures undone, and words joined across a hyphen, so
PDF-extracted text compares fairly with JATS). A sentence's score is the fraction of its words matched,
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
# Control characters, \x00 above all: report extraction turns glyphs it
# cannot map ("∼", "−", "→", "+") into them. They carry nothing and must not
# reach a snippet query.
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
# A hyphen or dash between word characters, with any space after it. Joined
# on both sides of every comparison: a line break leaves "neu- rons" (with a
# space, once whitespace is collapsed) or "cell-\ntype", and whether to join
# cannot be told from the text, but joining always gives one token stream for
# "neurons", "neu- rons", "cell-type" and "cell- type" alike.
_HYPHEN_JOIN = re.compile(r"(\w)[-\u00ad\u2010\u2011\u2013\u2212]\s*(?=\w)")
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


def clean(text: str) -> str:
    """Replace control characters with a space."""
    return _CONTROL.sub(" ", text)


def normalise(text: str) -> str:
    """Lowercase, drop control characters, undo ligatures, join words across
    a hyphen, collapse space."""
    text = clean(text)
    for lig, rep in _LIGATURES.items():
        text = text.replace(lig, rep)
    text = _HYPHEN_JOIN.sub(r"\1", text)
    text = text.replace("\u00ad", "")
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
    quote = " ".join(strip_citations(clean(quote)).split())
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
    different paper is never mistaken for an adjacent one. `frame` names what
    `offset` counts in: offsets in different frames of one document (snippet
    offsets and positions in extracted full text, say) cannot be compared.
    `label` is the section, `kind` the sort of passage (body, abstract, ...).
    """
    text: str
    offset: int = 0
    source: str = ""
    label: str = ""
    kind: str = ""
    frame: str = ""


@dataclass
class Indexed:
    """A passage tokenised once, for matching any number of sentences."""
    passage: Passage
    tokens: list[str]
    starts: list[int]        # char offset (in normalised text) of each token
    _matcher: SequenceMatcher | None = field(default=None, repr=False)

    def matcher(self) -> SequenceMatcher:
        """One matcher per passage: the passage side is indexed once."""
        if self._matcher is None:
            self._matcher = SequenceMatcher(None, [], self.tokens, autojunk=False)
        return self._matcher


def _index(p: Passage) -> Indexed:
    norm = normalise(strip_citations(p.text))
    toks, starts = [], []
    for m in _WORD.finditer(norm):
        toks.append(m.group())
        starts.append(m.start())
    return Indexed(p, toks, starts)


def index_passages(passages: Iterable[Passage | Indexed]) -> list[Indexed]:
    """Index passages once, to match many quotes against them."""
    return [p if isinstance(p, Indexed) else _index(p) for p in passages]


@dataclass
class SentenceMatch:
    sentence: str
    score: float
    source: str = ""
    label: str = ""
    position: int | None = None      # char position in the source document
    matched_text: str = ""
    kind: str = ""
    frame: str = ""

    @property
    def found(self) -> bool:
        return self.score >= PASS_SCORE


def _best_in(sent: list[str], ix: Indexed) -> tuple[float, int]:
    """Best score of `sent` in one passage, and the token index it starts at."""
    if not sent or not ix.tokens:
        return 0.0, 0
    sm = ix.matcher()
    sm.set_seq1(sent)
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


def match_sentence(sentence: str, passages: Sequence[Indexed]) -> SentenceMatch:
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
                ix.passage.kind, ix.passage.frame,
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
        `SPLICE_GAP_CHARS` after the previous found sentence. Two sentences
        placed in different frames of one document cannot be compared, and
        do not count either way.
        """
        hits = [s for s in self.sentences if s.found and s.position is not None]
        for prev, cur in zip(hits, hits[1:], strict=False):
            if cur.source != prev.source:
                return True
            if cur.frame != prev.frame:
                continue
            gap = cur.position - prev.position  # type: ignore[operator]
            if gap < 0 or gap - len(prev.matched_text) > SPLICE_GAP_CHARS:
                return True
        return False

    @property
    def misses(self) -> list[str]:
        return [s.sentence for s in self.sentences if not s.found]


def match_quote(quote: str, passages: Iterable[Passage | Indexed]) -> QuoteMatch:
    """Match each sentence of `quote` against `passages`, best passage wins.

    Pass passages from `index_passages` to match many quotes against the
    same text without re-indexing it.
    """
    indexed = index_passages(passages)
    return QuoteMatch([match_sentence(s, indexed) for s in split_sentences(quote)])


def merge(*results: QuoteMatch) -> QuoteMatch:
    """Per sentence, keep the best match across several checks of one quote.

    For combining a snippet check with a full-text check of the same paper:
    a sentence found by either is found. Give the two checks different
    passage frames, so `spliced` never compares their positions. All results
    must come from the same quote (same sentence split).
    """
    out = []
    for group in zip(*(r.sentences for r in results), strict=True):
        out.append(max(group, key=lambda s: s.score))
    return QuoteMatch(out)


# ── author-year citations ────────────────────────────────────────────────────

# Name particles: lower-case words before a surname ("van Groen", "de la
# Torre"). Never a surname on their own.
PARTICLES = frozenset({"van", "von", "de", "del", "della", "der", "den", "da",
                       "das", "di", "dos", "du", "la", "le", "y"})
_SURNAME = (r"(?:(?:" + "|".join(sorted(PARTICLES)) + r")\s+)*"
            r"[A-Z][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+")
_AUTHORS = rf"{_SURNAME}(?:\s+(?:et\s+al\.?|(?:and|&)\s+{_SURNAME}))?"
_CITE_YEAR = r"(?:18|19|20)\d{2}[a-z]?"
_AUTHOR_YEAR = re.compile(
    rf"(?P<authors>{_AUTHORS})\s*,?\s*\(?\s*(?P<years>{_CITE_YEAR}"
    rf"(?:\s*[,;]\s*{_CITE_YEAR})*)\)?")
# Capitalised words that precede a year without being authors.
_NOT_AUTHORS = frozenset({
    "Figure", "Fig", "Figs", "Table", "Tables", "Supplementary", "Movie", "Video",
    "In", "Since", "By", "From", "Until", "Before", "After", "During", "Between",
    "January", "February", "March", "April", "May", "June", "July", "August",
    "September", "October", "November", "December", "Spring", "Summer", "Autumn",
    "Winter", "Version", "Release", "Atlas", "Ensembl", "GRCm", "GRCh", "Windows",
    "The", "This", "Our", "Its", "As", "At", "On", "Of", "To", "And", "Or",
})


def author_year_citations(text: str) -> list[tuple[str, int]]:
    """(authors, year) for each author-year citation in `text`: "Jones and
    Hendry, 1989", "Jones, 1998, 2001" (two), "Phillips et al. (2019)".

    From the thalamus quote rechecks' anachronism check
    (research/thalamus/quote_provenance_20261203/clasca/).
    """
    out: list[tuple[str, int]] = []
    for m in _AUTHOR_YEAR.finditer(clean(text)):
        authors = m.group("authors").strip()
        first = [w for w in authors.split() if w not in PARTICLES][0].strip("'’-")
        if first in _NOT_AUTHORS or len(first) < 2:
            continue
        out.extend((authors, int(y)) for y in re.findall(r"(?:18|19|20)\d{2}", m.group("years")))
    return out
