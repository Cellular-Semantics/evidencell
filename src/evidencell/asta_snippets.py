"""Primary-text passages per node, fetched to local files (`just asta-snippets`).

Replaces the MCP `snippet_search` call that survey made from an LLM context
(#250, #259). For each node, one query goes to the Semantic Scholar snippet
endpoint, restricted to the node's papers: the report's corpus IDs plus every
paper the node already cites. The raw response and a trimmed file are written
to disk; an agent reads only the trimmed file.

Trimming, in order (counts of each cut are written into the file):

  1. drop title snippets and peer-review / reference-list sections;
  2. keep the top ``per_paper`` snippets of each paper, by score;
  3. keep the highest-scoring snippets that fit ``budget_tokens``.

``limit`` on the endpoint is a total across all papers, not a per-paper cap,
so the fetch asks for ``FETCH_LIMIT`` and the caps are applied here.

Papers that return no snippets (the index lacks their body text, or they fell
outside ``FETCH_LIMIT``) get a full-text fallback through atlas-skills
``paper-access``: Europe PMC JATS, then a preprint server's JATS, then an
open-access PDF (``--no-pdf`` declines PDFs). Passages carry their source
method -- ``EUROPEPMC_FULLTEXT``, ``PREPRINT_FULLTEXT`` or ``PDF_FULLTEXT`` --
because text extracted from a PDF is a weaker oracle for verbatim quotes than
JATS, and a preprint may differ from the published version. Paragraphs are
ranked against the node's query by BM25 within the paper; the top
``per_paper`` are kept, taken before the snippets but within at most
``FULLTEXT_BUDGET_SHARE`` of the token budget, each with the licence the source
declares. A paper whose only hits are its title or reference list counts as
silent. A JATS file a person adopted into the paper-access store is used too
(``ADOPTED_FULLTEXT``). A paper with no reachable text is listed in ``gap_papers`` with the
reason. Nothing is dropped silently.

The API key is read from ``ASTA_API_KEY`` and only ever sent as a header.
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

from evidencell._refs_models import SourceMethod
from evidencell.fetch import resolve_corpus_ids
from evidencell.paths import repo_root

SNIPPET_URL = "https://api.semanticscholar.org/graph/v1/snippet/search"
FETCH_LIMIT = 1000
DEFAULT_PER_PAPER = 5
DEFAULT_BUDGET_TOKENS = 30_000
# Full-text passages are taken before snippets (see run()), but never more than
# this share of the budget, so a run with many silent papers keeps its snippets.
FULLTEXT_BUDGET_SHARE = 0.5
MAX_QUERY_CHARS = 300
# The endpoint takes paperIds as one comma-separated parameter; keep URLs sane.
PAPER_ID_CHUNK = 100
FULLTEXT_STORE = Path("references_cache") / "paper_access"

# Labels are SourceMethod values (schema/references.yaml), so a passage can be
# written to the quote store under the label it carries.
SOURCE_SNIPPET = SourceMethod.EMBEDDED_SNIPPET_SEARCH.value
SOURCE_EUROPEPMC_FULLTEXT = SourceMethod.EUROPEPMC_FULLTEXT.value
SOURCE_PREPRINT_FULLTEXT = SourceMethod.PREPRINT_FULLTEXT.value
SOURCE_PDF_FULLTEXT = SourceMethod.PDF_FULLTEXT.value
# A file a person supplied with `paper-access adopt`, from wherever they found it.
SOURCE_ADOPTED_FULLTEXT = SourceMethod.ADOPTED_FULLTEXT.value
_JATS_SOURCE = {
    "europepmc": SOURCE_EUROPEPMC_FULLTEXT,
    "preprint_server": SOURCE_PREPRINT_FULLTEXT,
}
# PDF-extracted text: shorter blocks are headers, footers and figure labels.
MIN_PDF_PARAGRAPH_CHARS = 80

_DROP_SECTION = re.compile(r"peer review|reviewer|references", re.I)
_WORD = re.compile(r"[a-z0-9][a-z0-9\-]+")
_STOP = frozenset(
    "and are but for from has have into its not of on or that the their them "
    "these this those via was were with without".split()
)


class SnippetFetchError(RuntimeError):
    """The snippet endpoint could not be read. Never treated as 'no snippets'."""


# ── HTTP ──────────────────────────────────────────────────────────────────────

def api_key() -> str:
    key = os.environ.get("ASTA_API_KEY", "")
    if not key:
        raise SnippetFetchError(
            "ASTA_API_KEY is not set. It is the Semantic Scholar / ASTA key; "
            "set it in .claude/settings.local.json or your shell."
        )
    return key


def _get_json(url: str, key: str, *, retries: int = 4, timeout: int = 120) -> Any:
    req = urllib.request.Request(url, headers={"x-api-key": key})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as fh:
                return json.load(fh)
        except urllib.error.HTTPError as exc:
            # 429 is the shared key's rate limit; 5xx is transient upstream.
            if (exc.code == 429 or exc.code >= 500) and attempt < retries - 1:
                time.sleep(2 ** (attempt + 1))
                continue
            # Never echo the request: it carries the key in a header object.
            raise SnippetFetchError(f"snippet search failed: HTTP {exc.code}") from None
        except (urllib.error.URLError, OSError, json.JSONDecodeError) as exc:
            if attempt < retries - 1:
                time.sleep(2 ** (attempt + 1))
                continue
            raise SnippetFetchError(
                f"snippet search failed: {type(exc).__name__}: {exc}") from None
    raise SnippetFetchError("snippet search failed: retries exhausted")


Fetcher = Callable[[str, str], Any]


def search(query: str, corpus_ids: list[str], *, key: str,
           limit: int = FETCH_LIMIT, get: Fetcher = _get_json) -> tuple[list[dict], bool]:
    """Snippets matching `query` in `corpus_ids`, highest score first.

    Also returns whether any request came back full (``limit`` hits): then
    lower-scoring snippets exist that were not returned. ``limit`` applies per
    request, so this is judged per chunk, not on the total.
    """
    out: list[dict] = []
    truncated = False
    for i in range(0, len(corpus_ids), PAPER_ID_CHUNK):
        chunk = corpus_ids[i:i + PAPER_ID_CHUNK]
        params = urllib.parse.urlencode({
            "query": query,
            "paperIds": ",".join(f"CorpusId:{c}" for c in chunk),
            "limit": limit,
        })
        data = get(f"{SNIPPET_URL}?{params}", key).get("data") or []
        truncated = truncated or len(data) >= limit
        out.extend(data)
    out.sort(key=lambda s: -float(s.get("score") or 0))
    return out, truncated


# ── what to ask, and of which papers ─────────────────────────────────────────

def node_query(node: Mapping[str, Any]) -> str:
    """A query from the node's name, synonyms, markers, location and NT type."""
    parts: list[str] = [str(node.get("name") or node.get("id") or "")]
    for syn in node.get("synonyms") or []:
        parts.append(str(syn.get("term") or "") if isinstance(syn, dict) else str(syn))
    for slot in ("defining_markers", "neuropeptides"):
        for m in node.get(slot) or []:
            if isinstance(m, dict):
                parts.append(str(m.get("symbol") or m.get("name_in_source") or ""))
    for loc in node.get("anatomical_location") or []:
        if isinstance(loc, dict):
            parts.append(str(loc.get("name_in_source") or loc.get("label") or ""))
    nt = node.get("nt_type")
    if isinstance(nt, dict):
        parts.append(str(nt.get("name_in_source") or ""))

    seen: set[str] = set()
    kept: list[str] = []
    for p in (p.strip() for p in parts):
        if p and p.lower() not in seen:
            seen.add(p.lower())
            kept.append(p)
    query = ", ".join(kept)
    return query[:MAX_QUERY_CHARS].rsplit(",", 1)[0] if len(query) > MAX_QUERY_CHARS else query


