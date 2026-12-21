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


def fake_fulltext(tmp_path: Path, text: str | None, *, licence="cc-by", route="none"):
    calls = []

    def fetch(cid, ident):
        calls.append((cid, ident))
        if text is None:
            return snip.FullText(cid, route, licence=None, reason="closed access")
        path = tmp_path / f"{cid}.xml"
        paras = "".join(f"<p>{p}</p>" for p in text.split("\n"))
        path.write_text(f"<article><body><sec><title>Results</title>{paras}</sec></body></article>")
        return snip.FullText(cid, "europepmc", snip.SOURCE_EUROPEPMC_FULLTEXT, path, licence)
    fetch.calls = calls
    return fetch


def _run(tmp_path, refs, *, index, fulltext=None, write=True, find_sources=False, **kw):
    targets = vq.select(tmp_path, "r", **kw)
    return vq.run(targets, root=tmp_path, search=fake_search(index),
                  fulltext=fulltext, write=write, find_sources=find_sources, today=TODAY)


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
               fulltext=fake_fulltext(tmp_path, PAPER_TEXT), find_sources=True)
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

NARRATIVE = "Narrative: the report says interneurons are few and local. "
REPORT = vq.Report(
    quotes=[Passage(PAPER_TEXT, source="Smith et al., 2020"),
            Passage(OTHER_TEXT, source="Li et al., 2012")],
    text=NARRATIVE + PAPER_TEXT, prose=NARRATIVE)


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
    assert vq.same_paper("van Hooft et al., 2000", ["van Hooft et al., 2000"])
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
                fulltext=fake_fulltext(tmp_path, PAPER_TEXT), find_sources=True)
    vq.write_report(outs, tmp_path / "out", region="r", args="r")
    md = (tmp_path / "out" / "verify_summary.md").read_text()
    assert "## NOT_FOUND (2)" in md and "## Misattribution candidates (1)" in md
    assert len(json.loads((tmp_path / "out" / "verify_report.json").read_text())["quotes"]) == 2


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


# ── regressions: code review of #337 (4 Dec) ─────────────────────────────────

# 1. UNCHECKABLE only when a fetch was tried and found no route.

def _abstract_only(tmp_path, **kw):
    refs, [key] = _region(tmp_path, [INVENTED], **kw)
    return refs, key, {"1": [_rec("1", "An abstract.", kind="abstract")]}


def test_no_fulltext_run_leaves_abstract_only_quotes_unconfirmed(tmp_path):
    refs, key, index = _abstract_only(tmp_path)
    [o] = _run(tmp_path, refs, index=index, fulltext=None)
    assert o.unconfirmed and "status" not in o.result
    assert load_quotes(refs)[key]["status"] == "PENDING"


def test_no_identifier_leaves_abstract_only_quotes_unconfirmed(tmp_path):
    refs, key, index = _abstract_only(tmp_path, pmid=None)
    [o] = _run(tmp_path, refs, index=index, fulltext=fake_fulltext(tmp_path, None))
    assert o.unconfirmed and o.layers["fulltext"]["reason"] == "no PMID or DOI"


def test_fetch_error_leaves_quote_unconfirmed(tmp_path):
    refs, key, index = _abstract_only(tmp_path)
    [o] = _run(tmp_path, refs, index=index,
               fulltext=fake_fulltext(tmp_path, None, route="error"))
    assert o.unconfirmed and "status" not in o.result


def test_unreadable_full_text_leaves_quote_unconfirmed(tmp_path):
    refs, key, index = _abstract_only(tmp_path)

    def broken(cid, ident):
        path = tmp_path / "bad.xml"
        path.write_text("<article><body>")
        return snip.FullText(cid, "europepmc", snip.SOURCE_EUROPEPMC_FULLTEXT, path, None)
    [o] = _run(tmp_path, refs, index=index, fulltext=broken)
    assert o.unconfirmed and "unreadable" in o.layers["fulltext"]["reason"]


def test_recheck_with_failed_fetch_keeps_a_full_text_verdict(tmp_path):
    refs, key, index = _abstract_only(tmp_path)
    record_verification(refs, "1", key, {"status": "VERIFIED", "verified_on": TODAY,
                                         "verified_against": "EUROPEPMC_FULLTEXT"})
    _run(tmp_path, refs, index=index, recheck=True,
         fulltext=fake_fulltext(tmp_path, None, route="error"))
    assert load_quotes(refs)[key]["status"] == "VERIFIED"


# 2. A new run directory per run; a run report is never overwritten.

