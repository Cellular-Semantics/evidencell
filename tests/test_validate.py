"""Unit tests for evidencell.validate structural checks and edit simulation."""


from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import yaml as _yaml

from evidencell import kb_index as _kb_index
from evidencell import paths as _paths
from evidencell.validate import (
    PLACEHOLDER_SNIPPETS,
    _collect_quote_keys,
    _collect_refs,
    check_md_ids,
    check_quote_keys,
    check_ref_pmids,
    check_subtype_parents,
    linkml_validate,
    oak_dbs_available,
    parse_md_annotations,
    simulate_edit,
    structural_checks,
    validate_terms,
    workflow_run_file,
)


# ── Helpers ────────────────────────────────────────────────────────────────────

def _node(id: str, is_terminal: bool = False, cell_set_accession: str | None = None) -> dict:
    n = {"id": id, "name": f"Name for {id}"}
    if is_terminal:
        n["is_terminal"] = True
    if cell_set_accession:
        n["cell_set_accession"] = cell_set_accession
    return n


def _edge(id: str, type_a: str, type_b: str, evidence: list | None = None) -> dict:
    return {
        "id": id,
        "lit_type": type_a,
        "taxonomy_type": type_b,
        "evidence": evidence if evidence is not None else [{"snippet": "Real verbatim text."}],
    }


def _lit_evidence(snippet: str) -> dict:
    return {"corpus_id": "12345", "snippet": snippet}


# ── structural_checks: clean graph ────────────────────────────────────────────

def test_clean_graph_returns_no_errors():
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [_edge("e1", "A", "B")],
    }
    assert structural_checks(doc) == []


def test_empty_nodes_and_edges():
    assert structural_checks({"nodes": [], "edges": []}) == []


def test_no_nodes_or_edges_key():
    assert structural_checks({}) == []


# ── Duplicate node IDs ────────────────────────────────────────────────────────

def test_duplicate_node_id():
    doc = {
        "nodes": [_node("A"), _node("A")],
        "edges": [],
    }
    errors = structural_checks(doc)
    assert len(errors) == 1
    assert "Duplicate node id" in errors[0]
    assert "'A'" in errors[0]


# ── Edge endpoint references ──────────────────────────────────────────────────

def test_edge_lit_type_missing_node():
    doc = {
        "nodes": [_node("B")],
        "edges": [_edge("e1", "NONEXISTENT", "B")],
    }
    errors = structural_checks(doc)
    assert any("lit_type" in e and "NONEXISTENT" in e for e in errors)


def test_edge_taxonomy_type_missing_node():
    doc = {
        "nodes": [_node("A")],
        "edges": [_edge("e1", "A", "NONEXISTENT")],
    }
    errors = structural_checks(doc)
    assert any("taxonomy_type" in e and "NONEXISTENT" in e for e in errors)


def test_edge_both_endpoints_valid():
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [_edge("e1", "A", "B")],
    }
    assert structural_checks(doc) == []


# ── Evidence list ─────────────────────────────────────────────────────────────

def test_edge_missing_evidence_key():
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [{"id": "e1", "lit_type": "A", "taxonomy_type": "B"}],
    }
    errors = structural_checks(doc)
    assert any("evidence" in e for e in errors)


def test_edge_empty_evidence_list():
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [{"id": "e1", "lit_type": "A", "taxonomy_type": "B", "evidence": []}],
    }
    errors = structural_checks(doc)
    assert any("non-empty list" in e for e in errors)


def test_edge_null_evidence():
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [{"id": "e1", "lit_type": "A", "taxonomy_type": "B", "evidence": None}],
    }
    errors = structural_checks(doc)
    assert any("non-empty list" in e for e in errors)


# ── Snippet quality ───────────────────────────────────────────────────────────

def test_empty_snippet_blocked():
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [_edge("e1", "A", "B", evidence=[_lit_evidence("")])],
    }
    errors = structural_checks(doc)
    assert any("empty" in e and "snippet" in e for e in errors)


def test_whitespace_only_snippet_blocked():
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [_edge("e1", "A", "B", evidence=[_lit_evidence("   ")])],
    }
    errors = structural_checks(doc)
    assert any("empty" in e and "snippet" in e for e in errors)


# PLACEHOLDER_SNIPPETS currently blocks: TODO, ADD SNIPPET, PLACEHOLDER, TBD, ..., FIXME
# Strings NOT yet blocked (known gaps — add to PLACEHOLDER_SNIPPETS if they appear in practice):
#   "WIP", "STUB", "XXX", "CITATION_NEEDED", "N/A", "FILL IN"
# Rationale: keep the set tight to avoid false positives; expand on regression.
@pytest.mark.parametrize("placeholder", sorted(PLACEHOLDER_SNIPPETS))
def test_placeholder_snippets_blocked(placeholder: str):
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [_edge("e1", "A", "B", evidence=[_lit_evidence(placeholder)])],
    }
    errors = structural_checks(doc)
    assert any("placeholder" in e.lower() for e in errors)