def _walk(obj: Any) -> Iterable[tuple[str, Any]]:
    if isinstance(obj, Mapping):
        for k, v in obj.items():
            yield k, v
            yield from _walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v)


def node_corpus_ids(node: Mapping[str, Any], *, root: Path | None = None,
                    by_ref: Mapping[str, str] | None = None) -> list[str]:
    """Corpus IDs of every paper the node cites.

    From quote keys (`{corpus_id}_{hash}`) directly, and from PMID/DOI refs via
    the reference stores. A ref that no store maps to a corpus ID is skipped:
    it has no quotes in the store, so there is nothing of it to survey against.
    """
    ids: list[str] = []
    refs: list[str] = list(node.get("definition_references") or [])
    for k, v in _walk(node):
        if k == "quote_key" and isinstance(v, str) and "_" in v:
            ids.append(v.split("_", 1)[0])
        elif k == "ref" and isinstance(v, str):
            refs.append(v)
    if refs:
        if by_ref is None:
            by_ref = _ref_index(root or repo_root())
        ids.extend(by_ref[r] for r in refs if r in by_ref)
    return list(dict.fromkeys(ids))


def _ref_index(root: Path) -> dict[str, str]:
    """PMID:/DOI: ref → corpus ID, from the validated reference stores."""
    from evidencell.fetch import _from_references

    out: dict[str, str] = {}
    for cid, res in _from_references(root).items():
        if res.pmid:
            out.setdefault(f"PMID:{res.pmid}", cid)
        if res.doi:
            out.setdefault(f"DOI:{res.doi}", cid)
    return out