def test_run_report_is_never_overwritten(tmp_path):
    from datetime import datetime
    a = vq.default_run_dir(tmp_path, "r", datetime(2026, 12, 4, 10, 0, 0))
    b = vq.default_run_dir(tmp_path, "r", datetime(2026, 12, 4, 10, 5, 0))
    assert a != b
    vq.write_report([], a, region="r", args="r")
    with pytest.raises(FileExistsError):
        vq.write_report([], a, region="r", args="r")


def test_cli_refuses_an_out_dir_holding_a_report(tmp_path, monkeypatch, capsys):
    _region(tmp_path, [REAL])
    out = tmp_path / "out"
    vq.write_report([], out, region="r", args="r")
    monkeypatch.setattr(vq, "repo_root", lambda: tmp_path)
    assert vq.main(["r", "--report-only", "--out", str(out)]) == 1
    assert "already holds a run report" in capsys.readouterr().err


# 3. Snippet offsets and full-text offsets are never compared.

FIRST, SECOND = PAPER_TEXT.split(". ")


def test_jats_verdict_ignores_snippet_hits(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", FIRST + ".", start=12000)]},
               fulltext=fake_fulltext(tmp_path, "Filler. " * 5 + SECOND))
    assert (o.result["status"], o.result["verified_against"]) == ("PARTIAL", "EUROPEPMC_FULLTEXT")
    assert "spliced" not in load_quotes(refs)[key]


def test_pdf_text_takes_snippet_hits_without_false_splicing(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    pdf_text = tmp_path / "1.txt"
    pdf_text.write_text("Front matter long enough to be kept as a paragraph of text "
                        "in this file.\n\n" + SECOND + " And more words here to pass "
                        "the minimum paragraph length.")

    def fetch(cid, ident):
        return snip.FullText(cid, "pdf", snip.SOURCE_PDF_FULLTEXT, pdf_text, None)
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", FIRST + ".", start=12000)]},
               fulltext=fetch)
    assert (o.result["status"], o.result["verified_against"]) == ("VERIFIED", "PDF_FULLTEXT")
    assert "spliced" not in load_quotes(refs)[key]
    assert o.layers["fulltext"]["from_snippets"] == [FIRST]


# 4. REPORT_PROSE only from prose; a block the parser missed gets no label.

def test_quote_block_the_parser_missed_is_not_report_prose():
    report = vq.Report(quotes=[], text=NARRATIVE + PAPER_TEXT, prose=NARRATIVE)
    r = vq.report_issue(PAPER_TEXT, report, ["Smith et al., 2020"])
    assert r["issue"] is None and r["parser_missed"]
    assert vq.report_issue(NARRATIVE, report, [])["issue"] == "REPORT_PROSE"


# 6. One failing quote is an error in the report, not the end of the run.

def test_unreadable_report_is_an_error_and_the_run_goes_on(tmp_path, monkeypatch):
    refs, [bad, good] = _region(tmp_path, [INVENTED, REAL])
    record = json.loads((refs / "quotes" / "1.json").read_text())
    record[bad]["source_document"] = "rep"
    (refs / "quotes" / "1.json").write_text(json.dumps(record))
    (refs / "sources").mkdir()
    (refs / "sources" / "rep.json").write_text(json.dumps({"source_id": "rep", "path": "rep.pdf"}))
    (tmp_path / "rep.pdf").write_bytes(b"not a pdf")

    def boom(pdf):
        raise RuntimeError("cannot parse")
    monkeypatch.setattr(vq, "read_report", boom)
    outs = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)]})
    by_key = {o.key: o for o in outs}
    assert "cannot parse" in by_key[bad].error
    assert by_key[good].result["status"] == "VERIFIED"
    vq.write_report(outs, tmp_path / "out", region="r", args="r")
    assert "## Errors (1)" in (tmp_path / "out" / "verify_summary.md").read_text()


def test_unexpected_exception_is_recorded_per_quote(tmp_path):
    refs, keys = _region(tmp_path, [INVENTED, "Another invented sentence about thalamic cells."])

    def broken(cid, ident):
        raise RuntimeError("paper-access exploded")
    outs = _run(tmp_path, refs, index={"1": []}, fulltext=broken)
    assert len(outs) == 2 and all("exploded" in o.error for o in outs)


def test_cli_exits_non_zero_on_errors_and_still_writes_report(tmp_path, monkeypatch):
    _region(tmp_path, [REAL])
    monkeypatch.setattr(vq, "repo_root", lambda: tmp_path)
    monkeypatch.setattr(vq, "anachronism", lambda text, paper: 1 / 0)
    assert vq.main(["r", "--report-only", "--dry-run", "--out", str(tmp_path / "o")]) == 1
    assert (tmp_path / "o" / "verify_report.json").exists()


# 7. Name particles are not surnames; a key without a year still matches.

def test_particles_are_not_shared_surnames():
    assert not vq.same_paper("van Groen et al., 1990", ["van Hooft et al., 1990"])
    assert not vq.same_paper("de Lecea et al., 1998", ["de Vries et al., 1998"])


