"""Tests for the differential expression run store (src/evidencell/de_runs.py)
and the [name](ID) link check on MarkerSource.comparator."""

import json
import sqlite3
from pathlib import Path
from types import MappingProxyType

import pytest
import yaml

from evidencell import de_runs
from evidencell.de_runs import DERunError, import_cap_degs, lookup

FIXTURE = Path(__file__).parent / "fixtures" / "de_runs" / "cap_degs_cb_314_vs_315_score.json"
DATASET = "https://celltype.info/project/803/dataset/2364"
TOOL = "cap-client 0.4.0 (cap degs)"


def _import(runs_root, run_id="de_run_20261201_wmb_cb_test_score", raw=FIXTURE, **kw):
    return import_cap_degs(raw, run_id=run_id, dataset_accession=DATASET, tool=TOOL,
                           runs_root=runs_root, **kw)


# ── import ───────────────────────────────────────────────────────────────────


def test_import_writes_manifest_results_and_raw(tmp_path):
    run_dir = _import(tmp_path)
    manifest = yaml.safe_load((run_dir / "manifest.yaml").read_text())
    results = yaml.safe_load((run_dir / "de_results.yaml").read_text())
    assert manifest["record_type"] == "DifferentialExpressionRun"
    assert manifest["labelset"] == "subclass"
    assert manifest["sort_by"] == "SCORE"
    assert (run_dir / "raw" / "cap_degs.json").read_bytes() == FIXTURE.read_bytes()
    rows = results["rows"]
    assert [r["rank"] for r in rows] == list(range(1, len(rows) + 1))
    gabra6 = next(r for r in rows if r["gene"]["name_in_source"] == "Gabra6")
    assert gabra6["rank"] == 7
    assert gabra6["comparator_label"] == "315 DCO UBC Glut"
    assert gabra6["computation"] == "ON_DEMAND"
    # No taxonomy given: no accessions, no gene ids invented.
    assert "source_accession" not in gabra6
    assert set(gabra6["gene"]) == {"name_in_source"}


def test_import_never_overwrites_a_run(tmp_path):
    run_dir = _import(tmp_path)
    before = (run_dir / "de_results.yaml").read_text()
    with pytest.raises(DERunError, match="immutable"):
        _import(tmp_path)
    assert (run_dir / "de_results.yaml").read_text() == before


def test_import_rejects_non_cap_output(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"rows": []}))
    with pytest.raises(DERunError, match="not `cap degs` JSON"):
        _import(tmp_path / "runs", raw=bad)
    assert not (tmp_path / "runs").exists()


def test_import_rejects_unknown_cap_method(tmp_path):
    raw = json.loads(FIXTURE.read_text())
    raw["rows"][0]["method"] = "mystery"
    path = tmp_path / "raw.json"
    path.write_text(json.dumps(raw))
    with pytest.raises(DERunError, match="unknown CAP method"):
        _import(tmp_path / "runs", raw=path)
    assert not (tmp_path / "runs").exists()


def _fake_taxonomy(tmp_path, monkeypatch, labels):
    db = tmp_path / "tax.db"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE nodes (node_id TEXT, label TEXT)")
    con.executemany("INSERT INTO nodes VALUES (?, ?)", labels.items())
    con.commit()
    con.close()

    import evidencell.taxonomy_db as tdb

    class FakeDB:
        def __init__(self, path):
            self.path = path

        def _connect(self):
            return sqlite3.connect(self.path)

    monkeypatch.setattr(tdb, "require_taxonomy_db", lambda tid: db)
    monkeypatch.setattr(tdb, "TaxonomyDB", FakeDB)
    monkeypatch.setattr(
        de_runs, "_resolve_genes",
        lambda con, names, tid: {"Gabra6": {"ncbi_gene_id": "NCBIGene:14399", "symbol": "Gabra6"}},
    )


def test_import_resolves_labels_and_genes_with_taxonomy(tmp_path, monkeypatch):
    _fake_taxonomy(tmp_path, monkeypatch, {
        "CS20230722_SUBC_314": "314 CB Granule Glut",
        "CS20230722_SUBC_315": "315 DCO UBC Glut",
    })
    run_dir = _import(tmp_path / "runs", taxonomy_id="CCN20230722")
    rows = yaml.safe_load((run_dir / "de_results.yaml").read_text())["rows"]
    assert {r["source_accession"] for r in rows} == {"CS20230722_SUBC_314"}
    assert {r["comparator_accession"] for r in rows} == {"CS20230722_SUBC_315"}
    gabra6 = next(r for r in rows if r["gene"]["name_in_source"] == "Gabra6")
    assert gabra6["gene"] == {"name_in_source": "Gabra6", "ncbi_gene_id": "NCBIGene:14399",
                              "symbol": "Gabra6"}


def test_import_fails_loudly_on_unknown_label(tmp_path, monkeypatch):
    _fake_taxonomy(tmp_path, monkeypatch, {"CS20230722_SUBC_314": "314 CB Granule Glut"})
    with pytest.raises(DERunError, match="315 DCO UBC Glut"):
        _import(tmp_path / "runs", taxonomy_id="CCN20230722")
    assert not (tmp_path / "runs").exists()