# ── trimming ─────────────────────────────────────────────────────────────────

def approx_tokens(text: str) -> int:
    return len(text) // 4


@dataclass
class Trimmed:
    snippets: list[dict] = field(default_factory=list)
    dropped: Counter = field(default_factory=Counter)


def _excluded(snippet: Mapping[str, Any]) -> bool:
    sn = snippet.get("snippet") or {}
    return sn.get("snippetKind") == "title" or bool(_DROP_SECTION.search(sn.get("section") or ""))


def covered_papers(raw: list[dict]) -> set[str]:
    """Papers with at least one snippet that trimming would not discard.

    A paper whose only hits are its title or its reference list has no body
    text in the index, so it needs the full-text fallback like a silent one.
    """
    return {str((s.get("paper") or {}).get("corpusId") or "") for s in raw if not _excluded(s)}


def trim(raw: list[dict], *, per_paper: int, budget_tokens: int) -> Trimmed:
    out = Trimmed()
    per: Counter = Counter()
    used = 0
    for rank, s in enumerate(raw, 1):
        sn = s.get("snippet") or {}
        paper = s.get("paper") or {}
        cid = str(paper.get("corpusId") or "")
        text = str(sn.get("text") or "")
        if _excluded(s):
            out.dropped["title_or_excluded_section"] += 1
            continue
        if per[cid] >= per_paper:
            out.dropped["per_paper_cap"] += 1
            continue
        cost = approx_tokens(text)
        if used + cost > budget_tokens:
            out.dropped["token_budget"] += 1
            continue
        per[cid] += 1
        used += cost
        out.snippets.append({
            "corpus_id": cid,
            "title": paper.get("title"),
            "source_method": SOURCE_SNIPPET,
            "score": round(float(s.get("score") or 0), 4),
            "overall_rank": rank,
            "paper_rank": per[cid],
            "kind": sn.get("snippetKind"),
            "section": sn.get("section"),
            "text": text,
        })
    return out


# ── full-text fallback ───────────────────────────────────────────────────────

def jats_paragraphs(path: Path) -> list[tuple[str, str]]:
    """(section title, paragraph text) for the abstract and body of a JATS file."""
    root = ET.parse(path).getroot()

    def text(el: ET.Element) -> str:
        return re.sub(r"\s+", " ", "".join(el.itertext())).strip()

    out: list[tuple[str, str]] = []
    for abstract in root.iter("abstract"):
        out.extend(("Abstract", text(p)) for p in abstract.iter("p"))
    body = root.find(".//body")
    if body is None:
        return out

    def walk(el: ET.Element, title: str) -> None:
        for child in el:
            if child.tag == "p":
                out.append((title, text(child)))
            elif child.tag == "sec":
                heading = child.find("title")
                walk(child, text(heading) if heading is not None else title)
            elif child.tag not in ("title", "table-wrap", "fig", "ref-list"):
                walk(child, title)

    walk(body, "")
    return [(t, p) for t, p in out if p]


def text_paragraphs(path: Path) -> list[tuple[str, str]]:
    """Paragraphs of PDF-extracted text, split on blank lines; no section titles."""
    blocks = re.split(r"\n\s*\n", path.read_text(encoding="utf-8"))
    paras = (re.sub(r"\s+", " ", b).strip() for b in blocks)
    return [("", p) for p in paras if len(p) >= MIN_PDF_PARAGRAPH_CHARS]


def _terms(text: str) -> set[str]:
    return {w for w in _WORD.findall(text.lower()) if len(w) > 2 and w not in _STOP}


# Front matter and back matter that PDF text (and some JATS) keeps in the body.
_BOILERPLATE = re.compile(
    r"^(received|accepted|author contributions|correspondence|copyright|"
    r"the authors declare|this work was supported|we thank|acknowledg)"
    r"|department of .{0,80}universit", re.I)


