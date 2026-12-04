"""verify-quotes: the four layers, what is written, and the run report."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from evidencell import asta_snippets as snip
from evidencell import verify_quotes as vq
from evidencell.quote_match import Passage
from evidencell.references import (
    compute_quote_key,
    load_papers,
    load_quotes,
    record_verification,
    save_paper,
    set_paper_license,
    write_quote_to_refs,
)
from evidencell.source_links import link
from evidencell.validate import check_quote_set

TODAY = "2026-12-04"
PAPER_TEXT = ("Interneurons in the dLGN make up about 10% of neurons. "
              "They release GABA onto relay cells via dendritic triads.")
OTHER_TEXT = "Relay neurons of the dLGN express Slc17a6 throughout the nucleus."
REAL = PAPER_TEXT
SPLICED_PROSE = "Interneurons in the dLGN make up about 10% of neurons."
INVENTED = "AD1 cells express Tnnt1 and Col5a1 in the anterodorsal nucleus."
MISFILED = OTHER_TEXT


def _region(tmp_path: Path, quotes: list[str], *, method="DEEPSEARCH_REPORT",
            pmid="111") -> tuple[Path, list[str]]:
    refs = tmp_path / "references" / "r"
    save_paper(refs, "1", {"corpus_id": "1", "title": "T", "year": 2020,
                           "authors": ["A Smith"], "author_keys": ["Smith et al., 2020"],
                           "pmid": pmid, "resolution_confidence": "HIGH"})
    keys = [write_quote_to_refs(refs, "1", q, "Results", method, "run1") for q in quotes]
    run = tmp_path / "research" / "r" / "run1"
    run.mkdir(parents=True)
    (run / "pdf_corpus_ids.json").write_text(json.dumps(["1", "2"]))
    return refs, keys


def _rec(cid: str, text: str, *, kind="body", start=0) -> dict:
    return {"paper": {"corpusId": cid, "title": f"Paper {cid}"},
            "snippet": {"text": text, "snippetKind": kind, "section": "Results",
                        "snippetOffset": {"start": start}}}


def fake_search(index: dict[str, list[dict]]):
    calls = []

    def search(sentence, corpus_ids):
        calls.append((sentence, tuple(corpus_ids)))
        return [r for c in corpus_ids for r in index.get(c, [])]
    search.calls = calls
    return search


def fake_fulltext(tmp_path: Path, text: str | None, *, licence="cc-by"):
    calls = []

    def fetch(cid, ident):
        calls.append((cid, ident))
        if text is None:
            return snip.FullText(cid, "gap", licence=None, reason="closed access")
        path = tmp_path / f"{cid}.xml"
        paras = "".join(f"<p>{p}</p>" for p in text.split("\n"))
        path.write_text(f"<article><body><sec><title>Results</title>{paras}</sec></body></article>")
        return snip.FullText(cid, "europepmc", snip.SOURCE_EUROPEPMC_FULLTEXT, path, licence)
    fetch.calls = calls
    return fetch


def _run(tmp_path, refs, *, index, fulltext=None, write=True, **kw):
    targets = vq.select(tmp_path, "r", **kw)
    return vq.run(targets, root=tmp_path, search=fake_search(index),
                  fulltext=fulltext, write=write, today=TODAY)


# ── layers 2-4 ───────────────────────────────────────────────────────────────

def test_snippet_hit_verifies_without_fetching_full_text(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    ft = fake_fulltext(tmp_path, PAPER_TEXT)
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)]}, fulltext=ft)
    assert o.result["status"] == "VERIFIED"
    assert o.result["verified_against"] == "EMBEDDED_SNIPPET_SEARCH"
    assert ft.calls == []
    q = load_quotes(refs)[key]
    assert (q["status"], q["verified_against"], q["verified_on"]) == (
        "VERIFIED", "EMBEDDED_SNIPPET_SEARCH", TODAY)
    assert check_quote_set("1", json.loads((refs / "quotes" / "1.json").read_text())) == []


def test_snippet_miss_is_settled_by_full_text(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", "Unrelated text about mice.")]},
               fulltext=fake_fulltext(tmp_path, PAPER_TEXT))
    assert (o.result["status"], o.result["verified_against"]) == ("VERIFIED", "EUROPEPMC_FULLTEXT")
    assert load_papers(refs)["1"]["license"] == "cc-by"


def test_not_found_only_on_full_text_evidence(tmp_path):
    refs, [key] = _region(tmp_path, [INVENTED])
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)]},
               fulltext=fake_fulltext(tmp_path, PAPER_TEXT))
    assert (o.result["status"], o.result["verified_against"]) == ("NOT_FOUND", "EUROPEPMC_FULLTEXT")


def test_snippet_miss_without_full_text_stays_pending_and_unconfirmed(tmp_path):
    refs, [key] = _region(tmp_path, [INVENTED])
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)]},
               fulltext=fake_fulltext(tmp_path, None))
    assert o.unconfirmed and "status" not in o.result
    assert load_quotes(refs)[key]["status"] == "PENDING"


def test_no_body_indexed_and_no_full_text_is_uncheckable(tmp_path):
    refs, [key] = _region(tmp_path, [INVENTED])
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", "An abstract.", kind="abstract")]},
               fulltext=fake_fulltext(tmp_path, None))
    assert o.result["status"] == "UNCHECKABLE"
    assert "verified_against" not in load_quotes(refs)[key]


def test_paper_without_pmid_or_doi_gets_no_full_text_attempt(tmp_path):
    refs, _ = _region(tmp_path, [INVENTED], pmid=None)
    ft = fake_fulltext(tmp_path, PAPER_TEXT)
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)]}, fulltext=ft)
    assert ft.calls == [] and o.unconfirmed


def test_misattribution_candidate_from_the_reports_other_papers(tmp_path):
    refs, _ = _region(tmp_path, [MISFILED])
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)],
                                      "2": [_rec("2", OTHER_TEXT)]},
               fulltext=fake_fulltext(tmp_path, PAPER_TEXT))
    assert o.result["status"] == "NOT_FOUND"
    assert [c["corpus_id"] for c in o.candidates] == ["2"]


def test_spliced_is_recorded_and_cleared(tmp_path):
    far = PAPER_TEXT.split(". ")
    refs, [key] = _region(tmp_path, [REAL])
    index = {"1": [_rec("1", far[0] + ".", start=0), _rec("1", far[1], start=5000)]}
    [o] = _run(tmp_path, refs, index=index)
    assert load_quotes(refs)[key]["spliced"] is True
    record_verification(refs, "1", key, {"spliced": None})
    assert "spliced" not in load_quotes(refs)[key]


def test_full_text_fetched_once_per_paper(tmp_path):
    refs, _ = _region(tmp_path, [INVENTED, "Another invented sentence about thalamic cells."])
    ft = fake_fulltext(tmp_path, PAPER_TEXT)
    _run(tmp_path, refs, index={"1": []}, fulltext=ft)
    assert len(ft.calls) == 1


def test_snippets_are_cached_by_quote_key(tmp_path):
    refs, _ = _region(tmp_path, [REAL])
    search = fake_search({"1": [_rec("1", PAPER_TEXT)]})
    vq.run(vq.select(tmp_path, "r"), root=tmp_path, search=search, fulltext=None,
           write=False, today=TODAY)
    n = len(search.calls)
    vq.run(vq.select(tmp_path, "r"), root=tmp_path, search=search, fulltext=None,
           write=False, today=TODAY)
    assert n > 0 and len(search.calls) == n


def test_dry_run_writes_nothing(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)]}, write=False)
    assert load_quotes(refs)[key]["status"] == "PENDING"


def test_aborted_run_keeps_outcomes_so_far(tmp_path):
    refs, _ = _region(tmp_path, [REAL, "A second quote long enough to be checked here."])
    n = []

    def flaky(sentence, corpus_ids):
        n.append(1)
        if len(n) > 2:          # the first quote has two sentences
            raise snip.SnippetFetchError("HTTP 429")
        return [_rec("1", PAPER_TEXT)]
    with pytest.raises(vq.Aborted) as exc:
        vq.run(vq.select(tmp_path, "r"), root=tmp_path, search=flaky, fulltext=None,
               write=True, today=TODAY)
    assert len(exc.value.outcomes) == 1


# ── selection ────────────────────────────────────────────────────────────────

def test_selection_skips_checked_quotes_unless_recheck(tmp_path):
    refs, [a, b] = _region(tmp_path, [REAL, INVENTED])
    record_verification(refs, "1", a, {"status": "VERIFIED", "verified_against":
                                       "EUROPEPMC_FULLTEXT", "verified_on": TODAY})
    assert [t.key for t in vq.select(tmp_path, "r")] == [b]
    assert len(vq.select(tmp_path, "r", recheck=True)) == 2
    record_verification(refs, "1", a, {"verified_against": "UNRECORDED"})
    assert len(vq.select(tmp_path, "r")) == 2       # legacy mark: re-check


def test_unknown_region_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="no reference store"):
        vq.select(tmp_path, "nowhere")


# ── layer 1 ──────────────────────────────────────────────────────────────────

REPORT = vq.Report(
    quotes=[Passage(PAPER_TEXT, source="Smith et al., 2020"),
            Passage(OTHER_TEXT, source="Li et al., 2012")],
    text="Narrative: the report says interneurons are few and local. " + PAPER_TEXT)


@pytest.mark.parametrize("text, issue", [
    (REAL, None),
    (OTHER_TEXT, "ATTRIBUTION_MISMATCH"),
    ("Narrative: the report says interneurons are few and local.", "REPORT_PROSE"),
    (INVENTED, "NOT_IN_REPORT"),
])
def test_report_layer(text, issue):
    assert vq.report_issue(text, REPORT, ["Smith et al., 2020"])["issue"] == issue


def test_two_letter_surnames_match():
    assert vq.same_paper("Li et al., 2012", ["Li et al., 2012"])
    assert vq.same_paper("van Hooft et al., 2000", ["Hooft et al., 2000"])
    assert vq.same_paper("Clasca et al., 2012", ["Clascá et al., 2012"])
    assert not vq.same_paper("Li et al., 2012", ["Li et al., 2025"])


def test_report_layer_runs_offline_and_is_written(tmp_path, monkeypatch):
    refs, [key] = _region(tmp_path, [INVENTED])
    record = json.loads((refs / "quotes" / "1.json").read_text())
    record[key]["source_document"] = "rep"
    (refs / "quotes" / "1.json").write_text(json.dumps(record))
    (refs / "sources").mkdir()
    (refs / "sources" / "rep.json").write_text(json.dumps({"source_id": "rep", "path": "rep.pdf"}))
    (tmp_path / "rep.pdf").write_bytes(b"%PDF")
    monkeypatch.setattr(vq, "read_report", lambda pdf: REPORT)
    [o] = vq.run(vq.select(tmp_path, "r"), root=tmp_path, search=None, fulltext=None,
                 write=True, today=TODAY)
    assert load_quotes(refs)[key]["extraction_issue"] == "NOT_IN_REPORT"
    assert load_quotes(refs)[key]["status"] == "PENDING"


# ── report and writers ───────────────────────────────────────────────────────

def test_summary_lists_what_a_reviewer_needs(tmp_path):
    refs, _ = _region(tmp_path, [INVENTED, MISFILED])
    outs = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)],
                                       "2": [_rec("2", OTHER_TEXT)]},
                fulltext=fake_fulltext(tmp_path, PAPER_TEXT))
    vq.write_report(outs, tmp_path / "out", region="r", args="r")
    md = (tmp_path / "out" / "verify_summary.md").read_text()
    assert "## NOT_FOUND (2)" in md and "## Misattribution candidates (1)" in md
    assert len(json.loads((tmp_path / "out" / "verify_report.json").read_text())) == 2


def test_record_verification_refuses_other_fields_and_missing_quotes(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    with pytest.raises(ValueError, match="not verification fields"):
        record_verification(refs, "1", key, {"text": "x"})
    with pytest.raises(KeyError):
        record_verification(refs, "1", "1_deadbeef", {"status": "PENDING"})


def test_licence_is_filled_once(tmp_path):
    refs, _ = _region(tmp_path, [REAL])
    assert set_paper_license(refs, "1", "cc-by") is True
    assert set_paper_license(refs, "1", "cc0") is False
    assert load_papers(refs)["1"]["license"] == "cc-by"


def test_writer_records_source_document(tmp_path):
    refs = tmp_path / "references" / "r"
    key = write_quote_to_refs(refs, "9", "Some report text here.", "S", "DEEPSEARCH_REPORT",
                              "run", paper_meta={"title": "T"}, source_document="rep")
    assert load_quotes(refs)[key]["source_document"] == "rep"


# ── source links ─────────────────────────────────────────────────────────────

def test_link_is_additive_and_rerunnable(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    (tmp_path / "research" / "r" / "run1" / "run_config.json").write_text(
        json.dumps({"pdf_file": "inputs/deepsearch/My Report.pdf"}))
    (refs / "sources").mkdir()
    (refs / "sources" / "my_report.json").write_text(json.dumps(
        {"source_id": "my_report", "path": "inputs/deepsearch/My Report.pdf",
         "available": False, "region": "r", "runs": ["old"], "recovery_notes": "keep me"}))
    r = link(tmp_path)
    assert sum(r["linked"].values()) == 1 and r["created"] == 0
    assert load_quotes(refs)[key]["source_document"] == "my_report"
    rec = json.loads((refs / "sources" / "my_report.json").read_text())
    assert rec["runs"] == ["old", "run1"] and rec["recovery_notes"] == "keep me"
    assert sum(link(tmp_path)["linked"].values()) == 0


def test_link_never_changes_an_existing_source_document(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    (tmp_path / "research" / "r" / "run1" / "run_config.json").write_text(
        json.dumps({"pdf_file": "inputs/deepsearch/new.pdf"}))
    record = json.loads((refs / "quotes" / "1.json").read_text())
    record[key]["source_document"] = "original"
    (refs / "quotes" / "1.json").write_text(json.dumps(record))
    link(tmp_path)
    assert load_quotes(refs)[key]["source_document"] == "original"


def test_unresolvable_runs_are_reported(tmp_path):
    _region(tmp_path, [REAL])
    assert link(tmp_path)["unresolved"] == {"run1": 1}


def test_quote_key_unchanged_by_verification(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)]})
    assert key == compute_quote_key("1", load_quotes(refs)[key]["text"])