def test_todo_prefix_blocked():
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [_edge("e1", "A", "B", evidence=[_lit_evidence("TODO: add snippet")])],
    }
    errors = structural_checks(doc)
    assert any("placeholder" in e.lower() for e in errors)


def test_real_snippet_allowed():
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [_edge("e1", "A", "B", evidence=[_lit_evidence(
            "These cells express parvalbumin and are located in layer IV."
        )])],
    }
    assert structural_checks(doc) == []


def test_non_literature_evidence_no_snippet_ok():
    """Evidence items without a snippet field (e.g. ExpressionEvidence) should not error."""
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [_edge("e1", "A", "B", evidence=[
            {"marker_gene": "PVALB", "expression_pattern": "HIGH"}
        ])],
    }
    assert structural_checks(doc) == []


# ── Terminal node accession ───────────────────────────────────────────────────

def test_terminal_node_without_accession_errors():
    doc = {
        "nodes": [_node("A", is_terminal=True)],
        "edges": [],
    }
    errors = structural_checks(doc)
    assert any("cell_set_accession" in e for e in errors)


def test_terminal_node_with_accession_ok():
    doc = {
        "nodes": [_node("A", is_terminal=True, cell_set_accession="CS20221014_001")],
        "edges": [],
    }
    assert structural_checks(doc) == []


def test_non_terminal_node_without_accession_ok():
    doc = {
        "nodes": [_node("A", is_terminal=False)],
        "edges": [],
    }
    assert structural_checks(doc) == []


# ── simulate_edit ─────────────────────────────────────────────────────────────

def test_simulate_write(tmp_path: Path):
    f = tmp_path / "test.yaml"
    result = simulate_edit("Write", {"file_path": str(f), "content": "hello: world"}, f)
    assert result == "hello: world"


def test_simulate_edit_replaces_string(tmp_path: Path):
    f = tmp_path / "test.yaml"
    f.write_text("hello: world")
    result = simulate_edit(
        "Edit",
        {"file_path": str(f), "old_string": "world", "new_string": "earth"},
        f,
    )
    assert result == "hello: earth"


def test_simulate_edit_replace_all(tmp_path: Path):
    f = tmp_path / "test.yaml"
    f.write_text("a: 1\na: 2")
    result = simulate_edit(
        "Edit",
        {"file_path": str(f), "old_string": "a:", "new_string": "b:", "replace_all": True},
        f,
    )
    assert result == "b: 1\nb: 2"


def test_simulate_multiedit(tmp_path: Path):
    f = tmp_path / "test.yaml"
    f.write_text("hello: world\nfoo: bar")
    result = simulate_edit(
        "MultiEdit",
        {
            "file_path": str(f),
            "edits": [
                {"old_string": "world", "new_string": "earth"},
                {"old_string": "bar", "new_string": "baz"},
            ],
        },
        f,
    )
    assert result == "hello: earth\nfoo: baz"


def test_simulate_write_on_nonexistent_file(tmp_path: Path):
    f = tmp_path / "new.yaml"
    result = simulate_edit("Write", {"file_path": str(f), "content": "id: x"}, f)
    assert result == "id: x"


# ── Edge cases: node with no id, non-dict evidence ────────────────────────────

def test_node_without_id_field_ignored():
    """Nodes missing the 'id' key should be silently skipped (no crash, no error)."""
    doc = {
        "nodes": [{"name": "Unnamed node"}],  # no 'id' key
        "edges": [],
    }
    assert structural_checks(doc) == []


def test_non_dict_evidence_item_ignored():
    """A non-dict evidence item (e.g. a bare string) must not crash structural_checks."""
    doc = {
        "nodes": [_node("A"), _node("B")],
        "edges": [_edge("e1", "A", "B", evidence=["bare string evidence"])],
    }
    # Should pass — non-dict items are skipped, and the list is non-empty
    assert structural_checks(doc) == []


# ── linkml_validate ────────────────────────────────────────────────────────────


def test_linkml_validate_skips_when_schema_missing(tmp_path: Path):
    """When schema file does not exist, validation is skipped and passes."""
    missing_schema = tmp_path / "nonexistent_schema.yaml"
    ok, msg = linkml_validate("id: x", missing_schema)
    assert ok is True
    assert "schema not found" in msg.lower() or "skipped" in msg.lower()


def test_linkml_validate_returns_true_on_success(tmp_path: Path):
    schema = tmp_path / "schema.yaml"
    schema.write_text("id: fake")  # exists but won't be called — we mock subprocess
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = "Validation passed"
    mock_result.stderr = ""
    with patch("evidencell.validate.subprocess.run", return_value=mock_result):
        ok, output = linkml_validate("nodes: []", schema)
    assert ok is True
    assert "Validation passed" in output


