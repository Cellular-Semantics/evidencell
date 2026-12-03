"""Tests for per-node snippet fetch (`just asta-snippets`, #250 / #259).

The snippet endpoint and paper-access are replaced by fakes: nothing here
touches the network. The live behaviour was checked by hand on the vLGN nodes
(trial in PR #255); the interface test at the bottom pins the paper-access
surface this module calls.
"""

import inspect
import json
from pathlib import Path

import pytest

from evidencell import asta_snippets as snip
from evidencell.asta_snippets import (
    SOURCE_SNIPPET,
    SOURCE_EUROPEPMC_FULLTEXT,
    SOURCE_PDF_FULLTEXT,
    FullText,
    NodeRequest,
    SnippetFetchError,
    jats_paragraphs,
    node_corpus_ids,
    node_query,
    rank_paragraphs,
    text_paragraphs,
    trim,
)


def _hit(cid, text, score, *, kind="body", section="Results", title="T"):
    return {"score": score,
            "paper": {"corpusId": int(cid), "title": title},
            "snippet": {"text": text, "snippetKind": kind, "section": section}}


@pytest.fixture(autouse=True)
def _key(monkeypatch):
    monkeypatch.setenv("ASTA_API_KEY", "test-key")


# ── query and corpus ─────────────────────────────────────────────────────────

def test_node_query_collects_identity_and_properties_once():
    node = {
        "id": "n", "name": "vLGN GABAergic neuron",
        "synonyms": [{"term": "LGv GABA neuron"}],  # TypeSynonym.term
        "defining_markers": [{"symbol": "Sox14", "name_in_source": "Sox14"},
                             {"name_in_source": "PV"}],
        "anatomical_location": [{"name_in_source": "vLGN", "label": "ventral LGN"}],
        "nt_type": {"name_in_source": "GABAergic"},
    }
    assert node_query(node) == "vLGN GABAergic neuron, LGv GABA neuron, Sox14, PV, vLGN, GABAergic"


def test_node_query_is_capped_on_a_term_boundary():
    node = {"name": "x" * 50, "synonyms": [{"term": f"synonym number {i}"} for i in range(40)]}
    q = node_query(node)
    assert len(q) <= snip.MAX_QUERY_CHARS
    assert not q.endswith(",") and q.split(", ")[-1].startswith("synonym number")


def test_node_corpus_ids_from_quote_keys_and_refs(tmp_path):
    papers = tmp_path / "references" / "thalamus" / "papers"
    papers.mkdir(parents=True)
    (papers / "555.json").write_text(json.dumps({"corpus_id": "555", "pmid": "123"}))
    node = {
        "definition_references": ["PMID:123", "PMID:999"],  # 999: in no store
        "defining_markers": [{"sources": [{"ref": "PMID:123", "quote_key": "111_abcd1234"}]}],
        "nt_type": {"sources": [{"quote_key": "222_ffff0000"}, {"quote_key": "111_00000000"}]},
    }
    assert node_corpus_ids(node, root=tmp_path) == ["111", "222", "555"]


# ── trimming ─────────────────────────────────────────────────────────────────

def test_trim_drops_titles_sections_and_applies_caps():
    raw = [
        _hit(1, "title text", 0.99, kind="title"),
        _hit(1, "a" * 40, 0.9),
        _hit(1, "b" * 40, 0.8),
        _hit(1, "c" * 40, 0.7),              # third from paper 1: over per_paper=2
        _hit(2, "reviewer says", 0.6, section="Peer Review File"),
        _hit(2, "d" * 40, 0.5),
        _hit(3, "e" * 40, 0.4),              # 10 tokens; budget 30 is spent
    ]
    t = trim(raw, per_paper=2, budget_tokens=30)
    assert [s["text"][0] for s in t.snippets] == ["a", "b", "d"]
    assert dict(t.dropped) == {"title_or_excluded_section": 2,
                               "per_paper_cap": 1, "token_budget": 1}
    first = t.snippets[0]
    assert first["source_method"] == SOURCE_SNIPPET
    assert (first["corpus_id"], first["overall_rank"], first["paper_rank"]) == ("1", 2, 1)


