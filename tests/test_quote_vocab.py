"""The #290 quote vocabulary: legacy mapping, read path, write path, migration."""

from __future__ import annotations

import json

import pytest

from evidencell.migrate_quote_vocab import migrate
from evidencell.quote_vocab import is_legacy, normalise_quote
from evidencell.references import (
    append_quote,
    compute_quote_key,
    load_quotes,
    load_store,
    save_paper,
    write_quote_to_refs,
)


def _norm(method, status="pending"):
    q = normalise_quote({"text": "t", "source_method": method, "status": status})
    return q["source_method"], q["status"], q.get("verified_against")


# ── mapping ───────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("old, new", [
    ("asta_snippet", "EMBEDDED_SNIPPET_SEARCH"),
    ("ASTA_SNIPPET", "EMBEDDED_SNIPPET_SEARCH"),
    ("europepmc_fulltext", "EUROPEPMC_FULLTEXT"),
    ("abstract_only", "ABSTRACT_ONLY"),
    ("primary", "CURATOR_TRANSCRIBED"),
    ("PDF extraction", "PDF_FULLTEXT"),
])
def test_paper_text_routes_become_verified_against_themselves(old, new):
    for status in ("pending", "verified", "primary"):
        assert _norm(old, status) == (new, "VERIFIED", new)


def test_deepsearch_text_marked_checked_is_verified_against_unrecorded():
    for status in ("validated", "verified"):
        assert _norm("asta_report", status) == ("DEEPSEARCH_REPORT", "VERIFIED", "UNRECORDED")


def test_unchecked_deepsearch_text_stays_pending():
    assert _norm("ASTA_REPORT", "pending") == ("DEEPSEARCH_REPORT", "PENDING", None)


@pytest.mark.parametrize("old", [
    "targeted_fulltext_retrieval",
    "patch-clamp (rat hippocampal slice)",
    None,
])
def test_unknown_routes_are_unrecorded_and_pending(old):
    """Assigning a route would invent provenance; a curated label checks nothing."""
    for status in ("pending", "curated"):
        assert _norm(old, status) == ("UNRECORDED", "PENDING", None)


def test_normalise_is_idempotent_and_leaves_current_values_alone():
    q = {"text": "t", "source_method": "DEEPSEARCH_REPORT", "status": "PARTIAL",
         "verified_against": "PDF_FULLTEXT", "claims": ["x"]}
    assert normalise_quote(q) == q
    assert not is_legacy(q)
    once = normalise_quote({"text": "t", "source_method": "asta_snippet", "status": "pending"})
    assert normalise_quote(once) == once


# ── store paths ───────────────────────────────────────────────────────────────

def _legacy_region(tmp_path):
    d = tmp_path / "references" / "r"
    save_paper(d, "1", {"corpus_id": "1", "title": "T"})
    key = compute_quote_key("1", "old text")
    (d / "quotes").mkdir(parents=True, exist_ok=True)
    (d / "quotes" / "1.json").write_text(json.dumps({key: {
        "text": "old text", "source_method": "asta_report", "status": "validated"}}))
    return d, key


def test_read_path_maps_a_pre_cutover_file(tmp_path):
    d, key = _legacy_region(tmp_path)
    for q in (load_quotes(d)[key], load_store(d)["1"]["quotes"][key]):
        assert (q["source_method"], q["status"], q["verified_against"]) == (
            "DEEPSEARCH_REPORT", "VERIFIED", "UNRECORDED")


def test_append_to_a_pre_cutover_file_does_not_leave_it_mixed(tmp_path):
    d, key = _legacy_region(tmp_path)
    write_quote_to_refs(d, "1", "new text", "Results", "PDF_FULLTEXT", "run")
    raw = json.loads((d / "quotes" / "1.json").read_text())
    assert not any(is_legacy(q) for q in raw.values())
    assert raw[key]["status"] == "VERIFIED"


def test_writer_refuses_legacy_and_unrecorded_methods(tmp_path):
    d = tmp_path / "references" / "r"
    with pytest.raises(ValueError, match="not a SourceMethod"):
        write_quote_to_refs(d, "1", "x", "Results", "asta_snippet", "run")
    with pytest.raises(ValueError, match="legacy quotes only"):
        write_quote_to_refs(d, "1", "x", "Results", "UNRECORDED", "run")


def test_writer_marks_new_quotes_pending(tmp_path):
    d = tmp_path / "references" / "r"
    key = write_quote_to_refs(d, "1", "x", "Results", "EMBEDDED_SNIPPET_SEARCH", "run",
                              paper_meta={"title": "T"})
    assert load_quotes(d)[key]["status"] == "PENDING"


def test_append_quote_keeps_append_only_semantics(tmp_path):
    d, key = _legacy_region(tmp_path)
    assert append_quote(d, "1", key, {"text": "changed"}) is False


# ── migration ─────────────────────────────────────────────────────────────────

def test_migration_rewrites_then_changes_nothing(tmp_path):
    d, key = _legacy_region(tmp_path)
    transitions, changed = migrate(tmp_path, dry_run=True)
    assert changed == 1
    assert is_legacy(json.loads((d / "quotes" / "1.json").read_text())[key])
    assert migrate(tmp_path)[1] == 1
    assert not is_legacy(json.loads((d / "quotes" / "1.json").read_text())[key])
    assert migrate(tmp_path)[1] == 0
    assert transitions[(("asta_report", "validated"),
                        ("DEEPSEARCH_REPORT", "VERIFIED", "UNRECORDED"))] == 1


def test_committed_store_is_migrated():
    """Every committed quote file is in the current vocabulary."""
    from evidencell.paths import repo_root
    for qfile in (repo_root() / "references").rglob("quotes/*.json"):
        raw = json.loads(qfile.read_text(encoding="utf-8"))
        stale = [k for k, q in raw.items() if isinstance(q, dict) and is_legacy(q)]
        assert not stale, f"{qfile}: {stale[:3]}"
