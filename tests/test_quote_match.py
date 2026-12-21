"""quote_match: sentence splitting, citation stripping, scoring, splicing."""

from __future__ import annotations

import pytest

from evidencell.quote_match import (
    NOT_FOUND,
    PARTIAL,
    VERIFIED,
    Passage,
    match_quote,
    merge,
    normalise,
    split_sentences,
    strip_citations,
    words,
)

FILLER = "Filler about unrelated matters in another part of the paper. " * 20
SRC = ("Interneurons in the dLGN make up about 10% of neurons (Arcelli et al., 1997). "
       "They release GABA onto relay cells via dendritic triads. " + FILLER +
       "Most interneurons express Gad1 and Sox14 in the adult mouse.")


def _m(quote, *passages):
    return match_quote(quote, list(passages) or [Passage(SRC, source="1")])


# ── splitting and normalising ─────────────────────────────────────────────────

def test_split_keeps_abbreviations_and_drops_short_fragments():
    s = split_sentences("Cells were labelled, e.g. by Cre lines (Fig. 2). They project "
                        "to the cortex in all animals tested; see Fig. 3. Short one.")
    assert s == ["Cells were labelled, e.g. by Cre lines (Fig. 2)",
                 "They project to the cortex in all animals tested"]


def test_split_on_ellipsis():
    assert len(split_sentences("The first clause is long enough to keep... "
                               "and the second clause is long enough too")) == 2


def test_short_quote_is_one_sentence():
    assert split_sentences("Gad1+ cells") == ["Gad1+ cells"]


@pytest.mark.parametrize("cited", [
    "(Hoover et al., 2007)",
    "(Van Groen and Wyss, 1990b,c;Van Groen and Wyss, 1995; see Fig. 2)",
    "(Meibach andSiegel, 1977a,1997b; (Swanson, 1977)(Shibata, 1993) see Fig. 2)",
    "[12]", "[3-5, 9]",
    "(Alexander et al., 2020;(Sit et al., 2022)",
])
def test_citations_are_stripped_including_nested(cited):
    assert words(f"cells project {cited} to cortex") == ["cells", "project", "to", "cortex"]


def test_parenthetical_without_a_year_is_kept():
    assert "vglut2" in words("identified by Slc17a6 (Vglut2) expression")


def test_semicolons_inside_citations_do_not_split_sentences():
    q = ("The hippocampal formation is connected with the anterior thalamic nuclei "
         "(Meibach and Siegel, 1977a; Swanson, 1977). Dense projections arise from deep "
         "cells of the subiculum")
    assert len(split_sentences(q)) == 2


def test_normalise_undoes_ligatures_and_line_break_hyphens():
    assert normalise("ﬁring neu-\nrons") == "firing neurons"
    assert strip_citations("a (Li et al., 2012) b") == "a   b"


# ── verdicts ──────────────────────────────────────────────────────────────────

def test_verbatim_quote_with_report_citations_is_verified():
    m = _m("Interneurons in the dLGN make up about 10% of neurons (Arcelli 1997). "
           "They release GABA onto relay cells via dendritic triads.")
    assert m.status == VERIFIED and not m.spliced


def test_sentences_from_distant_passages_are_spliced():
    m = _m("Interneurons in the dLGN make up about 10% of neurons. "
           "Most interneurons express Gad1 and Sox14 in the adult mouse.")
    assert m.status == VERIFIED and m.spliced


def test_sentences_out_of_order_are_spliced():
    m = _m("They release GABA onto relay cells via dendritic triads. "
           "Interneurons in the dLGN make up about 10% of neurons.")
    assert m.spliced


def test_sentences_from_different_papers_are_spliced():
    a = Passage("Interneurons in the dLGN make up about 10% of neurons.", source="1")
    b = Passage("They release GABA onto relay cells via dendritic triads.", offset=0, source="2")
    assert _m("Interneurons in the dLGN make up about 10% of neurons. They release GABA "
              "onto relay cells via dendritic triads.", a, b).spliced


