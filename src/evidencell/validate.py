# validate.py — structural validation logic for KB YAML files
#
# Wraps linkml-validate and provides structural integrity checks.
# Imported by .claude/hooks/validate_mapping_hook.py and by pytest.

from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

import yaml

from evidencell.references import (
    compute_quote_key,
    load_papers,
    load_quotes,
    region_name,
    store_exists,
)

# ── Constants ──────────────────────────────────────────────────────────────────

# Snippet values that look like placeholders rather than real verbatim text
PLACEHOLDER_SNIPPETS: frozenset[str] = frozenset(
    {"TODO", "ADD SNIPPET", "PLACEHOLDER", "TBD", "...", "FIXME"}
)


# ── Structural checks ──────────────────────────────────────────────────────────

def structural_checks(doc: dict) -> list[str]:
    """
    Validate graph integrity beyond what LinkML checks.

    Checks:
    - No duplicate node IDs
    - Edge lit_type / taxonomy_type reference existing node IDs
    - Each edge has at least one evidence item
    - No empty or placeholder snippet values in LiteratureEvidence
    - Terminal nodes (is_terminal=true) have cell_set_accession populated

    Returns a list of error strings; empty list = OK.
    """
    errors: list[str] = []
    nodes = doc.get("nodes") or []
    edges = doc.get("edges") or []

    # Build node ID index; check for duplicates
    node_ids: dict[str, dict] = {}
    for node in nodes:
        nid = node.get("id")
        if not nid:
            continue
        if nid in node_ids:
            errors.append(f"Duplicate node id: '{nid}'")
        else:
            node_ids[nid] = node

    for edge in edges:
        eid = edge.get("id", "<unnamed edge>")

        # Endpoint references
        for ref_field in ("lit_type", "taxonomy_type"):
            ref = edge.get(ref_field)
            if ref and ref not in node_ids:
                errors.append(
                    f"Edge '{eid}': {ref_field}='{ref}' does not match any node id. "
                    f"Known ids: {sorted(node_ids)}"
                )

        # Evidence list presence
        evidence = edge.get("evidence")
        if not isinstance(evidence, list) or len(evidence) == 0:
            errors.append(
                f"Edge '{eid}': 'evidence' must be a non-empty list (min 1 item required)"
            )
            continue

        # Snippet quality checks on each evidence item
        for ev in evidence:
            if not isinstance(ev, dict):
                continue
            snippet = ev.get("snippet")
            if snippet is None:
                continue  # Not a LiteratureEvidence, or snippet not yet added
            stripped = str(snippet).strip()
            if stripped == "":
                errors.append(
                    f"Edge '{eid}': evidence has an empty 'snippet'. "
                    "Must be verbatim text copied from the cited paper."
                )
            elif stripped.upper() in PLACEHOLDER_SNIPPETS or stripped.upper().startswith("TODO"):
                errors.append(
                    f"Edge '{eid}': snippet looks like a placeholder: '{stripped}'. "
                    "Replace with an exact substring from the cited paper."
                )

    # Terminal nodes must have cell_set_accession
    for node in nodes:
        if node.get("is_terminal") is True and not node.get("cell_set_accession"):
            errors.append(
                f"Node '{node.get('id')}': is_terminal=true but "
                "cell_set_accession is missing or empty"
            )

    return errors


# ── Quote key provenance check ─────────────────────────────────────────────────

def _collect_quote_keys(obj: object, result: list[str] | None = None) -> list[str]:
    """Recursively collect all 'quote_key' values, and the members of
    'quote_keys' lists (workflow run files), from a nested dict/list."""
    if result is None:
        result = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "quote_key" and isinstance(v, str) and v:
                result.append(v)
            elif k == "quote_keys" and isinstance(v, list):
                result.extend(q for q in v if isinstance(q, str) and q)
            else:
                _collect_quote_keys(v, result)
    elif isinstance(obj, list):
        for item in obj:
            _collect_quote_keys(item, result)
    return result


def check_quote_keys(doc: dict, refs_path: Path) -> list[str]:
    """
    Check that every quote_key value in the YAML exists in references.json.

    Returns a list of error strings; empty = OK.
    Skips silently if references.json does not exist (fresh graph with no refs yet).
    """
    if not store_exists(refs_path):
        return []

    try:
        known: set[str] = set(load_quotes(refs_path))
    except (json.JSONDecodeError, OSError):
        return [f"Could not read the {region_name(refs_path)} reference store"]

    errors: list[str] = []
    for qk in _collect_quote_keys(doc):
        if qk not in known:
            errors.append(
                f"quote_key '{qk}' not found in the {region_name(refs_path)} reference store. "
                "Add the quote through the validated ingest path before referencing it."
            )
    return errors


def _known_identifiers(refs_path: Path) -> tuple[set[str], set[str]]:
    """(pmids, lowercased dois) recorded for a region. Reads identity only."""
    pmids: set[str] = set()
    dois: set[str] = set()
    for entry in load_papers(refs_path).values():
        if pmid := entry.get("pmid"):
            pmids.add(str(pmid))
        if doi := entry.get("doi"):
            dois.add(str(doi).lower())
    return pmids, dois


# ── Reference PMID/DOI check ───────────────────────────────────────────────────

# Matches ref: values that carry a PMID or DOI identifier
_PMID_RE = re.compile(r"^PMID:(\d+)$", re.IGNORECASE)
_DOI_RE = re.compile(r"^DOI:(.+)$", re.IGNORECASE)


def _collect_refs(obj: object, result: list[str] | None = None) -> list[str]:
    """Recursively collect all 'ref' string values from a nested dict/list."""
    if result is None:
        result = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "ref" and isinstance(v, str) and v:
                result.append(v)
            else:
                _collect_refs(v, result)
    elif isinstance(obj, list):
        for item in obj:
            _collect_refs(item, result)
    return result


def check_ref_pmids(doc: dict, refs_path: Path) -> list[str]:
    """
    Check that every PMID: or DOI: ref cited in the YAML has an entry in references.json.

    This prevents hallucinated PMIDs from being committed: if an agent invents a
    citation, the PMID will not be present in the validated references store.

    Skips silently if references.json does not exist.
    """
    if not store_exists(refs_path):
        return []

    try:
        known_pmids, known_dois = _known_identifiers(refs_path)
    except (json.JSONDecodeError, OSError):
        return []  # Already flagged by check_quote_keys if called first

    errors: list[str] = []
    for ref in _collect_refs(doc):
        m = _PMID_RE.match(ref.strip())
        if m:
            pmid = m.group(1)
            if pmid not in known_pmids:
                errors.append(
                    f"ref 'PMID:{pmid}' not found in the {region_name(refs_path)} reference store. "
                    "Add the reference through the validated ingest path first."
                )
            continue
        m = _DOI_RE.match(ref.strip())
        if m:
            doi = m.group(1).lower()
            if doi not in known_dois:
                errors.append(
                    f"ref 'DOI:{m.group(1)}' not found in the {region_name(refs_path)} reference store. "
                    "Add the reference through the validated ingest path first."
                )

    return errors


# ── Flat citation-list check (definition_references, xrefs) ────────────────────

