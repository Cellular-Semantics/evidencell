"""Check stored quotes against their report and their paper (#266, #143).

`just verify-quotes REGION [...]`. For each selected quote, cheapest first:

1. **Offline checks.** Every quote: author-year citations the attributed
   paper could not make (a later year, or the paper itself), report only.
   DEEPSEARCH_REPORT quotes whose report PDF is on disk: re-parse the report
   and find the quote. Not there at all is `NOT_IN_REPORT` (the extraction
   invented or rewrote it); there as the report's own narrative is
   `REPORT_PROSE`; quoted from another paper is `ATTRIBUTION_MISMATCH`.
   Recorded as `extraction_issue`.
2. **Snippets** in the attributed paper: one search for the whole quote,
   then one per sentence it did not find. Every sentence found: `VERIFIED`
   against EMBEDDED_SNIPPET_SEARCH, done.
3. **Snippets in the report's other papers** (`--find-source`, off by
   default), for sentences that missed. A hit is a misattribution candidate,
   listed in the run report only, with the layer's yield.
4. **Full text** through paper-access, for quotes still not verified: the
   verdict (`VERIFIED` / `PARTIAL` / `NOT_FOUND`) comes from the whole paper.
   Snippet hits count only beside PDF-extracted text, which can garble a
   passage the snippet index holds intact.

A snippet miss alone never makes a quote NOT_FOUND: the index may lack the
passage, or split it across windows. Without full text, such a quote stays
PENDING and is listed as unconfirmed. Only a paper with no indexed body,
whose full text was looked for and has no route, is UNCHECKABLE. Matching is
`quote_match`.

Writes the verdict onto each quote (status, verified_against, verified_on,
spliced, extraction_issue), the paper's licence when full text declared one,
and a run report in a new directory per run: `verify_report.json`
(everything, per quote) and `verify_summary.md` (counts and the lists a
reviewer needs). Snippet results are cached by quote key under
`references_cache/verify/`; the key hashes the text, so a cached result never
goes stale. A quote that fails (an unreadable report, say) is recorded as an
error and the run goes on.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any

from evidencell import asta_snippets as snip
from evidencell._refs_models import ExtractionIssue, QuoteStatus, SourceMethod
from evidencell.paths import repo_root
from evidencell.quote_match import (
    PARTIAL,
    PARTICLES,
    VERIFIED,
    Indexed,
    Passage,
    QuoteMatch,
    author_year_citations,
    index_passages,
    match_quote,
    merge,
    split_sentences,
)
from evidencell.references import (
    load_papers,
    load_quotes,
    record_verification,
    set_paper_license,
    store_exists,
)

CACHE_DIR = Path("references_cache") / "verify"
# Snippets asked for per search. The attributed paper's best few windows are
# enough to find a verbatim sentence; more only adds near-misses.
SNIPPETS_PER_SENTENCE = 10
# paper-access route meaning no source of the paper's text was found.
NO_ROUTE = "none"
# Seconds between snippet requests. The shared key allows about one request
# a second; a whole region is thousands of sentences, so pace rather than
# lean on 429 retries.
MIN_INTERVAL = 1.1
# Report quotes that may already rest on a weak check: re-check by default.
_UNCHECKED = {QuoteStatus.PENDING.value}


# ── selection ────────────────────────────────────────────────────────────────

@dataclass
class Target:
    region: str
    corpus_id: str
    key: str
    quote: dict


def select(root: Path, region: str, *, added_by: str | None = None,
           corpus_id: str | None = None, keys: Iterable[str] = (),
           recheck: bool = False) -> list[Target]:
    """Quotes to check. By default those not yet checked by a recorded check:
    PENDING, and VERIFIED against UNRECORDED (a legacy mark nothing backs).
    `recheck` takes every quote matching the other filters."""
    refs = root / "references" / region
    if not store_exists(refs):
        raise ValueError(f"no reference store for region '{region}'")
    wanted = set(keys)
    out = []
    for key, q in sorted(load_quotes(refs).items()):
        cid = key.split("_")[0]
        if wanted and key not in wanted:
            continue
        if corpus_id and cid != corpus_id:
            continue
        if added_by and q.get("added_by") != added_by:
            continue
        unchecked = (q.get("status") in _UNCHECKED
                     or q.get("verified_against") == SourceMethod.UNRECORDED.value)
        if not (recheck or wanted or unchecked):
            continue
        out.append(Target(region, cid, key, q))
    return out


# ── layer 1: offline checks ──────────────────────────────────────────────────

@dataclass
class Report:
    """A deepsearch report re-read: its quote blocks, its whole text, and its
    prose (the whole text less quote-styled spans)."""
    quotes: list[Passage]          # source = the author key it is credited to
    text: str
    prose: str
    _indexed: dict[str, list[Indexed]] = field(default_factory=dict, repr=False)

    def indexed(self, part: str) -> list[Indexed]:
        """`quotes`, `text` or `prose`, indexed once per report."""
        if part not in self._indexed:
            src = (self.quotes if part == "quotes"
                   else [Passage(getattr(self, part), source="report")])
            self._indexed[part] = index_passages(src)
        return self._indexed[part]


def read_report(pdf: Path) -> Report:
    import fitz  # pymupdf

    from evidencell.extract_asta_report import Span, _is_quote_span, extract_asta_report

    ex = extract_asta_report(pdf)
    blocks = [Passage(q.text, source=ak, label=q.section)
              for ak, aq in ex.extracted_quotes.items() for q in aq.quotes]
    text, prose = [], []
    with fitz.open(pdf) as doc:
        for page_num, page in enumerate(doc):
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    spans = line["spans"]
                    text.append("".join(sp["text"] for sp in spans))
                    prose.append("".join(
                        " " if _is_quote_span(Span(sp["text"], sp["size"],
                                                   bool(sp["flags"] & 2), page_num))
                        else sp["text"] for sp in spans))
    return Report(blocks, "\n".join(text), "\n".join(prose))


_NOT_NAMES = {"and", "al", "et"} | PARTICLES


def _fold(s: str) -> str:
    import unicodedata

    return "".join(c for c in unicodedata.normalize("NFKD", s)
                   if not unicodedata.combining(c)).lower()


def _key_sig(author_key: str) -> tuple[set[str], str]:
    toks = re.findall(r"[a-z]+|\d{4}", _fold(author_key))
    years = [t for t in toks if t.isdigit()]
    names = {t for t in toks if not t.isdigit() and t not in _NOT_NAMES}
    return names, (years[0] if years else "")


def same_paper(report_key: str, paper_keys: Iterable[str]) -> bool:
    """A report's author key ("van Hooft et al., 2000") names this paper.

    A shared surname (name particles such as "van" are not surnames), and the
    same year when both keys give one.
    """
    names, year = _key_sig(report_key)
    for k in paper_keys:
        n2, y2 = _key_sig(k)
        if names & n2 and (not year or not y2 or year == y2):
            return True
    return False


def report_issue(text: str, report: Report, paper_keys: list[str]) -> dict:
    """Layer 1. `issue` is None when the report quotes this text from this
    paper, and when the text is in the report but in neither a parsed quote
    block nor the prose (the parser missed a block: `parser_missed`)."""
    in_blocks = match_quote(text, report.indexed("quotes"))
    credited = sorted({s.source for s in in_blocks.sentences if s.found})
    if in_blocks.status == VERIFIED:
        foreign = [k for k in credited if not same_paper(k, paper_keys)]
        issue = ExtractionIssue.ATTRIBUTION_MISMATCH.value if foreign else None
        return {"issue": issue, "credited_to": credited}
    with_prose = merge(in_blocks, match_quote(text, report.indexed("prose")))
    if with_prose.status == VERIFIED:
        return {"issue": ExtractionIssue.REPORT_PROSE.value, "credited_to": credited,
                "scores": [s.score for s in with_prose.sentences]}
    whole = merge(in_blocks, match_quote(text, report.indexed("text")))
    if whole.status == VERIFIED:
        return {"issue": None, "credited_to": credited, "parser_missed": True}
    return {"issue": ExtractionIssue.NOT_IN_REPORT.value, "credited_to": credited,
            "scores": [s.score for s in whole.sentences]}


def anachronism(text: str, paper: dict) -> dict | None:
    """Author-year citations the attributed paper could not make. Report only.

    A paper of year Y cannot cite work from after Y (CERTAIN two or more
    years later, PROBABLE one year: in press, or online before print), and
    does not cite itself by author and year. Either way the text is from
    another paper: one that cites, or sits beside, the attributed one.
    """
    if not paper.get("year"):
        return None
    year = int(paper["year"])
    cites = author_year_citations(text)
    late = sorted({(a, y) for a, y in cites if y > year})
    first = sorted(_key_sig((paper.get("author_keys") or [""])[0])[0])
    own = sorted({(a, y) for a, y in cites
                  if y == year and first and _key_sig(a)[0] & set(first)})
    if not late and not own:
        return None
    out: dict[str, Any] = {"paper_year": year}
    if late:
        out["late_citations"] = [f"{a}, {y}" for a, y in late]
        out["severity"] = "CERTAIN" if max(y for _, y in late) - year >= 2 else "PROBABLE"
    if own:
        out["self_citations"] = [f"{a}, {y}" for a, y in own]
    return out


# ── layers 2 and 3: snippets ─────────────────────────────────────────────────

SnippetSearch = Callable[[str, list[str]], list[dict]]


def snippet_search(key: str, *, interval: float = MIN_INTERVAL) -> SnippetSearch:
    import time

    last = [0.0]

    def get(url: str, k: str) -> Any:
        wait = last[0] + interval - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        try:
            # More and longer retries than a one-off fetch: a sweep that
            # aborts on a burst of 429s wastes everything after it.
            return snip._get_json(url, k, retries=7)
        finally:
            last[0] = time.monotonic()

    def run(query: str, corpus_ids: list[str]) -> list[dict]:
        data, _ = snip.search(query[:snip.MAX_QUERY_CHARS], corpus_ids,
                              key=key, limit=SNIPPETS_PER_SENTENCE, get=get)
        return data
    return run


def _passages(records: Iterable[dict]) -> list[Passage]:
    out = []
    for r in records:
        s = r.get("snippet") or {}
        if s.get("snippetKind") == "title":
            continue
        out.append(Passage(
            s.get("text") or "",
            offset=int((s.get("snippetOffset") or {}).get("start") or 0),
            source=str((r.get("paper") or {}).get("corpusId") or ""),
            label=s.get("section") or "",
            kind=s.get("snippetKind") or "",
            frame="snippet",
        ))
    return out


class Cache:
    """Per-quote cache of network results, keyed by quote key (a content hash)."""

    def __init__(self, root: Path, *, refresh: bool = False) -> None:
        self.dir = root / CACHE_DIR
        self.refresh = refresh

    def load(self, key: str) -> dict:
        """Cached parts for this quote; {} when refreshing. An unreadable
        cache file is a cache miss: it holds nothing that cannot be fetched
        again."""
        path = self.dir / f"{key}.json"
        if self.refresh or not path.exists():
            return {}
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}

    def save(self, key: str, part: str, value: Any) -> None:
        path = self.dir / f"{key}.json"
        data = {}
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                data = {}
        data[part] = value
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def search_quote(key: str, text: str, corpus_id: str, search: SnippetSearch,
                 cache: Cache) -> tuple[dict, int]:
    """Snippets for one quote in its paper: one search for the whole quote,
    then one per sentence that search did not find. Returns the cache entry
    and the number of searches made (0 when all were cached)."""
    query = " ".join(split_sentences(text))
    entry = cache.load(key).get("snippets")
    made = 0
    if not isinstance(entry, dict) or entry.get("query") != query:
        entry = {"query": query, "quote": search(query, [corpus_id]), "sentences": {}}
        made += 1
    misses = match_quote(text, _passages(entry["quote"])).misses
    per = entry.get("sentences") or {}
    for s in misses:
        if s not in per:
            per[s] = search(s, [corpus_id])
            made += 1
    entry["sentences"] = {s: per[s] for s in misses}
    if made:
        cache.save(key, "snippets", entry)
    return entry, made


def find_source(key: str, misses: list[str], others: list[str], search: SnippetSearch,
                cache: Cache) -> tuple[dict[str, list[dict]], int]:
    """Layer 3: each missed sentence searched in the report's other papers."""
    entry = cache.load(key).get("cross")
    if not isinstance(entry, dict) or sorted(entry) != sorted(misses):
        entry = {s: search(s, others) for s in misses}
        cache.save(key, "cross", entry)
        return entry, len(misses)
    return entry, 0


