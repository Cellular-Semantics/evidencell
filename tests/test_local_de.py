"""Local within-dataset DE / expression runs (#318)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from evidencell import de_runs
from evidencell.de_runs import DERunError
from evidencell.local_de import (
    cell_masks, comparisons_of, de_table, declared_markers, import_panel, load_dataset, main,
    mirror, normalise, read_spec, region_markers, top_rows,
)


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


# ── Matrix formats and label tables ─────────────────────────────────────────


def _counts(tmp_path):
    spec = yaml.safe_load(_dataset(tmp_path).read_text())
    df = pd.read_csv(tmp_path / "m.csv", index_col=0)          # genes x cells
    return spec, df


def _x(adata):
    return pd.DataFrame(adata.X.toarray(), index=adata.obs_names, columns=adata.var_names)


def test_tsv_concat_matches_one_csv(tmp_path):
    spec, df = _counts(tmp_path)
    df.iloc[:, :30].to_csv(tmp_path / "m1.tsv.gz", sep="\t")
    df.iloc[:, 30:].to_csv(tmp_path / "m2.txt", sep="\t")
    ref = load_dataset(spec, tmp_path)
    got = load_dataset({**spec, "matrices": ["m1.tsv.gz", "m2.txt"], "combine": "concat"}, tmp_path)
    pd.testing.assert_frame_equal(_x(got).loc[ref.obs_names], _x(ref))
    with pytest.raises(DERunError, match="shares cells"):
        load_dataset({**spec, "matrices": ["m1.tsv.gz", "m1.tsv.gz"], "combine": "concat"}, tmp_path)
    with pytest.raises(DERunError, match="cells differ"):
        load_dataset({**spec, "matrices": ["m1.tsv.gz", "m2.txt"]}, tmp_path)


def test_delimited_matrix_with_two_gene_columns(tmp_path):
    spec, df = _counts(tmp_path)
    two = df.reset_index().rename(columns={"index": "gene_name"})
    two.insert(0, "gene_id", [f"ENS{i}" for i in range(len(two))])
    two.to_csv(tmp_path / "two.txt", sep="\t", index=False)
    entry = {"path": "two.txt", "index_column": "gene_name", "drop_columns": ["gene_id"]}
    pd.testing.assert_frame_equal(_x(load_dataset({**spec, "matrices": [entry]}, tmp_path)),
                                  _x(load_dataset(spec, tmp_path)))


def test_mtx_triplet_matches_csv(tmp_path):
    from scipy import io, sparse

    spec, df = _counts(tmp_path)
    io.mmwrite(str(tmp_path / "matrix.mtx"), sparse.csr_matrix(df.to_numpy()))
    pd.Series(df.columns).to_csv(tmp_path / "barcodes.tsv", sep="\t", header=False, index=False)
    pd.DataFrame({"id": [f"ENS{i}" for i in range(len(df))], "sym": df.index}).to_csv(
        tmp_path / "genes.tsv", sep="\t", header=False, index=False)
    ref = load_dataset(spec, tmp_path)
    got = load_dataset({**spec, "matrices": [{"path": "matrix.mtx", "format": "mtx",
                                              "barcodes": "barcodes.tsv", "genes": "genes.tsv"}]},
                       tmp_path)
    pd.testing.assert_frame_equal(_x(got), _x(ref))


def test_h5ad_matches_csv(tmp_path):
    import anndata as ad

    spec, df = _counts(tmp_path)
    ad.AnnData(X=df.T.to_numpy(dtype=np.float32), obs=pd.DataFrame(index=df.columns),
               var=pd.DataFrame(index=df.index)).write_h5ad(tmp_path / "m.h5ad")
    ref = load_dataset(spec, tmp_path)
    got = load_dataset({**spec, "matrices": ["m.h5ad"]}, tmp_path)
    pd.testing.assert_frame_equal(_x(got), _x(ref))


def test_label_tables_join_on_cell_id(tmp_path):
    spec, _ = _counts(tmp_path)
    pd.DataFrame({"barcode": [f"c{i:02d}" for i in range(0, 40)],
                  "derived": ["P1"] * 20 + ["P2"] * 20}).to_csv(tmp_path / "derived.tsv",
                                                                 sep="\t", index=False)
    tables = [{"path": "meta.csv", "cell_id_column": "cell"},
              {"path": "derived.tsv", "cell_id_column": "barcode",
               "origin": "DERIVED_FROM_EXPRESSION", "notes": "z-scores on paper markers"}]
    adata = load_dataset({**spec, "metadata": tables}, tmp_path)
    assert (adata.obs.loc["c00", ["cluster", "derived"]] == ["A", "P1"]).all()
    assert adata.obs.loc["c45", "derived"] == ""
    pd.DataFrame({"cell": ["c00"], "cluster": ["Z"]}).to_csv(tmp_path / "dup.csv", index=False)
    with pytest.raises(DERunError, match="earlier table"):
        load_dataset({**spec, "metadata": ["meta.csv", "dup.csv"]}, tmp_path)
    with pytest.raises(DERunError, match="in no metadata table"):
        load_dataset({**spec, "metadata": [tables[1]]}, tmp_path)


def test_tpm_units_recorded(tmp_path):
    spec = yaml.safe_load(_dataset(tmp_path).read_text())
    p = tmp_path / "tpm.yaml"
    p.write_text(yaml.safe_dump({**spec, "units": "tpm"}))
    de_dir, _ = import_panel(p, run_id="de_run_20261204_tpm", root=tmp_path,
                             runs_root=tmp_path / "runs", translator=False)
    _, results = de_runs.read_run(de_dir)
    assert "log1p(TPM rescaled to 1e6)" in yaml.safe_dump(results)
    spec_ln, df = _counts(tmp_path)
    np.log1p(df).to_csv(tmp_path / "ln.csv")
    got = load_dataset({**spec_ln, "matrices": ["ln.csv"], "units": "ln1p_tpm"}, tmp_path)
    np.testing.assert_allclose(_x(got).to_numpy(), _x(load_dataset(spec_ln, tmp_path)).to_numpy(),
                               rtol=1e-4)
    p.write_text(yaml.safe_dump({**spec, "units": "fpkm"}))
    with pytest.raises(DERunError, match="units"):
        read_spec(p)


# ── KB markers ───────────────────────────────────────────────────────────────


def test_declared_and_region_markers(tmp_path, monkeypatch):
    from evidencell import kb_index, paths

    graphs = tmp_path / "kb" / "graphs" / "thalamus"
    graphs.mkdir(parents=True)
    (graphs / "a.yaml").write_text(yaml.safe_dump({"nodes": [
        {"id": "a", "name": "a", "definition_basis": "CLASSICAL_MULTIMODAL",
         "defining_markers": [{"name_in_source": "PV", "symbol": "Pvalb"}],
         "negative_markers": [{"name_in_source": "Calb1"}],
         "at_source_sets": [{"dataset_accession": "GEO:GSE1", "source_label": "x"}]},
        {"id": "b", "name": "b", "definition_basis": "CLASSICAL_MULTIMODAL",
         "defining_markers": [{"name_in_source": "Sst", "symbol": "Sst"}]}]}))
    monkeypatch.setattr(paths, "repo_root", lambda: tmp_path)
    kb_index.clear_cache()
    try:
        # Calb1 has no official symbol: never matched by its wording.
        assert declared_markers("GEO:GSE1") == ["Pvalb"]
        assert region_markers("thalamus") == ["Pvalb", "Sst"]
        with pytest.raises(DERunError, match="no kb/graphs region"):
            region_markers("nowhere")
    finally:
        kb_index.clear_cache()


# ── Review fixes (#349) ──────────────────────────────────────────────────────


def test_top_rows_never_ranks_genes_lower_in_the_foreground():
    table = [{"gene": "up", "score": 4, "log_fold_change": 2, "p_value": 0.001},
             {"gene": "down", "score": -9, "log_fold_change": -5, "p_value": 0.0001}]
    assert [r["gene"] for r in top_rows(table, limit=10, max_pvalue=0.01)] == ["up"]


def test_mirror_equals_the_reverse_comparison(tmp_path):
    spec = read_spec(_dataset(tmp_path))
    adata = normalise(load_dataset(spec, tmp_path))
    masks = cell_masks(adata, spec)
    ab = {r["gene"]: r for r in mirror(de_table(adata, masks["a"], masks["b"]))}
    ba = {r["gene"]: r for r in de_table(adata, masks["b"], masks["a"])}
    assert ab.keys() == ba.keys()
    for g in ab:
        assert ab[g]["score"] == pytest.approx(ba[g]["score"], abs=1e-4)
        assert ab[g]["log_fold_change"] == pytest.approx(ba[g]["log_fold_change"], abs=1e-4)
        assert ab[g]["p_value"] == pytest.approx(ba[g]["p_value"], rel=1e-4)


def test_vs_rest_only_writes_the_de_run_alone(tmp_path):
    spec = yaml.safe_load(_dataset(tmp_path).read_text())
    p = tmp_path / "rest.yaml"
    p.write_text(yaml.safe_dump({**spec, "pairwise": [], "comparisons": []}))
    de_dir, expr_dir = import_panel(p, run_id="de_run_20261204_rest", root=tmp_path,
                                    runs_root=tmp_path / "runs", translator=False)
    assert de_dir.is_dir() and expr_dir is None


def test_both_runs_or_neither(tmp_path, monkeypatch):
    spec = _dataset(tmp_path)
    real = de_runs.write_run
    calls = []

    def flaky(runs_root, manifest, results, files):
        calls.append(manifest["id"])
        if len(calls) == 2:
            raise OSError("disk full")
        return real(runs_root, manifest, results, files)

    monkeypatch.setattr(de_runs, "write_run", flaky)
    runs = tmp_path / "runs"
    with pytest.raises(OSError):
        import_panel(spec, run_id="de_run_20261204_flaky", root=tmp_path, runs_root=runs,
                     translator=False)
    assert not any(runs.iterdir())


def test_ids_may_not_contain_vs(tmp_path):
    spec = yaml.safe_load(_dataset(tmp_path).read_text())
    bad = tmp_path / "bad.yaml"
    bad.write_text(yaml.safe_dump({**spec, "cell_sets": spec["cell_sets"] + [
        {"id": "a_vs_b", "kind": "LABEL", "labelset": "cluster", "label": "A"}]}))
    with pytest.raises(DERunError, match="_vs_"):
        read_spec(bad)


def test_labels_are_read_as_written(tmp_path):
    spec, _ = _counts(tmp_path)
    cells = [f"c{i:02d}" for i in range(60)]
    pd.DataFrame({"cell": cells, "num": [3] * 30 + [10] * 30,
                  "tag": ["NA"] * 30 + ["None"] * 30}).to_csv(tmp_path / "nums.csv", index=False)
    pd.DataFrame({"cell": cells[:40], "k": [1] * 40}).to_csv(tmp_path / "gap.csv", index=False)
    adata = load_dataset({**spec, "metadata": ["nums.csv", "gap.csv"], "scope_exclude": []},
                         tmp_path)
    assert set(adata.obs["num"]) == {"3", "10"}
    assert set(adata.obs["tag"]) == {"NA", "None"}
    assert set(adata.obs["k"]) == {"1", ""}          # not "1.0"


def test_cli_reports_bad_region_cleanly(tmp_path, monkeypatch, capsys):
    from evidencell import kb_index, paths

    (tmp_path / "kb" / "graphs" / "thalamus").mkdir(parents=True)
    monkeypatch.setattr(paths, "repo_root", lambda: tmp_path)
    kb_index.clear_cache()
    try:
        rc = main([str(_dataset(tmp_path)), "--run-id", "de_run_20261204_x",
                   "--no-kb-markers", "--region-markers", "thalmus"])
    finally:
        kb_index.clear_cache()
    assert rc == 1 and "no kb/graphs region 'thalmus'" in capsys.readouterr().err