def test_paper_key_without_a_year_matches_on_names():
    assert vq.same_paper("Smith et al., 2020", ["Smith et al."])
    assert vq.report_issue(PAPER_TEXT, REPORT, ["Smith et al."])["issue"] is None


# 8. Text is indexed once per report and once per paper.

def test_full_text_indexed_once_per_paper(tmp_path, monkeypatch):
    refs, _ = _region(tmp_path, [INVENTED, "Another invented sentence about thalamic cells."])
    calls = []
    real = vq.fulltext_passages
    monkeypatch.setattr(vq, "fulltext_passages", lambda ft: calls.append(1) or real(ft))
    _run(tmp_path, refs, index={"1": []}, fulltext=fake_fulltext(tmp_path, PAPER_TEXT))
    assert len(calls) == 1


def test_report_indexed_once():
    report = vq.Report(quotes=[Passage(PAPER_TEXT, source="Smith et al., 2020")],
                       text=PAPER_TEXT, prose="")
    assert report.indexed("quotes") is report.indexed("quotes")
    vq.report_issue(INVENTED, report, [])
    ix = report.indexed("text")
    vq.report_issue(INVENTED, report, [])
    assert report.indexed("text") is ix


# 9. Failures are loud.

def test_report_quote_without_a_report_says_why(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)]})
    assert o.layers["report"] == {"skipped": "no source_document"}
    vq.write_report([o], tmp_path / "out", region="r", args="r")
    assert "## Report not re-read (1)" in (tmp_path / "out" / "verify_summary.md").read_text()


def test_missing_report_pdf_says_why(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    record = json.loads((refs / "quotes" / "1.json").read_text())
    record[key]["source_document"] = "rep"
    (refs / "quotes" / "1.json").write_text(json.dumps(record))
    (refs / "sources").mkdir()
    (refs / "sources" / "rep.json").write_text(json.dumps({"source_id": "rep", "path": "gone.pdf"}))
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)]})
    assert o.layers["report"]["skipped"] == "report not on disk: gone.pdf"


def test_unreadable_run_corpus_is_an_error(tmp_path):
    refs, _ = _region(tmp_path, [INVENTED])
    (tmp_path / "research" / "r" / "run1" / "pdf_corpus_ids.json").write_text("{not json")
    [o] = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)]}, find_sources=True)
    assert "pdf_corpus_ids.json" in o.error


def test_unreadable_run_config_is_reported(tmp_path, capsys, monkeypatch):
    from evidencell import source_links
    _region(tmp_path, [REAL])
    (tmp_path / "research" / "r" / "run1" / "run_config.json").write_text("{bad")
    r = link(tmp_path)
    assert len(r["unreadable"]) == 1 and r["unresolved"] == {"run1": 1}
    monkeypatch.setattr(source_links, "repo_root", lambda: tmp_path)
    assert source_links.main(["--dry-run"]) == 1
    assert "unreadable" in capsys.readouterr().out


def test_run_name_naming_two_reports_is_not_linked(tmp_path):
    refs, [key] = _region(tmp_path, [REAL])
    for d, pdf in (("r", "a.pdf"), ("other", "b.pdf")):
        run = tmp_path / "research" / d / "run1"
        run.mkdir(parents=True, exist_ok=True)
        (run / "run_config.json").write_text(json.dumps({"pdf_file": pdf}))
    r = link(tmp_path)
    assert r["ambiguous"] == {"run1": ["a.pdf", "b.pdf"]}
    assert "source_document" not in load_quotes(refs)[key]


# 10. One run-to-report resolution.

def test_build_source_documents_is_link(tmp_path):
    from evidencell.migrate_refs import build_source_documents
    refs, [key] = _region(tmp_path, [REAL])
    (tmp_path / "research" / "r" / "run1" / "run_config.json").write_text(
        json.dumps({"pdf_file": "inputs/deepsearch/My Report.pdf"}))
    record = json.loads((refs / "quotes" / "1.json").read_text())
    record[key]["source_document"] = "original"
    (refs / "quotes" / "1.json").write_text(json.dumps(record))
    r = build_source_documents(tmp_path)
    assert set(r) >= {"linked", "unresolved", "created", "unreadable", "ambiguous"}
    assert load_quotes(refs)[key]["source_document"] == "original"


# ── regressions: thalamus-recheck feedback on #337 (4 Dec) ───────────────────

def _query_search(index: dict[str, str]):
    """Snippets whose text starts the query: a whole-quote search can miss a
    passage that a search for its sentence finds."""
    calls = []

    def search(query, corpus_ids):
        calls.append(query)
        return [_rec(c, t) for c in corpus_ids for t in index.get(c, [])
                if query.lower().startswith(t[:30].lower())]
    search.calls = calls
    return search