# ── search ───────────────────────────────────────────────────────────────────

def test_search_chunks_paper_ids_and_sorts_by_score(monkeypatch):
    monkeypatch.setattr(snip, "PAPER_ID_CHUNK", 2)
    calls = []

    def get(url, key):
        calls.append(url)
        n = len(calls)
        return {"data": [_hit(n, f"t{n}", n / 10)]}

    out, truncated = snip.search("q", ["1", "2", "3"], key="k", get=get)
    assert len(calls) == 2
    assert "paperIds=CorpusId%3A1%2CCorpusId%3A2" in calls[0]
    assert [s["score"] for s in out] == [0.2, 0.1]
    assert truncated is False


def test_truncation_is_judged_per_request_not_on_the_total(monkeypatch):
    monkeypatch.setattr(snip, "PAPER_ID_CHUNK", 1)
    # Two requests of 3 under limit 4: 6 in total, but neither came back full.
    full = {"data": [_hit(1, "x", 0.1)] * 3}
    assert snip.search("q", ["1", "2"], key="k", limit=4, get=lambda u, k: full)[1] is False
    assert snip.search("q", ["1", "2"], key="k", limit=3, get=lambda u, k: full)[1] is True


def test_title_or_reference_hits_do_not_count_as_coverage():
    raw = [_hit(1, "Title", 0.9, kind="title"),
           _hit(1, "ref list", 0.8, section="References"),
           _hit(2, "body text", 0.7)]
    assert snip.covered_papers(raw) == {"2"}


def test_missing_key_is_an_error(monkeypatch):
    monkeypatch.delenv("ASTA_API_KEY")
    with pytest.raises(SnippetFetchError, match="ASTA_API_KEY"):
        snip.api_key()


def test_http_failure_is_raised_without_the_key(monkeypatch):
    import urllib.error

    def boom(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)

    monkeypatch.setattr(snip.urllib.request, "urlopen", boom)
    with pytest.raises(SnippetFetchError) as exc:
        snip._get_json("https://example.org/x", "secret-key", retries=1)
    assert "403" in str(exc.value) and "secret-key" not in str(exc.value)


# ── full text ────────────────────────────────────────────────────────────────

JATS = """<article><front><article-meta><abstract><p>Sox14 marks vLGN
neurons.</p></abstract></article-meta></front><body>
<sec><title>Results</title><p>vLGNi neurons lack retinal input.</p>
<fig><caption><p>figure legend</p></caption></fig>
<sec><title>Projections</title><p>They project to the <italic>superior</italic>
colliculus.</p></sec></sec></body><back><ref-list><p>ref</p></ref-list></back></article>"""


def test_jats_paragraphs_keep_sections_and_skip_figures(tmp_path):
    f = tmp_path / "paper.jats.xml"
    f.write_text(JATS)
    assert jats_paragraphs(f) == [
        ("Abstract", "Sox14 marks vLGN neurons."),
        ("Results", "vLGNi neurons lack retinal input."),
        ("Projections", "They project to the superior colliculus."),
    ]


def test_text_paragraphs_drop_short_blocks(tmp_path):
    f = tmp_path / "paper.txt"
    long_para = "The ventral lateral geniculate nucleus contains GABAergic neurons " * 2
    f.write_text(f"J Neurosci 40:1\n\n{long_para}\n\n12\n")
    assert text_paragraphs(f) == [("", long_para.strip())]


def test_rank_paragraphs_prefers_specific_terms_and_skips_boilerplate():
    paras = [
        ("", "Author contributions: Sox14 vLGNi designed by A."),
        ("", "vLGN neurons project widely across vLGN targets in vLGN."),
        ("", "Sox14 neurons in vLGNi lack retinal input, unlike vLGN."),
        ("", "Unrelated methods text."),
    ]
    ranked = rank_paragraphs(paras, "vLGNi Sox14 vLGN", keep=5)
    assert [p for _, _, p in ranked][0].startswith("Sox14 neurons in vLGNi")
    assert all(not p.startswith("Author") for _, _, p in ranked)
    assert len(ranked) == 2


