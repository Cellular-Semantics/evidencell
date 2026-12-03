"""Tests for the cell-set comparison run store (src/evidencell/de_runs.py, #302)
and the [name](ID) link check on MarkerSource.comparator."""

import json
import sqlite3
import urllib.error
from pathlib import Path
from types import MappingProxyType, SimpleNamespace

import pytest
import yaml

from evidencell import de_runs
from evidencell.de_runs import (
    DERunError,
    canonical,
    check_de_sources,
    check_run,
    import_cap_degs,
    lookup,
    resolve_marker_source,
)

FIXTURE = Path(__file__).parent / "fixtures" / "de_runs" / "cap_degs_cb_314_vs_315_score.json"
DATASET = "https://celltype.info/project/803/dataset/2364"
TOOL = "cap-client 0.4.0 (cap degs)"
GRANULE, UBC = "314 CB Granule Glut", "315 DCO UBC Glut"
A, B, C = "A cells", "B cells", "C cells"


def _cap(path, rows, *, sort_by="score", compared_to=None, fellback=(), missing=(), limit=50,
         labelset="subclass"):
    """Write a `cap degs`-shaped JSON file."""
    raw = {"dataset_id": "1", "labelset": labelset, "compared_to": compared_to or "all other cells",
           "sort_by": sort_by, "max_pvalue": 0.01, "limit": limit, "seed": 42,
           "fellback": [{"cell_type": f, "n_cells": 10} for f in fellback],
           "missing": list(missing), "rows": rows}
    path.write_text(json.dumps(raw))
    return path


def _row(cell_type, gene, lfc, score, *, vs=None, method="on-demand", n=10):
    r = {"cell_type": cell_type, "n_cells": n, "gene": gene, "logFC": lfc, "score": score,
         "pValue": 0.0, "method": method}
    if vs:
        r["compared_to"] = vs
    return r


def _pair(tmp, fg, bg, genes, *, prefix=None, method="on-demand"):
    """Score and logFC fetches of one comparison. genes: [(name, lfc, score)]."""
    prefix = prefix or f"{fg[0]}_vs_{(bg or 'rest')[0]}"
    rows = [_row(fg, g, lfc, s, vs=bg, method=method) for g, lfc, s in genes]
    return [_cap(tmp / f"{prefix}_score.json", rows, sort_by="score", compared_to=bg),
            _cap(tmp / f"{prefix}_logfc.json", rows, sort_by="log_fold_change", compared_to=bg)]


def _fixture_pair(tmp):
    """The real cap degs fixture, plus the same rows as a logFC fetch."""
    raw = json.loads(FIXTURE.read_text())
    raw["sort_by"] = "log_fold_change"
    logfc = tmp / "vs_315_logfc.json"
    logfc.write_text(json.dumps(raw))
    score = tmp / "vs_315_score.json"
    score.write_bytes(FIXTURE.read_bytes())
    return [score, logfc]


def _import(runs_root, files, run_id="de_run_20261201_test_panel", **kw):
    kw.setdefault("translator", False)
    return import_cap_degs(files, run_id=run_id, dataset_accession=DATASET, tool=TOOL,
                           runs_root=runs_root, **kw)


def _load(run_dir):
    return (yaml.safe_load((run_dir / "manifest.yaml").read_text()),
            yaml.safe_load((run_dir / "de_results.yaml").read_text()))


def _panel(tmp, **kw):
    """A, B pairwise both ways and each vs rest."""
    raw = tmp / "raw"
    raw.mkdir(exist_ok=True)
    files = (_pair(raw, A, B, [("G1", 5.0, 30.0), ("G2", 9.0, 3.0)])
             + _pair(raw, B, A, [("G3", 4.0, 20.0)])
             + _pair(raw, A, None, [("G1", 2.0, 10.0), ("G4", 1.0, 12.0)])
             + _pair(raw, B, None, [("G3", 3.0, 8.0)]))
    kw.setdefault("rest_description", "All other cells of the dataset.")
    return _import(tmp / "runs", files, **kw)


# ── import ───────────────────────────────────────────────────────────────────


def test_import_merges_rankings_into_one_comparison(tmp_path):
    run_dir = _import(tmp_path / "runs", _fixture_pair(tmp_path))
    manifest, results = _load(run_dir)
    assert manifest["kind"] == "DIFFERENTIAL_EXPRESSION"
    assert manifest["scope"] == {"dataset_accession": DATASET}
    assert manifest["parameters"]["rankings_fetched"] == ["SCORE", "LOG_FOLD_CHANGE"]
    assert manifest["comparisons"] == [{"id": "314_cb_granule_glut_vs_315_dco_ubc_glut",
                                        "foreground": "314_cb_granule_glut",
                                        "background": "315_dco_ubc_glut"}]
    assert [cs["kind"] for cs in manifest["cell_sets"]] == ["LABEL", "LABEL"]
    (cmp,) = results["comparisons"]
    assert cmp["method"] == "on-demand" and cmp["fellback"] is False
    genes = {g["name_in_run"]: g for g in cmp["genes"]}
    gabra6 = genes["Gabra6"]
    assert gabra6["rank_score"] == 7
    assert gabra6["rank_log_fold_change"] is not None
    # No taxonomy: nothing invented; every gene is listed as unresolved.
    assert "ncbi_gene_id" not in gabra6
    assert {u["reason"] for u in manifest["genes_unresolved"]} == {"NO_TAXON"}
    raw_files = {c["file"] for c in manifest["raw_calls"]}
    assert raw_files == {"raw/vs_315_score.json", "raw/vs_315_logfc.json"}
    assert (run_dir / "raw" / "vs_315_score.json").read_bytes() == FIXTURE.read_bytes()


