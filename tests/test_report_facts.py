"""
Unit tests for src/evidencell/report_facts.py and the #310 facts blocks in
render.extract_node_facts.

Run with: just test-fast (no OAK DB, no network)
"""

import copy
from pathlib import Path

import pytest

from evidencell import at_metrics, de_runs
from evidencell.render import build_reference_index, extract_node_facts
from evidencell.report_facts import (
    available_data,
    de_matrix,
    evidence_matrix,
    marker_reliability,
    node_property_sources,
)

from tests.test_render import MINIMAL_GRAPH, MINIMAL_REFS


def _node(**extra) -> dict:
    node = copy.deepcopy(MINIMAL_GRAPH["nodes"][0])
    node.update(extra)
    return node


def _graph_with(node: dict) -> dict:
    graph = copy.deepcopy(MINIMAL_GRAPH)
    graph["nodes"][0] = node
    return graph


MORPH = {
    "description": "Horizontal dendrites in stratum oriens.",
    "sources": [{"ref": "PMID:99999999", "method": "biocytin fill", "quote_key": "222222_def67890"}],
}
EPHYS = {
    "description": "Sag and rebound firing.",
    "sources": [{"ref": "PMID:12345678", "method": "patch clamp"}],
}


# ── node_property_sources ─────────────────────────────────────────────────────


def test_node_property_sources_covers_every_property():
    node = _node(
        morphology=MORPH,
        electrophysiology=EPHYS,
        negative_markers=[{"name_in_source": "PV", "sources": [{"ref": "PMID:1"}]}],
        subtype_of=[{"parent": "sst_cell", "sources": [{"ref": "PMID:2"}]}],
        at_source_sets=[{"dataset_accession": "GEO:X", "source_label": "OLM",
                         "sources": [{"ref": "PMID:3"}]}],
    )
    used = [u for u, _ in node_property_sources(node)]
    for want in ("soma location", "neurotransmitter type", "Sst defining marker",
                 "PV negative marker", "morphology", "electrophysiology",
                 "subtype of sst_cell", "annotation-transfer source set"):
        assert want in used, want


def test_reference_index_labels_morphology_and_ephys_sources():
    # Before #310 the index scanned only location, NT, defining markers and
    # neuropeptides, so a morphology-only paper got no [n] label.
    graph = _graph_with(_node(morphology={"description": "x",
                                          "sources": [{"ref": "PMID:77777777"}]}))
    index = build_reference_index(graph, MINIMAL_REFS, "test_classical")
    assert "pmid:77777777" in index
    assert index["pmid:77777777"].used_for == "morphology"


# ── marker reliability ────────────────────────────────────────────────────────


def test_marker_reliability_counts_literature_and_de_apart():
    marker = {"name_in_source": "Htr2a", "sources": [
        {"ref": "PMID:1", "marker_type": "TRANSCRIPT"},
        {"ref": "PMID:2", "marker_type": "NOT_STATED"},
        {"ref": "PMID:3", "marker_type": "PROTEIN", "support": "REFUTE"},
        {"ref": "DOI:x", "evidence_type": "DIFFERENTIAL_EXPRESSION", "de_ranking": "SCORE"},
    ]}
    rel = marker_reliability(marker)
    assert rel["literature_sources"] == 3
    assert rel["de_sources"] == 1
    assert rel["detection"] == "PROTEIN+TRANSCRIPT"
    assert rel["refuting_sources"] == 1
    assert rel["by_marker_type"] == {"NOT_STATED": 1, "PROTEIN": 1, "TRANSCRIPT": 1}


def test_marker_reliability_not_stated_only():
    rel = marker_reliability({"sources": [{"ref": "PMID:1", "marker_type": "NOT_STATED"}]})
    assert rel["detection"] == "NOT_STATED"
    assert marker_reliability({"sources": []})["detection"] == "NONE"


# ── evidence matrix ───────────────────────────────────────────────────────────