# ── a whole run ──────────────────────────────────────────────────────────────

def test_run_writes_files_reserves_budget_for_fulltext_and_lists_gaps(tmp_path, monkeypatch):
    jats = tmp_path / "p.xml"
    jats.write_text(JATS)
    monkeypatch.setattr(snip, "resolve_corpus_ids", lambda ids, root: {
        c: type("R", (), {"pmid": "1" + c, "doi": ""})() for c in ids if c != "4"})

    searched = []

    def get(url, key):
        searched.append(url)
        return {"data": [_hit(1, "s" * 400, 0.9), _hit(1, "t" * 400, 0.8)]}

    fetched = []

    def get_fulltext(cid, ident, store, allow_pdf):
        fetched.append((cid, ident, allow_pdf))
        if cid == "2":
            return FullText(cid, "europepmc", SOURCE_EUROPEPMC_FULLTEXT, jats, "cc by")
        return FullText(cid, "none", reason="closed access")

    req = NodeRequest("n1", "vLGNi Sox14 retinal", ["1", "2", "3", "4"])
    # 150 tokens: the full-text passages (~20, within the 75-token full-text
    # share) go first, then one 100-token snippet.
    m = snip.run([req], tmp_path / "out", budget_tokens=150, root=tmp_path,
                 get=get, get_fulltext=get_fulltext)

    doc = json.loads((tmp_path / "out" / "snippets" / "n1.json").read_text())
    methods = [s["source_method"] for s in doc["snippets"]]
    assert methods.count(SOURCE_SNIPPET) == 1
    assert methods.count(SOURCE_EUROPEPMC_FULLTEXT) == 2
    assert {s["licence"] for s in doc["snippets"] if "licence" in s} == {"cc by"}
    assert doc["dropped"] == {"token_budget": 1}
    assert {g["corpus_id"]: g["route"] for g in doc["gap_papers"]} == {
        "3": "none", "4": "unresolved"}
    assert fetched == [("2", "PMID:12", True), ("3", "PMID:13", True)]
    assert m["fulltext"]["2"]["licence"] == "cc by"
    assert (tmp_path / "out" / "snippets_manifest.json").exists()

    # Same question again: the raw response is reused, not re-fetched.
    snip.run([req], tmp_path / "out", budget_tokens=150, root=tmp_path,
             get=get, get_fulltext=get_fulltext)
    assert len(searched) == 1
    # A different query is a different question.
    snip.run([NodeRequest("n1", "other", req.corpus_ids)], tmp_path / "out",
             root=tmp_path, get=get, get_fulltext=get_fulltext)
    assert len(searched) == 2


def test_run_without_fulltext_lists_every_silent_paper(tmp_path):
    m = snip.run([NodeRequest("n1", "q", ["1", "2"])], tmp_path, fulltext=False,
                 root=tmp_path, get=lambda url, key: {"data": [_hit(1, "x", 0.5)]})
    assert m["nodes"]["n1"]["gap_papers"] == ["2"]


def test_plan_nodes_takes_new_and_enrich_only(tmp_path):
    plan = tmp_path / "ingest_plan.yaml"
    plan.write_text("types:\n"
                    "  - {node_id: a, action: NEW}\n"
                    "  - {node_id: b, action: ENRICH}\n"
                    "  - {node_id: c, action: DUPLICATE}\n")
    assert snip._plan_nodes(plan) == ["a", "b"]


@pytest.mark.parametrize("exc", [
    ValueError("x: no papers to search"),
    LookupError("no node x"),                       # NodeNotFoundError
    __import__("evidencell.paths", fromlist=["x"]).AmbiguousNodeError("two files define x"),
])
def test_cli_reports_errors_without_traceback(monkeypatch, capsys, exc):
    def fail(*a, **k):
        raise exc
    monkeypatch.setattr(snip, "build_requests", fail)
    assert snip.main(["--node", "x", "--out", "/tmp/unused"]) == 1
    assert str(exc) in capsys.readouterr().out


# ── the paper-access surface this module depends on ─────────────────────────

