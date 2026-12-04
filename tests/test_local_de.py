"""Local within-dataset DE / expression runs and the marker check (#318)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from evidencell import de_runs
from evidencell.de_runs import DERunError
from evidencell.local_de import comparisons_of, import_panel, read_spec, top_rows
from evidencell.marker_check import LocalRuns, classify, source_de, source_expression


def _dataset(tmp_path: Path) -> Path:
    """60 cells: clusters A/B/C (20 each), dissections X/Y alternating.
    gA is expressed only in A, gB only in B; the rest is noise."""
    rng = np.random.default_rng(0)
    cells = [f"c{i:02d}" for i in range(60)]
    genes = ["gA", "gB"] + [f"n{i}" for i in range(20)]
    counts = rng.poisson(2, size=(60, len(genes)))
    counts[:20, 0] += 50
    counts[20:, 0] = 0
    counts[20:40, 1] += 50
    counts[:20, 1] = 0
    counts[40:, 1] = 0
    pd.DataFrame(counts, index=cells, columns=genes).T.to_csv(tmp_path / "m.csv")
    pd.DataFrame({"cell": cells, "cluster": ["A"] * 20 + ["B"] * 20 + ["C"] * 20,
                  "roi": ["X", "Y"] * 30, "qc": ["ok"] * 59 + ["bad"]}).to_csv(
        tmp_path / "meta.csv", index=False)
    spec = {
        "dataset_accession": "GEO:GSE000001", "dataset_name": "synthetic",
        "matrices": ["m.csv"], "orientation": "genes_by_cells", "metadata": "meta.csv",
        "cell_id_column": "cell", "scope_exclude": [{"labelset": "qc", "label": "bad"}],
        "rest_description": "All other cells.",
        "limit_per_ranking": 5, "max_pvalue": 0.05,
        "cell_sets": [
            {"id": "a", "kind": "LABEL", "labelset": "cluster", "label": "A"},
            {"id": "b", "kind": "LABEL", "labelset": "cluster", "label": "B"},
            {"id": "c", "kind": "LABEL", "labelset": "cluster", "label": "C"},
            {"id": "a_x", "kind": "FILTER",
             "where": [{"labelset": "cluster", "label": "A"}, {"labelset": "roi", "label": "X"}]},
            {"id": "not_a_x", "kind": "FILTER", "where": [{"labelset": "roi", "label": "X"}],
             "exclude": ["a_x"]},
        ],
        "vs_rest": ["a", "b"],
        "pairwise": [["a", "b", "c"]],
        "comparisons": [{"foreground": "a_x", "background": "not_a_x"}],
        "at_labels": {"A+B": ["a", "b"]},
    }
    p = tmp_path / "panel.yaml"
    p.write_text(yaml.safe_dump(spec), encoding="utf-8")
    return p


@pytest.fixture
def imported(tmp_path):
    spec = _dataset(tmp_path)
    runs = tmp_path / "runs"
    de_dir, expr_dir = import_panel(spec, run_id="de_run_20261204_synth", genes=["n3", "absent"],
                                    root=tmp_path, runs_root=runs, translator=False)
    return runs, de_dir, expr_dir


def test_import_writes_two_checked_runs(imported):
    runs, de_dir, expr_dir = imported
    for d in (de_dir, expr_dir):
        manifest, results = de_runs.read_run(d)
        assert de_runs.check_run(manifest, results, run_dir=d) == []
    de_m, de_r = de_runs.read_run(de_dir)
    assert de_m["kind"] == "DIFFERENTIAL_EXPRESSION"
    assert de_m["scope"]["n_cells"] == 59            # the "bad" cell is out of scope
    ids = {c["id"] for c in de_m["comparisons"]}
    assert {"a_vs_rest", "b_vs_rest", "a_vs_b", "c_vs_a", "a_x_vs_not_a_x"} <= ids
    top = {r["comparison"]: r["genes"][0]["name_in_run"] for r in de_r["comparisons"]}
    assert top["a_vs_rest"] == "gA"
    assert top["b_vs_rest"] == "gB"


def test_filter_sets_store_resolved_cells_and_excludes(imported):
    _, de_dir, _ = imported
    manifest, _ = de_runs.read_run(de_dir)
    sets = {cs["id"]: cs for cs in manifest["cell_sets"]}
    assert sets["a_x"]["n_cells"] == 10
    assert sets["not_a_x"]["exclude"] == ["a_x"]
    cells = (de_dir / sets["not_a_x"]["resolved"]["file"]).read_text().split()
    assert len(cells) == 20 and not set(cells) & set(
        (de_dir / sets["a_x"]["resolved"]["file"]).read_text().split())


def test_expression_rows_cover_de_genes_and_requested(imported):
    _, de_dir, expr_dir = imported
    manifest, results = de_runs.read_run(expr_dir)
    assert manifest["kind"] == "EXPRESSION_COMPARISON"
    assert all(c["background"] != "rest" for c in manifest["comparisons"])
    genes = {r["name_in_run"] for r in results["rows"]}
    assert {"gA", "gB", "n3"} <= genes and "absent" not in genes
    a_ga = next(r for r in results["rows"] if r["cell_set"] == "a" and r["name_in_run"] == "gA")
    assert a_ga["n_cells"] == 20 and a_ga["n_detected"] == 20
    b_ga = next(r for r in results["rows"] if r["cell_set"] == "b" and r["name_in_run"] == "gA")
    assert b_ga["n_detected"] == 0 and b_ga["sum_expr"] == 0


def test_genes_unresolved_without_taxon(imported):
    _, de_dir, _ = imported
    manifest, _ = de_runs.read_run(de_dir)
    assert {u["reason"] for u in manifest["genes_unresolved"]} == {"NO_TAXON"}


def test_runs_are_immutable(imported, tmp_path):
    runs, _, _ = imported
    with pytest.raises(DERunError, match="immutable"):
        import_panel(tmp_path / "panel.yaml", run_id="de_run_20261204_synth", root=tmp_path,
                     runs_root=runs, translator=False)


def test_spec_refusals(tmp_path):
    spec = yaml.safe_load(_dataset(tmp_path).read_text())
    bad = tmp_path / "bad.yaml"
    bad.write_text(yaml.safe_dump({**spec, "cell_sets": spec["cell_sets"] + [
        {"id": "a", "kind": "LABEL", "labelset": "cluster", "label": "A"}]}))
    with pytest.raises(DERunError, match="unique"):
        read_spec(bad)
    bad.write_text(yaml.safe_dump({**spec, "vs_rest": ["zzz"]}))
    with pytest.raises(DERunError, match="zzz"):
        comparisons_of(read_spec(bad))
    bad.write_text(yaml.safe_dump({**spec, "rest_description": ""}))
    with pytest.raises(DERunError, match="rest_description"):
        import_panel(bad, run_id="de_run_20261204_x", root=tmp_path,
                     runs_root=tmp_path / "r", translator=False)


def test_top_rows_ranks_and_p_filter():
    table = [{"gene": "x", "score": 5, "log_fold_change": 1, "p_value": 0.001},
             {"gene": "y", "score": 3, "log_fold_change": 4, "p_value": 0.001},
             {"gene": "z", "score": 9, "log_fold_change": 9, "p_value": 0.5}]
    rows = top_rows(table, limit=1, max_pvalue=0.01)
    by = {r["gene"]: r for r in rows}
    assert set(by) == {"x", "y"}
    assert by["x"]["rank_score"] == 1 and by["x"]["rank_log_fold_change"] is None
    assert by["y"]["rank_log_fold_change"] == 1 and by["y"]["rank_score"] is None


@pytest.mark.parametrize("src,atlas,neg,expected", [
    (True, True, False, "CONSISTENT"),
    (True, False, False, "MAPPING"),
    (False, False, False, "MARKER_CLAIM"),
    (False, True, False, "SOURCE_DISAGREES"),
    (False, False, True, "CONSISTENT"),
    (True, True, True, "MARKER_CLAIM"),
    (False, True, True, "MAPPING"),
    (None, True, False, "NOT_MEASURED"),
])
def test_classify(src, atlas, neg, expected):
    assert classify(src, atlas, neg) == expected


def test_marker_values_from_local_runs(imported):
    _, de_dir, expr_dir = imported
    runs = LocalRuns("GEO:GSE000001", de=de_runs.read_run(de_dir),
                     expr=de_runs.read_run(expr_dir), at_labels={"A+B": ["a", "b"]})
    assert runs.set_ids_for("A") == ["a"]
    assert runs.set_ids_for("A+B") == ["a", "b"]
    assert runs.set_ids_for("nope") == []
    ga = {"name_in_source": "gA"}
    src = source_expression(runs, "a", ga)
    assert src["pct"] == 1.0 and src["n_cells"] == 20
    de = source_de(runs, "a", ga)
    assert de["rest_compared"] and de["vs_rest"]["name_in_run"] == "gA"
    assert {s for s, _ in de["siblings"]} == {"b", "c"}
    assert all(lfc and lfc > 0 for _, lfc in de["siblings"])
    assert source_expression(runs, "b", ga)["pct"] == 0.0