def test_whole_quote_searched_first(tmp_path):
    refs, _ = _region(tmp_path, [REAL])
    search = _query_search({"1": [PAPER_TEXT]})
    [o] = vq.run(vq.select(tmp_path, "r"), root=tmp_path, search=search, fulltext=None,
                 write=False, today=TODAY)
    assert o.result["status"] == "VERIFIED" and len(search.calls) == 1


def test_sentences_searched_only_for_whole_quote_misses(tmp_path):
    refs, _ = _region(tmp_path, [REAL])
    search = _query_search({"1": [FIRST + ".", SECOND]})   # whole-quote query hits only FIRST
    [o] = vq.run(vq.select(tmp_path, "r"), root=tmp_path, search=search, fulltext=None,
                 write=False, today=TODAY)
    assert o.result["status"] == "VERIFIED"
    assert search.calls[1:] == [SECOND.rstrip(".")]
    assert o.layers["snippets"]["searches"] == 2


def test_find_source_is_off_by_default(tmp_path):
    refs, _ = _region(tmp_path, [MISFILED])
    search = fake_search({"1": [_rec("1", PAPER_TEXT)], "2": [_rec("2", OTHER_TEXT)]})
    [o] = vq.run(vq.select(tmp_path, "r"), root=tmp_path, search=search, fulltext=None,
                 write=False, today=TODAY)
    assert all(ids == ("1",) for _, ids in search.calls)
    assert o.candidates == [] and "find_source" not in o.layers


def test_find_source_yield_is_recorded(tmp_path):
    refs, _ = _region(tmp_path, [MISFILED, INVENTED])
    outs = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)],
                                       "2": [_rec("2", OTHER_TEXT)]}, find_sources=True)
    vq.write_report(outs, tmp_path / "out", region="r", args="r --find-source")
    y = json.loads((tmp_path / "out" / "verify_report.json").read_text())["find_source"]
    assert y == {"quotes": 2, "sentences": 2, "searches": 2, "candidates": 1,
                 "quotes_with_candidates": 1}
    assert "Find-source (layer 3): 2 searches" in (tmp_path / "out" / "verify_summary.md").read_text()


ANACHRONISTIC = ("Relay cells express Slc17a6 (Phillips et al., 2023), as shown "
                 "before (Smith et al., 2020).")


def test_anachronism_is_reported_not_written(tmp_path):
    refs, [key] = _region(tmp_path, [ANACHRONISTIC])
    [o] = vq.run(vq.select(tmp_path, "r"), root=tmp_path, search=None, fulltext=None,
                 write=True, today=TODAY)
    a = o.layers["anachronism"]
    assert (a["severity"], a["late_citations"]) == ("CERTAIN", ["Phillips et al., 2023"])
    assert a["self_citations"] == ["Smith et al., 2020"]
    assert o.result == {} and load_quotes(refs)[key]["status"] == "PENDING"
    vq.write_report([o], tmp_path / "out", region="r", args="r")
    assert "## Anachronistic or self citations" in (tmp_path / "out" / "verify_summary.md").read_text()


@pytest.mark.parametrize("year, severity", [(2017, "CERTAIN"), (2018, "PROBABLE")])
def test_anachronism_severity(year, severity):
    paper = {"year": year, "author_keys": ["Jones et al., 2018"]}
    assert vq.anachronism("Cells (Phillips et al., 2019) project.", paper)["severity"] == severity
    assert vq.anachronism("Cells (Phillips et al., 2001) project.", paper) is None


def test_null_glyphs_verify(tmp_path):
    lost = "Interneurons in the dLGN make up \x0010% of neurons. They release \x00GABA onto relay cells via dendritic triads."
    refs, _ = _region(tmp_path, [lost])
    search = fake_search({"1": [_rec("1", PAPER_TEXT.replace("about 10%", "∼10%"))]})
    [o] = vq.run(vq.select(tmp_path, "r"), root=tmp_path, search=search, fulltext=None,
                 write=False, today=TODAY)
    assert o.result["status"] == "VERIFIED"
    assert all("\x00" not in q for q, _ in search.calls)


def test_section_and_snippet_kind_in_run_report(tmp_path):
    refs, _ = _region(tmp_path, [INVENTED])
    outs = _run(tmp_path, refs, index={"1": [_rec("1", PAPER_TEXT)]})
    vq.write_report(outs, tmp_path / "out", region="r", args="r")
    [q] = json.loads((tmp_path / "out" / "verify_report.json").read_text())["quotes"]
    [row] = q["layers"]["snippets"]["sentences"]
    assert (row["section"], row["kind"]) == ("Results", "body")