# Node-level fields that hold a bare list of citation strings rather than a list
# of objects with a `ref:` key. `_collect_refs` cannot see these (it only yields
# values keyed `ref`), so they bypass check_ref_pmids entirely. See issues #81
# and #133: 48/192 definition_references entries do not resolve, and some point
# at unrelated papers.
#
# Kept separate from check_ref_pmids so the pre-edit hook's blocking behaviour is
# unchanged while the backlog is remediated — `just qc-content` reports these as
# warnings today, and they are promoted to hook/CI errors once the count is zero.
_FLAT_CITATION_FIELDS = ("definition_references", "prior_reference", "xrefs")


def _collect_flat_refs(
    obj: object,
    field_names: tuple[str, ...] = _FLAT_CITATION_FIELDS,
    result: list[tuple[str, str]] | None = None,
) -> list[tuple[str, str]]:
    """Recursively collect (field_name, citation) pairs from flat citation lists.

    Only string members are yielded. Non-citation members (CCN accessions such as
    ``CS20230722_SUPT_0069``, which legitimately appear in ``xrefs``) are returned
    too; filtering to PMID:/DOI: forms is the caller's job.
    """
    if result is None:
        result = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in field_names and isinstance(v, list):
                for item in v:
                    if isinstance(item, str) and item:
                        result.append((k, item))
            else:
                _collect_flat_refs(v, field_names, result)
    elif isinstance(obj, list):
        for item in obj:
            _collect_flat_refs(item, field_names, result)
    return result


def check_flat_ref_pmids(doc: dict, refs_path: Path) -> list[str]:
    """Check PMID:/DOI: entries in flat citation lists against references.json.

    Companion to :func:`check_ref_pmids` covering the fields listed in
    ``_FLAT_CITATION_FIELDS``. Entries that are not PMID:/DOI: shaped are skipped
    silently. Skips entirely when references.json is absent.

    Returns a list of error strings; empty = OK.
    """
    if not store_exists(refs_path):
        return []

    try:
        known_pmids, known_dois = _known_identifiers(refs_path)
    except (json.JSONDecodeError, OSError):
        return []

    errors: list[str] = []
    for field, raw in _collect_flat_refs(doc):
        ref = raw.strip()
        if m := _PMID_RE.match(ref):
            if m.group(1) not in known_pmids:
                errors.append(
                    f"{field}: 'PMID:{m.group(1)}' not found in the {region_name(refs_path)} reference store. "
                    "Either ingest the paper or remove the citation."
                )
        elif m := _DOI_RE.match(ref):
            if m.group(1).lower() not in known_dois:
                errors.append(
                    f"{field}: 'DOI:{m.group(1)}' not found in the {region_name(refs_path)} reference store. "
                    "Either ingest the paper or remove the citation."
                )
    return errors


# ── Quote-key integrity ───────────────────────────────────────────────────────

def _quote_key_errors(corpus_id: str, quote_key: str, quote: object) -> list[str]:
    """Integrity errors for one quote: its key must hash its own text."""
    text = quote.get("text") if isinstance(quote, dict) else quote
    if not isinstance(text, str) or not text:
        return [f"quote '{quote_key}' has no text — the key cannot attest anything."]
    expected = compute_quote_key(str(corpus_id), text)
    if expected != quote_key:
        return [
            f"quote_key '{quote_key}' does not match its text "
            f"(text hashes to '{expected}'). The key is a content hash, so "
            f"either the text was altered after the key was minted or the key "
            f"was not derived from it. Re-add the quote via "
            f"references.write_quote_to_refs()."
        ]
    return []


def check_quote_key_integrity(store: dict) -> list[str]:
    """Verify every quote_key is the content hash of the text it indexes.

    A quote key is ``{corpus_id}_{sha256(normalised text)[:8]}``, so each key is
    an assertion about its own value: *this exact text came from this paper*.
    Recomputing the hash is therefore a complete integrity check on the quote
    payload — it catches text edited after the key was minted, a key copied
    between quotes, and a key authored by hand rather than derived.

    That is not a hypothetical. The hippocampus store carried one such quote for
    six months: key ``11290620_d7c0cc69`` over text hashing to ``128a9329``, a
    curator-assembled composite whose key attested nothing. Splitting papers
    from quotes stops a quote write corrupting *paper identity*; only this check
    stops it corrupting *other quotes*.

    Takes a parsed whole-region store (the `load_store()` shape). Per-file
    callers — the pre-edit hook — use `check_quote_set()` on a single
    ``quotes/{cid}.json`` payload instead. Returns a list of error strings;
    empty = OK.
    """
    errors: list[str] = []
    for corpus_id, entry in store.items():
        if corpus_id.startswith("_") or not isinstance(entry, dict):
            continue
        for quote_key, quote in (entry.get("quotes") or {}).items():
            errors += _quote_key_errors(str(corpus_id), quote_key, quote)
    return errors


# ── Reference-store schema conformance ───────────────────────────────────────

# The intended retrieval vocabulary. Held here rather than enforced as a schema
# enum because 22 legacy quotes record an experimental method in this field;
# mapping those onto retrieval values would invent provenance. Reported instead.
SOURCE_METHODS = frozenset({
    "asta_report", "asta_snippet", "europepmc_fulltext",
    "targeted_fulltext_retrieval", "abstract_only", "primary",
})


def check_paper_record(corpus_id: str, record: dict) -> list[str]:
    """Validate one ``papers/{cid}.json`` payload as a `Paper`.

    The split store keeps paper identity and quotes in separate files with
    separate schema classes. Validating each file against its own class is what
    lets the hook judge a quotes write on the quotes alone (issue #168): the old
    approach rebuilt the retired monolith shape from a quotes file and then
    failed every write for the paper fields the quotes file never carried.

    Uses the generated pydantic models, in process: linkml-validate costs ~1.5s
    per subprocess, which across 540 store files would be minutes per sweep.
    """
    from pydantic import ValidationError

    from evidencell._refs_models import Paper

    if not isinstance(record, dict):
        return [f"paper '{corpus_id}': not an object"]
    try:
        Paper.model_validate(record)
    except ValidationError as exc:
        return [
            f"paper '{corpus_id}': {'.'.join(str(x) for x in e['loc'])}: {e['msg']}"
            for e in exc.errors()
        ]
    return []


def _quote_schema_errors(quote_key: str, quote: object) -> list[str]:
    from pydantic import ValidationError

    from evidencell._refs_models import Quote

    if not isinstance(quote, dict):
        return [f"quote '{quote_key}': not an object"]
    try:
        Quote.model_validate(quote)
    except ValidationError as exc:
        return [
            f"quote '{quote_key}': {'.'.join(str(x) for x in e['loc'])}: {e['msg']}"
            for e in exc.errors()
        ]
    return []


def check_quote_set(corpus_id: str, quotes: dict) -> list[str]:
    """Validate one ``quotes/{cid}.json`` payload: ``{quote_key: Quote}``.

    Each value must conform to `Quote` and each key must equal
    ``compute_quote_key(corpus_id, text)``. This is the complete per-file
    contract for a quotes file; nothing about the owning paper is needed to
    judge it, which is the point — see `check_paper_record`.
    """
    if not isinstance(quotes, dict):
        return [f"quotes file for '{corpus_id}' must be a JSON object keyed by quote_key"]
    errors: list[str] = []
    for quote_key, quote in quotes.items():
        schema = _quote_schema_errors(quote_key, quote)
        errors += schema
        if not schema:
            errors += _quote_key_errors(corpus_id, quote_key, quote)
    return errors