def rank_paragraphs(paragraphs: list[tuple[str, str]], query: str,
                    *, keep: int) -> list[tuple[float, str, str]]:
    """Top paragraphs by BM25 against the query, within this one paper.

    Scoring within the paper means a term on every page of it (the region's
    own name, in a paper about that region) counts for little, and the terms
    that pick out this node's passages count for most.
    """
    import math

    q = _terms(query)
    docs = [(sec, p, Counter(w for w in _WORD.findall(p.lower())))
            for sec, p in paragraphs if not _BOILERPLATE.search(p)]
    if not q or not docs:
        return []
    n = len(docs)
    avg = sum(sum(c.values()) for _, _, c in docs) / n
    df = Counter(t for _, _, c in docs for t in q if t in c)
    k1, b = 1.5, 0.75
    scored = []
    for sec, p, c in docs:
        length = sum(c.values())
        score = sum(
            math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
            * c[t] * (k1 + 1) / (c[t] + k1 * (1 - b + b * length / avg))
            for t in q if t in c)
        if score > 0:
            scored.append((score, sec, p))
    scored.sort(key=lambda s: -s[0])
    return scored[:keep]


@dataclass
class FullText:
    corpus_id: str
    route: str
    source_method: str | None = None
    # JATS XML, or the text paper-access extracted from a PDF.
    path: Path | None = None
    licence: str | None = None
    reason: str = ""


FullTextFetcher = Callable[[str, str, Path, bool], FullText]


def fetch_fulltext(corpus_id: str, identifier: str, store: Path,
                   allow_pdf: bool = True) -> FullText:
    """One paper's text through paper-access: JATS, or a PDF's extracted text."""
    from paper_access import store as pa_store
    from paper_access import waterfall
    import httpx
    from paper_access.errors import PaperAccessError

    try:
        rec = waterfall.fetch(identifier, store, allow_pdf=allow_pdf, probe_asta=False)
        path = pa_store.source_path(store, rec)
    except (PaperAccessError, httpx.HTTPError, OSError) as exc:
        return FullText(corpus_id, "error", reason=f"{type(exc).__name__}: {exc}")
    licence = rec.metadata.license if rec.metadata else None
    if path is not None and path.suffix in (".xml", ".nxml", ".jats"):
        method = _JATS_SOURCE.get(rec.route, SOURCE_ADOPTED_FULLTEXT)
        return FullText(corpus_id, rec.route, method, path, licence)
    text_file = rec.local_source.text_file if rec.local_source else None
    if path is not None and text_file:
        return FullText(corpus_id, rec.route, SOURCE_PDF_FULLTEXT,
                        path.parent.parent / text_file, licence)
    reason = (rec.gap or {}).get("reason") or f"route {rec.route}, no usable text"
    return FullText(corpus_id, rec.route, licence=licence, reason=reason)


def fulltext_passages(ft: FullText, query: str, *, keep: int,
                      budget_tokens: int) -> tuple[list[dict], str]:
    """The paper's best paragraphs within budget, and why there are none if so."""
    if ft.path is None:
        return [], ft.reason or "no text"
    try:
        paragraphs = (text_paragraphs(ft.path) if ft.source_method == SOURCE_PDF_FULLTEXT
                      else jats_paragraphs(ft.path))
    except (ET.ParseError, UnicodeDecodeError, OSError) as exc:
        return [], f"text unreadable: {type(exc).__name__}: {exc}"
    candidates = rank_paragraphs(paragraphs, query, keep=keep)
    if not candidates:
        return [], "no paragraph matched the query"
    ranked, used = [], 0
    for scored in candidates:
        cost = approx_tokens(scored[2])
        if used + cost > budget_tokens:
            continue  # a shorter, lower-ranked paragraph may still fit
        used += cost
        ranked.append(scored)
    if not ranked:
        return [], "full-text budget used up by earlier papers"
    return [{
        "corpus_id": ft.corpus_id,
        "title": None,
        "source_method": ft.source_method,
        "licence": ft.licence,
        "score": round(score, 4),
        "overall_rank": None,
        "paper_rank": i,
        "kind": "body",
        "section": sec,
        "text": para,
    } for i, (score, sec, para) in enumerate(ranked, 1)], ""


# ── one run ──────────────────────────────────────────────────────────────────

