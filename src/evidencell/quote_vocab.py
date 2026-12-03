"""The quote vocabulary: `source_method`, `status` and `verified_against` (#290).

Quote records carried free-text values here until schema v0.3.0: mixed case
(`asta_report` and `ASTA_REPORT`), four status words nothing defined
(`validated`, `verified`, `primary`, `curated`), and experimental methods in
the retrieval field ("patch-clamp (rat hippocampal slice)"). The schema now
types all three as enums. This module holds the one mapping from the old
values to the new, used twice:

- `migrate_quote_vocab` rewrites the committed store once;
- `references` applies `normalise_quote()` on load, so a quote file written
  before the cutover (another branch, an open PR) still reads correctly.

The mapping uses only what a record already says. Nothing is re-checked
against a paper here; that is `verify-quotes` (#266).

- `source_method` maps by name. A value that names no retrieval route (an
  experimental method, `targeted_fulltext_retrieval`, nothing at all) becomes
  `UNRECORDED`: assigning a route would invent provenance.
- `status` follows from where the text came from. Text taken from the paper
  itself is `VERIFIED` against that route. Deep-research text that an old
  check marked `validated`/`verified` is `VERIFIED` against `UNRECORDED`,
  since the check left no record of what it compared. Everything else is
  `PENDING`.
"""

from __future__ import annotations

from evidencell._refs_models import QuoteStatus, SourceMethod

# Old source_method spellings, lowercased, to the new value. Current values
# pass through by name (see `normalise_source_method`).
LEGACY_SOURCE_METHODS: dict[str, SourceMethod] = {
    "asta_report": SourceMethod.DEEPSEARCH_REPORT,
    "asta_snippet": SourceMethod.EMBEDDED_SNIPPET_SEARCH,
    "europepmc_fulltext": SourceMethod.EUROPEPMC_FULLTEXT,
    "abstract_only": SourceMethod.ABSTRACT_ONLY,
    "primary": SourceMethod.CURATOR_TRANSCRIBED,
    "pdf extraction": SourceMethod.PDF_FULLTEXT,
    # Names a job ("we fetched the full text"), not where the text came from.
    # None of the runs that wrote it recorded the route.
    "targeted_fulltext_retrieval": SourceMethod.UNRECORDED,
}

# Status words written before the cutover. Matched case-sensitively: the new
# values are upper case, so `verified` is legacy and `VERIFIED` is not.
LEGACY_STATUSES = frozenset({
    "pending", "validated", "verified", "primary", "curated", "superseded",
})

# Legacy statuses that claimed a check had been done.
_LEGACY_CHECKED = frozenset({"validated", "verified", "primary", "curated"})

# Routes whose text is the source's own words, so a quote's text is evidence
# of itself. DEEPSEARCH_REPORT (a report's prose) and UNRECORDED are not.
OWN_TEXT_METHODS = frozenset(SourceMethod) - {
    SourceMethod.DEEPSEARCH_REPORT, SourceMethod.UNRECORDED,
}

# Statuses that are the outcome of a check, so must say what was checked.
CHECKED_STATUSES = frozenset({
    QuoteStatus.VERIFIED, QuoteStatus.PARTIAL, QuoteStatus.NOT_FOUND,
})


def normalise_source_method(value: object) -> SourceMethod:
    """The SourceMethod for a stored value, legacy or current."""
    raw = str(value or "").strip()
    if raw in SourceMethod.__members__:
        return SourceMethod(raw)
    return LEGACY_SOURCE_METHODS.get(raw.lower(), SourceMethod.UNRECORDED)


def normalise_quote(quote: dict) -> dict:
    """Return `quote` with source_method, status and verified_against current.

    Idempotent: a quote already in the new vocabulary comes back unchanged
    (as a copy). Other fields are untouched. An unrecognised, non-legacy
    status is left as it is so the validator reports it rather than this
    function guessing.
    """
    out = dict(quote)
    method = normalise_source_method(quote.get("source_method"))
    out["source_method"] = method.value

    status = quote.get("status")
    if status is None or status in LEGACY_STATUSES:
        if method in OWN_TEXT_METHODS:
            out["status"] = QuoteStatus.VERIFIED.value
            out["verified_against"] = method.value
        elif method is SourceMethod.DEEPSEARCH_REPORT and status in _LEGACY_CHECKED:
            out["status"] = QuoteStatus.VERIFIED.value
            out["verified_against"] = SourceMethod.UNRECORDED.value
        else:
            out["status"] = QuoteStatus.PENDING.value
            out.pop("verified_against", None)
    return out


def is_legacy(quote: dict) -> bool:
    """True when `normalise_quote` would change this quote."""
    return normalise_quote(quote) != quote


def verification_errors(quote_key: str, quote: dict) -> list[str]:
    """Check status and verified_against agree.

    The schema types each field; this is the rule between them. A checked
    status must say what it was checked against; an unchecked one must not
    claim a comparison. A report's prose is not the paper, so a check against
    DEEPSEARCH_REPORT verifies nothing.
    """
    status = quote.get("status")
    against = quote.get("verified_against")
    if status in {s.value for s in CHECKED_STATUSES}:
        if not against:
            return [f"quote '{quote_key}': status {status} needs verified_against "
                    f"(the text it was checked against)."]
        if against == SourceMethod.DEEPSEARCH_REPORT.value:
            return [f"quote '{quote_key}': verified_against DEEPSEARCH_REPORT — a "
                    f"deep-research report paraphrases the paper; check against "
                    f"the paper's own text."]
    elif against:
        return [f"quote '{quote_key}': verified_against set on a {status or 'missing'} "
                f"status; only VERIFIED, PARTIAL or NOT_FOUND record a check."]
    return []