def test_gene_rows_are_one_line_each(tmp_path):
    run_dir = _import(tmp_path / "runs", _fixture_pair(tmp_path))
    text = (run_dir / "de_results.yaml").read_text()
    assert "  - {name_in_run: Gabra6," in text


def test_null_rank_means_outside_that_rankings_top_list(tmp_path):
    files = [_cap(tmp_path / "s.json", [_row(A, "G1", 1.0, 9.0, vs=B)], sort_by="score",
                  compared_to=B),
             _cap(tmp_path / "l.json", [_row(A, "G2", 8.0, 1.0, vs=B)],
                  sort_by="log_fold_change", compared_to=B)]
    _, results = _load(_import(tmp_path / "runs", files))
    genes = {g["name_in_run"]: g for g in results["comparisons"][0]["genes"]}
    assert genes["G1"]["rank_score"] == 1 and genes["G1"]["rank_log_fold_change"] is None
    assert genes["G2"]["rank_log_fold_change"] == 1 and genes["G2"]["rank_score"] is None


def test_panel_import_records_design_rest_and_methods(tmp_path):
    manifest, results = _load(_panel(tmp_path, cell_set_ids={A: "a", B: "b"}))
    assert manifest["design"] == "PAIRWISE_AND_REST"
    assert {c["id"] for c in manifest["comparisons"]} == {"a_vs_b", "b_vs_a", "a_vs_rest",
                                                          "b_vs_rest"}
    rest = next(cs for cs in manifest["cell_sets"] if cs["id"] == "rest")
    assert rest == {"id": "rest", "kind": "REST", "description": "All other cells of the dataset."}
    a_vs_b = next(r for r in results["comparisons"] if r["comparison"] == "a_vs_b")
    assert [g["name_in_run"] for g in a_vs_b["genes"]] == ["G1", "G2"]  # score order first


def test_import_never_overwrites_a_run(tmp_path):
    run_dir = _import(tmp_path / "runs", _fixture_pair(tmp_path))
    before = (run_dir / "de_results.yaml").read_text()
    with pytest.raises(DERunError, match="immutable"):
        _import(tmp_path / "runs", _fixture_pair(tmp_path))
    assert (run_dir / "de_results.yaml").read_text() == before


def test_import_rejects_non_cap_output(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"rows": []}))
    with pytest.raises(DERunError, match="not `cap degs` JSON"):
        _import(tmp_path / "runs", [bad])
    assert not (tmp_path / "runs").exists()


def test_import_requires_every_ranking_for_every_comparison(tmp_path):
    files = _pair(tmp_path, A, B, [("G1", 1.0, 2.0)])
    files.append(_cap(tmp_path / "a_rest_score.json", [_row(A, "G1", 1.0, 2.0)]))
    with pytest.raises(DERunError, match="not fetched by \\['LOG_FOLD_CHANGE'\\]"):
        _import(tmp_path / "runs", files, rest_description="x")


def test_import_refuses_values_that_differ_between_fetches(tmp_path):
    files = [_cap(tmp_path / "s.json", [_row(A, "G1", 1.0, 9.0, vs=B)], compared_to=B),
             _cap(tmp_path / "l.json", [_row(A, "G1", 1.5, 9.0, vs=B)],
                  sort_by="log_fold_change", compared_to=B)]
    with pytest.raises(DERunError, match="aren't one computation"):
        _import(tmp_path / "runs", files)


def test_import_refuses_mixed_methods_in_a_comparison(tmp_path):
    files = [_cap(tmp_path / "s.json", [_row(A, "G1", 1.0, 9.0, vs=B)], compared_to=B),
             _cap(tmp_path / "l.json", [_row(A, "G1", 1.0, 9.0, vs=B, method="precomputed")],
                  sort_by="log_fold_change", compared_to=B)]
    with pytest.raises(DERunError, match="mixes methods"):
        _import(tmp_path / "runs", files)


def test_import_refuses_files_with_different_settings(tmp_path):
    files = _pair(tmp_path, A, B, [("G1", 1.0, 2.0)])
    raw = json.loads(files[1].read_text())
    raw["limit"] = 200
    files[1].write_text(json.dumps(raw))
    with pytest.raises(DERunError, match="differ in limit"):
        _import(tmp_path / "runs", files)


def test_import_refuses_a_comparison_fetched_twice_by_one_ranking(tmp_path):
    files = _pair(tmp_path, A, B, [("G1", 1.0, 2.0)])
    files.append(_cap(tmp_path / "again_score.json", [_row(A, "G1", 1.0, 2.0, vs=B)],
                      compared_to=B))
    with pytest.raises(DERunError, match="is in two files"):
        _import(tmp_path / "runs", files)