@dataclass
class NodeRequest:
    node_id: str
    query: str
    corpus_ids: list[str]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def run(requests: list[NodeRequest], out_dir: Path, *,
        per_paper: int = DEFAULT_PER_PAPER,
        budget_tokens: int = DEFAULT_BUDGET_TOKENS,
        fulltext: bool = True,
        allow_pdf: bool = True,
        refetch: bool = False,
        root: Path | None = None,
        get: Fetcher = _get_json,
        get_fulltext: FullTextFetcher = fetch_fulltext) -> dict:
    """Fetch, trim and write every node's snippet file; return the manifest."""
    root = root or repo_root()
    raw_dir, trimmed_dir = out_dir / "raw_snippets", out_dir / "snippets"
    raw_dir.mkdir(parents=True, exist_ok=True)
    trimmed_dir.mkdir(parents=True, exist_ok=True)
    key = api_key()
    store = root / FULLTEXT_STORE
    fulltext_cache: dict[str, FullText] = {}
    manifest: dict[str, Any] = {
        "created": _now(), "per_paper": per_paper, "budget_tokens": budget_tokens,
        "fetch_limit": FETCH_LIMIT, "nodes": {}, "fulltext": {},
    }

    for req in requests:
        raw_path = raw_dir / f"{req.node_id}.json"
        cached = json.loads(raw_path.read_text()) if raw_path.exists() and not refetch else None
        # A cached response is reused only for the same question.
        if cached and cached.get("query") == req.query and cached.get("corpus_ids") == req.corpus_ids:
            raw, truncated = cached["data"], bool(cached.get("truncated"))
        else:
            raw, truncated = search(req.query, req.corpus_ids, key=key, get=get)
            raw_path.write_text(json.dumps({
                "node_id": req.node_id, "query": req.query,
                "corpus_ids": req.corpus_ids, "fetched": _now(),
                "truncated": truncated, "data": raw,
            }, indent=1))

        covered = covered_papers(raw)
        silent = [c for c in req.corpus_ids if c not in covered]
        gaps: list[dict] = []
        passages: list[dict] = []
        # Full-text passages are taken first and the snippets get what is left:
        # a paper the index lacks is often a node's primary paper, and putting
        # it last would let the snippets crowd it out of the budget.
        if silent and fulltext:
            unseen = [c for c in silent if c not in fulltext_cache]
            idents = resolve_corpus_ids(unseen, root=root) if unseen else {}
            fulltext_budget = int(budget_tokens * FULLTEXT_BUDGET_SHARE)
            for cid in silent:
                if cid not in fulltext_cache:
                    res = idents.get(cid)
                    ident = (f"PMID:{res.pmid}" if res and res.pmid
                             else f"DOI:{res.doi}" if res and res.doi else "")
                    fulltext_cache[cid] = (
                        get_fulltext(cid, ident, store, allow_pdf) if ident
                        else FullText(cid, "unresolved", reason="no PMID or DOI for corpus ID"))
                ft = fulltext_cache[cid]
                left = fulltext_budget - sum(approx_tokens(x["text"]) for x in passages)
                got, why = fulltext_passages(ft, req.query, keep=per_paper, budget_tokens=left)
                passages.extend(got)
                if not got:
                    gaps.append({"corpus_id": cid, "route": ft.route, "reason": why})
        elif silent:
            gaps = [{"corpus_id": c, "route": "not_tried", "reason": "--no-fulltext"}
                    for c in silent]
        t = trim(raw, per_paper=per_paper,
                 budget_tokens=budget_tokens - sum(approx_tokens(x["text"]) for x in passages))

        doc: dict[str, Any] = {
            "node_id": req.node_id,
            "query": req.query,
            "corpus_ids": req.corpus_ids,
            "per_paper": per_paper,
            "budget_tokens": budget_tokens,
            "raw_count": len(raw),
            "raw_truncated": truncated,
            "dropped": dict(t.dropped),
            "gap_papers": gaps,
            "snippets": t.snippets + passages,
        }
        (trimmed_dir / f"{req.node_id}.json").write_text(json.dumps(doc, indent=1))
        manifest["nodes"][req.node_id] = {
            "query": req.query,
            "papers": len(req.corpus_ids),
            "raw_count": len(raw),
            "raw_truncated": doc["raw_truncated"],
            "kept_snippets": len(t.snippets),
            "fulltext_passages": len(passages),
            "dropped": dict(t.dropped),
            "gap_papers": [g["corpus_id"] for g in gaps],
            "approx_tokens": sum(approx_tokens(s["text"]) for s in doc["snippets"]),
        }

    manifest["fulltext"] = {
        cid: {"route": ft.route, "source_method": ft.source_method,
              "licence": ft.licence, "reason": ft.reason}
        for cid, ft in fulltext_cache.items()
    }
    (out_dir / "snippets_manifest.json").write_text(json.dumps(manifest, indent=1))
    return manifest