def test_linkml_validate_returns_false_on_failure(tmp_path: Path):
    schema = tmp_path / "schema.yaml"
    schema.write_text("id: fake")
    mock_result = MagicMock()
    mock_result.returncode = 1
    mock_result.stdout = ""
    mock_result.stderr = "ERROR: missing required field 'id'"
    with patch("evidencell.validate.subprocess.run", return_value=mock_result):
        ok, output = linkml_validate("bad: yaml", schema)
    assert ok is False
    assert "missing required field" in output


def test_linkml_validate_dispatches_target_class_by_path(tmp_path: Path):
    """target_class is selected by file_path location."""
    from evidencell.validate import _target_class_for_kb_path

    assert _target_class_for_kb_path(Path("kb/datasets/foo.yaml")) == "BulkDataset"
    assert _target_class_for_kb_path(Path("kb/correlation_runs/run_x/manifest.yaml")) == "CorrelationRun"
    assert _target_class_for_kb_path(Path("kb/correlation_runs/run_x/other.yaml")) is None
    assert _target_class_for_kb_path(Path("kb/annotation_transfer_runs/at_run/manifest.yaml")) == "AnnotationTransferRun"
    assert _target_class_for_kb_path(Path("kb/annotation_transfer_runs/at_run/other.yaml")) is None
    assert _target_class_for_kb_path(Path("kb/graphs/region/foo.yaml")) == "CellTypeMappingGraph"
    assert _target_class_for_kb_path(Path("kb/taxonomy/CCN20230722/cluster.yaml")) == "TaxonomyNodeList"
    assert _target_class_for_kb_path(Path("kb/taxonomy/CCN20230722/taxonomy_meta.yaml")) is None


def test_linkml_validate_skips_paths_with_no_schema_class(tmp_path: Path):
    """If file_path resolves to None target_class, validation is skipped."""
    schema = tmp_path / "schema.yaml"
    schema.write_text("id: fake")
    ok, msg = linkml_validate("anything: goes", schema, file_path=Path("kb/taxonomy/CCN20230722/taxonomy_meta.yaml"))
    assert ok is True
    assert "skipped" in msg.lower() or "no schema class" in msg.lower()


# ── Provenance check fixtures ─────────────────────────────────────────────────


@pytest.fixture()
def refs_file(tmp_path: Path, write_store) -> Path:
    refs = {
        "201041756": {
            "corpus_id": "201041756",
            "pmid": "31420995",
            "doi": "10.1111/ejn.14606",
            "authors": ["Winterer J"],
            "year": 2019,
            "title": "OLM interneurons",
            "journal": "Eur J Neurosci",
            "quotes": {
                "201041756_aabb1234": {
                    "text": "OLM cells express Sst and Chrna2.",
                    "section": "Results 3.3",
                    "claims": ["sst_positive"],
                },
                "201041756_ccdd5678": {
                    "text": "Npy is consistently expressed.",
                    "section": "Results 3.5",
                    "claims": ["npy_positive"],
                },
            },
        },
        "987654": {
            "corpus_id": "987654",
            "pmid": "12345678",
            "doi": "10.1234/fake.2020.001",
            "quotes": {},
        },
    }
    write_store(tmp_path, refs)
    return tmp_path


# ── _collect_quote_keys ───────────────────────────────────────────────────────


def test_collect_quote_keys_nested():
    doc = {
        "nodes": [
            {"defining_markers": [{"sources": [{"quote_key": "abc_11223344"}]}]}
        ],
        "edges": [{"evidence": [{"quote_key": "def_aabbccdd"}, {"corpus_id": "xyz"}]}],
    }
    keys = _collect_quote_keys(doc)
    assert keys == ["abc_11223344", "def_aabbccdd"]


def test_collect_quote_keys_includes_quote_keys_lists():
    doc = {"types": [{"unplaced": [
        {"finding": "f", "quote_keys": ["1_aabbccdd", 25102132617100715, "2_11223344"]}]}]}
    # Non-strings are left to schema validation, which rejects them.
    assert _collect_quote_keys(doc) == ["1_aabbccdd", "2_11223344"]


@pytest.mark.parametrize("path,expected", [
    ("/r/research/thalamus/run1/ingest_plan.yaml", ("thalamus", "IngestPlan")),
    ("/r/research/thalamus/run1/unplaced/pvt1_gao.yaml", ("thalamus", "UnplacedFindings")),
    ("/r/research/thalamus/run1/cl_mappings.json", None),
    ("/r/research/thalamus/ingest_plan.yaml", None),
    ("/r/research/thalamus/run1/unplaced/notes.md", None),
    ("/r/kb/graphs/thalamus/ingest_plan.yaml", None),
])
def test_workflow_run_file(path, expected):
    assert workflow_run_file(Path(path)) == expected