def check_store_records(store: dict) -> list[str]:
    """Validate paper and quote records against schema/references.yaml.

    Whole-region form over the `load_store()` shape, used by the `qc-content`
    sweep. Thin wrapper over `check_paper_record` and the per-quote schema check;
    key integrity is reported separately by `check_quote_key_integrity` so the
    sweep's finding categories stay distinct.
    """
    errors: list[str] = []
    for corpus_id, entry in store.items():
        if corpus_id.startswith("_") or not isinstance(entry, dict):
            continue
        paper = {k: v for k, v in entry.items() if k != "quotes"}
        errors += check_paper_record(str(corpus_id), paper)
        for quote_key, quote in (entry.get("quotes") or {}).items():
            errors += _quote_schema_errors(quote_key, quote)
    return errors


def check_source_methods(store: dict) -> list[str]:
    """Flag source_method values outside the intended vocabulary."""
    errors: list[str] = []
    for corpus_id, entry in store.items():
        if corpus_id.startswith("_") or not isinstance(entry, dict):
            continue
        for quote_key, quote in (entry.get("quotes") or {}).items():
            if not isinstance(quote, dict):
                continue
            value = quote.get("source_method")
            if value and str(value).strip().lower() not in SOURCE_METHODS:
                errors.append(
                    f"quote '{quote_key}': source_method {value!r} is not a retrieval "
                    f"method. Expected one of {sorted(SOURCE_METHODS)}. Experimental "
                    f"methods describe how a finding was made, not how the text was "
                    f"obtained."
                )
    return errors


def check_source_documents(store: dict, known_sources: set[str]) -> list[str]:
    """Report ASTA_REPORT quotes whose source document is unrecorded.

    ASTA report text is ASTA's prose about a paper, not necessarily the paper's
    own words, so knowing which report a passage came from is what makes it
    checkable at all.

    Reports **one finding per affected paper**, not one per quote. The
    distinction matters for the baseline: 241 quotes are affected, and those
    deepsearch PDFs were never committed, so a per-quote finding fills three
    quarters of the baseline. Collapsed, the same fact costs one line per paper
    and the count tracks papers still needing provenance.

    Note the PDF is not the only possible oracle: verifying the quote against
    the *paper* would make the missing report irrelevant, and is the stronger
    check since the report only paraphrases the paper (issue #143).

    A `source_document` pointing at a record that does not exist is a different
    problem — a broken reference rather than a missing one — so it stays
    per-quote.
    """
    errors: list[str] = []
    unrecorded: dict[str, int] = {}

    for corpus_id, entry in store.items():
        if corpus_id.startswith("_") or not isinstance(entry, dict):
            continue
        for quote_key, quote in (entry.get("quotes") or {}).items():
            if not isinstance(quote, dict):
                continue
            if (quote.get("source_method") or "").lower() != "asta_report":
                continue
            sid = quote.get("source_document")
            if not sid:
                unrecorded[corpus_id] = unrecorded.get(corpus_id, 0) + 1
            elif sid not in known_sources:
                errors.append(
                    f"quote '{quote_key}': source_document '{sid}' has no record "
                    f"under references/{{region}}/sources/."
                )

    for corpus_id, n in sorted(unrecorded.items()):
        errors.append(
            f"paper '{corpus_id}': {n} asta_report quote(s) with no "
            f"source_document — the ASTA report they came from is unrecorded."
        )
    return errors


# ── Reference-store append-only guard ─────────────────────────────────────────

# Paper fields that identify *which* paper an entry is. A quote-adding write has
# no business touching these; changing one silently re-points every citation
# that resolves through this entry.
_IDENTITY_FIELDS = ("corpus_id", "pmid", "doi", "title", "year", "authors")


def check_paper_append_only(corpus_id: str, old: dict, new: dict) -> list[str]:
    """Verify a ``papers/{cid}.json`` rewrite leaves identity untouched.

    Identity is set once at ingest. Changing a set field is rejected; filling a
    field that was previously absent or empty is allowed — that is exactly what
    repairing an incomplete record (the hook's advisory warning on a quotes
    write) needs to do.
    """
    errors: list[str] = []
    if not isinstance(new, dict):
        return [f"paper '{corpus_id}' would be replaced by a non-object."]
    for fld in _IDENTITY_FIELDS:
        before, after = old.get(fld), new.get(fld)
        if before and before != after:
            errors.append(
                f"paper '{corpus_id}': identity field '{fld}' would change "
                f"from {before!r} to {after!r}. Identity is set once at ingest; "
                f"a correction needs its own reviewed change, not a quote write."
            )
    return errors


def check_quote_set_append_only(old: dict, new: dict, corpus_id: str = "") -> list[str]:
    """Verify a ``quotes/{cid}.json`` rewrite only adds.

    No key may be dropped, and the ``text`` of a surviving key may not change:
    the key hashes the text, so a text edit under the same key is a quote
    silently replaced. Other fields (``claims``, ``status``, hints) are curation
    state and may be edited freely.
    """
    errors: list[str] = []
    label = f"paper '{corpus_id}': " if corpus_id else ""
    if not isinstance(new, dict):
        return [f"{label}quotes would be replaced by a non-object."]
    for qk, old_quote in old.items():
        if qk not in new:
            errors.append(
                f"{label}quote '{qk}' would be removed. "
                f"Quotes accumulate; they are not replaced."
            )
            continue
        new_quote = new[qk]
        old_text = old_quote.get("text") if isinstance(old_quote, dict) else old_quote
        new_text = new_quote.get("text") if isinstance(new_quote, dict) else new_quote
        if old_text and old_text != new_text:
            errors.append(
                f"{label}quote '{qk}': text would change. The key hashes the text, "
                f"so this replaces the quote. Add a corrected quote via "
                f"references.write_quote_to_refs() instead of editing this one."
            )
    return errors


def check_store_append_only(old: dict, new: dict) -> list[str]:
    """Verify a whole-store write only adds — never drops or rewrites.

    The reference store is append-only by design: papers are ingested once and
    quotes accumulate as successive deepsearches surface them. Nothing in that
    workflow legitimately removes a paper, removes a quote, or edits a paper's
    identity. `write_quote_to_refs()` already behaves this way — it is
    idempotent and leaves existing entries untouched — but nothing forced its
    use, so a hand-edit or a careless whole-file rewrite could quietly discard
    content. This makes the append-only contract enforceable at write time.

    Whole-region form over the `load_store()` shape; thin wrapper over
    `check_paper_append_only` and `check_quote_set_append_only`. Returns a list
    of error strings; empty = OK.
    """
    errors: list[str] = []

    for corpus_id, old_entry in old.items():
        if corpus_id.startswith("_") or not isinstance(old_entry, dict):
            continue

        new_entry = new.get(corpus_id)
        if new_entry is None:
            errors.append(
                f"paper '{corpus_id}' ({str(old_entry.get('title', ''))[:50]}) "
                f"would be removed. The reference store is append-only."
            )
            continue
        if not isinstance(new_entry, dict):
            errors.append(f"paper '{corpus_id}' would be replaced by a non-object.")
            continue

        errors += check_paper_append_only(str(corpus_id), old_entry, new_entry)
        errors += check_quote_set_append_only(
            old_entry.get("quotes") or {}, new_entry.get("quotes") or {},
            corpus_id=str(corpus_id),
        )

    return errors


