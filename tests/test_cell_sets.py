"""Dataset records and cell-set nodes under kb/datasets/{id}/ (#317).

The fixture is a cut-down Phillips 2019 (GSE133912): retrograde projection
labels (OBSERVATION), clusters made within each projection system (CLUSTER,
a small taxonomy) and library batch (TECHNICAL).
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from evidencell import cell_sets as cs
from evidencell.de_runs import canonical
from evidencell.validate import _target_class_for_kb_path, linkml_validate

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA = REPO_ROOT / "schema" / "celltype_mapping.yaml"
ACC = "GEO:GSE133912"

SOURCE = {"ref": "PMID:31527803", "method": "retrograde labelling",
          "scope": "mouse thalamus", "quote_key": "31527803_aaaa0001"}

DATASET = {
    "id": "GSE133912",
    "record_type": "Dataset",
    "accessions": [ACC],
    "describing_paper": "PMID:31527803",
    "species": "NCBITaxon:10090",
    "labelsets": [
        {"name": "Projection", "kind": "OBSERVATION", "origin": "AUTHOR",
         "meaning": "Cortical area the retrograde tracer was injected into.",
         "sources": [SOURCE]},
        {"name": "cluster", "kind": "CLUSTER", "origin": "AUTHOR",
         "within_labelset": "Projection", "taxonomy_id": "GSE133912"},
        {"name": "date_lib", "kind": "TECHNICAL", "meaning": "Library batch."},
    ],
}


def _visual(**extra):
    return {"id": "phillips2019_visual", "name": "Visual-cortex-projecting thalamic neurons",
            "definition_basis": "SELECTED_CELL_SET",
            "cell_set": {"kind": "LABEL", "dataset_accession": ACC,
                         "labelset": "Projection", "label": "Visual"},
            "identification": {"basis": ["RETROGRADE_LABEL"], "sources": [SOURCE]},
            "label_origin": "AUTHOR", **extra}


def _vis1(**extra):
    return {"id": "phillips2019_visual_vis_1", "name": "Visual-projecting, cluster Vis_1",
            "definition_basis": "SELECTED_CELL_SET",
            "cell_set": {"kind": "FILTER", "dataset_accession": ACC,
                         "where": [{"labelset": "Projection", "label": "Visual"},
                                   {"labelset": "cluster", "label": "Vis_1"}]},
            "identification": {"basis": ["RETROGRADE_LABEL"], "sources": [SOURCE]},
            "within": ["GSE133912:Vis_1"], "label_origin": "AUTHOR", **extra}


@pytest.fixture()
def root(tmp_path: Path) -> Path:
    ds_dir = tmp_path / "kb" / "datasets" / "GSE133912"
    ds_dir.mkdir(parents=True)
    (ds_dir / "dataset.yaml").write_text(yaml.safe_dump(DATASET))
    tax = tmp_path / "kb" / "taxonomy" / "GSE133912"
    tax.mkdir(parents=True)
    terms = [{"id": f"GSE133912:{label}", "name": label,
              "definition_basis": "PRIOR_TRANSCRIPTOMIC"} for label in ("Vis_1", "Vis_2", "Vis_3")]
    (tax / "cluster.yaml").write_text(yaml.safe_dump(
        {"taxonomy_id": "GSE133912", "taxonomy_level": "cluster", "taxonomy_rank": 0,
         "nodes": terms}))
    return tmp_path


def _check(root: Path, *nodes) -> list[str]:
    doc = {"dataset_id": "GSE133912", "nodes": list(nodes)}
    path = root / "kb" / "datasets" / "GSE133912" / "cell_sets.yaml"
    return cs.check_dataset_file(doc, path, root)


# ── Schema and routing ─────────────────────────────────────────────────────

def test_target_class_by_path():
    assert _target_class_for_kb_path(Path("kb/datasets/GSE1/dataset.yaml")) == "Dataset"
    assert _target_class_for_kb_path(Path("kb/datasets/GSE1/cell_sets.yaml")) == "CellSetCollection"
    assert _target_class_for_kb_path(Path("kb/datasets/GSE1/other.yaml")) is None
    assert _target_class_for_kb_path(Path("kb/datasets/foo.yaml")) == "BulkDataset"


def test_fixture_is_schema_valid():
    ok, msg = linkml_validate(yaml.safe_dump(DATASET), SCHEMA,
                              file_path=Path("kb/datasets/GSE133912/dataset.yaml"))
    assert ok, msg
    union = {"id": "phillips2019_visual_or_somatosensory", "name": "Visual or somatosensory",
             "definition_basis": "SELECTED_CELL_SET",
             "cell_set": {"kind": "ANY_OF", "dataset_accession": ACC, "members": [
                 {"kind": "LABEL", "labelset": "Projection", "label": "Visual"},
                 {"kind": "LABEL", "labelset": "Projection", "label": "Somatosensory"}]},
             "identification": {"basis": ["RETROGRADE_LABEL"], "sources": [SOURCE]},
             "grouping_rationale": {"basis": ["FROM_RESULTS"], "runs": ["at_run_x"],
                                    "excluded": [{"cell_set": {"kind": "LABEL",
                                                               "labelset": "Projection",
                                                               "label": "Motor"},
                                                  "reason": "maps elsewhere"}]},
             "runs": [{"run_id": "at_run_x", "kind": "ANNOTATION_TRANSFER",
                       "source_label": "pooled"}]}
    doc = {"dataset_id": "GSE133912", "nodes": [_visual(), _vis1(), union]}
    ok, msg = linkml_validate(yaml.safe_dump(doc), SCHEMA,
                              file_path=Path("kb/datasets/GSE133912/cell_sets.yaml"))
    assert ok, msg


# ── Dataset checks ─────────────────────────────────────────────────────────

def test_dataset_ok():
    assert cs.check_dataset(DATASET, "GSE133912") == []


def test_dataset_problems():
    bad = {**DATASET, "labelsets": [
        {"name": "Projection", "kind": "OBSERVATION"},                       # no sources
        {"name": "cluster", "kind": "CLUSTER", "within_labelset": "date_lib"},
        {"name": "date_lib", "kind": "TECHNICAL", "taxonomy_id": "X"},
    ]}
    errors = cs.check_dataset(bad, "other")
    assert any("directory name" in e for e in errors)
    assert any("needs sources" in e for e in errors)
    assert any("within_labelset 'date_lib'" in e for e in errors)
    assert any("taxonomy_id is for CLUSTER" in e for e in errors)


# ── Kind ───────────────────────────────────────────────────────────────────

def test_set_kind():
    assert cs.set_kind(_visual()["cell_set"], DATASET) == cs.OBSERVATION_SET
    assert cs.set_kind(_vis1()["cell_set"], DATASET) == cs.OBSERVATION_WITHIN_CLUSTER
    grouping = {"kind": "ANY_OF", "dataset_accession": ACC, "members": [
        {"kind": "LABEL", "labelset": "cluster", "label": "Vis_1"},
        {"kind": "LABEL", "labelset": "cluster", "label": "Vis_2"}]}
    assert cs.set_kind(grouping, DATASET) == cs.CLUSTER_GROUPING
    with pytest.raises(cs.CellSetError, match="single cluster"):
        cs.set_kind({"kind": "LABEL", "labelset": "cluster", "label": "Vis_1"}, DATASET)
    with pytest.raises(cs.CellSetError, match="TECHNICAL"):
        cs.set_kind({"kind": "LABEL", "labelset": "date_lib", "label": "x"}, DATASET)
    mixed = {"kind": "ANY_OF", "members": [grouping["members"][0], _visual()["cell_set"]]}
    with pytest.raises(cs.CellSetError, match="mixes"):
        cs.set_kind(mixed, DATASET)


# ── Node checks ────────────────────────────────────────────────────────────

def test_good_nodes_pass(root):
    assert _check(root, _visual(), _vis1()) == []


def test_observation_set_needs_identification(root):
    node = _visual()
    del node["identification"]
    assert any("needs identification" in e for e in _check(root, node))


def test_cluster_grouping_has_no_identification(root):
    node = {"id": "g", "name": "g", "definition_basis": "SELECTED_CELL_SET",
            "cell_set": {"kind": "ANY_OF", "dataset_accession": ACC, "members": [
                {"kind": "LABEL", "labelset": "cluster", "label": "Vis_1"},
                {"kind": "LABEL", "labelset": "cluster", "label": "Vis_2"}]},
            "identification": {"basis": ["RETROGRADE_LABEL"], "sources": [SOURCE]},
            "grouping_rationale": {"basis": ["CURATOR_JUDGEMENT"], "notes": "both LGd-like"}}
    errors = _check(root, node)
    assert any("has no identification" in e for e in errors)


def test_within_must_match_cluster_clauses(root):
    assert any("within must name exactly" in e for e in _check(root, _vis1(within=[])))
    assert any("within must name exactly" in e
               for e in _check(root, _visual(within=["GSE133912:Vis_1"])))


def test_within_term_must_exist(root):
    node = _vis1()
    node["cell_set"]["where"][1]["label"] = "Vis_9"
    node["within"] = ["GSE133912:Vis_9"]
    assert any("not a term of small taxonomy" in e for e in _check(root, node))


def test_single_cluster_is_not_a_node(root):
    node = _visual(cell_set={"kind": "LABEL", "dataset_accession": ACC,
                             "labelset": "cluster", "label": "Vis_1"})
    assert any("small-taxonomy term" in e for e in _check(root, node))


def test_union_needs_rationale_and_its_evidence(root):
    union = _visual(id="u", cell_set={"kind": "ANY_OF", "dataset_accession": ACC, "members": [
        {"kind": "LABEL", "labelset": "Projection", "label": "Visual"},
        {"kind": "LABEL", "labelset": "Projection", "label": "Motor"}]})
    assert any("needs grouping_rationale" in e for e in _check(root, union))
    union["grouping_rationale"] = {"basis": ["FROM_RESULTS", "SOURCE_STATES_EQUIVALENT",
                                             "CURATOR_JUDGEMENT"]}
    errors = _check(root, union)
    assert any("FROM_RESULTS needs the runs" in e for e in errors)
    assert any("SOURCE_STATES_EQUIVALENT needs" in e for e in errors)
    assert any("CURATOR_JUDGEMENT needs notes" in e for e in errors)


def test_whole_dissection_is_not_a_node(root):
    node = _visual(identification={"basis": ["ANATOMICAL_DISSECTION"], "sources": [SOURCE]})
    assert any("whole dissection" in e for e in _check(root, node))
    within = _vis1(identification={"basis": ["ANATOMICAL_DISSECTION"], "sources": [SOURCE]})
    assert _check(root, within) == []


def test_rationale_only_on_unions(root):
    node = _visual(grouping_rationale={"basis": ["CURATOR_JUDGEMENT"], "notes": "x"})
    assert any("for ANY_OF sets only" in e for e in _check(root, node))


def test_foreign_dataset_and_labelset(root):
    node = _visual(cell_set={"kind": "LABEL", "dataset_accession": "GEO:GSE1",
                             "labelset": "Region", "label": "LGd"})
    errors = _check(root, node)
    assert any("not one of the dataset's accessions" in e for e in errors)
    assert any("labelset 'Region'" in e for e in errors)


def test_collection_needs_dataset(tmp_path):
    path = tmp_path / "kb" / "datasets" / "X" / "cell_sets.yaml"
    path.parent.mkdir(parents=True)
    errors = cs.check_dataset_file({"dataset_id": "X", "nodes": []}, path, tmp_path)
    assert errors and "no dataset.yaml" in errors[0]


def test_missing_runs_are_reported(root):
    node = _visual(runs=[{"run_id": "at_none", "kind": "ANNOTATION_TRANSFER"},
                         {"run_id": "de_none", "kind": "DIFFERENTIAL_EXPRESSION"}])
    errors = _check(root, node)
    assert any("AT run 'at_none' has no run" in e for e in errors)
    assert any("DE run 'de_none' has no run" in e for e in errors)


# ── Canonical key ──────────────────────────────────────────────────────────

def test_any_of_key_ignores_member_order_and_inherits_scope():
    a = {"kind": "LABEL", "labelset": "cluster", "label": "Sst-OLM"}
    b = {"kind": "LABEL", "labelset": "cluster", "label": "Htr3a-OLM"}
    one = canonical({"kind": "ANY_OF", "dataset_accession": ACC, "members": [a, b]})
    two = canonical({"kind": "ANY_OF", "dataset_accession": ACC,
                     "members": [{**b, "dataset_accession": ACC}, a]})
    assert one == two
    assert one != canonical({"kind": "ANY_OF", "dataset_accession": "GEO:GSE1", "members": [a, b]})


# ── Classical nodes' at_source_sets ────────────────────────────────────────

def test_curated_at_source_sets_drops_candidates():
    node = {"at_source_sets": [
        {"dataset_accession": ACC, "source_label": "Visual"},
        {"dataset_accession": ACC, "source_label": "Vis_1", "basis": "CANDIDATE"},
        {"dataset_accession": ACC, "source_label": "Vis_2", "basis": "LITERATURE"}]}
    assert [s["source_label"] for s in cs.curated_at_source_sets(node)] == ["Visual", "Vis_2"]


def test_source_node_resolution(root):
    (root / "kb" / "datasets" / "GSE133912" / "cell_sets.yaml").write_text(
        yaml.safe_dump({"dataset_id": "GSE133912", "nodes": [_visual()]}))

    def graph(**entry):
        return {"nodes": [{"id": "dlgn_relay_neuron", "at_source_sets": [
            {"dataset_accession": ACC, **entry}]}]}

    assert cs.check_source_nodes(graph(source_label="Visual",
                                       source_node="phillips2019_visual"), root) == []
    assert cs.check_source_nodes(graph(source_label="Vis_1",
                                       source_node="GSE133912:Vis_1"), root) == []
    assert any("not the entry's dataset and label" in e for e in cs.check_source_nodes(
        graph(source_label="Motor", source_node="phillips2019_visual"), root))
    assert any("not the entry's source_label" in e for e in cs.check_source_nodes(
        graph(source_label="Vis_2", source_node="GSE133912:Vis_1"), root))
    assert any("neither a cell-set node" in e for e in cs.check_source_nodes(
        graph(source_label="x", source_node="nope"), root))


# ── KB index ───────────────────────────────────────────────────────────────

def test_kb_index_holds_cell_sets_apart(root, monkeypatch):
    from evidencell import kb_index, paths

    (root / "kb" / "graphs" / "thalamus").mkdir(parents=True)
    (root / "kb" / "datasets" / "GSE133912" / "cell_sets.yaml").write_text(
        yaml.safe_dump({"dataset_id": "GSE133912", "nodes": [_visual()]}))
    monkeypatch.setattr(paths, "repo_root", lambda: root)
    kb_index.clear_cache()
    try:
        index = kb_index.get_index()
        assert "phillips2019_visual" in index.cell_sets
        assert "phillips2019_visual" not in index.nodes
    finally:
        kb_index.clear_cache()