# ── layer 4: full text ───────────────────────────────────────────────────────

FullTextFetch = Callable[[str, str], "snip.FullText"]


@dataclass
class FullTextDoc:
    """One paper's full text, fetched and indexed once per run."""
    ft: snip.FullText
    passages: list[Indexed] | None = None     # None: no usable text
    error: str = ""                           # text there but unreadable


def fulltext_passages(ft: snip.FullText) -> list[Passage]:
    assert ft.path is not None
    paras = (snip.text_paragraphs(ft.path) if ft.source_method == snip.SOURCE_PDF_FULLTEXT
             else snip.jats_paragraphs(ft.path))
    out, offset = [], 0
    for title, text in paras:
        out.append(Passage(text, offset=offset, source=ft.corpus_id, label=title,
                           kind="fulltext", frame="fulltext"))
        offset += len(text) + 1
    return out


def load_fulltext(ft: snip.FullText) -> FullTextDoc:
    if ft.path is None or not ft.source_method:
        return FullTextDoc(ft)
    try:
        return FullTextDoc(ft, index_passages(fulltext_passages(ft)))
    except (OSError, ValueError, SyntaxError) as exc:   # ParseError is a SyntaxError
        return FullTextDoc(ft, error=f"text unreadable: {type(exc).__name__}: {exc}")