# ── AT run_ref validation ──────────────────────────────────────────────────────

def _collect_run_refs(obj: object, result: list[str] | None = None) -> list[str]:
    """Recursively collect all ``run_ref`` string values from a nested dict/list."""
    if result is None:
        result = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "run_ref" and isinstance(v, str) and v:
                result.append(v)
            else:
                _collect_run_refs(v, result)
    elif isinstance(obj, list):
        for item in obj:
            _collect_run_refs(item, result)
    return result


def check_run_refs(doc: dict, index_path: Path) -> list[str]:
    """Check that every ``run_ref`` value resolves to a registered AT run.

    Reads ``index_path`` (``kb/annotation_transfer_runs/index.yaml``) and
    verifies each ``run_ref`` in the document appears under ``runs:``.

    Returns a list of error strings; empty = OK.
    Skips silently when the index file does not exist (no AT runs registered yet).
    """
    run_refs = _collect_run_refs(doc)
    if not run_refs:
        return []

    if not index_path.exists():
        return []

    try:
        index = yaml.safe_load(index_path.read_text(encoding="utf-8")) or {}
    except Exception as exc:
        return [f"Could not read AT run index {index_path}: {exc}"]

    runs = index.get("runs") or []
    # Supports both list format (current: [{id: ...}, ...]) and legacy dict format
    if isinstance(runs, dict):
        known: set[str] = set(runs.keys())
    else:
        known: set[str] = {e["id"] for e in runs if isinstance(e, dict) and "id" in e}

    errors: list[str] = []
    for ref in run_refs:
        if ref not in known:
            errors.append(
                f"run_ref '{ref}' not found in {index_path.name}. "
                "Register the AT run with: just register-at-run"
            )
    return errors


# ── subtype_of parent resolution (#183) ────────────────────────────────────────

def check_subtype_parents(doc: dict, file_path: Path | None = None) -> list[str]:
    """Check that every ``subtype_of`` parent is a canonical literature node.

    A parent resolves if it is a non-stub node in this document, or a
    canonical node in any other kb/graphs file (via the KB index). Stubs and
    atlas nodes are not parents: a stub's real record lives elsewhere, and
    atlas hierarchy lives in the taxonomy. ``file_path`` is the file being
    written; its on-disk copy is ignored, since ``doc`` replaces it.

    Returns a list of error strings; empty = OK.
    """
    from evidencell import kb_index, paths

    claims = [
        (node.get("id"), assertion.get("parent"))
        for node in doc.get("nodes") or []
        if isinstance(node, dict)
        for assertion in node.get("subtype_of") or []
        if isinstance(assertion, dict) and assertion.get("parent")
    ]
    if not claims:
        return []

    local = {
        n["id"]: n for n in doc.get("nodes") or []
        if isinstance(n, dict) and n.get("id")
    }
    this_file = file_path.resolve() if file_path else None
    index = None
    errors: list[str] = []
    for child, parent in claims:
        if parent == child:
            errors.append(f"Node '{child}': subtype_of names itself as parent.")
            continue
        node = local.get(parent)
        if node is not None and not kb_index.is_stub(node):
            continue
        if node is not None and node.get("definition_basis") == paths.ATLAS_BASIS:
            errors.append(
                f"Node '{child}': subtype_of parent '{parent}' is an atlas node. "
                "Atlas hierarchy lives in the taxonomy; relate lit types to atlas "
                "nodes with a MappingEdge."
            )
            continue
        if index is None:
            try:
                index = kb_index.get_index()
            except kb_index.KbIndexError as exc:
                return [f"Cannot resolve subtype_of parents: {exc}"]
        canonical = [
            r for r in index.nodes.get(parent, [])
            if not r.is_stub and r.source_file.resolve() != this_file
        ]
        if not canonical:
            errors.append(
                f"Node '{child}': subtype_of parent '{parent}' is not a canonical "
                "node in this file or any kb/graphs file. Write the parent's node "
                "file first, or check the id."
            )
    return errors


# ── Edit simulation ────────────────────────────────────────────────────────────

def check_rationale_currency(doc: dict) -> list[str]:
    """Phase 3: for each edge with a stored ``rationale_source_hash``,
    recompute the hash from current state and compare. Mismatch =>
    return a warning string flagging the rationale as stale. Edges
    without a stored hash are ignored (they're either pre-Phase-3
    legacy stubs or just haven't been through gen-report yet — the
    "(verdict pending)" rendering convention covers them).

    Non-blocking — surfaced as warnings, not errors. Caller decides
    whether to treat as advisory or actionable.
    """
    from . import _rationale_hash

    warnings: list[str] = []
    nodes_by_id: dict[str, dict] = {}
    for n in doc.get("nodes") or []:
        if isinstance(n, dict) and n.get("id"):
            nodes_by_id[n["id"]] = n
    for edge in doc.get("edges") or []:
        if not isinstance(edge, dict):
            continue
        stored = edge.get("rationale_source_hash")
        if not stored:
            continue
        lit_node = nodes_by_id.get(edge.get("lit_type") or "")
        tax_node = nodes_by_id.get(edge.get("taxonomy_type") or "")
        if _rationale_hash.is_stale(edge, lit_node, tax_node):
            current = _rationale_hash.compute_hash(edge, lit_node, tax_node)
            warnings.append(
                f"Edge '{edge.get('id', '<unnamed>')}': rationale stale — "
                f"stored hash {stored}, current {current}. "
                f"Regenerate report via just gen-report-node."
            )
    return warnings


def simulate_edit(tool_name: str, tool_input: dict, file_path: Path) -> str:
    """
    Return the content a file would have after a proposed Claude Code edit tool call.

    Supports Write, Edit, and MultiEdit.
    """
    if tool_name == "Write":
        return tool_input.get("content", "")

    current = file_path.read_text(encoding="utf-8") if file_path.exists() else ""

    if tool_name == "Edit":
        old = tool_input.get("old_string", "")
        new = tool_input.get("new_string", "")
        replace_all = tool_input.get("replace_all", False)
        if old in current:
            return current.replace(old, new) if replace_all else current.replace(old, new, 1)

    elif tool_name == "MultiEdit":
        for edit in tool_input.get("edits", []):
            old = edit.get("old_string", "")
            new = edit.get("new_string", "")
            replace_all = edit.get("replace_all", False)
            if old in current:
                current = current.replace(old, new) if replace_all else current.replace(old, new, 1)

    return current


# ── LinkML schema validation (subprocess) ──────────────────────────────────────

def workflow_run_file(file_path: Path) -> tuple[str, str] | None:
    """
    (region, target class in workflow_schema.yaml) for a workflow run file that
    holds KB-pending content, or None for any other path.

    research/{region}/{run}/ingest_plan.yaml          → IngestPlan
    research/{region}/{run}/unplaced/{node_id}.yaml   → UnplacedFindings
    """
    parts = file_path.parts
    if "research" not in parts:
        return None
    i = parts.index("research")
    # region, run, then the file (or unplaced/file)
    rest = parts[i + 1:]
    if len(rest) == 3 and rest[2] == "ingest_plan.yaml":
        return rest[0], "IngestPlan"
    if len(rest) == 4 and rest[2] == "unplaced" and file_path.suffix == ".yaml":
        return rest[0], "UnplacedFindings"
    return None


