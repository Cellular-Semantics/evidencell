"""Unit tests for src/evidencell/references.py"""

import pytest

from evidencell.references import (
    _normalise_authors,
    compute_quote_key,
    load_store,
    write_quote_to_refs,
)


# ── compute_quote_key ────────────────────────────────────────────────────────

def test_compute_quote_key_format():
    key = compute_quote_key("12345", "Some quote text")
    assert key.startswith("12345_")
    assert len(key) == len("12345_") + 8


def test_compute_quote_key_deterministic():
    key1 = compute_quote_key("99", "Exactly the same text")
    key2 = compute_quote_key("99", "Exactly the same text")
    assert key1 == key2


def test_compute_quote_key_normalises_case():
    key_lower = compute_quote_key("1", "some text here")
    key_upper = compute_quote_key("1", "SOME TEXT HERE")
    key_mixed = compute_quote_key("1", "Some Text Here")
    assert key_lower == key_upper == key_mixed


def test_compute_quote_key_normalises_whitespace():
    key_single = compute_quote_key("1", "word another")
    key_multi = compute_quote_key("1", "word  another")
    key_tab = compute_quote_key("1", "word\tanother")
    key_newline = compute_quote_key("1", "word\nanother")
    assert key_single == key_multi == key_tab == key_newline


def test_compute_quote_key_different_texts_differ():
    key1 = compute_quote_key("1", "first quote")
    key2 = compute_quote_key("1", "second quote")
    assert key1 != key2


def test_compute_quote_key_different_corpus_ids_differ():
    key1 = compute_quote_key("111", "same text")
    key2 = compute_quote_key("222", "same text")
    assert key1 != key2


def test_compute_quote_key_known_value():
    # Regression: matches the normalisation documented in asta-report-ingest.md
    # and used in extract_asta_report.py tests
    import hashlib
    text = "Some interneurons of the hippocampus"
    normalised = " ".join(text.lower().split())
    expected_hash = hashlib.sha256(normalised.encode()).hexdigest()[:8]
    expected_key = f"1015389_{expected_hash}"
    assert compute_quote_key("1015389", text) == expected_key


# ── write_quote_to_refs ──────────────────────────────────────────────────────

@pytest.fixture
def tmp_refs(tmp_path):
    """Return a region store directory with no store in it yet."""
    return tmp_path


@pytest.fixture
def existing_refs(tmp_path, write_store):
    """Return the region dir of a store with one existing paper + quote."""
    refs = {
        "42": {
            "corpus_id": "42",
            "author_keys": ["Smith et al., 2020"],
            "title": "Existing paper",
            "year": 2020,
            "authors": ["Alice Smith"],
            "pmid": "12345678",
            "doi": "10.1234/existing",
            "resolution_confidence": "HIGH",
            "quotes": {
                "42_abc12345": {
                    "text": "existing quote text",
                    "section": "Results",
                    "claims": [],
                    "source_method": "DEEPSEARCH_REPORT",
                    "status": "VERIFIED", "verified_against": "UNRECORDED",
                    "added_by": "prior_run",
                }
            },
        },
    }
    write_store(tmp_path, refs)
    return tmp_path


def test_write_quote_creates_file(tmp_refs):
    key = write_quote_to_refs(
        region_dir=tmp_refs,
        corpus_id="100",
        quote_text="A new quote from the paper.",
        section="Results",
        source_method="EMBEDDED_SNIPPET_SEARCH",
        added_by="test_run",
    )
    # A region with no store is created in the split layout: papers/ + quotes/.
    assert (tmp_refs / "papers" / "100.json").exists()
    assert not (tmp_refs / "references.json").exists(), "must not mint a monolith"
    data = load_store(tmp_refs)
    assert "100" in data
    assert key in data["100"]["quotes"]
    assert data["100"]["quotes"][key]["text"] == "A new quote from the paper."


def test_write_quote_returns_correct_key(tmp_refs):
    key = write_quote_to_refs(
        region_dir=tmp_refs,
        corpus_id="200",
        quote_text="Quote for key check.",
        section="Methods",
        source_method="EUROPEPMC_FULLTEXT",
        added_by="test_run",
    )
    assert key == compute_quote_key("200", "Quote for key check.")


def test_write_quote_idempotent(tmp_refs):
    kwargs = dict(
        region_dir=tmp_refs,
        corpus_id="300",
        quote_text="Same quote written twice.",
        section="Discussion",
        source_method="EMBEDDED_SNIPPET_SEARCH",
        added_by="test_run",
    )
    key1 = write_quote_to_refs(**kwargs)
    key2 = write_quote_to_refs(**kwargs)
    assert key1 == key2
    data = load_store(tmp_refs)
    assert len(data["300"]["quotes"]) == 1