# ── one quote ────────────────────────────────────────────────────────────────

@dataclass
class Outcome:
    key: str
    corpus_id: str
    source_method: str
    before: dict
    layers: dict = field(default_factory=dict)
    result: dict = field(default_factory=dict)     # fields to write; {} = none
    unconfirmed: bool = False
    candidates: list[dict] = field(default_factory=list)
    license: str | None = None
    error: str | None = None


def _sentence_rows(m: QuoteMatch) -> list[dict]:
    return [{"sentence": s.sentence, "score": s.score, "found": s.found,
             "section": s.label, "kind": s.kind} for s in m.sentences]


def check_quote(t: Target, *, paper: dict, report: Report | None,
                report_skipped: str | None = None,
                run_corpus: list[str] | None = None,
                search: SnippetSearch | None,
                fulltext: Callable[[str, str], FullTextDoc] | None, cache: Cache,
                today: str) -> Outcome:
    """Check one quote. `report_skipped` says why a DEEPSEARCH_REPORT quote's
    report is not re-read; `run_corpus` (layer 3) is None unless asked for."""
    q = t.quote
    text = q.get("text") or ""
    method = q.get("source_method") or ""
    out = Outcome(t.key, t.corpus_id, method,
                  {k: q.get(k) for k in ("status", "verified_against", "spliced",
                                         "extraction_issue") if q.get(k) is not None})
    result: dict[str, Any] = {}

    # 1. offline: anachronism, then the report
    anach = anachronism(text, paper)
    if anach:
        out.layers["anachronism"] = anach
    if method == SourceMethod.DEEPSEARCH_REPORT.value:
        if report is not None:
            r = report_issue(text, report, list(paper.get("author_keys") or []))
            out.layers["report"] = r
            result["extraction_issue"] = r["issue"]       # None clears an old one
        else:
            out.layers["report"] = {"skipped": report_skipped or "no report"}

    if search is None:
        out.result = result
        return out

    # 2. snippets in the attributed paper
    hits, made = search_quote(t.key, text, t.corpus_id, search, cache)
    records = hits["quote"] + [r for rs in hits["sentences"].values() for r in rs]
    snip_match = match_quote(text, _passages(records))
    body_indexed = any((r.get("snippet") or {}).get("snippetKind") == "body"
                       for r in records)
    out.layers["snippets"] = {"status": snip_match.status, "body_indexed": body_indexed,
                              "searches": made, "sentences": _sentence_rows(snip_match)}
    if snip_match.status == VERIFIED:
        result.update(status=QuoteStatus.VERIFIED.value,
                      verified_against=SourceMethod.EMBEDDED_SNIPPET_SEARCH.value,
                      verified_on=today, spliced=snip_match.spliced or None)
        out.result = result
        return out

    # 3. the report's other papers, for the sentences that missed (opt-in)
    others = [c for c in (run_corpus or []) if c != t.corpus_id]
    if run_corpus is not None:
        misses = snip_match.misses
        layer: dict[str, Any] = {"sentences": len(misses), "searches": 0, "candidates": 0}
        if not others:
            layer["skipped"] = "no other papers in the run"
        elif misses:
            cross, layer["searches"] = find_source(t.key, misses, others, search, cache)
            cm = match_quote(" ".join(f"{s}." for s in misses),
                             _passages(r for rs in cross.values() for r in rs))
            titles = {str((r.get("paper") or {}).get("corpusId")): (r.get("paper") or {}).get("title")
                      for rs in cross.values() for r in rs}
            out.candidates = [{"sentence": s.sentence, "corpus_id": s.source,
                               "title": titles.get(s.source), "score": s.score,
                               "section": s.label, "kind": s.kind}
                              for s in cm.sentences if s.found]
            layer["candidates"] = len(out.candidates)
        out.layers["find_source"] = layer

    # 4. full text
    ft = None
    ident = (f"PMID:{paper['pmid']}" if paper.get("pmid")
             else f"DOI:{paper['doi']}" if paper.get("doi") else "")
    if fulltext is None:
        out.layers["fulltext"] = {"reason": "full text not requested"}
    elif not ident:
        out.layers["fulltext"] = {"reason": "no PMID or DOI"}
    else:
        doc = fulltext(t.corpus_id, ident)
        ft = doc.ft
        out.layers["fulltext"] = {"route": ft.route, "source_method": ft.source_method,
                                  "reason": doc.error or ft.reason}
        out.license = ft.licence
        if doc.passages is not None:
            ft_match = match_quote(text, doc.passages)
            verdict = ft_match
            if ft.source_method == snip.SOURCE_PDF_FULLTEXT:
                # PDF extraction can garble what the snippet index holds
                # intact. The two place text in different frames, so
                # `spliced` compares positions only within each.
                verdict = merge(snip_match, ft_match)
                out.layers["fulltext"]["from_snippets"] = [
                    s.sentence for s, f in zip(snip_match.sentences, ft_match.sentences,
                                               strict=True)
                    if s.found and not f.found]
            out.layers["fulltext"].update(status=ft_match.status,
                                          sentences=_sentence_rows(ft_match))
            result.update(status=verdict.status, verified_against=ft.source_method,
                          verified_on=today, spliced=verdict.spliced or None)
            out.result = result
            return out

    # Only a search that found no route to the text, for a paper whose body
    # is not indexed either, shows there is nothing to check against.
    if (ft is not None and ft.route == NO_ROUTE and not body_indexed
            and snip_match.status != PARTIAL):
        result.update(status=QuoteStatus.UNCHECKABLE.value, verified_against=None,
                      verified_on=today, spliced=None)
    else:
        out.unconfirmed = True
    out.result = result
    return out


