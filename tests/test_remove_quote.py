"""remove-quote: refuses while a quote is cited; removes it otherwise (#266)."""

from __future__ import annotations

import json

import pytest

from evidencell import remove_quote as rq
from evidencell.references import load_quotes, save_paper, write_quote_to_refs


def _store(root, region="r", text="Relay neurons express Slc17a6 in the dLGN."):
    refs = root / "references" / region
    if not (refs / "papers" / "1.json").exists():
        save_paper(refs, "1", {"corpus_id": "1", "title": "T", "year": 2020,
                               "resolution_confidence": "HIGH"})
    return refs, write_quote_to_refs(refs, "1", text, "Results", "DEEPSEARCH_REPORT", "run")


@pytest.mark.parametrize("where, content", [
    ("kb/graphs/r/nodes.yaml", "sources:\n- quote_key: {key}\n"),
    ("reports/r/report.md", "> text\n<!-- quote_key: {key} -->\n"),
])
def test_refuses_while_cited(tmp_path, where, content):
    refs, key = _store(tmp_path)
    f = tmp_path / where
    f.parent.mkdir(parents=True)
    f.write_text(content.format(key=key))
    with pytest.raises(ValueError, match=where):
        rq.remove_quote(tmp_path, key)
    assert key in load_quotes(refs)


def test_removes_an_uncited_quote_and_keeps_the_rest(tmp_path):
    refs, key = _store(tmp_path)
    _, other = _store(tmp_path, text="A different quote that stays in the store.")
    (tmp_path / "kb").mkdir()
    rq.remove_quote(tmp_path, key)
    quotes = load_quotes(refs)
    assert key not in quotes and other in quotes
    assert (refs / "papers" / "1.json").exists()


def test_dry_run_removes_nothing(tmp_path):
    refs, key = _store(tmp_path)
    rq.remove_quote(tmp_path, key, dry_run=True)
    assert key in load_quotes(refs)


def test_absent_key_and_ambiguous_region_refused(tmp_path):
    _store(tmp_path, "a")
    _, key = _store(tmp_path, "b")
    with pytest.raises(ValueError, match="several regions"):
        rq.remove_quote(tmp_path, key)
    rq.remove_quote(tmp_path, key, region="a")
    assert key in json.loads((tmp_path / "references/b/quotes/1.json").read_text())
    with pytest.raises(ValueError, match="no reference store"):
        rq.remove_quote(tmp_path, "1_deadbeef")


def test_cli(tmp_path, monkeypatch, capsys):
    refs, key = _store(tmp_path)
    (tmp_path / "reports").mkdir()
    (tmp_path / "reports" / "x.md").write_text(key)
    monkeypatch.setattr(rq, "repo_root", lambda: tmp_path)
    assert rq.main([key]) == 1 and "cited by 1 file" in capsys.readouterr().err
    (tmp_path / "reports" / "x.md").write_text("")
    assert rq.main([key]) == 0 and key not in load_quotes(refs)