def test_collect_quote_keys_empty():
    assert _collect_quote_keys({}) == []
    assert _collect_quote_keys({"nodes": []}) == []


# ── check_quote_keys ──────────────────────────────────────────────────────────


def test_check_quote_keys_valid(refs_file: Path):
    doc = {"nodes": [{"sources": [{"quote_key": "201041756_aabb1234"}]}]}
    assert check_quote_keys(doc, refs_file) == []


def test_check_quote_keys_missing(refs_file: Path):
    doc = {"nodes": [{"sources": [{"quote_key": "INVENTED_KEY_deadbeef"}]}]}
    errors = check_quote_keys(doc, refs_file)
    assert len(errors) == 1
    assert "INVENTED_KEY_deadbeef" in errors[0]


def test_check_quote_keys_no_refs_file(tmp_path: Path):
    """Silently skip if references.json is absent (fresh graph)."""
    doc = {"nodes": [{"sources": [{"quote_key": "anything_aaaabbbb"}]}]}
    assert check_quote_keys(doc, tmp_path / "references.json") == []


def test_check_quote_keys_reports_all_missing(refs_file: Path):
    doc = {"x": {"quote_key": "bad_00000001"}, "y": {"quote_key": "bad_00000002"}}
    errors = check_quote_keys(doc, refs_file)
    assert len(errors) == 2


# ── _collect_refs ─────────────────────────────────────────────────────────────


def test_collect_refs_basic():
    doc = {
        "defining_markers": [{"sources": [{"ref": "PMID:31420995"}]}],
        "neuropeptides": [{"sources": [{"ref": "DOI:10.1234/x"}]}],
    }
    refs = _collect_refs(doc)
    assert "PMID:31420995" in refs
    assert "DOI:10.1234/x" in refs


def test_collect_refs_ignores_non_ref_keys():
    doc = {"reference": "not a ref field", "ref": "PMID:99999999"}
    assert _collect_refs(doc) == ["PMID:99999999"]


# ── check_ref_pmids ───────────────────────────────────────────────────────────


def test_check_ref_pmids_valid_pmid(refs_file: Path):
    doc = {"sources": [{"ref": "PMID:31420995"}]}
    assert check_ref_pmids(doc, refs_file) == []


def test_check_ref_pmids_valid_doi(refs_file: Path):
    doc = {"sources": [{"ref": "DOI:10.1111/ejn.14606"}]}
    assert check_ref_pmids(doc, refs_file) == []


def test_check_ref_pmids_hallucinated_pmid(refs_file: Path):
    doc = {"sources": [{"ref": "PMID:00000001"}]}
    errors = check_ref_pmids(doc, refs_file)
    assert len(errors) == 1
    assert "PMID:00000001" in errors[0]


def test_check_ref_pmids_hallucinated_doi(refs_file: Path):
    doc = {"sources": [{"ref": "DOI:10.9999/invented.2099.0001"}]}
    assert len(check_ref_pmids(doc, refs_file)) == 1


def test_check_ref_pmids_non_pmid_ref_ignored(refs_file: Path):
    """corpus_id-style refs (no PMID:/DOI: prefix) are not checked."""
    doc = {"sources": [{"ref": "corpus:abc123"}]}
    assert check_ref_pmids(doc, refs_file) == []


def test_check_ref_pmids_no_refs_file(tmp_path: Path):
    doc = {"sources": [{"ref": "PMID:99999999"}]}
    assert check_ref_pmids(doc, tmp_path / "references.json") == []


# ── parse_md_annotations ───────────────────────────────────────────────────────


_SAMPLE_MD = """\
# OLM Interneurons

Some intro text with an ontology term: CA1 stratum oriens [UBERON:0014548].

> OLM cells express Sst and Chrna2.
> — Winterer et al. 2019, Results §3.3 · [1] <!-- quote_key: 201041756_aabb1234 -->

A bare blockquote without annotation:

> This line has no quote_key.

Cluster mapping: 0769 Sst Gaba_3 [CS20230722_CLUS_0769]

## References

1. [31420995](https://pubmed.ncbi.nlm.nih.gov/31420995/) Winterer et al. 2019
"""


def test_parse_md_quote_key_extracted():
    result = parse_md_annotations(_SAMPLE_MD)
    assert "201041756_aabb1234" in result["quote_keys"]


def test_parse_md_unannotated_blockquote_flagged():
    result = parse_md_annotations(_SAMPLE_MD)
    assert any("no quote_key" in line or "This line" in line
               for line in result["unannotated_blockquotes"])


def test_parse_md_attribution_line_not_flagged():
    """The '> — Author...' attribution line must NOT appear in unannotated_blockquotes."""
    result = parse_md_annotations(_SAMPLE_MD)
    for line in result["unannotated_blockquotes"]:
        assert "Winterer" not in line