# ── CLI ──────────────────────────────────────────────────────────────────────

def _plan_nodes(plan: Path) -> list[str]:
    import yaml

    data = yaml.safe_load(plan.read_text()) or {}
    return [t["node_id"] for t in data.get("types") or []
            if t.get("action") in ("NEW", "ENRICH")]


def build_requests(node_ids: list[str], *, report_corpus_ids: list[str],
                   queries: Mapping[str, str], root: Path | None = None) -> list[NodeRequest]:
    from evidencell.node_lookup import get_node

    by_ref = _ref_index(root or repo_root())
    reqs = []
    for nid in node_ids:
        node = get_node(nid)
        if node.kind != "lit":
            raise ValueError(f"{nid}: is an atlas node; snippets are for literature nodes")
        corpus = list(dict.fromkeys(
            [str(c) for c in report_corpus_ids] + node_corpus_ids(node.data, by_ref=by_ref)))
        if not corpus:
            raise ValueError(f"{nid}: no papers to search (no --corpus-ids and no cited refs)")
        reqs.append(NodeRequest(nid, queries.get(nid) or node_query(node.data), corpus))
    return reqs


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(
        prog="asta-snippets",
        description="Fetch primary-text snippets per node (S2 snippet search, "
                    "full-text fallback) into local files.")
    who = ap.add_mutually_exclusive_group(required=True)
    who.add_argument("--node", action="append", default=[], metavar="NODE_ID")
    who.add_argument("--plan", type=Path, metavar="INGEST_PLAN",
                     help="ingest_plan.yaml: every NEW / ENRICH type")
    ap.add_argument("--corpus-ids", type=Path, metavar="JSON",
                    help="JSON list of corpus IDs to search for every node "
                         "(e.g. pdf_corpus_ids.json); the node's own refs are always added")
    ap.add_argument("--queries", type=Path, metavar="JSON",
                    help="JSON {node_id: query} overriding the generated query")
    ap.add_argument("--out", type=Path, required=True, metavar="DIR")
    ap.add_argument("--per-paper", type=int, default=DEFAULT_PER_PAPER)
    ap.add_argument("--budget-tokens", type=int, default=DEFAULT_BUDGET_TOKENS)
    ap.add_argument("--no-fulltext", action="store_true",
                    help="list zero-snippet papers as gaps without fetching full text")
    ap.add_argument("--no-pdf", action="store_true",
                    help="full-text fallback takes JATS only, never a PDF's text")
    ap.add_argument("--refetch", action="store_true",
                    help="query again even where raw_snippets/{node}.json exists")
    args = ap.parse_args(argv)

    nodes = args.node or _plan_nodes(args.plan)
    report_ids = json.loads(args.corpus_ids.read_text()) if args.corpus_ids else []
    queries = json.loads(args.queries.read_text()) if args.queries else {}
    from evidencell.paths import AmbiguousNodeError

    try:
        reqs = build_requests(nodes, report_corpus_ids=report_ids, queries=queries)
    except (ValueError, LookupError, AmbiguousNodeError) as exc:
        print(f"ERROR: {exc}")
        return 1
    try:
        manifest = run(
            reqs, args.out, per_paper=args.per_paper, budget_tokens=args.budget_tokens,
            fulltext=not args.no_fulltext, allow_pdf=not args.no_pdf,
            refetch=args.refetch)
    except SnippetFetchError as exc:
        print(f"ERROR: {exc}")
        return 1

    for nid, m in manifest["nodes"].items():
        gaps = f", {len(m['gap_papers'])} gap papers" if m["gap_papers"] else ""
        trunc = " [raw hit FETCH_LIMIT]" if m["raw_truncated"] else ""
        print(f"{nid}: {m['kept_snippets']} snippets + {m['fulltext_passages']} full-text "
              f"passages from {m['papers']} papers, ~{m['approx_tokens']} tokens{gaps}{trunc}")
    print(f"→ {args.out}/snippets/  (manifest: {args.out}/snippets_manifest.json)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