def test_import_needs_a_rest_description(tmp_path):
    with pytest.raises(DERunError, match="rest_description"):
        _import(tmp_path / "runs", _pair(tmp_path, A, None, [("G1", 1.0, 2.0)]))


def test_import_records_fellback(tmp_path):
    # As CAP writes it: a fellback cell type's rows say what they were compared to.
    rows = [_row(A, "G1", 1.0, 2.0, vs="all other cells")]
    files = [_cap(tmp_path / "s.json", rows, fellback=[A]),
             _cap(tmp_path / "l.json", rows, sort_by="log_fold_change", fellback=[A])]
    _, results = _load(_import(tmp_path / "runs", files, rest_description="x"))
    assert results["comparisons"][0]["fellback"] is True


def test_import_refuses_fellback_rows_with_no_comparator(tmp_path):
    rows = [_row(A, "G1", 1.0, 2.0)]
    files = [_cap(tmp_path / "s.json", rows, fellback=[A]),
             _cap(tmp_path / "l.json", rows, sort_by="log_fold_change", fellback=[A])]
    with pytest.raises(DERunError, match="do not say what it was compared to"):
        _import(tmp_path / "runs", files, rest_description="x")


def test_import_refuses_a_row_that_disagrees_with_the_file(tmp_path):
    rows = [_row(A, "G1", 1.0, 2.0, vs=C)]
    files = [_cap(tmp_path / "s.json", rows, compared_to=B),
             _cap(tmp_path / "l.json", rows, sort_by="log_fold_change", compared_to=B)]
    with pytest.raises(DERunError, match="but the file says compared_to"):
        _import(tmp_path / "runs", files)


def test_import_refuses_partial_panels(tmp_path):
    files = _pair(tmp_path, A, B, [("G1", 1.0, 2.0)])
    raw = json.loads(files[0].read_text())
    raw["missing"] = [{"cell_type": C, "reason": "no cells"}]
    files[0].write_text(json.dumps(raw))
    with pytest.raises(DERunError, match="no rows for"):
        _import(tmp_path / "runs", files)


def test_import_cell_set_ids_must_name_known_labels(tmp_path):
    with pytest.raises(DERunError, match="not in the raw files"):
        _import(tmp_path / "runs", _pair(tmp_path, A, B, [("G1", 1.0, 2.0)]),
                cell_set_ids={"Z cells": "z"})


