"""Tests for the AT run catalogue, consistency check and reverse index
(src/evidencell/at_runs.py, #288), and the resolver built on them."""

import pytest
import yaml

from evidencell import at_metrics, at_runs
from evidencell.at_runs import (
    ATRunError,
    at_landing,
    check_at_consistency,
    label_status,
    scan_runs,
)

DATASET = "GEO:GSE185862"
TAX = "CCN20230722"


def _row(label, target="CS20230722_SUPT_0036", f1=0.9, level="SUPERTYPE"):
    return {"source_label": label, "taxonomy_level": level, "target_accession": target,
            "target_name": "t", "n_cells": 10, "coverage": 0.9, "purity": 0.9, "f1": f1}


def _run(root, run_id, labels, *, dataset=DATASET, taxonomy=TAX, files=None):
    """Write a minimal run. ``files``: {filename: [labels]} overrides labels."""
    d = root / run_id
    d.mkdir(parents=True)
    (d / "manifest.yaml").write_text(yaml.safe_dump({
        "id": run_id, "source_dataset_accession": dataset, "target_taxonomy_id": taxonomy}))
    for name, file_labels in (files or {"at_results.yaml": labels}).items():
        (d / name).write_text(yaml.safe_dump({
            "run_id": run_id, "taxonomy_id": taxonomy,
            "rows": [_row(lab) for lab in file_labels]}))
    return d


def _edge_doc(label, run_ref="at_run_20260508_yao", dataset=DATASET, **extra):
    item = {"evidence_type": "ANNOTATION_TRANSFER", "source_cluster_label": label,
            "source_dataset_accession": dataset, **extra}
    if run_ref:
        item["run_ref"] = run_ref
    return {"edges": [{"id": "e1", "evidence": [item]}]}


def _categories(findings):
    return [(f.severity, f.category) for f in findings]


# ── catalogue ────────────────────────────────────────────────────────────────


def test_scan_raises_on_unreadable_runs_instead_of_skipping(tmp_path):
    _run(tmp_path, "at_run_20260508_yao", ["DG"])
    (tmp_path / "at_run_20260509_nomanifest").mkdir()
    bad = tmp_path / "at_run_20260510_badyaml"
    bad.mkdir()
    (bad / "manifest.yaml").write_text("id: [unclosed")
    with pytest.raises(ATRunError) as exc:
        scan_runs(tmp_path)
    assert "nomanifest: no manifest.yaml" in str(exc.value)
    assert "badyaml: manifest.yaml unreadable" in str(exc.value)


def test_scan_raises_on_run_without_results(tmp_path):
    d = tmp_path / "at_run_20260508_empty"
    d.mkdir()
    (d / "manifest.yaml").write_text(yaml.safe_dump({"id": d.name}))
    with pytest.raises(ATRunError, match="no readable at_results"):
        scan_runs(tmp_path)


def test_default_file_is_never_picked_alphabetically(tmp_path):
    _run(tmp_path, "at_run_20260512_cham", None, files={
        "at_results_chamberland.yaml": ["Sst_Tac1"],
        "at_results_chamberland_by_class.yaml": ["Sst_Tac1"]})
    run = scan_runs(tmp_path)["at_run_20260512_cham"]
    assert run.default_file() is None
    with pytest.raises(ATRunError, match="several result files"):
        run.labels()
    assert run.labels("at_results_chamberland.yaml") == {"Sst_Tac1"}


def test_load_result_set_refuses_to_guess_the_variant(tmp_path):
    _run(tmp_path, "at_run_20260512_cham", None, files={
        "at_results_chamberland.yaml": ["Sst_Tac1"],
        "at_results_chamberland_by_class.yaml": ["Sst_Tac1"]})
    with pytest.raises(ATRunError, match="pass variant"):
        at_metrics.load_result_set("at_run_20260512_cham", runs_root=tmp_path)
    assert at_metrics.variant_for_relpath("at_results_chamberland_by_class.yaml") == \
        "chamberland_by_class"


# ── labels ───────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("label,status", [
    ("DG", "OK"),
    ("DG (Yao 2021 subclass)", "DECORATED"),
    ("Sst-OLM + Htr3a-OLM (combined)", "COMBINED"),
    ("Granule-mature / Granule-immature", "COMBINED"),
    ("L3 IT ENT (Yao 2021 subclass)", "NOT_IN_RUN"),
])
def test_label_status(label, status):
    labels = {"DG", "Sst-OLM", "Htr3a-OLM", "Granule-mature", "Granule-immature",
              "L2/3 IT ENTl"}
    assert label_status(label, labels) == status