def _target_class_for_kb_path(file_path: Path) -> str | None:
    """
    Pick the LinkML target_class for a KB YAML file by its location.

    Returns None if the file is in a path with no schema class (validation skipped).
    """
    parts = file_path.parts
    try:
        kb_idx = parts.index("kb")
    except ValueError:
        return "CellTypeMappingGraph"

    sub = parts[kb_idx + 1] if kb_idx + 1 < len(parts) else ""
    name = file_path.name

    if sub == "datasets":
        return "BulkDataset"
    if sub == "correlation_runs":
        if name == "manifest.yaml":
            return "CorrelationRun"
        return None
    if sub == "annotation_transfer_runs":
        if name == "manifest.yaml":
            return "AnnotationTransferRun"
        return None
    if sub == "de_runs":
        if name == "manifest.yaml":
            return "DifferentialExpressionRun"
        if name == "de_results.yaml":
            return "DifferentialExpressionResultSet"
        if name == "expr_results.yaml":
            return "ExpressionComparisonResultSet"
        return None
    if sub == "taxonomy":
        # Per-level taxonomy YAMLs; gzipped variants supported.
        taxonomy_levels = {
            "cluster.yaml", "supertype.yaml", "subclass.yaml",
            "class.yaml", "neurotransmitter.yaml",
            "cluster.yaml.gz", "supertype.yaml.gz", "subclass.yaml.gz",
            "class.yaml.gz", "neurotransmitter.yaml.gz",
        }
        if name in taxonomy_levels:
            return "TaxonomyNodeList"
        return None
    if sub == "graphs":
        return "CellTypeMappingGraph"
    return None


def linkml_validate(
    content: str,
    schema_path: Path,
    original_name: str = "input.yaml",
    file_path: Path | None = None,
    target_class: str | None = None,
) -> tuple[bool, str]:
    """
    Validate YAML content against a LinkML schema.

    Writes content to a temp file and runs linkml-validate as a subprocess.
    An explicit target_class wins; otherwise it is chosen by file_path
    location when provided, and defaults to CellTypeMappingGraph.

    Returns (passed: bool, output_text: str).
    """
    if not schema_path.exists():
        return True, f"(schema not found at {schema_path} — linkml-validate skipped)"

    if target_class is None and file_path is not None:
        target_class = _target_class_for_kb_path(file_path)
        if target_class is None:
            return True, f"(no schema class for {file_path} — linkml-validate skipped)"
    elif target_class is None:
        target_class = "CellTypeMappingGraph"

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir) / original_name
        tmp.write_text(content, encoding="utf-8")

        result = subprocess.run(
            [
                "uv", "run", "linkml-validate",
                "--schema", str(schema_path),
                "--target-class", target_class,
                str(tmp),
            ],
            capture_output=True,
            text=True,
            cwd=schema_path.parent.parent,  # project root (schema is at root/schema/...)
        )
        output = (result.stdout + result.stderr).strip()
        return result.returncode == 0, output


# ── Term-reference validation (linkml-term-validator + OAK) ────────────────────

_SQLITE_OBO_PREFIX = "sqlite:obo:"

# OAK adapter schemes that point at a local file. The substring after the
# colon is a filesystem path (relative to the project root or absolute).
_FILE_ADAPTER_PREFIXES = ("simpleobo:", "pronto:")


def _semsql_db_path(adapter_name: str) -> Path:
    """Return the on-disk path of an OAK semsql sqlite DB for `adapter_name`.

    Modern OAK (oaklib's SqlImplementation) caches semsql DBs under
    `~/.data/oaklib/{name}.db` (the gzipped form `{name}.db.gz` is the
    download, decompressed alongside on first use). Overridable via
    PYSTOW_HOME. Returns the decompressed `.db` path without checking
    existence; callers test `.exists()`.

    The earlier convention `~/.data/semsql/sqlite/{name}.db` is **not**
    used by current oaklib releases — checking it always missed and the
    soft-skip path silently bypassed term validation for every hook
    invocation. See the fix in the term-validation-bindings work.
    """
    try:
        import pystow  # local import — pystow is an oaklib dependency
        return pystow.join("oaklib", name=f"{adapter_name}.db")
    except ImportError:
        # Fallback for environments without pystow on the import path
        return Path.home() / ".data" / "oaklib" / f"{adapter_name}.db"


def oak_dbs_available(oak_config_path: Path) -> tuple[bool, list[str]]:
    """Return (all_present, missing_db_names).

    Reads `conf/oak_config.yaml` and checks each adapter's backing file:
      - `sqlite:obo:<name>`  → oaklib-cached semsql DB at ~/.data/oaklib/
      - `simpleobo:<path>` / `pronto:<path>` → local file relative to the
        project root (the parent of `conf/`).
      - Empty values are skipped (validation deliberately disabled).
      - Any other adapter scheme is ignored — we can't offline-check it.
    """
    if not oak_config_path.exists():
        # No config means no terms to validate — report as available.
        return True, []
    try:
        cfg = yaml.safe_load(oak_config_path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return True, []

    project_root = oak_config_path.parent.parent
    adapters = (cfg.get("ontology_adapters") or {})
    missing: list[str] = []
    for prefix, adapter in adapters.items():
        if not isinstance(adapter, str) or not adapter:
            continue
        if adapter.startswith(_SQLITE_OBO_PREFIX):
            name = adapter[len(_SQLITE_OBO_PREFIX):]
            if not _semsql_db_path(name).exists():
                missing.append(name)
            continue
        for file_prefix in _FILE_ADAPTER_PREFIXES:
            if adapter.startswith(file_prefix):
                rel = adapter[len(file_prefix):]
                path = Path(rel)
                if not path.is_absolute():
                    path = project_root / path
                if not path.exists():
                    missing.append(rel)
                break
    return (not missing), missing


def validate_terms(
    content: str,
    schema_path: Path,
    original_name: str = "input.yaml",
    file_path: Path | None = None,
) -> tuple[bool, str]:
    """
    Validate ontology-term CURIEs in YAML content via linkml-term-validator.

    Subprocess-based, mirroring `linkml_validate`. Writes the simulated
    post-edit content to a tempfile, then invokes the `validate-data`
    subcommand of linkml-term-validator with the project's
    `conf/oak_config.yaml`.

    The target class is chosen by file_path location exactly as in
    `linkml_validate`; defaults to CellTypeMappingGraph otherwise. The
    `validate` subcommand cannot take one — it always falls back to the
    schema tree root (CellTypeMappingGraph), which crashes on any other
    document shape, e.g. AT/correlation run manifests (#209).

    Soft-skip behaviour: if `conf/oak_config.yaml` is missing, or if any
    required OAK semsql DB is not yet cached, returns
    `(True, "[skipped: …]")` so the hook does not block fresh-clone writes.
    Curators see the message in stderr and can run `just fetch-oak-dbs`.

    Returns (passed: bool, output_text: str).
    """
    if file_path is not None:
        target_class = _target_class_for_kb_path(file_path)
        if target_class is None:
            return True, f"(no schema class for {file_path} — term check skipped)"
    else:
        target_class = "CellTypeMappingGraph"

    project_root = schema_path.parent.parent
    oak_config_path = project_root / "conf" / "oak_config.yaml"

    if not oak_config_path.exists():
        return True, f"(oak_config not found at {oak_config_path} — term check skipped)"

    available, missing = oak_dbs_available(oak_config_path)
    if not available:
        joined = ", ".join(sorted(missing))
        return (
            True,
            f"[term check skipped: OAK semsql DB missing for {joined}; "
            f"run `just fetch-oak-dbs` to enable]",
        )

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir) / original_name
        tmp.write_text(content, encoding="utf-8")

        result = subprocess.run(
            [
                "uv", "run", "linkml-term-validator",
                "validate-data",
                "--config", str(oak_config_path),
                "--schema", str(schema_path),
                "--target-class", target_class,
                str(tmp),
            ],
            capture_output=True,
            text=True,
            cwd=project_root,
        )
        output = (result.stdout + result.stderr).strip()
        return result.returncode == 0, output