# ── a run ────────────────────────────────────────────────────────────────────

class Aborted(Exception):
    """The run stopped early: the snippet API gave out, or it was
    interrupted. Carries the outcomes so far, which are already written
    (unless a dry run) and go into the run report."""

    def __init__(self, outcomes: list[Outcome], total: int, reason: str) -> None:
        super().__init__(reason)
        self.outcomes, self.total, self.reason = outcomes, total, reason


def _run_corpus(root: Path, added_by: str | None) -> list[str]:
    """The corpus IDs of a run's report, for layer 3. Raises if the run's
    `pdf_corpus_ids.json` cannot be read."""
    if not added_by:
        return []
    for f in sorted(root.glob(f"research/*/{added_by}/pdf_corpus_ids.json")):
        try:
            return [str(c).replace("CorpusId:", "") for c in json.loads(f.read_text())]
        except (json.JSONDecodeError, OSError) as exc:
            raise ValueError(f"unreadable {f.relative_to(root)}: {exc}") from exc
    return []


@dataclass
class _ReportRead:
    report: Report | None = None
    skipped: str | None = None     # why there is no report to re-read
    error: str | None = None       # there is one, and it cannot be read


def _read_source(root: Path, region: str, sid: str) -> _ReportRead:
    rec = root / "references" / region / "sources" / f"{sid}.json"
    if not rec.exists():
        return _ReportRead(skipped=f"no source record {rec.relative_to(root)}")
    try:
        path = json.loads(rec.read_text(encoding="utf-8")).get("path")
    except (json.JSONDecodeError, OSError) as exc:
        return _ReportRead(error=f"unreadable source record {sid}: {exc}")
    if not path:
        return _ReportRead(skipped=f"source record {sid} names no path")
    if not (root / path).exists():
        return _ReportRead(skipped=f"report not on disk: {path}")
    try:
        return _ReportRead(read_report(root / path))
    except Exception as exc:
        return _ReportRead(error=f"report {path} unreadable: {type(exc).__name__}: {exc}")