def test_parse_md_curie_ids_extracted():
    result = parse_md_annotations(_SAMPLE_MD)
    assert "UBERON:0014548" in result["curie_ids"]


def test_parse_md_accession_extracted():
    result = parse_md_annotations(_SAMPLE_MD)
    assert "CS20230722_CLUS_0769" in result["accessions"]


def test_parse_md_pmid_from_reference_table():
    result = parse_md_annotations(_SAMPLE_MD)
    assert "31420995" in result["pmids"]


def test_parse_md_empty_document():
    result = parse_md_annotations("")
    assert result["quote_keys"] == []
    assert result["unannotated_blockquotes"] == []
    assert result["curie_ids"] == []
    assert result["accessions"] == []
    assert result["pmids"] == []


# ── parse_md_annotations: numbered-ref attribution path ───────────────────────


_NUMBERED_REF_MD = """\
# Test report

## Mapping candidates

> Some authored-prose evidence narrative (e.g. derived from a bulk-correlation analysis).
> — Knoedler et al. 2022 · [3]

> A LITERATURE quote with quote_key (existing path).
> — Winterer et al. 2019 · [1] <!-- quote_key: 201041756_aabb1234 -->

> Bogus-ref blockquote — [99] does not exist in the references table below.
> — Nobody · [99]

## References

| # | Citation | PMID | Used for |
|---|---|---|---|
| [1] | Winterer et al. 2019 | [31420995](https://pubmed.ncbi.nlm.nih.gov/31420995/) | OLM markers |
| [3] | Knoedler et al. 2022 | [35143761](https://pubmed.ncbi.nlm.nih.gov/35143761/) | Bulk correlation evidence |
"""


def test_parse_md_collects_ref_table_labels():
    """References-table rows like `| [3] | ... |` populate ref_table_labels."""
    result = parse_md_annotations(_NUMBERED_REF_MD)
    assert result["ref_table_labels"] == {"1", "3"}


def test_parse_md_blockquote_with_numbered_ref_passes():
    """A blockquote attributed to `[N]` where N is in the references table is
    NOT flagged as unannotated, even without a quote_key."""
    result = parse_md_annotations(_NUMBERED_REF_MD)
    # The Knoedler blockquote should NOT be in unannotated
    for line in result["unannotated_blockquotes"]:
        assert "Knoedler" not in line
        assert "bulk-correlation" not in line


def test_parse_md_blockquote_with_bogus_numbered_ref_fails():
    """A blockquote attributed to a `[N]` not in the references table IS flagged."""
    result = parse_md_annotations(_NUMBERED_REF_MD)
    assert any("Bogus-ref" in line for line in result["unannotated_blockquotes"])


def test_parse_md_quote_key_path_still_works():
    """Existing quote_key-annotated blockquote is still extracted and not flagged."""
    result = parse_md_annotations(_NUMBERED_REF_MD)
    assert "201041756_aabb1234" in result["quote_keys"]
    for line in result["unannotated_blockquotes"]:
        assert "LITERATURE quote" not in line


# ── check_md_ids ───────────────────────────────────────────────────────────────


def test_check_md_unannotated_blockquote_is_error():
    annotations = {
        "quote_keys": [],
        "unannotated_blockquotes": ["> This line has no key."],
        "curie_ids": [],
        "accessions": [],
        "pmids": [],
    }
    errors = check_md_ids(annotations, Path("/nonexistent/references.json"))
    assert len(errors) == 1
    assert "Unannotated blockquote" in errors[0]


def test_check_md_missing_quote_key(refs_file: Path):
    annotations = {
        "quote_keys": ["INVENTED_KEY_deadbeef"],
        "unannotated_blockquotes": [],
        "curie_ids": [],
        "accessions": [],
        "pmids": [],
    }
    errors = check_md_ids(annotations, refs_file)
    assert any("INVENTED_KEY_deadbeef" in e for e in errors)


def test_check_md_valid_quote_key(refs_file: Path):
    annotations = {
        "quote_keys": ["201041756_aabb1234"],
        "unannotated_blockquotes": [],
        "curie_ids": [],
        "accessions": [],
        "pmids": [],
    }
    assert check_md_ids(annotations, refs_file) == []


def test_check_md_hallucinated_pmid(refs_file: Path):
    annotations = {
        "quote_keys": [],
        "unannotated_blockquotes": [],
        "curie_ids": [],
        "accessions": [],
        "pmids": ["00000001"],
    }
    errors = check_md_ids(annotations, refs_file)
    assert any("00000001" in e for e in errors)


def test_check_md_valid_pmid(refs_file: Path):
    annotations = {
        "quote_keys": [],
        "unannotated_blockquotes": [],
        "curie_ids": [],
        "accessions": [],
        "pmids": ["31420995"],
    }
    assert check_md_ids(annotations, refs_file) == []