# ── Ontology-term validation for reports ─────────────────────────────────────

def _oak_adapters(oak_config_path: Path) -> dict[str, str] | None:
    """prefix -> OAK adapter string, from conf/oak_config.yaml.

    Only prefixes listed there are validated. An empty adapter means
    "deliberately not validated"; an unlisted prefix is not an ontology at all
    — report CURIE syntax matches PMID:12345678 just as well as CL:0000540.

    Returns None when the config file is absent — distinct from a config that
    lists no usable adapters, which is a deliberate state rather than a
    missing one, and must not be reported as unavailable.
    """
    if not oak_config_path.exists():
        return None
    try:
        cfg = yaml.safe_load(oak_config_path.read_text(encoding="utf-8")) or {}
        adapters = cfg.get("ontology_adapters") or {}
        # Empty values are kept: `GEO: ""` means "declared, deliberately not
        # validated", which is different from the key being absent entirely.
        return {k: (v or "") for k, v in adapters.items() if isinstance(v, str)}
    except (yaml.YAMLError, OSError, AttributeError):
        # Unreadable or wrong-shaped config. Treated as absent so the caller
        # reports it as unchecked; raising here would put a traceback where
        # the hook owes an allow/block verdict, and would abort a whole sweep
        # on the first report carrying a CURIE.
        return None


def _adapter_available(adapter: str, project_root: Path) -> bool:
    """Whether an adapter's backing data is on disk."""
    for prefix in _FILE_ADAPTER_PREFIXES:
        if adapter.startswith(prefix):
            return (project_root / adapter.split(":", 1)[1]).exists()
    if adapter.startswith(_SQLITE_OBO_PREFIX):
        return _semsql_db_path(adapter[len(_SQLITE_OBO_PREFIX):]).exists()
    # Unknown scheme (ols:, ubergraph:, bioportal:, an absolute sqlite path…).
    # Assume reachable and let the lookup decide, matching oak_dbs_available()
    # above — reporting "run `just fetch-oak-dbs`" for a remote adapter would
    # be both wrong and unactionable.
    return True


def check_ontology_terms(
    curies: list[str],
    oak_config_path: Path,
) -> tuple[list[str], dict[str, dict]]:
    """Resolve ontology CURIEs against OAK. Returns (errors, unavailable).

    Replaces the term_index.json lookup, which had no writer and so never ran.
    Uses the same adapters that validate KB YAML, so a term is checked against
    the live ontology rather than a snapshot that can go stale — and labels do
    move (see `Update CL:4310096 label after upstream rename` on main).

    `unavailable` maps prefix -> {"adapter", "terms", "reason"} for prefixes
    whose backing data is absent, so the caller can report what it could not
    check instead of passing vacuously. Structured rather than prose because a
    sweep needs to aggregate it across files and say it once. Per prefix, not
    all-or-nothing: a missing MBA file must not silently disable CL and UBERON
    checking too.
    """
    if not curies:
        return [], {}

    adapters = _oak_adapters(oak_config_path)
    if adapters is None:
        return [], {"*": {"adapter": "", "terms": sorted(set(curies)),
                          "reason": f"{oak_config_path} not found"}}
    if not adapters:
        # Parsed but lists no usable adapter — a renamed key or a truncated
        # file looks exactly like this. Report it: silently checking nothing
        # is the failure mode this check exists to remove.
        return [], {"*": {"adapter": "", "terms": sorted(set(curies)),
                          "reason": f"{oak_config_path} lists no usable "
                                    f"ontology_adapters"}}

    project_root = oak_config_path.parent.parent
    by_prefix: dict[str, list[str]] = {}
    for curie in curies:
        by_prefix.setdefault(curie.split(":")[0], []).append(curie)

    errors: list[str] = []
    unavailable: dict[str, dict] = {}
    cache: dict[str, object] = {}

    for prefix, terms in sorted(by_prefix.items()):
        adapter_str = adapters.get(prefix)
        if not adapter_str:
            # Absent from the config: not an ontology prefix at all (PMID …).
            # Present but empty: declared and deliberately not validated.
            continue
        if not _adapter_available(adapter_str, project_root):
            unavailable[prefix] = {
                "adapter": adapter_str, "terms": sorted(set(terms)),
                "reason": "backing data not on disk; run `just fetch-oak-dbs`",
            }
            continue
        try:
            if adapter_str not in cache:
                from oaklib import get_adapter  # heavy import; only when needed
                cache[adapter_str] = get_adapter(adapter_str)
            adapter = cache[adapter_str]
        except Exception as exc:  # noqa: BLE001 - adapter construction is third-party
            unavailable[prefix] = {
                "adapter": adapter_str, "terms": sorted(set(terms)),
                "reason": f"adapter failed to load: {exc}",
            }
            continue

        prefix_errors: list[str] = []
        for curie in sorted(set(terms)):
            try:
                label = adapter.label(curie)
            except Exception as exc:  # noqa: BLE001
                # Discard this prefix's findings entirely. Keeping the ones
                # gathered before the failure would present a partial scan as
                # authoritative while the rest of the prefix went unexamined.
                prefix_errors = []
                unavailable[prefix] = {
                    "adapter": adapter_str, "terms": sorted(set(terms)),
                    "reason": f"lookup failed at {curie}: {exc}; "
                              f"no term of this prefix was checked",
                }
                break
            if not label:
                prefix_errors.append(
                    f"Ontology term '{curie}' does not resolve in {adapter_str}. "
                    f"Verify it against the live ontology before citing it."
                )
        errors.extend(prefix_errors)
    return errors, unavailable


# ── Identifier links in free text ([name](ID)) ─────────────────────────────────

# Fields whose free text may carry [name](ID) links that the hook checks.
_LINKED_TEXT_FIELDS = ("comparator",)
_LINK_RE = re.compile(r"\[([^\[\]]+)\]\(([^()\s]+)\)")
# Leftovers that look like a link but did not parse as one, e.g. "[x](y]".
_BROKEN_LINK_RE = re.compile(r"\[[^\[\]]*\]\s*\(|\]\(")
_CURIE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_.]*:[^\s]+$")