def test_paper_access_interface():
    """Pin what fetch_fulltext calls, so a paper-access bump that moves it fails here."""
    from paper_access import store, waterfall
    from paper_access.record import Availability, LocalSource, Metadata

    params = inspect.signature(waterfall.fetch).parameters
    assert {"identifier", "store_root", "allow_pdf", "probe_asta"} <= set(params)
    assert list(inspect.signature(store.source_path).parameters) == ["store", "record"]
    fields = {f for cls in (Availability, LocalSource, Metadata)
              for f in cls.__dataclass_fields__}
    assert {"route", "local_source", "metadata", "gap", "text_file", "license"} <= fields
    assert set(snip._JATS_SOURCE) <= {name for name, _ in waterfall.RUNGS}


def test_fetch_fulltext_maps_routes(tmp_path, monkeypatch):
    from paper_access import waterfall
    from paper_access.ids import Identifier
    from paper_access.record import Availability, LocalSource, Metadata

    def fake(route, kind, path, text_file=None):
        rec = Availability(input="PMID:1", route=route, ids={"pmid": Identifier.given("1")})
        rec.local_source = LocalSource(kind=kind, path=path, sha256="0", bytes=1,
                                       text_file=text_file)
        rec.metadata = Metadata(source_api="europepmc", retrieved_at="now", license="cc by")
        return rec

    monkeypatch.setattr(waterfall, "fetch",
                        lambda *a, **k: fake("europepmc", "jats", "source/paper.jats.xml"))
    ft = snip.fetch_fulltext("1", "PMID:1", tmp_path)
    assert (ft.source_method, ft.licence, ft.path.name) == (
        SOURCE_EUROPEPMC_FULLTEXT, "cc by", "paper.jats.xml")

    monkeypatch.setattr(waterfall, "fetch", lambda *a, **k: fake(
        "unpaywall", "pdf", "source/paper.pdf", "source/paper.txt"))
    ft = snip.fetch_fulltext("1", "PMID:1", tmp_path)
    assert ft.source_method == SOURCE_PDF_FULLTEXT and ft.path.name == "paper.txt"

    def gap(*a, **k):
        rec = Availability(input="PMID:1", route="none")
        rec.gap = {"reason": "closed"}
        return rec
    monkeypatch.setattr(waterfall, "fetch", gap)
    ft = snip.fetch_fulltext("1", "PMID:1", tmp_path)
    assert (ft.route, ft.path, ft.reason) == ("none", None, "closed")

    # A paper-access error is a gap with its reason, not a crash of the run.
    from paper_access.errors import PaperAccessError

    def broken(*a, **k):
        raise PaperAccessError("record is not self-consistent")
    monkeypatch.setattr(waterfall, "fetch", broken)
    ft = snip.fetch_fulltext("1", "PMID:1", tmp_path)
    assert ft.route == "error" and "self-consistent" in ft.reason


def test_module_has_no_stale_paths():
    assert snip.FULLTEXT_STORE == Path("references_cache") / "paper_access"


def test_fulltext_gaps_say_why(tmp_path):
    jats = tmp_path / "p.xml"
    jats.write_text(JATS)
    ok = FullText("1", "europepmc", SOURCE_EUROPEPMC_FULLTEXT, jats)

    got, why = snip.fulltext_passages(ok, "vLGNi Sox14", keep=5, budget_tokens=0)
    assert (got, why) == ([], "full-text budget used up by earlier papers")
    got, why = snip.fulltext_passages(ok, "cerebellum", keep=5, budget_tokens=100)
    assert (got, why) == ([], "no paragraph matched the query")

    bad = tmp_path / "bad.xml"
    bad.write_text("<article><body><p>&nbsp;</p></body></article>")
    got, why = snip.fulltext_passages(
        FullText("2", "preprint_server", snip.SOURCE_PREPRINT_FULLTEXT, bad),
        "q", keep=5, budget_tokens=100)
    assert got == [] and why.startswith("text unreadable: ParseError")