def _report_for(root: Path, region: str, quote: dict,
                cache: dict[tuple[str, str], _ReportRead]) -> tuple[Report | None, str | None]:
    """The quote's report, or None and why not. Raises if the report or its
    record is there but cannot be read; read once per report, so every quote
    from it gets the same error."""
    sid = quote.get("source_document")
    if not sid:
        return None, "no source_document"
    if (region, sid) not in cache:
        cache[(region, sid)] = _read_source(root, region, sid)
    got = cache[(region, sid)]
    if got.error:
        raise RuntimeError(got.error)
    return got.report, got.skipped


def run(targets: list[Target], *, root: Path, search: SnippetSearch | None,
        fulltext: FullTextFetch | None, write: bool, refresh: bool = False,
        find_sources: bool = False, today: str | None = None,
        progress: Callable[[str], None] = lambda _: None,
        ) -> list[Outcome]:
    today = today or date.today().isoformat()
    cache = Cache(root, refresh=refresh)
    reports: dict[tuple[str, str], _ReportRead] = {}
    papers: dict[str, dict[str, dict]] = {}
    docs: dict[str, FullTextDoc] = {}

    def ft_fetch(cid: str, ident: str) -> FullTextDoc:
        if cid not in docs:
            assert fulltext is not None
            docs[cid] = load_fulltext(fulltext(cid, ident))
        return docs[cid]

    outcomes: list[Outcome] = []
    for i, t in enumerate(targets, 1):
        refs = root / "references" / t.region
        try:
            if t.region not in papers:
                papers[t.region] = load_papers(refs)
            paper = papers[t.region].get(t.corpus_id, {})
            report, skipped = (None, None)
            if t.quote.get("source_method") == SourceMethod.DEEPSEARCH_REPORT.value:
                report, skipped = _report_for(root, t.region, t.quote, reports)
            o = check_quote(
                t, paper=paper, report=report, report_skipped=skipped,
                run_corpus=(_run_corpus(root, t.quote.get("added_by"))
                            if find_sources else None),
                search=search, fulltext=ft_fetch if fulltext is not None else None,
                cache=cache, today=today)
            if write and o.result:
                record_verification(refs, t.corpus_id, t.key, o.result)
            if write and o.license and t.corpus_id in papers[t.region]:
                set_paper_license(refs, t.corpus_id, o.license)
        except snip.SnippetFetchError as exc:
            raise Aborted(outcomes, len(targets), str(exc)) from None
        except KeyboardInterrupt:
            raise Aborted(outcomes, len(targets), "interrupted") from None
        except Exception as exc:
            # One bad quote (an unreadable report, a parse failure) must not
            # cost the rest of the run, nor the report of what was done.
            o = Outcome(t.key, t.corpus_id, t.quote.get("source_method") or "", {},
                        error=f"{type(exc).__name__}: {exc}")
        outcomes.append(o)
        status = ("ERROR" if o.error else
                  o.result.get("status", "unconfirmed" if o.unconfirmed else "-"))
        progress(f"[{i}/{len(targets)}] {t.key}: {status}")
    return outcomes


