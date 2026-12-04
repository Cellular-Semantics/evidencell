"""Check stored quotes against their report and their paper (#266, #143).

`just verify-quotes REGION [...]`. For each selected quote, cheapest first:

1. **Report** (DEEPSEARCH_REPORT quotes whose report PDF is on disk): re-parse
   the report and find the quote. Not there at all is `NOT_IN_REPORT` (the
   extraction invented or rewrote it); there only as the report's narrative
   is `REPORT_PROSE`; quoted from another paper is `ATTRIBUTION_MISMATCH`.
   Recorded as `extraction_issue`.
2. **Snippets** in the attributed paper, one search per sentence. Every
   sentence found: `VERIFIED` against EMBEDDED_SNIPPET_SEARCH, done.
3. **Snippets in the report's other papers**, for sentences that missed. A hit
   is a misattribution candidate, listed in the run report only.
4. **Full text** through paper-access, for quotes still not verified: the
   verdict (`VERIFIED` / `PARTIAL` / `NOT_FOUND`) comes from the whole paper.

A snippet miss alone never makes a quote NOT_FOUND: the index may lack the
passage, or split it across windows. With no full text, such a quote stays
PENDING and is listed as unconfirmed; a paper with no indexed body and no
full text is UNCHECKABLE. Matching is `quote_match`.

Writes the verdict onto each quote (status, verified_against, verified_on,
spliced, extraction_issue), the paper's licence when full text declared one,
and a run report: `verify_report.json` (everything, per quote) and
`verify_summary.md` (counts and the lists a reviewer needs). Snippet and
report results are cached by quote key under `references_cache/verify/`;
the key hashes the text, so a cached result never goes stale.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from evidencell import asta_snippets as snip
from evidencell._refs_models import ExtractionIssue, QuoteStatus, SourceMethod
from evidencell.paths import repo_root
from evidencell.quote_match import (
    PARTIAL,
    Passage,
    QuoteMatch,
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
# Snippets asked for per sentence. The attributed paper's best few windows are
# enough to find a verbatim sentence; more only adds near-misses.
SNIPPETS_PER_SENTENCE = 10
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


# ── layer 1: the report ──────────────────────────────────────────────────────

@dataclass
class Report:
    """A deepsearch report re-read: its quote blocks and its whole text."""
    quotes: list[Passage]          # source = the author key it is credited to
    text: str


def read_report(pdf: Path) -> Report:
    import fitz  # pymupdf

    from evidencell.extract_asta_report import extract_asta_report

    ex = extract_asta_report(pdf)
    blocks = [Passage(q.text, source=ak, label=q.section)
              for ak, aq in ex.extracted_quotes.items() for q in aq.quotes]
    with fitz.open(pdf) as doc:
        text = "\n".join(page.get_text() for page in doc)
    return Report(blocks, text)


def _key_sig(author_key: str) -> tuple[set[str], str]:
    import unicodedata

    plain = "".join(c for c in unicodedata.normalize("NFKD", author_key)
                    if not unicodedata.combining(c))
    toks = re.findall(r"[a-z]+|\d{4}", plain.lower())
    years = [t for t in toks if t.isdigit()]
    names = {t for t in toks if not t.isdigit() and t not in {"and", "al", "et"}}
    return names, (years[0] if years else "")


def same_paper(report_key: str, paper_keys: Iterable[str]) -> bool:
    """A report's author key ("van Hooft et al., 2000") names this paper.
    Same year and a shared surname; tolerant of particles and spacing."""
    names, year = _key_sig(report_key)
    for k in paper_keys:
        n2, y2 = _key_sig(k)
        if year and year == y2 and names & n2:
            return True
    return False


def report_issue(text: str, report: Report, paper_keys: list[str]) -> dict:
    """Layer 1. `issue` is None when the report quotes this text from this paper."""
    in_blocks = match_quote(text, report.quotes)
    credited = sorted({s.source for s in in_blocks.sentences if s.found})
    if in_blocks.status == "VERIFIED":
        foreign = [k for k in credited if not same_paper(k, paper_keys)]
        issue = ExtractionIssue.ATTRIBUTION_MISMATCH.value if foreign else None
        return {"issue": issue, "credited_to": credited}
    whole = merge(in_blocks, match_quote(text, [Passage(report.text, source="report")]))
    issue = (ExtractionIssue.REPORT_PROSE if whole.status == "VERIFIED"
             else ExtractionIssue.NOT_IN_REPORT).value
    return {"issue": issue, "credited_to": credited,
            "scores": [s.score for s in whole.sentences]}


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

    def run(sentence: str, corpus_ids: list[str]) -> list[dict]:
        data, _ = snip.search(sentence[:snip.MAX_QUERY_CHARS], corpus_ids,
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
            label=s.get("section") or s.get("snippetKind") or "",
        ))
    return out


class Cache:
    """Per-quote cache of network results, keyed by quote key (a content hash)."""

    def __init__(self, root: Path, *, refresh: bool = False) -> None:
        self.dir = root / CACHE_DIR
        self.refresh = refresh

    def get(self, key: str, part: str, compute: Callable[[], Any],
            *, valid: Callable[[Any], bool] = lambda _: True) -> Any:
        path = self.dir / f"{key}.json"
        data = {}
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                data = {}
        if part in data and not self.refresh and valid(data[part]):
            return data[part]
        data[part] = compute()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return data[part]


def search_sentences(sentences: list[str], corpus_ids: list[str],
                     search: SnippetSearch) -> dict[str, list[dict]]:
    return {s: search(s, corpus_ids) for s in sentences}


# ── layer 4: full text ───────────────────────────────────────────────────────

FullTextFetch = Callable[[str, str], "snip.FullText"]


def fulltext_passages(ft: snip.FullText) -> list[Passage]:
    assert ft.path is not None
    paras = (snip.text_paragraphs(ft.path) if ft.source_method == snip.SOURCE_PDF_FULLTEXT
             else snip.jats_paragraphs(ft.path))
    out, offset = [], 0
    for title, text in paras:
        out.append(Passage(text, offset=offset, source=ft.corpus_id, label=title))
        offset += len(text) + 1
    return out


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


def _sentence_rows(m: QuoteMatch) -> list[dict]:
    return [{"sentence": s.sentence, "score": s.score, "where": s.label,
             "found": s.found} for s in m.sentences]


def check_quote(t: Target, *, paper: dict, report: Report | None,
                run_corpus: list[str], search: SnippetSearch | None,
                fulltext: FullTextFetch | None, cache: Cache,
                today: str) -> Outcome:
    q = t.quote
    text = q.get("text") or ""
    method = q.get("source_method") or ""
    out = Outcome(t.key, t.corpus_id, method,
                  {k: q.get(k) for k in ("status", "verified_against", "spliced",
                                         "extraction_issue") if q.get(k) is not None})
    result: dict[str, Any] = {}

    # 1. report
    if report is not None and method == SourceMethod.DEEPSEARCH_REPORT.value:
        r = report_issue(text, report, list(paper.get("author_keys") or []))
        out.layers["report"] = r
        result["extraction_issue"] = r["issue"]       # None clears an old one

    if search is None:
        out.result = {k: v for k, v in result.items()}
        return out

    sentences = split_sentences(text)

    # 2. snippets in the attributed paper
    # Keyed per sentence: a change to sentence splitting invalidates the entry.
    hits = cache.get(t.key, "snippets", lambda: search_sentences(
        sentences, [t.corpus_id], search), valid=lambda h: sorted(h) == sorted(sentences))
    records = [r for rs in hits.values() for r in rs]
    snip_match = match_quote(text, _passages(records))
    body_indexed = any((r.get("snippet") or {}).get("snippetKind") == "body"
                       for r in records)
    out.layers["snippets"] = {"status": snip_match.status, "body_indexed": body_indexed,
                              "sentences": _sentence_rows(snip_match)}
    if snip_match.status == "VERIFIED":
        result.update(status=QuoteStatus.VERIFIED.value,
                      verified_against=SourceMethod.EMBEDDED_SNIPPET_SEARCH.value,
                      verified_on=today, spliced=snip_match.spliced or None)
        out.result = result
        return out

    # 3. the report's other papers, for the sentences that missed
    others = [c for c in run_corpus if c != t.corpus_id]
    if others and snip_match.misses:
        misses = snip_match.misses
        cross = cache.get(t.key, "cross", lambda: search_sentences(
            misses, others, search), valid=lambda h: sorted(h) == sorted(misses))
        cm = match_quote(" ".join(f"{s}." for s in snip_match.misses),
                         _passages(r for rs in cross.values() for r in rs))
        titles = {str((r.get("paper") or {}).get("corpusId")): (r.get("paper") or {}).get("title")
                  for rs in cross.values() for r in rs}
        out.candidates = [{"sentence": s.sentence, "corpus_id": s.source,
                           "title": titles.get(s.source), "score": s.score}
                          for s in cm.sentences if s.found]

    # 4. full text
    ft = None
    ident = (f"PMID:{paper['pmid']}" if paper.get("pmid")
             else f"DOI:{paper['doi']}" if paper.get("doi") else "")
    if fulltext is not None and ident:
        ft = fulltext(t.corpus_id, ident)
        out.layers["fulltext"] = {"route": ft.route, "source_method": ft.source_method,
                                  "reason": ft.reason}
        out.license = ft.licence
    if ft is not None and ft.path is not None and ft.source_method:
        try:
            ft_match = match_quote(text, fulltext_passages(ft))
        except (OSError, ValueError, SyntaxError) as exc:   # ParseError is a SyntaxError
            out.layers["fulltext"]["reason"] = f"text unreadable: {type(exc).__name__}"
        else:
            combined = merge(snip_match, ft_match)
            out.layers["fulltext"].update(status=ft_match.status,
                                          sentences=_sentence_rows(ft_match))
            result.update(status=combined.status, verified_against=ft.source_method,
                          verified_on=today,
                          spliced=(ft_match.spliced or None)
                          if ft_match.status == "VERIFIED" else
                          (combined.spliced or None))
            out.result = result
            return out

    if not body_indexed and snip_match.status != PARTIAL:
        result.update(status=QuoteStatus.UNCHECKABLE.value, verified_against=None,
                      verified_on=today, spliced=None)
    else:
        out.unconfirmed = True
    out.result = result
    return out


# ── a run ────────────────────────────────────────────────────────────────────

class Aborted(Exception):
    """The snippet API gave out mid-run. Carries the outcomes so far, which
    are already written (unless a dry run) and go into the run report."""

    def __init__(self, outcomes: list[Outcome], total: int, reason: str) -> None:
        super().__init__(reason)
        self.outcomes, self.total, self.reason = outcomes, total, reason


def _run_corpus(root: Path, added_by: str | None) -> list[str]:
    if not added_by:
        return []
    for f in root.glob(f"research/*/{added_by}/pdf_corpus_ids.json"):
        try:
            return [str(c).replace("CorpusId:", "") for c in json.loads(f.read_text())]
        except (json.JSONDecodeError, OSError):
            return []
    return []


def _report_for(root: Path, region: str, quote: dict,
                cache: dict[str, Report | None]) -> Report | None:
    sid = quote.get("source_document")
    if not sid:
        return None
    if sid not in cache:
        rec = root / "references" / region / "sources" / f"{sid}.json"
        pdf = None
        if rec.exists():
            path = json.loads(rec.read_text(encoding="utf-8")).get("path")
            pdf = root / path if path else None
        cache[sid] = read_report(pdf) if pdf is not None and pdf.exists() else None
    return cache[sid]


def run(targets: list[Target], *, root: Path, search: SnippetSearch | None,
        fulltext: FullTextFetch | None, write: bool, refresh: bool = False,
        today: str | None = None, progress: Callable[[str], None] = lambda _: None,
        ) -> list[Outcome]:
    today = today or date.today().isoformat()
    cache = Cache(root, refresh=refresh)
    reports: dict[str, Report | None] = {}
    corpora: dict[str | None, list[str]] = {}
    papers: dict[str, dict[str, dict]] = {}
    ft_once: dict[str, snip.FullText] = {}

    def ft_fetch(cid: str, ident: str) -> snip.FullText:
        if cid not in ft_once:
            assert fulltext is not None
            ft_once[cid] = fulltext(cid, ident)
        return ft_once[cid]

    outcomes: list[Outcome] = []
    for i, t in enumerate(targets, 1):
        refs = root / "references" / t.region
        if t.region not in papers:
            papers[t.region] = load_papers(refs)
        added_by = t.quote.get("added_by")
        if added_by not in corpora:
            corpora[added_by] = _run_corpus(root, added_by)
        try:
            o = check_quote(
                t, paper=papers[t.region].get(t.corpus_id, {}),
                report=_report_for(root, t.region, t.quote, reports),
                run_corpus=corpora[added_by], search=search,
                fulltext=ft_fetch if fulltext is not None else None,
                cache=cache, today=today)
        except snip.SnippetFetchError as exc:
            raise Aborted(outcomes, len(targets), str(exc)) from None
        outcomes.append(o)
        if write and o.result:
            record_verification(refs, t.corpus_id, t.key, o.result)
        if write and o.license and t.corpus_id in papers[t.region]:
            set_paper_license(refs, t.corpus_id, o.license)
        progress(f"[{i}/{len(targets)}] {t.key}: {o.result.get('status', 'unconfirmed' if o.unconfirmed else '-')}")
    return outcomes


# ── run report ───────────────────────────────────────────────────────────────

def summary(outcomes: list[Outcome], *, region: str, args: str) -> str:
    status = Counter(o.result.get("status") or ("unconfirmed" if o.unconfirmed else "not checked")
                     for o in outcomes)
    against = Counter(o.result.get("verified_against") for o in outcomes
                      if o.result.get("verified_against"))
    issues = Counter(o.result.get("extraction_issue") for o in outcomes
                     if o.result.get("extraction_issue"))
    lines = [f"# Quote verification: {region}", "", f"`verify-quotes {args}`", "",
             f"{len(outcomes)} quotes checked.", "", "| Result | Quotes |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in status.most_common()]
    if against:
        lines += ["", "Verified against: " + ", ".join(f"{k} {v}" for k, v in against.most_common())]
    if issues:
        lines += ["", "Extraction issues: " + ", ".join(f"{k} {v}" for k, v in issues.most_common())]

    def section(title: str, rows: list[Outcome], detail: Callable[[Outcome], str]) -> None:
        if rows:
            lines.extend(["", f"## {title} ({len(rows)})", ""])
            lines.extend(f"- `{o.key}` {detail(o)}" for o in rows)

    def weakest(o: Outcome) -> str:
        layer = o.layers.get("fulltext") or o.layers.get("snippets") or {}
        missed = [s for s in layer.get("sentences", []) if not s["found"]]
        return "; ".join(f"{s['score']:.2f} \"{s['sentence'][:90]}\"" for s in missed[:2])

    section("NOT_FOUND", [o for o in outcomes if o.result.get("status") == "NOT_FOUND"], weakest)
    section("PARTIAL", [o for o in outcomes if o.result.get("status") == "PARTIAL"], weakest)
    section("Misattribution candidates", [o for o in outcomes if o.candidates],
            lambda o: "; ".join(f"→ {c['corpus_id']} ({c['score']:.2f}) {str(c['title'])[:60]}"
                                for c in o.candidates))
    section("Extraction issues", [o for o in outcomes if o.result.get("extraction_issue")],
            lambda o: f"{o.result['extraction_issue']}; report credits "
                      f"{', '.join(o.layers['report'].get('credited_to') or ['nothing'])}")
    section("Spliced", [o for o in outcomes if o.result.get("spliced")],
            lambda o: f"{o.result.get('status')} against {o.result.get('verified_against')}")
    section("Unconfirmed (snippets missed, no full text)", [o for o in outcomes if o.unconfirmed],
            lambda o: f"{(o.layers.get('fulltext') or {}).get('reason') or 'no PMID/DOI'}; {weakest(o)}")
    section("UNCHECKABLE", [o for o in outcomes if o.result.get("status") == "UNCHECKABLE"],
            lambda o: (o.layers.get("fulltext") or {}).get("reason") or "")
    return "\n".join(lines) + "\n"


def write_report(outcomes: list[Outcome], out_dir: Path, *, region: str, args: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "verify_report.json").write_text(json.dumps(
        [o.__dict__ for o in outcomes], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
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
    ap.add_argument("--no-fulltext", action="store_true", help="skip layer 4")
    ap.add_argument("--no-pdf", action="store_true", help="full text from JATS only")
    ap.add_argument("--refresh", action="store_true", help="ignore cached snippet results")
    ap.add_argument("--dry-run", action="store_true", help="write the run report, not the store")
    ap.add_argument("--out", type=Path, help="run report directory "
                    "(default research/{region}/verify_{date}/)")
    args = ap.parse_args(argv)

    root = repo_root()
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
                       progress=lambda m: print(m, file=sys.stderr))
    except Aborted as exc:
        outcomes, rc = exc.outcomes, 1
        print(f"ERROR: {exc.reason}. Stopped after {len(outcomes)} of {exc.total} "
              f"quotes; the report covers those. Re-run the same command to "
              f"continue: checked quotes are skipped unless --recheck, and "
              f"cached snippets are reused.", file=sys.stderr)
    out = args.out or root / "research" / args.region / f"verify_{date.today():%Y%m%d}"
    argstr = " ".join(argv if argv is not None else sys.argv[1:])
    write_report(outcomes, out, region=args.region, args=argstr)
    print(summary(outcomes, region=args.region, args=argstr))
    print(f"Run report: {out}", file=sys.stderr)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