EDGE = {
    "id": "e1",
    "evidence": [
        {"evidence_type": "ANNOTATION_TRANSFER", "supports": "SUPPORT", "run_ref": "at_run_x",
         "source_cluster_label": "OLM", "metrics_by_level": [
             {"taxonomy_level": "CLUSTER", "best_target_accession": "CS_CLUS_1", "f1_score": 0.9},
             {"taxonomy_level": "SUPERTYPE", "best_target_accession": "CS_SUPT_9", "f1_score": 0.7},
         ]},
        {"evidence_type": "LITERATURE", "supports": "SUPPORT"},
        {"evidence_type": "ATLAS_METADATA", "supports": "PARTIAL"},
    ],
    "property_comparisons": [
        {"property": "location", "alignment": "CONSISTENT"},
        {"property": "marker_Sst", "alignment": "CONSISTENT"},
        {"property": "negative_marker_Pvalb", "alignment": "DISCORDANT"},
        {"property": "nt_type", "alignment": "CONSISTENT"},
    ],
    "discovery_score": {"region_fraction": 0.8, "region_fraction_100um": 0.95,
                        "region_evidence": "SELF", "at_signal": {"f1": 0.9}},
}


def test_evidence_matrix_reads_each_line():
    m = evidence_matrix(EDGE, "CS_CLUS_1", [])
    assert m["soma"] == {"available": True, "region_fraction": 0.8, "region_fraction_100um": 0.95,
                         "region_evidence": "SELF", "alignment": "CONSISTENT"}
    assert m["markers"]["alignments"] == {"marker_Sst": "CONSISTENT",
                                          "negative_marker_Pvalb": "DISCORDANT"}
    assert m["markers"]["counts"] == {"CONSISTENT": 1, "DISCORDANT": 1}
    assert m["annotation_transfer"]["items"][0]["best_target_here_at"] == ["CLUSTER"]
    assert m["differential_expression"]["available"] is False
    assert m["literature"]["by_support"] == {"SUPPORT": 1}
    assert m["other_evidence"] == {"ATLAS_METADATA:PARTIAL": 1}


def test_evidence_matrix_empty_edge_marks_lines_unavailable():
    m = evidence_matrix({"id": "e"}, "CS_X", [])
    assert not any(m[k]["available"] for k in
                   ("soma", "markers", "annotation_transfer", "differential_expression", "literature"))


# ── DE matrix ─────────────────────────────────────────────────────────────────


DE_MANIFEST = {
    "id": "de_run_test",
    "kind": "DIFFERENTIAL_EXPRESSION",
    "scope": {"dataset_accession": "https://cap/ds/1", "dataset_name": "Test partition"},
    "cell_sets": [
        {"id": "a", "kind": "LABEL", "labelset": "supertype", "label": "A", "accession": "CS_A"},
        {"id": "b", "kind": "LABEL", "labelset": "supertype", "label": "B", "accession": "CS_B"},
        {"id": "rest", "kind": "REST"},
    ],
    "comparisons": [
        {"id": "a_vs_b", "foreground": "a", "background": "b"},
        {"id": "a_vs_rest", "foreground": "a", "background": "rest"},
        {"id": "b_vs_a", "foreground": "b", "background": "a"},
    ],
    "parameters": {"rankings_fetched": ["SCORE", "LOG_FOLD_CHANGE"], "limit_per_ranking": 200},
}
DE_RESULTS = {"comparisons": [
    {"comparison": "a_vs_b", "method": "on-demand", "fellback": False, "genes": [
        {"ncbi_gene_id": "NCBIGene:20604", "rank_score": 3, "rank_log_fold_change": None,
         "log_fold_change": 2.1, "score": 30.0, "p_value": 0.0}]},
    {"comparison": "a_vs_rest", "method": "on-demand", "fellback": True, "genes": []},
    {"comparison": "b_vs_a", "method": "on-demand", "fellback": False, "genes": []},
]}


@pytest.fixture
def one_de_run(monkeypatch):
    monkeypatch.setattr(de_runs, "run_dirs", lambda runs_root=None: [Path("run")])
    monkeypatch.setattr(de_runs, "checked_run", lambda run_dir: (DE_MANIFEST, DE_RESULTS))