# ── run report ───────────────────────────────────────────────────────────────

def find_source_yield(outcomes: list[Outcome]) -> dict | None:
    """What layer 3 cost and found this run; None if it did not run."""
    layers = [o.layers["find_source"] for o in outcomes if "find_source" in o.layers]
    if not layers:
        return None
    return {"quotes": len(layers),
            "sentences": sum(x["sentences"] for x in layers),
            "searches": sum(x["searches"] for x in layers),
            "candidates": sum(x["candidates"] for x in layers),
            "quotes_with_candidates": sum(1 for x in layers if x["candidates"])}


def summary(outcomes: list[Outcome], *, region: str, args: str) -> str:
    status = Counter("error" if o.error else
                     o.result.get("status") or ("unconfirmed" if o.unconfirmed else "not checked")
                     for o in outcomes)
    against = Counter(o.result.get("verified_against") for o in outcomes
                      if o.result.get("verified_against"))
    issues = Counter(o.result.get("extraction_issue") for o in outcomes
                     if o.result.get("extraction_issue"))
    searches = sum((o.layers.get("snippets") or {}).get("searches", 0) for o in outcomes)
    lines = [f"# Quote verification: {region}", "", f"`verify-quotes {args}`", "",
             f"{len(outcomes)} quotes checked; {searches} snippet searches in the "
             f"attributed papers (cached ones not counted).", "",
             "| Result | Quotes |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in status.most_common()]
    if against:
        lines += ["", "Verified against: " + ", ".join(f"{k} {v}" for k, v in against.most_common())]
    if issues:
        lines += ["", "Extraction issues: " + ", ".join(f"{k} {v}" for k, v in issues.most_common())]
    y = find_source_yield(outcomes)
    if y:
        lines += ["", f"Find-source (layer 3): {y['searches']} searches for {y['sentences']} "
                      f"missed sentences of {y['quotes']} quotes; {y['candidates']} "
                      f"candidate(s) in {y['quotes_with_candidates']} quote(s)."]

    def section(title: str, rows: list[Outcome], detail: Callable[[Outcome], str]) -> None:
        if rows:
            lines.extend(["", f"## {title} ({len(rows)})", ""])
            lines.extend(f"- `{o.key}` {detail(o)}" for o in rows)

    def weakest(o: Outcome) -> str:
        layer = o.layers.get("fulltext") or {}
        if "sentences" not in layer:
            layer = o.layers.get("snippets") or {}
        missed = [s for s in layer.get("sentences", []) if not s["found"]]
        return "; ".join(f"{s['score']:.2f} \"{s['sentence'][:90]}\"" for s in missed[:2])

    def anach(o: Outcome) -> str:
        a = o.layers["anachronism"]
        parts = []
        if a.get("late_citations"):
            parts.append(f"{a['severity']}: cites {'; '.join(a['late_citations'])} "
                         f"(paper {a['paper_year']})")
        if a.get("self_citations"):
            parts.append(f"cites itself: {'; '.join(a['self_citations'])}")
        return "; ".join(parts)

    section("Errors", [o for o in outcomes if o.error], lambda o: str(o.error))
    section("NOT_FOUND", [o for o in outcomes if o.result.get("status") == "NOT_FOUND"], weakest)
    section("PARTIAL", [o for o in outcomes if o.result.get("status") == "PARTIAL"], weakest)
    section("Anachronistic or self citations (not written to the store)",
            [o for o in outcomes if "anachronism" in o.layers], anach)
    section("Misattribution candidates", [o for o in outcomes if o.candidates],
            lambda o: "; ".join(f"→ {c['corpus_id']} ({c['score']:.2f}) {str(c['title'])[:60]}"
                                for c in o.candidates))
    section("Extraction issues", [o for o in outcomes if o.result.get("extraction_issue")],
            lambda o: f"{o.result['extraction_issue']}; report credits "
                      f"{', '.join(o.layers['report'].get('credited_to') or ['nothing'])}")
    section("In the report, but in no parsed quote block", [
        o for o in outcomes if (o.layers.get("report") or {}).get("parser_missed")],
        lambda o: "no extraction_issue recorded")
    section("Report not re-read", [
        o for o in outcomes if (o.layers.get("report") or {}).get("skipped")],
        lambda o: o.layers["report"]["skipped"])
    section("Spliced", [o for o in outcomes if o.result.get("spliced")],
            lambda o: f"{o.result.get('status')} against {o.result.get('verified_against')}")
    section("Unconfirmed (snippets missed, no full text)", [o for o in outcomes if o.unconfirmed],
            lambda o: f"{(o.layers.get('fulltext') or {}).get('reason') or '?'}; {weakest(o)}")
    section("UNCHECKABLE", [o for o in outcomes if o.result.get("status") == "UNCHECKABLE"],
            lambda o: (o.layers.get("fulltext") or {}).get("reason") or "")
    return "\n".join(lines) + "\n"


REPORT_FILES = ("verify_report.json", "verify_summary.md")


def default_run_dir(root: Path, region: str, now: datetime | None = None) -> Path:
    """A new directory per run: a re-run the same day must not overwrite the
    report of the one before."""
    return root / "research" / region / f"verify_{(now or datetime.now()):%Y%m%d_%H%M%S}"


def write_report(outcomes: list[Outcome], out_dir: Path, *, region: str, args: str) -> None:
    """Write the run report. Refuses a directory that already holds one: a
    run report is a snapshot, never overwritten."""
    taken = [f for f in REPORT_FILES if (out_dir / f).exists()]
    if taken:
        raise FileExistsError(f"{out_dir} already holds a run report ({', '.join(taken)})")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "verify_report.json").write_text(json.dumps(
        {"region": region, "args": args, "find_source": find_source_yield(outcomes),
         "quotes": [o.__dict__ for o in outcomes]},
        indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "verify_summary.md").write_text(
        summary(outcomes, region=region, args=args), encoding="utf-8")


# ── CLI ──────────────────────────────────────────────────────────────────────

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="verify-quotes",
        description="Check stored quotes against their report and their paper.")
    ap.add_argument("region")
    ap.add_argument("--added-by", help="only quotes added by this run (its research/ dir name)")
    ap.add_argument("--corpus-id", help="only quotes from this paper")
    ap.add_argument("--key", action="append", default=[], help="only this quote (repeatable)")
    ap.add_argument("--recheck", action="store_true",
                    help="include quotes already checked by a recorded check")
    ap.add_argument("--limit", type=int, help="check at most N quotes (trials)")
    ap.add_argument("--report-only", action="store_true",
                    help="layer 1 only: re-read reports, no network")
    ap.add_argument("--find-source", action="store_true",
                    help="layer 3: search the report's other papers for sentences "
                         "the attributed paper missed (off by default; yield is reported)")
    ap.add_argument("--no-fulltext", action="store_true", help="skip layer 4")
    ap.add_argument("--no-pdf", action="store_true", help="full text from JATS only")
    ap.add_argument("--refresh", action="store_true", help="ignore cached snippet results")
    ap.add_argument("--dry-run", action="store_true", help="write the run report, not the store")
    ap.add_argument("--out", type=Path, help="run report directory, new or empty "
                    "(default research/{region}/verify_{date}_{time}/)")
    args = ap.parse_args(argv)

    root = repo_root()
    out = args.out or default_run_dir(root, args.region)
    taken = [f for f in REPORT_FILES if (out / f).exists()]
    if taken:
        print(f"ERROR: {out} already holds a run report; give a new --out.", file=sys.stderr)
        return 1
    try:
        targets = select(root, args.region, added_by=args.added_by,
                         corpus_id=args.corpus_id, keys=args.key, recheck=args.recheck)
        if args.limit:
            targets = targets[:args.limit]
        search = None if args.report_only else snippet_search(snip.api_key())
    except (ValueError, snip.SnippetFetchError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    fulltext = None
    if not (args.report_only or args.no_fulltext):
        store = root / snip.FULLTEXT_STORE
        allow_pdf = not args.no_pdf

        def fulltext(cid: str, ident: str) -> snip.FullText:
            return snip.fetch_fulltext(cid, ident, store, allow_pdf)

    print(f"{len(targets)} quotes to check in {args.region}.", file=sys.stderr)
    rc = 0
    try:
        outcomes = run(targets, root=root, search=search, fulltext=fulltext,
                       write=not args.dry_run, refresh=args.refresh,
                       find_sources=args.find_source,
                       progress=lambda m: print(m, file=sys.stderr))
    except Aborted as exc:
        outcomes, rc = exc.outcomes, 1
        print(f"ERROR: {exc.reason}. Stopped after {len(outcomes)} of {exc.total} "
              f"quotes; the report covers those. Re-run the same command to "
              f"continue: checked quotes are skipped unless --recheck, and "
              f"cached snippets are reused.", file=sys.stderr)
    argstr = " ".join(argv if argv is not None else sys.argv[1:])
    write_report(outcomes, out, region=args.region, args=argstr)
    print(summary(outcomes, region=args.region, args=argstr))
    print(f"Run report: {out}", file=sys.stderr)
    errors = sum(1 for o in outcomes if o.error)
    if errors:
        print(f"ERROR: {errors} quote(s) could not be checked; see Errors in the "
              f"run report.", file=sys.stderr)
        rc = 1
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