def test_write_quote_preserves_existing_paper(existing_refs):
    write_quote_to_refs(
        region_dir=existing_refs,
        corpus_id="42",
        quote_text="New quote for existing paper.",
        section="Introduction",
        source_method="EMBEDDED_SNIPPET_SEARCH",
        added_by="test_run",
    )
    data = load_store(existing_refs)
    # Existing quote still present
    assert "42_abc12345" in data["42"]["quotes"]
    # New quote also added
    new_key = compute_quote_key("42", "New quote for existing paper.")
    assert new_key in data["42"]["quotes"]


def test_write_quote_preserves_existing_entries(existing_refs):
    write_quote_to_refs(
        region_dir=existing_refs,
        corpus_id="99",
        quote_text="New paper entry.",
        section="Results",
        source_method="EMBEDDED_SNIPPET_SEARCH",
        added_by="test_run",
    )
    data = load_store(existing_refs)
    # Original paper still present
    assert "42" in data
    assert data["42"]["title"] == "Existing paper"


def test_write_quote_uses_paper_meta(tmp_refs):
    meta = {
        "title": "A Great Paper",
        "year": 2023,
        "authors": [{"name": "Jane Doe"}, {"name": "Bob Lee"}],
        "externalIds": {"PubMed": "99887766", "DOI": "10.9999/great"},
    }
    write_quote_to_refs(
        region_dir=tmp_refs,
        corpus_id="500",
        quote_text="Quote with metadata.",
        section="Results",
        source_method="EUROPEPMC_FULLTEXT",
        added_by="test_run",
        paper_meta=meta,
    )
    data = load_store(tmp_refs)
    entry = data["500"]
    assert entry["title"] == "A Great Paper"
    assert entry["year"] == 2023
    assert entry["pmid"] == "99887766"
    assert entry["doi"] == "10.9999/great"
    assert "Doe et al., 2023" in entry["author_keys"]


def test_write_quote_status_pending(tmp_refs):
    key = write_quote_to_refs(
        region_dir=tmp_refs,
        corpus_id="600",
        quote_text="Status check quote.",
        section="Results",
        source_method="EMBEDDED_SNIPPET_SEARCH",
        added_by="test_run",
    )
    data = load_store(tmp_refs)
    assert data["600"]["quotes"][key]["status"] == "PENDING"


def test_write_quote_touches_only_paper_and_quote_files(tmp_refs):
    """No region-wide bookkeeping file: two branches adding quotes for
    different papers in one region must not conflict (#192)."""
    write_quote_to_refs(
        region_dir=tmp_refs,
        corpus_id="700",
        quote_text="Only per-paper files change.",
        section="Results",
        source_method="EMBEDDED_SNIPPET_SEARCH",
        added_by="my_extraction_run",
    )
    written = sorted(str(p.relative_to(tmp_refs)) for p in tmp_refs.rglob("*") if p.is_file())
    assert written == ["papers/700.json", "quotes/700.json"]


def test_load_store_ignores_stray_meta_file(existing_refs):
    """A leftover _meta.json from before #192 is neither loaded nor a paper."""
    (existing_refs / "_meta.json").write_text('{"region": "test"}')
    assert set(load_store(existing_refs)) == {"42"}


# ── _normalise_authors ────────────────────────────────────────────────────────
#
# Regression for the asta-report-ingest free-form-writer bug class:
# subagents have written `authors` as a comma-joined string (sexually_dimorphic
# pilot, 2026-04-25). _normalise_authors must coerce all observed shapes to
# list[str].

def test_normalise_authors_list_of_strings_passthrough():
    assert _normalise_authors(["Iris Oren", "Wiebke Nissen"]) == [
        "Iris Oren",
        "Wiebke Nissen",
    ]


def test_normalise_authors_list_of_dicts():
    assert _normalise_authors(
        [{"authorId": "1", "name": "Jane Doe"}, {"authorId": "2", "name": "Bob Lee"}]
    ) == ["Jane Doe", "Bob Lee"]


def test_normalise_authors_comma_string_with_et_al():
    """Regression: free-form writer flattened the list to a string.

    See planning/minirefs_author_rendering_fix.md.
    """
    assert _normalise_authors(
        "Shannon B. Z. Stephens, Melvin L. Rouse, K. Tolson et al."
    ) == ["Shannon B. Z. Stephens", "Melvin L. Rouse", "K. Tolson"]


def test_normalise_authors_comma_string_no_et_al():
    assert _normalise_authors("Ha Na Choe, E. Jarvis") == ["Ha Na Choe", "E. Jarvis"]


def test_normalise_authors_empty():
    assert _normalise_authors([]) == []
    assert _normalise_authors("") == []
    assert _normalise_authors(None) == []