def test_check_md_unknown_accession():
    annotations = {
        "quote_keys": [],
        "unannotated_blockquotes": [],
        "curie_ids": [],
        "accessions": ["CS99999999_FAKE"],
        "pmids": [],
    }
    kb_nodes = {"CS20230722_CLUS_0769": {}}
    errors = check_md_ids(annotations, Path("/nonexistent/references.json"), kb_nodes=kb_nodes)
    assert any("CS99999999_FAKE" in e for e in errors)


def test_check_md_no_caches_no_errors():
    """When refs file absent and no kb_nodes, all checks skip silently."""
    annotations = {
        "quote_keys": ["some_key_abc12345"],
        "unannotated_blockquotes": [],
        "curie_ids": ["UBERON:0014548"],
        "accessions": ["CS20230722_CLUS_0001"],
        "pmids": ["31420995"],
    }
    errors = check_md_ids(annotations, Path("/nonexistent/references.json"), kb_nodes=None)
    assert errors == []


# ── oak_dbs_available + validate_terms ─────────────────────────────────────────


def _write_oak_config(tmp_path: Path, adapters: dict[str, str]) -> Path:
    """Write a minimal conf/oak_config.yaml under tmp_path/conf/."""
    cfg_dir = tmp_path / "conf"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = cfg_dir / "oak_config.yaml"
    body = "ontology_adapters:\n"
    for k, v in adapters.items():
        body += f"  {k}: \"{v}\"\n" if v else f"  {k}: \"\"\n"
    cfg_path.write_text(body, encoding="utf-8")
    return cfg_path


def test_oak_dbs_available_missing_config_returns_true(tmp_path: Path):
    """Missing oak_config.yaml means nothing to validate → all-present."""
    ok, missing = oak_dbs_available(tmp_path / "no_config.yaml")
    assert ok is True
    assert missing == []


def test_oak_dbs_available_skips_empty_adapters(tmp_path: Path):
    """Adapters with empty-string value are ignored (linkml/schema/xsd/rdf/etc)."""
    cfg = _write_oak_config(
        tmp_path,
        {"linkml": "", "schema": "", "MYAPP": "http://example.org"},
    )
    # No sqlite:obo:* adapters → no DBs required → all-present.
    ok, missing = oak_dbs_available(cfg)
    assert ok is True
    assert missing == []


def test_oak_dbs_available_reports_missing(tmp_path: Path):
    """sqlite:obo:<name> adapters without a corresponding DB file are flagged."""
    cfg = _write_oak_config(
        tmp_path,
        {"CL": "sqlite:obo:cl", "UBERON": "sqlite:obo:uberon"},
    )
    # Point pystow at an empty tmp dir so no DB files exist.
    fake_semsql = tmp_path / "semsql_home"
    fake_semsql.mkdir()
    with patch(
        "evidencell.validate._semsql_db_path",
        side_effect=lambda name: fake_semsql / f"{name}.db",
    ):
        ok, missing = oak_dbs_available(cfg)
    assert ok is False
    assert sorted(missing) == ["cl", "uberon"]


def test_oak_dbs_available_all_present(tmp_path: Path):
    """When DB files exist on disk, returns (True, [])."""
    cfg = _write_oak_config(tmp_path, {"CL": "sqlite:obo:cl"})
    fake_semsql = tmp_path / "semsql_home"
    fake_semsql.mkdir()
    (fake_semsql / "cl.db").write_bytes(b"")  # marker file
    with patch(
        "evidencell.validate._semsql_db_path",
        side_effect=lambda name: fake_semsql / f"{name}.db",
    ):
        ok, missing = oak_dbs_available(cfg)
    assert ok is True
    assert missing == []


def test_oak_dbs_available_file_adapter_missing(tmp_path: Path):
    """simpleobo:<path> adapters whose file is absent are flagged as missing."""
    cfg = _write_oak_config(
        tmp_path,
        {"NCBITaxon": "simpleobo:conf/oak_dbs/taxslim.obo"},
    )
    # No file at conf/oak_dbs/taxslim.obo under tmp_path → missing.
    ok, missing = oak_dbs_available(cfg)
    assert ok is False
    assert missing == ["conf/oak_dbs/taxslim.obo"]


def test_oak_dbs_available_file_adapter_present(tmp_path: Path):
    """simpleobo:<path> adapters resolve relative to project_root and pass when present."""
    slim_path = tmp_path / "conf" / "oak_dbs" / "taxslim.obo"
    slim_path.parent.mkdir(parents=True)
    slim_path.write_bytes(b"")  # marker
    cfg = _write_oak_config(
        tmp_path,
        {"NCBITaxon": "simpleobo:conf/oak_dbs/taxslim.obo"},
    )
    ok, missing = oak_dbs_available(cfg)
    assert ok is True
    assert missing == []


