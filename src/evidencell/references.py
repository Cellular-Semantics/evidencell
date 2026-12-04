"""Utilities for reading and writing references.json quote stores.

references.json is the authoritative store for verified quotes and paper metadata.
PropertySource.quote_key values in KB YAML files must exist in references.json
before the pre-edit hook will allow the write.

The quote_key format is: {corpus_id}_{sha256[:8]} where the hash is over the
normalised quote text (lowercase + collapsed whitespace). This matches the
computation documented in workflows/asta-report-ingest.md and tested here.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from evidencell._refs_models import QuoteStatus, SourceMethod
from evidencell.quote_vocab import LEGACY_SOURCE_METHODS, normalise_quote


def source_document_id(pdf_path: str) -> str:
    """Stable SourceDocument id for a deepsearch report, from its filename."""
    stem = Path(pdf_path).stem.lower()
    slug = "".join(c if c.isalnum() else "_" for c in stem)
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug.strip("_")


def compute_quote_key(corpus_id: str, text: str) -> str:
    """Return the content-hashed quote key for a given corpus_id and quote text.

    Normalisation: lowercase + collapse all whitespace to single spaces.
    This matches the computation in asta-report-ingest.md so that quotes
    ingested by different workflows produce the same key for identical text.

    Args:
        corpus_id: Semantic Scholar numerical corpus ID (string).
        text: Verbatim quote text (will be normalised before hashing).

    Returns:
        Quote key in the form "{corpus_id}_{hash8}".
    """
    normalised = " ".join(text.lower().split())
    h = hashlib.sha256(normalised.encode()).hexdigest()[:8]
    return f"{corpus_id}_{h}"


def write_quote_to_refs(
    region_dir: Path,
    corpus_id: str,
    quote_text: str,
    section: str,
    source_method: SourceMethod | str,
    added_by: str,
    paper_meta: dict | None = None,
    source_document: str | None = None,
) -> str:
    """Add a quote to a region's store, creating the paper if it is new.

    The single supported write path. It derives the quote key from the text, so
    the key always attests what it indexes, and it is idempotent: re-adding the
    same passage returns the same key and changes nothing. Paper identity is
    written once and never overwritten — `paper_meta` is ignored when the paper
    already exists.

    Args:
        region_dir: The region's store directory, e.g. `references/hippocampus`.
            Use `paths.refs_dir_for_region()` or `refs_dir_for_graph()`.
        corpus_id: Semantic Scholar numerical corpus ID (string).
        quote_text: Verbatim quote text.
        section: Section of the source document the passage came from.
        source_method: How the text was obtained: a SourceMethod value
            (schema/references.yaml). Legacy spellings are refused.
        added_by: Identifier of the run adding this quote.
        paper_meta: Metadata used only when creating a new paper record.
        source_document: For a DEEPSEARCH_REPORT quote, the SourceDocument id
            of the report it came from (see `migrate_refs._source_id`). It is
            what lets `verify-quotes` re-read the report.

    Returns:
        The quote_key, e.g. "201041756_a3f8c291".
    """
    # The store used to be a single references.json. Passing that old path now
    # would create a *directory* of that name under the region, and every
    # later read would raise ShadowedStoreError. Fail clearly instead.
    if region_dir.name == "references.json":
        raise ValueError(
            f"{region_dir} is the retired monolith path. Pass the region "
            f"directory instead ({region_dir.parent}); the store is papers/ + "
            f"quotes/, not a single file."
        )

    try:
        method = SourceMethod(source_method)
    except ValueError:
        current = LEGACY_SOURCE_METHODS.get(str(source_method).strip().lower())
        hint = f" The current name is {current.value!r}." if current else ""
        raise ValueError(
            f"source_method {source_method!r} is not a SourceMethod value.{hint} "
            f"Expected one of {[m.value for m in SourceMethod]}."
        ) from None
    if method is SourceMethod.UNRECORDED:
        raise ValueError("source_method UNRECORDED is for legacy quotes only; "
                         "name the route the text came from.")

    quote_key = compute_quote_key(corpus_id, quote_text)
    quote_record = {
        "text": quote_text,
        "section": section,
        "claims": [],
        "source_method": method.value,
        "status": QuoteStatus.PENDING.value,
        "added_by": added_by,
    }
    if source_document:
        quote_record["source_document"] = source_document

    paper_file = region_dir / _PAPERS_DIR / f"{corpus_id}.json"
    if not paper_file.exists():
        save_paper(region_dir, corpus_id, _build_paper_entry(corpus_id, paper_meta or {}))
    append_quote(region_dir, corpus_id, quote_key, quote_record)
    return quote_key


def _build_paper_entry(corpus_id: str, meta: dict) -> dict:
    """Build a references.json paper entry from paper_catalogue metadata."""
    # Build author_keys: ["Last et al., Year"] style
    author_keys: list[str] = meta.get("author_keys", [])
    if not author_keys:
        authors = meta.get("authors", [])
        year = meta.get("year", "")
        if authors:
            # authors may be list of strings or list of dicts with "name"
            first = authors[0]
            if isinstance(first, dict):
                first = first.get("name", "")
            last = first.split()[-1] if first else "Unknown"
            suffix = f" et al., {year}" if len(authors) > 1 else f", {year}"
            author_keys = [f"{last}{suffix}"]

    # Resolve pmid — paper_catalogue uses externalIds.PubMed
    pmid = meta.get("pmid", "")
    if not pmid:
        ext = meta.get("externalIds", {})
        pmid = str(ext.get("PubMed", "")) if ext else ""

    # Resolve doi
    doi = meta.get("doi", "")
    if not doi:
        ext = meta.get("externalIds", {})
        doi = ext.get("DOI", "") if ext else ""

    return {
        "corpus_id": corpus_id,
        "author_keys": author_keys,
        "title": meta.get("title", ""),
        "year": meta.get("year", None),
        "authors": _normalise_authors(meta.get("authors", [])),
        "pmid": pmid,
        "doi": doi,
        "resolution_confidence": meta.get("resolution_confidence", "LOW"),
        "quotes": {},
    }


def _normalise_authors(authors) -> list[str]:
    """Normalise an authors field to list[str] of full names.

    Accepts list[str] (canonical), list[dict] (Semantic Scholar batch shape),
    or a comma-joined string with an optional 'et al.' suffix (the historical
    asta-report-ingest free-form-writer shape — see
    planning/minirefs_author_rendering_fix.md).
    """
    if not authors:
        return []
    if isinstance(authors, str):
        s = authors.strip()
        if not s:
            return []
        for suffix in (", et al.", ", et al", " et al.", " et al"):
            if s.endswith(suffix):
                s = s[: -len(suffix)].rstrip(",").rstrip()
                break
        return [part.strip() for part in s.split(",") if part.strip()]
    result: list[str] = []
    for a in authors:
        if isinstance(a, str):
            result.append(a)
        elif isinstance(a, dict):
            name = a.get("name", "")
            if name:
                result.append(name)
    return result


# ══════════════════════════════════════════════════════════════════════════════
# Split layout: papers/ + quotes/
# ══════════════════════════════════════════════════════════════════════════════
#
# The monolithic references.json conflated two things with different lifecycles:
# paper identity, written once at ingest and immutable thereafter, and quotes,
# which accumulate as successive deepsearches surface passages from the same
# paper. Holding both in one file meant every quote-adding write had the whole
# identity block in its blast radius.
#
#   references/{region}/
#     papers/{corpus_id}.json    identity — write-once
#     quotes/{corpus_id}.json    {quote_key: quote} — append-only
#
# quote_key is unchanged ({corpus_id}_{hash}); this moves where quotes live, not
# what they are called, so no KB YAML or report needs touching.
#
# `load_store()` reads either layout and returns the legacy single-dict shape,
# so existing readers work untouched during migration. See
# planning/pub_store_split_followup.md for the plan to remove that shim.

_PAPERS_DIR = "papers"
_QUOTES_DIR = "quotes"


def region_name(region_dir: Path) -> str:
    """Region a store directory denotes. Message text should use this rather
    than reaching for `.name` directly, so the spelling stays in one place."""
    return region_dir.name


def store_exists(region_dir: Path) -> bool:
    """True when the region has a store.

    Readers must use this rather than `Path.exists()`. Every provenance check
    treats a missing store as "nothing to check" and returns [], so a bare
    existence test against the wrong path silently disables the entire
    anti-hallucination guard for the region.

    Deliberately agrees with `load_store()`: a stray references.json with no
    papers/ is *not* a store. Reporting one would let checks run against an
    empty view and declare every citation unresolvable.
    """
    return (region_dir / _PAPERS_DIR).is_dir()


class ShadowedStoreError(RuntimeError):
    """A references.json exists alongside papers/ — two stores, one region."""


def _reject_shadowed_store(d: Path) -> None:
    """Refuse to read a region that has both layouts present.

    Reading the split and ignoring the monolith would silently discard whatever
    is in the monolith: a write lands, the file is visibly on disk, and the
    content never appears. Workflow docs still mention references.json by name,
    so this is reachable by an agent following current instructions. Fail loudly
    instead of quietly preferring one copy.
    """
    legacy = d / "references.json"
    if legacy.exists() and (d / _PAPERS_DIR).is_dir():
        raise ShadowedStoreError(
            f"{legacy} exists alongside {d / _PAPERS_DIR}. This region is split; "
            f"references.json is no longer read and its contents would be "
            f"silently ignored. Merge it in via references.write_quote_to_refs() "
            f"(or delete it if redundant), then retry."
        )


def load_store(refs_path: Path) -> dict:
    """Read a whole region: identity with each paper's quotes attached.

    Returns `{corpus_id: {...paper..., "quotes": {...}}}`, or `{}` when the
    region has no store. A stray `_meta.json` (retired region bookkeeping,
    #192) is ignored.

    This is the *whole-region* view, and it is the expensive one — it reads
    every paper and every quote. Two callers legitimately want it:
    `render`, which needs identity for citations and text for blockquotes, and
    `qc_content`, which validates the store end to end. Anything asking a
    narrower question should use `load_papers()` or `load_quotes()` instead.

    Raises ShadowedStoreError if a stray references.json sits beside papers/.
    """
    d = refs_path
    _reject_shadowed_store(d)
    return _load_split(d)


def load_papers(refs_path: Path) -> dict[str, dict]:
    """Paper identity records for a region, keyed by corpus_id.

    Reads only papers/. Callers answering questions about *which paper* — is
    this PMID known, what does this corpus ID resolve to — have no business
    parsing quote text to do it.
    """
    d = refs_path
    _reject_shadowed_store(d)
    papers_dir = d / _PAPERS_DIR
    if not papers_dir.is_dir():
        return {}
    out: dict[str, dict] = {}
    for f in sorted(papers_dir.glob("*.json")):
        entry = json.loads(f.read_text(encoding="utf-8"))
        out[str(entry.get("corpus_id") or f.stem)] = entry
    return out


def load_quotes(refs_path: Path) -> dict[str, dict]:
    """Every quote in a region, keyed by quote_key.

    Reads only quotes/. The key already carries the corpus_id, so callers
    needing the owning paper can derive it without loading identity records.
    """
    d = refs_path
    _reject_shadowed_store(d)
    quotes_dir = d / _QUOTES_DIR
    if not quotes_dir.is_dir():
        return {}
    out: dict[str, dict] = {}
    for f in sorted(quotes_dir.glob("*.json")):
        payload = _read_quote_file(f)
        if isinstance(payload, dict):
            out.update(payload)
    return out


def _load_split(d: Path) -> dict:
    """Read the split layout, without the shadowed-store check.

    Migration legitimately produces a transient state where papers/ and
    references.json coexist: it writes the split files, verifies them, and only
    then removes the monolith. The public loader must reject that state; the
    migration needs to read through it to confirm the split before deleting
    the only other copy.
    """
    store: dict = {}
    quotes_dir = d / _QUOTES_DIR
    for paper_file in sorted((d / _PAPERS_DIR).glob("*.json")):
        corpus_id = paper_file.stem
        entry = json.loads(paper_file.read_text(encoding="utf-8"))
        quote_file = quotes_dir / f"{corpus_id}.json"
        entry["quotes"] = (
            _read_quote_file(quote_file) if quote_file.exists() else {}
        )
        store[corpus_id] = entry
    return store


def _normalised(quotes: dict) -> dict:
    """Quotes with legacy source_method/status values mapped to the current
    vocabulary (#290). The committed store is migrated; this is the read path
    for files written before the cutover, e.g. on another branch."""
    return {k: normalise_quote(q) if isinstance(q, dict) else q
            for k, q in quotes.items()}


def _read_quote_file(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return _normalised(payload) if isinstance(payload, dict) else payload


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def save_paper(refs_path: Path, corpus_id: str, entry: dict) -> Path:
    """Write a paper identity record. Refuses to overwrite an existing one.

    Identity is set once at ingest. A genuine correction (as with the Hochgerner
    corpus_id re-key) is a deliberate, reviewed act — it should not be reachable
    by a function whose job is adding papers.
    """
    path = refs_path / _PAPERS_DIR / f"{corpus_id}.json"
    if path.exists():
        raise FileExistsError(
            f"paper {corpus_id} already exists at {path}. Identity is write-once; "
            f"edit the file deliberately if a correction is genuinely needed."
        )
    payload = {k: v for k, v in entry.items() if k != "quotes"}
    payload.setdefault("corpus_id", corpus_id)
    _write_json(path, payload)
    return path


def append_quote(refs_path: Path, corpus_id: str, quote_key: str, quote: dict) -> bool:
    """Add one quote to a paper's quote file. Returns True if it was new.

    Append-only and idempotent: an existing key is left exactly as it is, so a
    later deepsearch surfacing the same passage cannot alter what is recorded.
    """
    path = refs_path / _QUOTES_DIR / f"{corpus_id}.json"
    # Normalised so a pre-cutover file is not rewritten half old, half new.
    quotes = _read_quote_file(path) if path.exists() else {}
    if quote_key in quotes:
        return False
    quotes[quote_key] = quote
    _write_json(path, quotes)
    return True


# Fields a verification may set on an existing quote. Text and key never
# change; claims and hints are curation, not verification.
VERIFICATION_FIELDS = frozenset({
    "status", "verified_against", "verified_on", "spliced", "extraction_issue",
})


def record_verification(refs_path: Path, corpus_id: str, quote_key: str,
                        result: dict) -> bool:
    """Write a verification result onto one stored quote. Returns True if changed.

    Only `VERIFICATION_FIELDS` may be set; a key mapped to None is removed (a
    re-check that clears an earlier `spliced` or `extraction_issue`). Raises
    KeyError when the quote does not exist: a verdict is about a stored quote,
    never a way to add one.
    """
    stray = set(result) - VERIFICATION_FIELDS
    if stray:
        raise ValueError(f"not verification fields: {sorted(stray)}")
    path = refs_path / _QUOTES_DIR / f"{corpus_id}.json"
    quotes = _read_quote_file(path) if path.exists() else {}
    if quote_key not in quotes:
        raise KeyError(f"quote {quote_key} is not in {path}")
    before = dict(quotes[quote_key])
    quote = quotes[quote_key]
    for field, value in result.items():
        if value is None:
            quote.pop(field, None)
        else:
            quote[field] = value
    if quote == before:
        return False
    _write_json(path, quotes)
    return True


def set_paper_license(refs_path: Path, corpus_id: str, license: str) -> bool:
    """Record a paper's licence if it has none. Returns True if written.

    Paper records are write-once for identity; the licence is not identity,
    and filling an absent field is the one change the append-only guard allows.
    A licence already recorded is left alone.
    """
    path = refs_path / _PAPERS_DIR / f"{corpus_id}.json"
    entry = json.loads(path.read_text(encoding="utf-8"))
    if entry.get("license"):
        return False
    entry["license"] = license
    _write_json(path, entry)
    return True