def test_de_matrix_keeps_candidate_foregrounds_and_reads_marker_rows(one_de_run):
    node = _node(defining_markers=[
        {"name_in_source": "Sst", "symbol": "Sst", "ncbi_gene_id": "NCBIGene:20604"},
        {"name_in_source": "Npy", "symbol": "Npy", "ncbi_gene_id": "NCBIGene:109648"},
        {"name_in_source": "X"},
    ])
    rows = de_matrix(node, ["CS_A"])
    assert [r["comparison_id"] for r in rows] == ["a_vs_b", "a_vs_rest"]
    a_vs_b = rows[0]
    assert a_vs_b["background"] == {"kind": "LABEL", "label": "B", "accession": "CS_B"}
    by_marker = {(m["marker"], m["role"]): m for m in a_vs_b["markers"]}
    sst = by_marker[("Sst", "defining marker")]
    assert sst["status"] == "RANKED" and sst["rank_score"] == 3
    assert sst["rank_log_fold_change"] is None
    assert by_marker[("Npy", "defining marker")]["status"] == "NOT_IN_ROWS"
    assert by_marker[("X", "defining marker")]["status"] == "NO_GENE_ID"
    # The fixture's neuropeptide Sst has no gene id: reported, not matched by name.
    assert by_marker[("Sst", "neuropeptide")]["status"] == "NO_GENE_ID"
    assert rows[1]["fellback"] is True


def test_extract_node_facts_carries_new_blocks(one_de_run, monkeypatch):
    # The atlas stub now has an accession, so _node_b_info looks it up.
    monkeypatch.setenv("EVIDENCELL_ALLOW_MISSING_TAXONOMY_DB", "1")
    node = _node(morphology=MORPH, electrophysiology=EPHYS)
    graph = _graph_with(node)
    graph["nodes"][1]["cell_set_accession"] = "CS_A"
    facts = extract_node_facts(graph, MINIMAL_REFS, "test_classical", Path("test.yaml"))
    cn = facts["classical_nodes"][0]
    assert cn["morphology"]["description"] == MORPH["description"]
    assert cn["morphology"]["sources"][0]["ref_label"].startswith("[")
    assert cn["electrophysiology"]["sources"][0]["method"] == "patch clamp"
    assert "morphology_notes" not in cn and "electrophysiology_class" not in cn
    assert cn["defining_markers"][0]["reliability"]["literature_sources"] == 1
    assert {"de_matrix", "available_data"} <= facts.keys()
    for e in facts["edges"]:
        assert "evidence_matrix" in e
    # Quotes say whether they are verified.
    assert facts["quotes"]["222222_def67890"]["status"] == "verified"


# ── available data ────────────────────────────────────────────────────────────


def test_available_data_lists_gaps_and_at_status(monkeypatch):
    calls = []

    def fake_resolve(ds, tid, label, runs_root=None):
        calls.append((ds, tid, label))
        return {"status": "NO_RUN", "run_ref": None}

    monkeypatch.setattr(at_metrics, "resolve_source", fake_resolve)
    node = _node(
        defining_markers=[{"name_in_source": "Sst", "sources": [
            {"ref": "PMID:12345678", "marker_type": "NOT_STATED"}]}],
        at_source_sets=[{"dataset_accession": "GEO:X", "source_label": "OLM",
                         "correspondence": "EXACT", "sources": [{"ref": "PMID:12345678"}]}],
    )
    out = available_data(node, lambda r: "[1]", ["CCN20230722"], [], [])
    assert calls == [("GEO:X", "CCN20230722", "OLM")]
    assert out["annotation_transfer"][0]["runs"]["CCN20230722"]["status"] == "NO_RUN"
    assert out["marker_sources"]["no_assay_stated"] == ["Sst"]
    # The fixture's PV (negative) and Sst (neuropeptide) have no sources at all.
    assert out["marker_sources"]["no_source"] == ["PV", "Sst"]
    gaps = " | ".join(out["gaps"])
    assert "GEO:X / OLM: NO_RUN on CCN20230722" in gaps
    assert "no stored DE run" in gaps
    assert "no morphology recorded" in gaps
    assert "no electrophysiology recorded" in gaps
    assert "Sst" in gaps
    assert out["literature"]["soma location"] == ["[1]"]


def test_available_data_without_at_sources_says_so():
    out = available_data(_node(morphology=MORPH), lambda r: "[1]", [], [], [])
    assert out["annotation_transfer"] == []
    assert any("no annotation-transfer source set" in g for g in out["gaps"])
    assert out["modalities"]["morphology"] == {"present": True, "refs": ["[1]"]}