def _linked_texts(obj, path: str = "") -> list[tuple[str, str]]:
    """(path, text) for every _LINKED_TEXT_FIELDS string anywhere in obj."""
    found: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            where = f"{path}.{key}" if path else str(key)
            if key in _LINKED_TEXT_FIELDS and isinstance(value, str):
                found.append((where, value))
            else:
                found.extend(_linked_texts(value, where))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            found.extend(_linked_texts(item, f"{path}[{i}]"))
    return found


def _names_match(name: str, labels: list[str]) -> bool:
    """Case-insensitive match, allowing a plural "s" on either side."""
    def norm(text: str) -> str:
        return " ".join(text.casefold().split()).rstrip("s")
    wanted = norm(name)
    return any(norm(label) == wanted for label in labels if label)


def check_identifier_links(
    doc: dict,
    oak_config_path: Path,
) -> tuple[list[str], list[str]]:
    """Check [name](ID) links in free-text fields such as MarkerSource.comparator.

    Each link must parse; its ID must be a URL (not checked), an atlas
    accession (resolved through node_lookup.get_node, name checked against the
    taxonomy label) or an ontology CURIE (resolved through the OAK adapters in
    conf/oak_config.yaml, name checked against the label and synonyms). An
    ID is an atlas accession if node_lookup.get_node resolves it to an atlas
    node, so any taxonomy's accession format works; a CURIE whose prefix is
    not an ontology is tried as a prefixed accession (WMB:CS20230722_…). The
    name check is what catches a real ID attached to the wrong name.

    Returns (errors, unchecked). ``unchecked`` lists links whose ID could not
    be looked up (no taxonomy DB, OAK data not on disk), for the hook's
    "Checks NOT run" report: unresolvable is reported, never passed silently.
    """
    return check_link_texts(_linked_texts(doc), oak_config_path)


def check_link_texts(
    texts: list[tuple[str, str]],
    oak_config_path: Path,
    *,
    taxonomy_id: str | None = None,
) -> tuple[list[str], list[str]]:
    """check_identifier_links over explicit (where, text) pairs. With
    ``taxonomy_id``, an atlas accession must also belong to that taxonomy
    (a DE run's cell set descriptions may only name its own taxonomy's
    nodes)."""
    errors: list[str] = []
    unchecked: list[str] = []
    curies: dict[str, list[tuple[str, str]]] = {}

    for where, text in texts:
        links = _LINK_RE.findall(text)
        if _BROKEN_LINK_RE.search(_LINK_RE.sub("", text)):
            errors.append(
                f"{where}: malformed identifier link in {text!r}. "
                "Write links as [name](ID)."
            )
        for name, target in links:
            if target.startswith(("http://", "https://")):
                continue
            if _CURIE_RE.match(target):
                curies.setdefault(target, []).append((where, name))
            else:
                _atlas_link_into(errors, unchecked, where, name, target, taxonomy_id)

    if curies:
        errors_c, unchecked_c = _check_curie_links(curies, oak_config_path, taxonomy_id)
        errors.extend(errors_c)
        unchecked.extend(unchecked_c)
    return errors, unchecked


def _atlas_link_into(errors: list[str], unchecked: list[str],
                     where: str, name: str, target: str,
                     taxonomy_id: str | None = None) -> None:
    """Check [name](target) as an atlas-accession link; record the outcome."""
    status, message = _check_atlas_link(name, target, taxonomy_id)
    link = f"{where}: [{name}]({target})"
    if status == "unchecked":
        unchecked.append(f"{link} — {message}")
    elif status == "not_found":
        errors.append(f"{link} — the ID is not a URL, an atlas accession or an "
                      f"ontology CURIE: {message}")
    elif status == "error":
        errors.append(f"{link} — {message}")


def _check_atlas_link(name: str, accession: str,
                      taxonomy_id: str | None = None) -> tuple[str, str]:
    """(status, message) for one atlas-accession link. Status is "ok",
    "unchecked" (taxonomy not available), "not_found" (no node has this id)
    or "error".

    Every failure of the lookup becomes a status, never an exception: the
    pre-edit hook must return a verdict.
    """
    from evidencell import paths
    from evidencell.kb_index import KbIndexError
    from evidencell.node_lookup import NodeNotFoundError, get_node
    from evidencell.taxonomy_db import TaxonomyDBUnavailable, UnknownTaxonomyError

    try:
        view = get_node(accession)
    except NodeNotFoundError as exc:
        return "not_found", str(exc)
    except (UnknownTaxonomyError, paths.AmbiguousNodeError, KbIndexError) as exc:
        return "error", str(exc)
    except TaxonomyDBUnavailable:
        return "unchecked", "taxonomy not available"
    if view.kind != "atlas":
        return "error", f"{accession!r} is a KB cell type node, not an atlas accession."
    if taxonomy_id and view.taxonomy_id != taxonomy_id:
        return "error", (f"{accession!r} is a node of {view.taxonomy_id}, not of this "
                         f"run's taxonomy {taxonomy_id}.")
    label = view.data.get("label") or ""
    if not _names_match(name, [label]):
        return "error", f"the name does not match the node's label {label!r}."
    return "ok", ""