# ── consistency check ────────────────────────────────────────────────────────


def test_label_absent_from_cited_run_is_an_error(tmp_path):
    _run(tmp_path, "at_run_20260508_yao", ["DG", "L2/3 IT ENTl"])
    findings = check_at_consistency(_edge_doc("L3 IT ENT (Yao 2021 subclass)"), tmp_path)
    assert _categories(findings) == [("ERROR", "NOT_IN_RUN")]
    assert "L2/3 IT ENTl" in findings[0].message  # closest label offered


def test_decorated_and_combined_labels_warn(tmp_path):
    _run(tmp_path, "at_run_20260508_yao", ["DG", "Sst-OLM", "Htr3a-OLM"])
    assert _categories(check_at_consistency(_edge_doc("DG (Yao 2021 subclass)"),
                                            tmp_path)) == [("WARN", "DECORATED")]
    assert _categories(check_at_consistency(_edge_doc("Sst-OLM + Htr3a-OLM"),
                                            tmp_path)) == [("WARN", "COMBINED")]
    assert check_at_consistency(_edge_doc("DG"), tmp_path) == []


def test_missing_run_wrong_dataset_and_unstated_variant(tmp_path):
    _run(tmp_path, "at_run_20260508_yao", ["DG"])
    _run(tmp_path, "at_run_20260512_cham", None, dataset="GEO:GSE99888", files={
        "at_results_a.yaml": ["Sst_Tac1"], "at_results_b.yaml": ["Sst_Tac1"]})
    assert _categories(check_at_consistency(_edge_doc("DG", run_ref="at_run_x"),
                                            tmp_path)) == [("ERROR", "RUN_MISSING")]
    assert ("ERROR", "DATASET_MISMATCH") in _categories(check_at_consistency(
        _edge_doc("DG", dataset="GEO:GSE1"), tmp_path))
    assert _categories(check_at_consistency(
        _edge_doc("Sst_Tac1", run_ref="at_run_20260512_cham", dataset="GEO:GSE99888"),
        tmp_path)) == [("ERROR", "VARIANT_UNSTATED")]
    assert check_at_consistency(
        _edge_doc("Sst_Tac1", run_ref="at_run_20260512_cham", dataset="GEO:GSE99888",
                  f1_source_relpath="at_results_b.yaml"), tmp_path) == []


def test_items_without_a_stored_run(tmp_path):
    _run(tmp_path, "at_run_20260508_yao", ["DG"])
    # Imported results with no run: traceability warning, not an error.
    assert _categories(check_at_consistency(
        _edge_doc("MLI1", run_ref=None, dataset="SCP:SCP795"), tmp_path)) == \
        [("WARN", "NO_RUN")]
    assert _categories(check_at_consistency(
        _edge_doc("GPi Shell", run_ref=None, dataset=None,
                  source_cell_set_accession="CS20250428_GROUP_0016"), tmp_path)) == \
        [("WARN", "NO_RUN")]
    assert _categories(check_at_consistency(
        _edge_doc("GPi Shell", run_ref=None, dataset=None), tmp_path)) == \
        [("ERROR", "NO_DATASET")]
    # No run_ref but the dataset has runs: the label is checked against them.
    assert _categories(check_at_consistency(
        _edge_doc("L3 IT ENT", run_ref=None), tmp_path)) == [("ERROR", "NOT_IN_RUN")]


def test_source_set_label_must_match_a_run_exactly(tmp_path):
    _run(tmp_path, "at_run_20260508_yao", ["DG"])

    def doc(label, dataset=DATASET):
        return {"nodes": [{"id": "n1", "at_source_sets": [
            {"dataset_accession": dataset, "source_label": label}]}]}

    assert check_at_consistency(doc("DG"), tmp_path) == []
    findings = check_at_consistency(doc("DG (Yao 2021 subclass)"), tmp_path)
    assert _categories(findings) == [("ERROR", "LABEL_NOT_MATCHED")]
    assert "'DG'" in findings[0].message
    # No run of the dataset yet: at-coverage's business, not an inconsistency.
    assert check_at_consistency(doc("X", dataset="GEO:GSE1"), tmp_path) == []