# ── lookup ───────────────────────────────────────────────────────────────────


def test_lookup_by_label_and_comparator(tmp_path):
    _import(tmp_path)
    hit = lookup(source_label="314 CB Granule Glut", comparator="315 DCO UBC Glut",
                 runs_root=tmp_path)
    assert hit.status == "OK"
    assert hit.run_id == "de_run_20261201_wmb_cb_test_score"
    assert hit.rows[6]["gene"]["name_in_source"] == "Gabra6"


def test_lookup_reports_no_run(tmp_path):
    _import(tmp_path)
    miss = lookup(source_label="314 CB Granule Glut", runs_root=tmp_path)  # vs all other cells
    assert miss.status == "NO_RUN"
    assert miss.rows == []


def test_lookup_refuses_to_choose_between_rankings(tmp_path):
    _import(tmp_path)
    raw = json.loads(FIXTURE.read_text())
    raw["sort_by"] = "log_fold_change"
    path = tmp_path / "raw_lfc.json"
    path.write_text(json.dumps(raw))
    _import(tmp_path, run_id="de_run_20261201_wmb_cb_test_logfc", raw=path)
    with pytest.raises(DERunError, match="pass sort_by"):
        lookup(source_label="314 CB Granule Glut", comparator="315 DCO UBC Glut",
               runs_root=tmp_path)
    hit = lookup(source_label="314 CB Granule Glut", comparator="315 DCO UBC Glut",
                 sort_by="LOG_FOLD_CHANGE", runs_root=tmp_path)
    assert hit.run_id == "de_run_20261201_wmb_cb_test_logfc"


def test_lookup_raises_on_unreadable_run(tmp_path):
    _import(tmp_path)
    (tmp_path / "de_run_20261201_broken").mkdir()
    with pytest.raises(DERunError, match="lacks manifest.yaml"):
        lookup(source_label="314 CB Granule Glut", comparator="315 DCO UBC Glut",
               runs_root=tmp_path)


# ── [name](ID) links ─────────────────────────────────────────────────────────


def _links(text, oak_config=Path("/nonexistent/conf/oak_config.yaml")):
    from evidencell.validate import check_identifier_links

    doc = {"nodes": [{"defining_markers": [{"sources": [{"comparator": text}]}]}]}
    return check_identifier_links(doc, oak_config)


def test_links_accept_urls_and_plain_text():
    assert _links(f"all other cells in [the cerebellar partition]({DATASET})") == ([], [])
    assert _links("other cerebellar cortical neurons") == ([], [])


def test_links_reject_malformed_and_unknown_ids():
    errors, _ = _links("other cells of [314 CB Granule Glut](CS20230722_SUBC_314]")
    assert "malformed" in errors[0]
    errors, _ = _links("vs [thing](NOTANID)")
    assert "not a URL, an atlas accession or an ontology CURIE" in errors[0]


def test_links_check_atlas_names(monkeypatch):
    import evidencell.node_lookup as nl

    def fake_get_node(key):
        if key != "CS20230722_SUBC_315":
            raise nl.NodeNotFoundError(f"'{key}' unknown")
        return nl.NodeView("atlas", key, MappingProxyType({"label": "315 DCO UBC Glut"}),
                           None, "CCN20230722", ())

    monkeypatch.setattr(nl, "get_node", fake_get_node)
    assert _links("other cells of [315 DCO UBC Glut](CS20230722_SUBC_315)") == ([], [])
    errors, _ = _links("other cells of [314 CB Granule Glut](CS20230722_SUBC_315)")
    assert "does not match the node's label" in errors[0]
    errors, _ = _links("other cells of [x](CS20230722_SUBC_99999)")
    assert "unknown" in errors[0]


def test_links_report_unavailable_taxonomy_as_unchecked(monkeypatch):
    import evidencell.node_lookup as nl
    from evidencell.taxonomy_db import TaxonomyDBUnavailable

    def no_db(key):
        raise TaxonomyDBUnavailable("no DB")

    monkeypatch.setattr(nl, "get_node", no_db)
    errors, unchecked = _links("other cells of [315 DCO UBC Glut](CS20230722_SUBC_315)")
    assert errors == []
    assert "taxonomy not available" in unchecked[0]


def test_links_without_oak_config_are_unchecked_not_wrong():
    errors, unchecked = _links("other [interneurons](CL:0000099)")
    assert errors == []
    assert "not found" in unchecked[0]


def test_links_reject_prefix_that_is_not_an_ontology(tmp_path):
    conf = tmp_path / "conf" / "oak_config.yaml"
    conf.parent.mkdir()
    conf.write_text("ontology_adapters:\n  CL: ''\n")
    errors, _ = _links("from [a paper](PMID:12345678)", oak_config=conf)
    assert "not an ontology" in errors[0]
    # CL declared but deliberately not validated: unchecked, not an error.
    errors, unchecked = _links("other [interneurons](CL:0000099)", oak_config=conf)
    assert errors == [] and unchecked