def _check_curie_links(
    curies: dict[str, list[tuple[str, str]]],
    oak_config_path: Path,
    taxonomy_id: str | None = None,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    unchecked: list[str] = []
    adapters = _oak_adapters(oak_config_path)
    if adapters is None:
        return [], [f"{where}: [{name}]({curie}) — {oak_config_path} not found"
                    for curie, uses in sorted(curies.items()) for where, name in uses]
    project_root = oak_config_path.parent.parent
    cache: dict[str, object] = {}
    for curie, uses in sorted(curies.items()):
        prefix = curie.split(":", 1)[0]
        adapter_str = adapters.get(prefix)
        if adapter_str is None:
            # Not an ontology: a prefixed atlas accession (WMB:CS…), or wrong.
            local = curie.split(":", 1)[1]
            for where, name in uses:
                status, message = _check_atlas_link(name, local, taxonomy_id)
                link = f"{where}: [{name}]({curie})"
                if status == "unchecked":
                    unchecked.append(f"{link} — {message}")
                elif status == "not_found":
                    errors.append(f"{link} — prefix {prefix} is not an ontology in "
                                  f"conf/oak_config.yaml, and {local!r} is not an "
                                  "atlas accession.")
                elif status == "error":
                    errors.append(f"{link} — {message}")
            continue
        if not adapter_str or not _adapter_available(adapter_str, project_root):
            unchecked.extend(f"{where}: [{name}]({curie}) — no OAK data for {prefix}"
                             for where, name in uses)
            continue
        try:
            if adapter_str not in cache:
                from oaklib import get_adapter
                cache[adapter_str] = get_adapter(adapter_str)
            adapter = cache[adapter_str]
            label = adapter.label(curie)
            aliases = list(adapter.entity_aliases(curie) or []) if label else []
        except Exception as exc:  # noqa: BLE001 - third-party adapter
            unchecked.extend(f"{where}: [{name}]({curie}) — lookup failed: {exc}"
                             for where, name in uses)
            continue
        for where, name in uses:
            if not label:
                errors.append(f"{where}: [{name}]({curie}) — the term does not resolve.")
            elif not _names_match(name, [label, *aliases]):
                errors.append(
                    f"{where}: [{name}]({curie}) — the name matches neither the "
                    f"label {label!r} nor a synonym."
                )
    return errors, unchecked


# ── Markdown annotation parsing ────────────────────────────────────────────────

# Blockquote attribution line: starts with `> —` (em-dash)
_MD_ATTRIBUTION_RE = re.compile(r"^>\s*[—–-]")
# Hidden quote key annotation: <!-- quote_key: X -->
_MD_QUOTE_KEY_RE = re.compile(r"<!--\s*quote_key:\s*(\S+)\s*-->")
# Ontology CURIEs: [PREFIX:digits]  e.g. [UBERON:0014548]
_MD_CURIE_RE = re.compile(r"\[([A-Z]+:\d+)\]")
# Atlas cluster accessions: [CS...] (upper-alpha-numeric + underscore)
_MD_ACCESSION_RE = re.compile(r"\[(CS[A-Z0-9_]+)\]")
# PMID from pubmed hyperlink in reference table: [digits](https://pubmed...)
_MD_PMID_RE = re.compile(r"\[(\d{7,9})\]\(https://pubmed")
# Numbered reference label at the start of a references-table row:
# `| [3] | Author 2024 | ... |`
_MD_REF_TABLE_LABEL_RE = re.compile(r"^\|\s*\[(\d+)\]\s*\|")
# Numbered reference cite anywhere in text: `[3]`. Used to detect attributions
# like `> — Knoedler et al. 2022 · [3]`. Distinct from CURIE and accession
# patterns above.
_MD_NUMBERED_REF_CITE_RE = re.compile(r"\[(\d+)\]")


def parse_md_annotations(text: str) -> dict:
    """
    Parse machine-readable annotations embedded in a Markdown report.

    A blockquote block is considered validly annotated if EITHER:
      (a) it contains a `<!-- quote_key: X -->` annotation (verbatim-quote
          path; X is validated against references.json), OR
      (b) it carries an attribution line `> — ...` containing a numbered
          reference cite `[N]` where N matches a row in the report's
          References table (authored-prose path; trades text-content
          validation for visible numbered-ref provenance).

    Blocks meeting neither criterion are flagged in `unannotated_blockquotes`.

    Returns a dict with:
      quote_keys             — list of quote_key values from <!-- quote_key: X --> on > lines
      unannotated_blockquotes— blockquote blocks with no acceptable attribution
                               (represented by first content line of each block)
      curie_ids              — list of [PREFIX:digits] CURIEs found anywhere in text
      accessions             — list of [CS...] atlas accessions found anywhere
      pmids                  — list of PMIDs from PubMed hyperlinks in reference table
      ref_table_labels       — set of numbered ref labels declared in the References table
    """
    quote_keys: list[str] = []
    unannotated_blockquotes: list[str] = []
    curie_ids: list[str] = []
    accessions: list[str] = []
    pmids: list[str] = []
    ref_table_labels: set[str] = set()

    lines = text.splitlines()

    # Pass 1a: extract CURIEs, accessions, PMIDs from every line; collect
    # numbered ref labels from any `| [N] | ... |` table row (typically the
    # References table at the bottom of the report).
    for line in lines:
        curie_ids.extend(_MD_CURIE_RE.findall(line))
        accessions.extend(_MD_ACCESSION_RE.findall(line))
        pmids.extend(_MD_PMID_RE.findall(line))
        m = _MD_REF_TABLE_LABEL_RE.match(line)
        if m:
            ref_table_labels.add(m.group(1))

    # Pass 2: blockquote blocks — check for an acceptable annotation
    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        if stripped.startswith(">"):
            # Collect entire contiguous blockquote block
            block_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block_lines.append(lines[i].strip())
                i += 1

            # Extract all quote keys from the block (path (a))
            block_has_key = False
            for bl in block_lines:
                qk_match = _MD_QUOTE_KEY_RE.search(bl)
                if qk_match:
                    quote_keys.append(qk_match.group(1))
                    block_has_key = True

            # If no quote_key, look for a numbered-ref cite on the
            # attribution line(s) (path (b)).
            block_has_numbered_ref = False
            if not block_has_key:
                for bl in block_lines:
                    if not _MD_ATTRIBUTION_RE.match(bl):
                        continue
                    nums = _MD_NUMBERED_REF_CITE_RE.findall(bl)
                    if any(n in ref_table_labels for n in nums):
                        block_has_numbered_ref = True
                        break

            # Flag if neither annotation form is present
            if not block_has_key and not block_has_numbered_ref:
                representative = next(
                    (bl for bl in block_lines if not _MD_ATTRIBUTION_RE.match(bl)),
                    block_lines[0],
                )
                unannotated_blockquotes.append(representative)
        else:
            i += 1

    return {
        "quote_keys": quote_keys,
        "unannotated_blockquotes": unannotated_blockquotes,
        "curie_ids": curie_ids,
        "accessions": accessions,
        "pmids": pmids,
        "ref_table_labels": ref_table_labels,
    }


def check_md_ids(
    annotations: dict,
    refs_path: Path,
    kb_nodes: dict | None = None,
) -> list[str]:
    """
    Validate machine-readable annotations extracted by parse_md_annotations().

    Checks performed (silently skipped when the backing cache does not exist):
      1. Unannotated blockquotes — always an error
      2. quote_keys — existence in references.json
      3. pmids — existence in references.json
      4. (curie_ids are handled by check_ontology_terms, not here)
      5. accessions — if kb_nodes dict provided
      6. gene_symbols — (reserved; not yet implemented)

    Returns list of error strings; empty = OK.
    """
    errors: list[str] = []

    # 1. Unannotated blockquotes — unconditional
    for line in annotations.get("unannotated_blockquotes", []):
        errors.append(
            f"Unannotated blockquote (missing '<!-- quote_key: X -->' annotation): {line[:80]}"
        )

    # Identity answers the PMID questions, quote keys the attribution ones;
    # neither needs quote text.
    known_quote_keys: set[str] = set()
    known_pmids: set[str] = set()
    have_store = store_exists(refs_path)
    if have_store:
        try:
            known_pmids, _ = _known_identifiers(refs_path)
            known_quote_keys = set(load_quotes(refs_path))
        except (json.JSONDecodeError, OSError):
            errors.append(f"Could not read the {region_name(refs_path)} reference store")
            have_store = False

    if have_store:
        # 2. quote_keys
        for qk in annotations.get("quote_keys", []):
            if qk not in known_quote_keys:
                errors.append(
                    f"quote_key '{qk}' not found in the "
                    f"{region_name(refs_path)} reference store. "
                    "Add the quote through the validated ingest path before referencing it."
                )

        # 3. pmids
        for pmid in annotations.get("pmids", []):
            if pmid not in known_pmids:
                errors.append(
                    f"PMID '{pmid}' not found in the "
                    f"{region_name(refs_path)} reference store. "
                    "Add the reference through the validated ingest path first."
                )

    # 4. curie_ids are validated against OAK by check_ontology_terms(), which
    #    callers invoke separately so they can also report which prefixes were
    #    unavailable. The term_index.json this once used had no writer and so
    #    never ran (issue #142).

    # 5. accessions — checked against kb_nodes if provided
    if kb_nodes is not None:
        for acc in annotations.get("accessions", []):
            if acc not in kb_nodes:
                errors.append(
                    f"Atlas accession '{acc}' not found in KB nodes. "
                    "Check the accession against the taxonomy."
                )

    return errors