def test_unreadable_store_is_one_error_not_a_crash(tmp_path):
    (tmp_path / "at_run_20260509_nomanifest").mkdir()
    assert _categories(check_at_consistency(_edge_doc("DG"), tmp_path)) == \
        [("ERROR", "RUN_UNREADABLE")]


# ── resolver and at-coverage statuses ────────────────────────────────────────


def test_resolve_source_statuses(tmp_path):
    _run(tmp_path, "at_run_20260508_yao", ["DG", "CA1-ProS"])
    _run(tmp_path, "at_run_20260509_yao_hmba", ["SUB-ProS"], taxonomy="CCN20250428")

    def status(label, dataset=DATASET):
        return at_metrics.resolve_source(dataset, TAX, label, runs_root=tmp_path)

    assert status("DG") == {"status": "RESOLVED", "run_ref": "at_run_20260508_yao",
                            "other_taxonomy_runs": [], "close_labels": []}
    assert status("x", dataset="GEO:GSE1")["status"] == "NO_RUN"
    other = status("SUB-ProS")
    assert other["status"] == "NO_RUN_ON_TAXONOMY"
    assert other["other_taxonomy_runs"] == [
        {"taxonomy_id": "CCN20250428", "run_ref": "at_run_20260509_yao_hmba"}]
    mismatch = status("CA1-ProS (Yao 2021 subclass)")
    assert mismatch["status"] == "LABEL_NOT_MATCHED"
    assert mismatch["close_labels"][0] == "CA1-ProS"


def test_resolver_raises_rather_than_skipping_an_unreadable_run(tmp_path):
    _run(tmp_path, "at_run_20260508_yao", ["DG"])
    (tmp_path / "at_run_20260509_nomanifest").mkdir()
    with pytest.raises(ATRunError):
        at_metrics.resolve_run_for_source(DATASET, TAX, "DG", runs_root=tmp_path)


# ── reverse index ────────────────────────────────────────────────────────────


def test_at_landing_lists_every_run_targeting_an_accession(tmp_path):
    _run(tmp_path, "at_run_20260508_yao", ["DG"])
    d = _run(tmp_path, "at_run_20260509_other", None, dataset="GEO:GSE2",
             files={"at_results.yaml": []})
    (d / "at_results.yaml").write_text(yaml.safe_dump({"rows": [
        _row("Granule", f1=0.95), _row("Mossy", target="CS20230722_SUPT_0001")]}))
    hits = at_landing("CS20230722_SUPT_0036", tmp_path)
    assert [(h["run_ref"], h["source_label"]) for h in hits] == [
        ("at_run_20260509_other", "Granule"), ("at_run_20260508_yao", "DG")]
    assert at_landing("CS20230722_SUPT_9999", tmp_path) == []


def test_scan_cache_sees_new_runs(tmp_path):
    _run(tmp_path, "at_run_20260508_yao", ["DG"])
    assert set(scan_runs(tmp_path)) == {"at_run_20260508_yao"}
    _run(tmp_path, "at_run_20260509_new", ["CA3"])
    assert set(scan_runs(tmp_path)) == {"at_run_20260508_yao", "at_run_20260509_new"}
    at_runs._CACHE.clear()


def test_metrics_must_be_rows_of_the_cited_run(tmp_path):
    _run(tmp_path, "at_run_20260508_yao", ["DG"])  # DG → SUPT_0036 at SUPERTYPE, F1 0.9

    def doc(acc, f1):
        return _edge_doc("DG", metrics_by_level=[{
            "taxonomy_level": "SUPERTYPE", "best_target_accession": acc, "f1_score": f1}])

    assert check_at_consistency(doc("CS20230722_SUPT_0036", 0.902), tmp_path) == []
    wrong_f1 = check_at_consistency(doc("CS20230722_SUPT_0036", 0.8), tmp_path)
    assert _categories(wrong_f1) == [("ERROR", "METRICS_MISMATCH")]
    assert "the run has 0.900" in wrong_f1[0].message
    wrong_target = check_at_consistency(doc("CS20230722_SUPT_0096", 0.8), tmp_path)
    assert "the run's best there is CS20230722_SUPT_0036" in wrong_target[0].message