def test_validate_terms_skips_when_config_missing(tmp_path: Path):
    """If conf/oak_config.yaml is missing, term check returns soft-success."""
    # schema_path.parent.parent is the project root; oak_config lives at
    # project_root/conf/oak_config.yaml. Don't create it.
    schema = tmp_path / "schema" / "celltype_mapping.yaml"
    schema.parent.mkdir(parents=True)
    schema.write_text("id: fake")
    ok, msg = validate_terms("id: x", schema)
    assert ok is True
    assert "term check skipped" in msg.lower() or "oak_config not found" in msg.lower()


def test_validate_terms_skips_when_oak_dbs_missing(tmp_path: Path):
    """If oak_config exists but DB files are absent, soft-skip with informative msg."""
    schema = tmp_path / "schema" / "celltype_mapping.yaml"
    schema.parent.mkdir(parents=True)
    schema.write_text("id: fake")
    _write_oak_config(tmp_path, {"CL": "sqlite:obo:cl"})
    fake_semsql = tmp_path / "semsql_home"
    fake_semsql.mkdir()
    with patch(
        "evidencell.validate._semsql_db_path",
        side_effect=lambda name: fake_semsql / f"{name}.db",
    ):
        ok, msg = validate_terms("id: x", schema)
    assert ok is True
    assert "term check skipped" in msg.lower()
    assert "cl" in msg.lower()
    assert "just fetch-oak-dbs" in msg


def test_validate_terms_returns_true_on_success(tmp_path: Path):
    """When subprocess returns 0, validate_terms reports (True, output)."""
    schema = tmp_path / "schema" / "celltype_mapping.yaml"
    schema.parent.mkdir(parents=True)
    schema.write_text("id: fake")
    _write_oak_config(tmp_path, {"CL": "sqlite:obo:cl"})
    # Pretend the OAK DB is present
    fake_semsql = tmp_path / "semsql_home"
    fake_semsql.mkdir()
    (fake_semsql / "cl.db").write_bytes(b"")
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = "All terms resolved"
    mock_result.stderr = ""
    with patch(
        "evidencell.validate._semsql_db_path",
        side_effect=lambda name: fake_semsql / f"{name}.db",
    ), patch("evidencell.validate.subprocess.run", return_value=mock_result):
        ok, output = validate_terms("nodes: []", schema)
    assert ok is True
    assert "All terms resolved" in output


def test_validate_terms_returns_false_on_failure(tmp_path: Path):
    """When subprocess returns non-zero, validate_terms reports (False, output)."""
    schema = tmp_path / "schema" / "celltype_mapping.yaml"
    schema.parent.mkdir(parents=True)
    schema.write_text("id: fake")
    _write_oak_config(tmp_path, {"CL": "sqlite:obo:cl"})
    fake_semsql = tmp_path / "semsql_home"
    fake_semsql.mkdir()
    (fake_semsql / "cl.db").write_bytes(b"")
    mock_result = MagicMock()
    mock_result.returncode = 1
    mock_result.stdout = ""
    mock_result.stderr = "ERROR: unresolved term CL:9999999999"
    with patch(
        "evidencell.validate._semsql_db_path",
        side_effect=lambda name: fake_semsql / f"{name}.db",
    ), patch("evidencell.validate.subprocess.run", return_value=mock_result):
        ok, output = validate_terms("nodes: [{id: x, cl_term: CL:9999999999}]", schema)
    assert ok is False
    assert "CL:9999999999" in output


@pytest.mark.parametrize(
    "kb_rel,expected_class",
    [
        ("kb/graphs/BG/x.yaml", "CellTypeMappingGraph"),
        ("kb/annotation_transfer_runs/at_run_x/manifest.yaml", "AnnotationTransferRun"),
        ("kb/correlation_runs/run_x/manifest.yaml", "CorrelationRun"),
        ("kb/datasets/x.yaml", "BulkDataset"),
        (None, "CellTypeMappingGraph"),
    ],
    ids=["graph", "at_manifest", "correlation_manifest", "dataset", "no_path"],
)
def test_validate_terms_passes_target_class_by_path(
    tmp_path: Path, kb_rel: str | None, expected_class: str
):
    """Regression (#209): the term validator must get the same target class
    as linkml_validate. Without one it defaults to the tree root
    (CellTypeMappingGraph) and crashes on run manifests.
    """
    schema = tmp_path / "schema" / "celltype_mapping.yaml"
    schema.parent.mkdir(parents=True)
    schema.write_text("id: fake")
    _write_oak_config(tmp_path, {"CL": "sqlite:obo:cl"})
    fake_semsql = tmp_path / "semsql_home"
    fake_semsql.mkdir()
    (fake_semsql / "cl.db").write_bytes(b"")
    mock_result = MagicMock(returncode=0, stdout="ok", stderr="")
    file_path = tmp_path / kb_rel if kb_rel else None
    with patch(
        "evidencell.validate._semsql_db_path",
        side_effect=lambda name: fake_semsql / f"{name}.db",
    ), patch("evidencell.validate.subprocess.run", return_value=mock_result) as run:
        ok, _ = validate_terms("id: x", schema, file_path=file_path)
    assert ok is True
    cmd = run.call_args.args[0]
    assert "validate-data" in cmd
    assert cmd[cmd.index("--target-class") + 1] == expected_class