def test_one_word_changed_still_passes_a_paraphrase_does_not():
    assert _m("Most interneurons express Gad1 and Sox14 in the adult rat.").status == VERIFIED
    assert _m("Local GABAergic cells comprise roughly a tenth of dLGN neurons.").status == NOT_FOUND


def test_partial_when_one_sentence_is_invented():
    m = _m("They release GABA onto relay cells via dendritic triads. "
           "AD1 cells express Tnnt1 and Col5a1 in the anterodorsal nucleus.")
    assert m.status == PARTIAL
    assert m.misses == ["AD1 cells express Tnnt1 and Col5a1 in the anterodorsal nucleus"]


def test_merge_keeps_the_best_score_per_sentence():
    q = ("They release GABA onto relay cells via dendritic triads. "
         "Most interneurons express Gad1 and Sox14 in the adult mouse.")
    first = match_quote(q, [Passage("They release GABA onto relay cells via dendritic triads.")])
    second = match_quote(q, [Passage("Most interneurons express Gad1 and Sox14 in the adult mouse.")])
    assert first.status == PARTIAL and second.status == PARTIAL
    assert merge(first, second).status == VERIFIED


def test_no_passages_is_not_found_not_an_error():
    assert match_quote("Anything at all of reasonable length here.", []).status == NOT_FOUND


# ── regressions: review of #337 (4 Dec) ──────────────────────────────────────

@pytest.mark.parametrize("pdf", ["neu- rons", "neu-\nrons", "neu-  rons"])
def test_line_break_hyphenation_after_whitespace_collapse(pdf):
    assert words(f"relay {pdf} fire") == words("relay neurons fire")


def test_hyphenated_compounds_match_across_line_breaks():
    assert words("cell-\ntype markers") == words("cell-type markers")
    assert words("cell- type markers") == words("cell-type markers")


def test_pdf_hyphenation_does_not_cost_the_sentence():
    pdf = Passage("Thalamic relay neu- rons in the dorsal lateral genic- ulate nucleus "
                  "fire bursts of action poten- tials.", source="1")
    assert _m("Thalamic relay neurons in the dorsal lateral geniculate nucleus fire "
              "bursts of action potentials.", pdf).status == VERIFIED


def test_control_characters_are_dropped():
    assert normalise("about \x0010% of\x07 cells") == "about 10% of cells"
    assert all("\x00" not in s for s in split_sentences(
        "Interneurons make up \x0010% of all neurons in the nucleus. They are \x00GABAergic "
        "and local in their projections."))


def test_quote_with_lost_glyphs_verifies():
    src = Passage("Interneurons make up ∼10% of neurons and are Gad1+ in the adult.")
    assert _m("Interneurons make up \x0010% of neurons and are Gad1\x00 in the adult.",
              src).status == VERIFIED


def test_indexed_passages_are_reused(monkeypatch):
    from evidencell import quote_match as qm
    ix = qm.index_passages([Passage(SRC, source="1")])
    calls = []
    real = qm._index
    monkeypatch.setattr(qm, "_index", lambda p: calls.append(p) or real(p))
    for _ in range(3):
        assert match_quote("They release GABA onto relay cells via dendritic triads.",
                           ix).status == VERIFIED
    assert calls == []
    assert ix[0].matcher() is ix[0].matcher()


def test_positions_in_different_frames_are_not_compared():
    q = ("Interneurons in the dLGN make up about 10% of neurons. "
         "They release GABA onto relay cells via dendritic triads.")
    snip = match_quote(q, [Passage("Interneurons in the dLGN make up about 10% of neurons.",
                                   offset=12000, source="1", frame="snippet")])
    full = match_quote(q, [Passage("They release GABA onto relay cells via dendritic triads.",
                                   offset=3000, source="1", frame="fulltext")])
    merged = merge(snip, full)
    assert merged.status == VERIFIED and not merged.spliced


def test_author_year_citations():
    from evidencell.quote_match import author_year_citations
    assert author_year_citations(
        "as shown (Jones and Hendry, 1989; van Groen et al., 2003a) and Phillips "
        "et al. (2019), not in Figure 2019") == [
        ("Jones and Hendry", 1989), ("van Groen et al.", 2003), ("Phillips et al.", 2019)]