def test_failed_import_leaves_nothing_behind(tmp_path, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("disk full")

    monkeypatch.setattr(de_runs, "_dump", boom)
    with pytest.raises(RuntimeError):
        _import(tmp_path / "runs", _fixture_pair(tmp_path))
    assert list((tmp_path / "runs").iterdir()) == []


def _fake_taxonomy(tmp_path, monkeypatch, labels, level="subclass"):
    """labels: accession → label, all at ``level``; genes resolve to nothing."""
    import evidencell.taxonomy_db as tdb

    class FakeDB:
        def __init__(self, path):
            pass

        def get_nodes_by_label(self, label, lvl=None):
            return [{"node_id": acc} for acc, lab in labels.items()
                    if lab == label and lvl in (None, level)]

    monkeypatch.setattr(tdb, "require_taxonomy_db", lambda tid: tmp_path / "tax.db")
    monkeypatch.setattr(tdb, "TaxonomyDB", FakeDB)
    monkeypatch.setattr(de_runs, "resolve_run_genes", lambda names, **kw: {
        n: de_runs._GeneResult({"symbol": n, "ncbi_gene_id": f"NCBIGene:{i}",
                                "gene_id_source": "TAXONOMY_TABLE"})
        for i, n in enumerate(names, start=1)})


def test_import_resolves_labels_with_taxonomy(tmp_path, monkeypatch):
    _fake_taxonomy(tmp_path, monkeypatch, {"CS20230722_SUBC_314": GRANULE,
                                           "CS20230722_SUBC_315": UBC})
    manifest, results = _load(_import(tmp_path / "runs", _fixture_pair(tmp_path),
                                      taxonomy_id="CCN20230722"))
    assert {cs["label"]: cs["accession"] for cs in manifest["cell_sets"]} == {
        GRANULE: "CS20230722_SUBC_314", UBC: "CS20230722_SUBC_315"}
    assert "genes_unresolved" not in manifest
    assert all(g["ncbi_gene_id"] for g in results["comparisons"][0]["genes"])


def test_import_fails_loudly_on_unknown_label(tmp_path, monkeypatch):
    _fake_taxonomy(tmp_path, monkeypatch, {"CS20230722_SUBC_314": GRANULE})
    with pytest.raises(DERunError, match="315 DCO UBC Glut"):
        _import(tmp_path / "runs", _fixture_pair(tmp_path), taxonomy_id="CCN20230722")


def test_import_resolves_labels_only_at_the_labelset_level(tmp_path, monkeypatch):
    _fake_taxonomy(tmp_path, monkeypatch, {"CS20230722_CLUS_1": GRANULE,
                                           "CS20230722_CLUS_2": UBC}, level="cluster")
    with pytest.raises(DERunError, match="'subclass' node"):
        _import(tmp_path / "runs", _fixture_pair(tmp_path), taxonomy_id="CCN20230722")


# ── gene resolution ──────────────────────────────────────────────────────────


@pytest.fixture
def gene_db(tmp_path, monkeypatch):
    from evidencell import gene_identity as gi
    import evidencell.taxonomy_db as tdb

    db = tmp_path / "genes.db"
    con = sqlite3.connect(db)
    con.executescript(gi.GENE_DDL)
    rows = [  # ensembl, symbol, col, ncbi, label
        ("ENSMUSG00000051401", "Kctd16", 0, "NCBIGene:383348", "Kctd16"),
        ("ENSMUSG00000118202", "Kctd16", 1, None, None),
        ("ENSMUSG00000000001", "Gnai3", 2, "NCBIGene:14679", "Gnai3"),
        ("ENSMUSG00000030555", "Nkx3-1", 3, "NCBIGene:18095", "Nkx3-1"),
        ("ENSMUSG00000110195", "Pde2a", 4, None, None),
    ]
    con.executemany(
        "INSERT INTO genes VALUES (?, ?, ?, ?, ?, 'NCBITaxon:10090', ?, ?)",
        [(e, s, c, n, lab, gi.normalise_name(s), gi.normalise_name(lab) if lab else None)
         for e, s, c, n, lab in rows])
    con.commit()
    con.close()
    monkeypatch.setattr(tdb, "require_taxonomy_db", lambda tid: db)
    monkeypatch.setattr(tdb, "read_taxonomy_meta",
                        lambda tid: SimpleNamespace(species_id="NCBITaxon:10090"))
    return db


def test_genes_resolve_by_table_and_cap_suffix(gene_db):
    out = de_runs.resolve_run_genes(["Gnai3", "Nkx3-1", "Kctd16-51401"],
                                    taxonomy_id="T", translator=False)
    assert out["Gnai3"].fields["gene_id_source"] == "TAXONOMY_TABLE"
    # A real symbol ending in -digits is that gene, not a suffix.
    assert out["Nkx3-1"].fields["ncbi_gene_id"] == "NCBIGene:18095"
    k = out["Kctd16-51401"]
    assert k.fields == {"symbol": "Kctd16", "gene_id": "ENSMUSG00000051401",
                        "gene_id_source": "SUFFIX", "ncbi_gene_id": "NCBIGene:383348"}
    assert k.reason is None


def test_suffix_must_name_a_gene_with_that_symbol(gene_db):
    # ENSMUSG00000000001 is Gnai3, not Foo.
    out = de_runs.resolve_run_genes(["Foo-1"], taxonomy_id="T", translator=False)
    assert out["Foo-1"].reason == "TRANSLATOR_UNAVAILABLE"
    assert "gene_id" not in out["Foo-1"].fields


def test_ensembl_without_ncbi_goes_to_nodenorm(gene_db, monkeypatch):
    from evidencell import gene_identity as gi

    monkeypatch.setattr(gi, "nodenorm", lambda curies, **kw: {
        "ENSEMBL:ENSMUSG00000110195": {"ncbi_gene_id": "NCBIGene:207728", "label": "Pde2a"}})
    out = de_runs.resolve_run_genes(["Pde2a"], taxonomy_id="T")
    assert out["Pde2a"].fields == {"symbol": "Pde2a", "gene_id": "ENSMUSG00000110195",
                                   "gene_id_source": "TRANSLATOR",
                                   "ncbi_gene_id": "NCBIGene:207728"}


def test_translator_failure_is_recorded_not_guessed(gene_db, monkeypatch):
    from evidencell import gene_identity as gi

    def down(*a, **k):
        raise urllib.error.URLError("down")

    monkeypatch.setattr(gi, "nodenorm", down)
    monkeypatch.setattr(gi, "nameres_lookup", down)
    out = de_runs.resolve_run_genes(["Pde2a", "Unknown1"], taxonomy_id="T")
    assert out["Pde2a"].reason == "TRANSLATOR_UNAVAILABLE"
    assert out["Pde2a"].fields["gene_id"] == "ENSMUSG00000110195"
    assert out["Unknown1"].reason == "TRANSLATOR_UNAVAILABLE"


def test_name_resolver_needs_one_exact_label(gene_db, monkeypatch):
    from evidencell import gene_identity as gi

    monkeypatch.setattr(gi, "nameres_lookup", lambda name, taxon: [
        {"ncbi_gene_id": "NCBIGene:1", "label": "Abc1"},
        {"ncbi_gene_id": "NCBIGene:2", "label": "Abc1a"}])
    out = de_runs.resolve_run_genes(["Abc1", "Abc"], taxonomy_id="T")
    assert out["Abc1"].fields["ncbi_gene_id"] == "NCBIGene:1"
    assert out["Abc1"].fields["gene_id_source"] == "TRANSLATOR"
    assert out["Abc"].reason == "NO_MATCH"


def test_refresh_genes_fills_only_unresolved_genes(tmp_path, monkeypatch):
    run_dir = _import(tmp_path / "runs", _fixture_pair(tmp_path))
    monkeypatch.setattr(de_runs, "resolve_run_genes", lambda names, **kw: {
        n: (de_runs._GeneResult({"symbol": n, "ncbi_gene_id": "NCBIGene:14399",
                                 "gene_id_source": "TRANSLATOR"})
            if n == "Gabra6" else de_runs._GeneResult(reason="NO_TAXON"))
        for n in names})
    assert de_runs.refresh_genes(run_dir.name, taxon="NCBITaxon:10090",
                                 runs_root=tmp_path / "runs") == 1
    manifest, results = _load(run_dir)
    gabra6 = next(g for g in results["comparisons"][0]["genes"] if g["name_in_run"] == "Gabra6")
    assert gabra6["ncbi_gene_id"] == "NCBIGene:14399"
    assert "Gabra6" not in {u["name_in_run"] for u in manifest["genes_unresolved"]}
    assert check_run(manifest, results, run_dir=run_dir) == []


def test_refresh_genes_needs_a_taxon_without_a_taxonomy(tmp_path):
    run_dir = _import(tmp_path / "runs", _fixture_pair(tmp_path))
    with pytest.raises(DERunError, match="pass the species as taxon"):
        de_runs.refresh_genes(run_dir.name, runs_root=tmp_path / "runs")


def test_refresh_genes_passes_the_taxon_and_keeps_reasons_it_didnt_relearn(tmp_path, monkeypatch):
    run_dir = _import(tmp_path / "runs", _fixture_pair(tmp_path), taxon="NCBITaxon:10090")
    before = {u["name_in_run"]: u["reason"] for u in _load(run_dir)[0]["genes_unresolved"]}
    assert set(before.values()) == {"TRANSLATOR_UNAVAILABLE"}
    seen = {}

    def fake(names, **kw):
        seen.update(kw)
        return {n: de_runs._GeneResult(reason="TRANSLATOR_UNAVAILABLE") for n in names}

    monkeypatch.setattr(de_runs, "resolve_run_genes", fake)
    de_runs.refresh_genes(run_dir.name, taxon="NCBITaxon:10090", runs_root=tmp_path / "runs")
    assert seen["taxon"] == "NCBITaxon:10090"
    after = {u["name_in_run"]: u["reason"] for u in _load(run_dir)[0]["genes_unresolved"]}
    assert after == before


# ── run checks ───────────────────────────────────────────────────────────────


def _manifest(**over):
    m = {"id": "de_run_20261202_x", "record_type": "DifferentialExpressionRun",
         "kind": "DIFFERENTIAL_EXPRESSION", "tool": TOOL, "retrieved_at": "2026-12-02",
         "scope": {"dataset_accession": DATASET},
         "cell_sets": [{"id": "a", "kind": "LABEL", "labelset": "s", "label": A},
                       {"id": "rest", "kind": "REST", "description": "the rest"}],
         "comparisons": [{"id": "a_vs_rest", "foreground": "a", "background": "rest"}],
         "parameters": {"rankings_fetched": ["SCORE"]}}
    m.update(over)
    return m


def _results(genes=None):
    genes = genes or [{"name_in_run": "G1", "ncbi_gene_id": "NCBIGene:1", "rank_score": 1}]
    return {"run_id": "de_run_20261202_x",
            "comparisons": [{"comparison": "a_vs_rest", "method": "on-demand", "genes": genes}]}


def test_check_run_accepts_a_clean_run():
    assert check_run(_manifest(), _results()) == []


@pytest.mark.parametrize("over, expected", [
    ({"comparisons": [{"id": "a_vs_z", "foreground": "a", "background": "z"}]},
     "background 'z' is not a cell set"),
    ({"comparisons": [{"id": "r", "foreground": "rest", "background": "a"}]},
     "REST can't be a foreground"),
    ({"scope": {"project_accession": "p"}}, "REST needs a single-dataset scope"),
    ({"cell_sets": [{"id": "a", "kind": "LABEL", "labelset": "s", "label": A},
                    {"id": "rest", "kind": "REST"}]}, "REST needs a description"),
    ({"cell_sets": [{"id": "a", "kind": "FILTER", "where": [{"labelset": "t", "label": "x"}]},
                    {"id": "rest", "kind": "REST", "description": "r"}]},
     "FILTER needs resolved"),
    ({"cell_sets": [{"id": "a", "kind": "LABEL", "labelset": "s", "label": A},
                    {"id": "a", "kind": "REST", "description": "r"}]}, "defined twice"),
])
def test_check_run_catches_bad_references(over, expected):
    problems = check_run(_manifest(**over), None)
    assert any(expected in p for p in problems), problems


def test_check_run_catches_exclude_cycles():
    clause = [{"labelset": "t", "label": "x"}]
    res = {"file": "raw/c.txt", "sha256": "0" * 64, "n_cells": 1}
    sets = [{"id": "f", "kind": "FILTER", "where": clause, "exclude": ["g"], "resolved": res},
            {"id": "g", "kind": "FILTER", "where": clause, "exclude": ["f"], "resolved": res}]
    problems = check_run(_manifest(cell_sets=sets, comparisons=[
        {"id": "f_vs_g", "foreground": "f", "background": "g"}]), None)
    assert any("exclude cycle" in p for p in problems)


def test_check_run_matches_results_to_manifest():
    results = _results()
    results["comparisons"][0]["comparison"] = "other"
    assert any("don't match the manifest" in p for p in check_run(_manifest(), results))


def test_check_run_requires_unresolved_genes_listed():
    problems = check_run(_manifest(), _results([{"name_in_run": "Gm1", "rank_score": 1}]))
    assert any("genes_unresolved must list" in p for p in problems)


def test_check_run_rejects_ranks_for_rankings_not_fetched():
    problems = check_run(_manifest(), _results([
        {"name_in_run": "G1", "ncbi_gene_id": "NCBIGene:1", "rank_score": 1,
         "rank_log_fold_change": 3}]))
    assert any("wasn't fetched" in p for p in problems)


def test_check_run_verifies_stored_files(tmp_path):
    run_dir = _import(tmp_path / "runs", _fixture_pair(tmp_path))
    manifest, results = _load(run_dir)
    assert check_run(manifest, results, run_dir=run_dir) == []
    (run_dir / "raw" / "vs_315_score.json").write_text("{}")
    assert any("does not match its sha256" in p
               for p in check_run(manifest, results, run_dir=run_dir))


def test_run_links_must_name_nodes_of_the_runs_taxonomy(monkeypatch):
    import evidencell.node_lookup as nl

    monkeypatch.setattr(nl, "get_node", lambda key: nl.NodeView(
        "atlas", key, MappingProxyType({"label": "X"}), None, "CCN202210140", ()))
    manifest = _manifest(taxonomy_id="CCN20230722", cell_sets=[
        {"id": "a", "kind": "LABEL", "labelset": "s", "label": A},
        {"id": "rest", "kind": "REST", "description": "rest, incl. [X](CS202210140_1)"}])
    errors, _ = de_runs.check_run_links(manifest, Path("/nonexistent/oak_config.yaml"))
    assert "not of this run's taxonomy CCN20230722" in errors[0]


# ── specs and lookup ─────────────────────────────────────────────────────────


def _label(label, **kw):
    return {"kind": "LABEL", "dataset_accession": DATASET, "labelset": "subclass",
            "label": label, **kw}


def test_canonical_filter_ignores_clause_order_and_prefers_terms():
    a = {"kind": "FILTER", "dataset_accession": DATASET, "where": [
        {"labelset": "cluster", "label": "c1"},
        {"labelset": "tissue", "label": "hippocampal formation", "term": "UBERON:0002421"}]}
    b = {"kind": "FILTER", "dataset_accession": DATASET, "where": [
        {"labelset": "tissue", "label": "HPF", "term": "UBERON:0002421"},
        {"labelset": "cluster", "label": "c1"}]}
    assert canonical(a) == canonical(b)
    assert canonical(a) != canonical({**b, "dataset_accession": "other"})


def test_canonical_label_ignores_accession():
    assert canonical(_label(A)) == canonical(_label(A, accession="CS1"))


def test_lookup_finds_comparison_and_absent_comparator_means_rest(tmp_path):
    _panel(tmp_path, cell_set_ids={A: "a", B: "b"})
    runs = tmp_path / "runs"
    found = lookup(_label(A), _label(B), runs_root=runs)
    assert found.comparison_id == "a_vs_b"
    assert [g["name_in_run"] for g in found.genes("LOG_FOLD_CHANGE")] == ["G2", "G1"]
    assert lookup(_label(A), runs_root=runs).comparison_id == "a_vs_rest"
    assert lookup(_label(C), runs_root=runs).status == "NO_RUN"


def test_lookup_picks_latest_retrieved(tmp_path):
    for run_id, when in (("de_run_20261201_z", "2026-12-01T00:00:00+00:00"),
                         ("de_run_20261202_a", "2026-12-02T00:00:00+00:00")):
        _import(tmp_path / "runs", _fixture_pair(tmp_path), run_id=run_id, retrieved_at=when)
    found = lookup(_label(GRANULE), _label(UBC), runs_root=tmp_path / "runs")
    assert found.run_id == "de_run_20261202_a"
    assert found.alternatives == ["de_run_20261201_z"]


def test_lookup_reports_an_accession_that_isnt_the_runs(tmp_path):
    _import(tmp_path / "runs", _fixture_pair(tmp_path))
    found = lookup(_label(GRANULE, accession="CS_WRONG"), _label(UBC), runs_root=tmp_path / "runs")
    assert "not the run's" in found.problems[0]


def test_lookup_refuses_rest_of_a_project(tmp_path):
    with pytest.raises(DERunError, match="rest of a project"):
        lookup({"kind": "LABEL", "project_accession": "p", "labelset": "s", "label": A},
               runs_root=tmp_path)


def test_lookup_ignores_unfinished_imports(tmp_path):
    (tmp_path / "runs" / ".de_run_x.tmp").mkdir(parents=True)
    assert lookup(_label(A), runs_root=tmp_path / "runs").status == "NO_RUN"


def test_lookup_raises_on_unreadable_run(tmp_path):
    (tmp_path / "runs" / "de_run_20261201_broken").mkdir(parents=True)
    with pytest.raises(DERunError):
        lookup(_label(A), runs_root=tmp_path / "runs")


def _write_run(runs_root, manifest, results):
    d = runs_root / manifest["id"]
    d.mkdir(parents=True)
    (d / "manifest.yaml").write_text(yaml.safe_dump(manifest))
    (d / de_runs.RESULTS_FILE[manifest["kind"]]).write_text(yaml.safe_dump(results))
    return d


def test_lookup_raises_derunerror_on_a_malformed_run(tmp_path):
    # A comparison naming a cell set the run lacks: a KeyError if indexed blindly.
    m = _manifest(comparisons=[{"id": "a_vs_z", "foreground": "a", "background": "z"}])
    _write_run(tmp_path, m, {"run_id": m["id"], "comparisons": [
        {"comparison": "a_vs_z", "method": "x", "genes": []}]})
    with pytest.raises(DERunError, match="fails its checks"):
        lookup(_label(A), runs_root=tmp_path)


def test_lookup_reads_each_run_once(tmp_path, monkeypatch):
    _panel(tmp_path, cell_set_ids={A: "a", B: "b"})
    calls = []
    real = de_runs.read_run
    monkeypatch.setattr(de_runs, "read_run", lambda d: calls.append(d) or real(d))
    for _ in range(3):
        lookup(_label(A), _label(B), runs_root=tmp_path / "runs")
    assert len(calls) == 1


def _filter_run(runs_root, run_id, set_id, sha, retrieved_at):
    m = _manifest(id=run_id, retrieved_at=retrieved_at, cell_sets=[
        {"id": set_id, "kind": "FILTER", "where": [{"labelset": "s", "label": A}],
         "resolved": {"file": "raw/cells.txt", "sha256": sha, "n_cells": 3}},
        {"id": "rest", "kind": "REST", "description": "the rest"}],
        comparisons=[{"id": f"{set_id}_vs_rest", "foreground": set_id, "background": "rest"}])
    _write_run(runs_root, m, {"run_id": run_id, "comparisons": [
        {"comparison": f"{set_id}_vs_rest", "method": "x",
         "genes": [{"name_in_run": "G1", "ncbi_gene_id": "NCBIGene:1", "rank_score": 1}]}]})


def test_reannotation_warning_follows_the_spec_not_the_run_local_id(tmp_path):
    spec = {"kind": "FILTER", "dataset_accession": DATASET, "where": [{"labelset": "s", "label": A}]}
    _filter_run(tmp_path, "de_run_20261201_x", "a_cells", "1" * 64, "2026-12-01")
    _filter_run(tmp_path, "de_run_20261202_y", "a", "2" * 64, "2026-12-02")
    found = lookup(spec, runs_root=tmp_path)
    assert found.run_id == "de_run_20261202_y"
    assert any("re-annotated" in w for w in found.warnings)


def test_cli_lookup_no_run_is_not_a_failure(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(de_runs.paths, "de_runs_dir", lambda: tmp_path)
    assert de_runs.main(["lookup", "--dataset", DATASET, "--labelset", "s", "--label", A]) == 0
    assert "status: NO_RUN" in capsys.readouterr().out


# ── MarkerSource resolution and graph checks ─────────────────────────────────


@pytest.fixture
def panel_runs(tmp_path, monkeypatch):
    """A/B panel; G1, G3 resolve to NCBIGene:1, :3."""
    monkeypatch.setattr(de_runs, "resolve_run_genes", lambda names, **kw: {
        n: de_runs._GeneResult({"symbol": n, "ncbi_gene_id": f"NCBIGene:{n[1:]}",
                                "gene_id_source": "TAXONOMY_TABLE"}) for n in names})
    _panel(tmp_path, cell_set_ids={A: "a", B: "b"})
    return tmp_path / "runs"


def _source(ranking="SCORE", comparator_set=None, **kw):
    s = {"ref": "DOI:x", "marker_type": "TRANSCRIPT", "evidence_type": "DIFFERENTIAL_EXPRESSION",
         "cell_set": _label(A), "de_ranking": ranking, **kw}
    if comparator_set:
        s["comparator_set"] = comparator_set
    return s


G1 = {"symbol": "G1", "ncbi_gene_id": "NCBIGene:1"}


def test_marker_source_resolves_to_its_row(panel_runs):
    res = resolve_marker_source(_source(comparator_set=_label(B)), G1, panel_runs)
    assert res.status == "OK" and res.row["rank_score"] == 1


@pytest.mark.parametrize("source, marker, status", [
    (_source(ranking=None), G1, "MISSING_FIELDS"),
    (_source(comparator_set=_label(C)), G1, "NO_RUN"),
    (_source(comparator_set=_label(B)), {"symbol": "G1"}, "NO_GENE_ID"),
    (_source(comparator_set=_label(B)), {"symbol": "G9", "ncbi_gene_id": "NCBIGene:9"},
     "GENE_NOT_IN_ROWS"),
    (_source(ranking="P_VALUE", comparator_set=_label(B)), G1, "NOT_RANKED"),
])
def test_marker_source_failures(panel_runs, source, marker, status):
    assert resolve_marker_source(source, marker, panel_runs).status == status


def _doc(*sources, marker=G1):
    return {"nodes": [{"id": "n1", "defining_markers": [
        {**marker, "name_in_source": marker["symbol"], "sources": list(sources)}]}]}


LIT = {"ref": "PMID:1", "marker_type": "PROTEIN", "quote_key": "q"}


def test_de_never_alone(panel_runs):
    problems = check_de_sources(_doc(_source(comparator_set=_label(B))), panel_runs)
    assert any("every source is differential expression" in p for p in problems)
    assert check_de_sources(_doc(LIT, _source(comparator_set=_label(B))), panel_runs) == []


def test_de_fields_on_a_literature_source_are_refused(panel_runs):
    problems = check_de_sources(_doc({**LIT, "de_ranking": "SCORE"}), panel_runs)
    assert any("for DE / expression-comparison sources only" in p for p in problems)


def test_comparator_prose_must_link_the_comparator(panel_runs, tmp_path):
    # The panel has no taxonomy, so its cell sets carry no accession to link.
    src = _source(comparator_set=_label(B), comparator="cells of [B cells](CS20230722_SUPT_0001)")
    problems = check_de_sources(_doc(LIT, src), panel_runs)
    assert any("not the comparator cell set" in p for p in problems)


def test_comparator_prose_prefixed_accession_is_still_checked(panel_runs, tmp_path):
    conf = tmp_path / "oak_config.yaml"
    conf.write_text("ontology_adapters:\n  CL: ''\n")
    src = _source(comparator_set=_label(B),
                  comparator="cells of [B cells](WMB:CS20230722_SUPT_0001)")
    problems = check_de_sources(_doc(LIT, src), panel_runs, conf)
    assert any("not the comparator cell set" in p for p in problems)
    src["comparator"] = "cells that are not [neuron](CL:0000540)"
    assert check_de_sources(_doc(LIT, src), panel_runs, conf) == []


def test_expression_comparison_cites_the_foreground_row(tmp_path):
    m = _manifest(kind="EXPRESSION_COMPARISON", parameters={},
                  cell_sets=[{"id": "a", "kind": "LABEL", "labelset": "subclass", "label": A},
                             {"id": "b", "kind": "LABEL", "labelset": "subclass", "label": B}],
                  comparisons=[{"id": "a_vs_b", "foreground": "a", "background": "b"}])
    row = {"name_in_run": "G1", "ncbi_gene_id": "NCBIGene:1", "n_cells": 10, "sum_expr": 1.0}
    # The background's row first, so taking the first match would cite it.
    _write_run(tmp_path, m, {"run_id": m["id"], "rows": [
        {**row, "cell_set": "b", "n_detected": 9}, {**row, "cell_set": "a", "n_detected": 2}]})
    src = {"ref": "DOI:x", "marker_type": "TRANSCRIPT", "evidence_type": "EXPRESSION_COMPARISON",
           "cell_set": _label(A), "comparator_set": _label(B)}
    res = resolve_marker_source(src, G1, tmp_path)
    assert res.status == "OK" and res.row["cell_set"] == "a" and res.row["n_detected"] == 2


def test_unresolvable_source_is_reported_with_node_and_marker(panel_runs):
    problems = check_de_sources(_doc(LIT, _source(comparator_set=_label(C))), panel_runs)
    assert problems == [f"Node 'n1' marker 'G1' source[1]: NO_RUN: no stored run has this "
                        f"comparison ({A} vs {C})."]


def test_committed_runs_pass_their_checks():
    """Every run in kb/de_runs passes check_run (the qc sweep's de_run check)."""
    for run_dir in de_runs.run_dirs():
        manifest, results = de_runs.read_run(run_dir)
        assert check_run(manifest, results, run_dir=run_dir) == [], run_dir.name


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


def test_links_accept_any_taxonomy_accession_format(monkeypatch):
    import evidencell.node_lookup as nl

    def fake_get_node(key):
        if key != "CS202106160_42":
            raise nl.NodeNotFoundError(f"'{key}' unknown")
        return nl.NodeView("atlas", key, MappingProxyType({"label": "L2/3 IT"}),
                           None, "CCN202106160", ())

    monkeypatch.setattr(nl, "get_node", fake_get_node)
    assert _links("other cells of [L2/3 IT](CS202106160_42)") == ([], [])


def test_links_accept_prefixed_atlas_accessions(monkeypatch, tmp_path):
    import evidencell.node_lookup as nl

    monkeypatch.setattr(nl, "get_node", lambda key: nl.NodeView(
        "atlas", key, MappingProxyType({"label": "315 DCO UBC Glut"}), None, "CCN20230722", ()))
    conf = tmp_path / "conf" / "oak_config.yaml"
    conf.parent.mkdir()
    conf.write_text("ontology_adapters:\n  CL: ''\n")
    assert _links("[315 DCO UBC Glut](WMB:CS20230722_SUBC_315)", oak_config=conf) == ([], [])


def test_links_turn_lookup_failures_into_errors_not_crashes(monkeypatch):
    import evidencell.node_lookup as nl
    from evidencell import paths

    def ambiguous(key):
        raise paths.AmbiguousNodeError(f"'{key}' is defined in 2 files")

    monkeypatch.setattr(nl, "get_node", ambiguous)
    errors, _ = _links("other cells of [x](CS20230722_SUBC_315)")
    assert "defined in 2 files" in errors[0]

    monkeypatch.setattr(nl, "get_node", lambda key: nl.NodeView(
        "lit", key, MappingProxyType({"name": "x"}), Path("f.yaml"), None, ()))
    errors, _ = _links("other cells of [x](some_lit_node)")
    assert "not an atlas accession" in errors[0]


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