def test_validate_terms_skips_path_with_no_schema_class(tmp_path: Path):
    """A KB path with no schema class (e.g. an AT run's f1_matrix sidecar)
    is skipped, as in linkml_validate — no subprocess call."""
    schema = tmp_path / "schema" / "celltype_mapping.yaml"
    schema.parent.mkdir(parents=True)
    schema.write_text("id: fake")
    file_path = tmp_path / "kb" / "annotation_transfer_runs" / "r" / "at_results.yaml"
    with patch("evidencell.validate.subprocess.run") as run:
        ok, msg = validate_terms("id: x", schema, file_path=file_path)
    assert ok is True
    assert "term check skipped" in msg
    run.assert_not_called()


# ── check_subtype_parents (#183) ──────────────────────────────────────────────

_LIT_PARENT = {"id": "parent_type", "definition_basis": "CLASSICAL_MULTIMODAL"}


def _subtype_doc(parent: str, extra_nodes: list | None = None) -> dict:
    child = {
        "id": "child_type",
        "definition_basis": "CLASSICAL_ANATOMICAL",
        "subtype_of": [{"parent": parent, "kind": "DEFINITIONAL", "confidence": "LOW"}],
    }
    return {"nodes": [child, *(extra_nodes or [])], "edges": []}


@pytest.fixture
def subtype_kb(tmp_path, monkeypatch):
    """An isolated kb/graphs tree holding one canonical parent in another file."""
    (tmp_path / "schema").mkdir()
    monkeypatch.setattr(_paths, "repo_root", lambda: tmp_path)
    _kb_index.clear_cache()
    kb = tmp_path / "kb" / "graphs" / "thalamus"
    kb.mkdir(parents=True)
    (kb / "parent_type.yaml").write_text(
        _yaml.safe_dump({"nodes": [_LIT_PARENT], "edges": []}), encoding="utf-8"
    )
    yield kb
    _kb_index.clear_cache()


def test_subtype_parent_in_another_file_resolves(subtype_kb):
    assert check_subtype_parents(_subtype_doc("parent_type"), subtype_kb / "child_type.yaml") == []


def test_subtype_parent_in_same_document_resolves(subtype_kb):
    doc = _subtype_doc("local_parent", [{"id": "local_parent", "definition_basis": "CLASSICAL_ANATOMICAL"}])
    assert check_subtype_parents(doc, subtype_kb / "child_type.yaml") == []


def test_subtype_parent_missing_is_rejected(subtype_kb):
    errors = check_subtype_parents(_subtype_doc("no_such_type"), subtype_kb / "child_type.yaml")
    assert len(errors) == 1 and "no_such_type" in errors[0]


def test_subtype_parent_stub_does_not_count(subtype_kb):
    """A lit stub of the parent in the child's file is not the parent's record."""
    stub = {"id": "elsewhere", "definition_basis": "CLASSICAL_ANATOMICAL", "reference_stub": True}
    errors = check_subtype_parents(_subtype_doc("elsewhere", [stub]), subtype_kb / "child_type.yaml")
    assert len(errors) == 1 and "not a canonical node" in errors[0]


def test_subtype_parent_atlas_node_is_rejected(subtype_kb):
    atlas = {"id": "CS_1", "definition_basis": "ATLAS_TRANSCRIPTOMIC"}
    errors = check_subtype_parents(_subtype_doc("CS_1", [atlas]), subtype_kb / "child_type.yaml")
    assert len(errors) == 1 and "atlas node" in errors[0]


def test_subtype_parent_self_is_rejected(subtype_kb):
    errors = check_subtype_parents(_subtype_doc("child_type"), subtype_kb / "child_type.yaml")
    assert len(errors) == 1 and "itself" in errors[0]


def test_subtype_parent_only_in_file_being_replaced_is_rejected(subtype_kb):
    """The on-disk copy of the file being written does not vouch for a parent the new doc drops."""
    errors = check_subtype_parents(_subtype_doc("parent_type"), subtype_kb / "parent_type.yaml")
    assert len(errors) == 1


def test_no_subtype_of_skips_index(monkeypatch):
    def boom():
        raise AssertionError("index should not be built")
    monkeypatch.setattr(_kb_index, "get_index", boom)
    assert check_subtype_parents({"nodes": [_LIT_PARENT]}) == []