def test_fulltext_skips_a_paragraph_that_does_not_fit_and_takes_a_shorter_one(tmp_path):
    f = tmp_path / "paper.txt"
    long_p = "Sox14 vLGNi neurons " + "x " * 400
    short_p = "Sox14 neurons sit in the vLGNi, away from retinal input, as shown in this mouse study."
    f.write_text(f"{long_p}\n\n{short_p}\n")
    ft = FullText("1", "unpaywall", SOURCE_PDF_FULLTEXT, f)
    got, _ = snip.fulltext_passages(ft, "Sox14 vLGNi", keep=5, budget_tokens=50)
    assert [p["text"] for p in got] == [short_p]


def test_fulltext_share_leaves_room_for_snippets(tmp_path, monkeypatch):
    """Many silent papers cannot take more than FULLTEXT_BUDGET_SHARE of the budget."""
    big = tmp_path / "p.txt"
    big.write_text("\n\n".join(f"Sox14 vLGNi paragraph {i} " + "y " * 150 for i in range(5)))
    monkeypatch.setattr(snip, "resolve_corpus_ids", lambda ids, root: {
        c: type("R", (), {"pmid": c, "doi": ""})() for c in ids})
    req = NodeRequest("n", "Sox14 vLGNi", [str(i) for i in range(1, 9)])
    m = snip.run([req], tmp_path / "o", budget_tokens=1000, root=tmp_path,
                 get=lambda u, k: {"data": [_hit(1, "z" * 400, 0.9)]},
                 get_fulltext=lambda c, i, s, a: FullText(c, "unpaywall", SOURCE_PDF_FULLTEXT, big))
    n = m["nodes"]["n"]
    doc = json.loads((tmp_path / "o" / "snippets" / "n.json").read_text())
    full = [x for x in doc["snippets"] if x["source_method"] == SOURCE_PDF_FULLTEXT]
    assert sum(snip.approx_tokens(x["text"]) for x in full) <= 500
    assert n["kept_snippets"] == 1
    assert any(g["reason"] == "full-text budget used up by earlier papers"
               for g in doc["gap_papers"])


def test_resolution_and_fetch_happen_once_per_paper_per_run(tmp_path, monkeypatch):
    resolved = []

    def resolve(ids, root):
        resolved.extend(ids)
        return {c: type("R", (), {"pmid": c, "doi": ""})() for c in ids}
    monkeypatch.setattr(snip, "resolve_corpus_ids", resolve)
    fetched = []

    def get_ft(c, i, s, a):
        fetched.append(c)
        return FullText(c, "none", reason="closed")
    reqs = [NodeRequest(n, "q " + n, ["1", "2"]) for n in ("a", "b")]
    snip.run(reqs, tmp_path, root=tmp_path, get=lambda u, k: {"data": []}, get_fulltext=get_ft)
    assert sorted(resolved) == ["1", "2"] and sorted(fetched) == ["1", "2"]


def test_adopted_jats_is_used(tmp_path, monkeypatch):
    from paper_access import waterfall
    from paper_access.ids import Identifier
    from paper_access.record import Availability, LocalSource

    def adopted(*a, **k):
        rec = Availability(input="PMID:1", route="manual", ids={"pmid": Identifier.given("1")})
        rec.local_source = LocalSource(kind="jats", path="source/paper.jats.xml",
                                       sha256="0", bytes=1)
        return rec
    monkeypatch.setattr(waterfall, "fetch", adopted)
    ft = snip.fetch_fulltext("1", "PMID:1", tmp_path)
    assert ft.source_method == snip.SOURCE_ADOPTED_FULLTEXT and ft.path.name == "paper.jats.xml"


def test_node_corpus_ids_uses_a_given_ref_index(tmp_path):
    node = {"definition_references": ["PMID:7"]}
    assert node_corpus_ids(node, by_ref={"PMID:7": "70"}) == ["70"]


def test_labels_are_source_method_values():
    """A passage's label must be writable to the quote store as is."""
    from evidencell._refs_models import SourceMethod
    for label in (snip.SOURCE_SNIPPET, snip.SOURCE_EUROPEPMC_FULLTEXT,
                  snip.SOURCE_PREPRINT_FULLTEXT, snip.SOURCE_PDF_FULLTEXT,
                  snip.SOURCE_ADOPTED_FULLTEXT):
        SourceMethod(label)
