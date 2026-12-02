"""Tests for the anat_heatmap module.

Tier: fast (pure logic + a tiny temp SQLite fixture; no network/OAK/real DB).
"""

import re
import sqlite3

import pytest

from evidencell.anat_heatmap import (
    DEFAULT_MAX_ROWS,
    METRIC_COLUMNS,
    RAMP,
    HeatmapTree,
    aggregate_metric,
    ancestors_of,
    bucket_index,
    build_heatmap,
    build_heatmap_tree,
    count_rows,
    location_split,
    off_target_branches,
    find_roots,
    flatten_tree,
    load_anat_graph,
    main,
    node_depths,
    prune,
    prune_to_connected,
    render_lines,
    suggest_cutoff,
    summarize_distribution,
)

_ANSI = re.compile(r"\x1b\[[0-9;]*m")


def _strip(s: str) -> str:
    return _ANSI.sub("", s)


# ── aggregate_metric ──────────────────────────────────────────────────────────


def test_aggregate_takes_max_over_duplicate_edges():
    rows = [
        ("MBA:754", "Olfactory tubercle", 0.20),
        ("MBA:754", "Olfactory tubercle", 0.35),  # duplicate edge, higher
        ("MBA:477", "Striatum", 0.10),
    ]
    values, labels = aggregate_metric(rows)
    assert values == {"MBA:754": 0.35, "MBA:477": 0.10}
    assert labels["MBA:754"] == "Olfactory tubercle"


def test_aggregate_skips_null_values_but_keeps_label():
    rows = [("MBA:754", "Olfactory tubercle", None)]
    values, labels = aggregate_metric(rows)
    assert values == {}
    assert labels == {"MBA:754": "Olfactory tubercle"}


# ── prune_to_connected ────────────────────────────────────────────────────────


def _toy_parents():
    # 567 (Cerebrum) ─ 698 (Olf areas) ─ 754 (Olf tubercle)
    #               └─ 477 (Striatum)  ─ 754 also? keep simple: single parent
    return {
        "MBA:754": {"MBA:698"},
        "MBA:698": {"MBA:567"},
        "MBA:477": {"MBA:567"},
        "MBA:567": set(),
    }


def test_prune_adds_connecting_ancestors():
    parents = _toy_parents()
    keep = prune_to_connected({"MBA:754"}, parents)
    assert keep == {"MBA:754", "MBA:698", "MBA:567"}


def test_prune_present_with_no_parents_is_its_own_keep():
    keep = prune_to_connected({"MBA:567"}, _toy_parents())
    assert keep == {"MBA:567"}


def test_find_roots_picks_topmost_kept_nodes():
    parents = _toy_parents()
    keep = prune_to_connected({"MBA:754", "MBA:477"}, parents)
    assert find_roots(keep, parents) == {"MBA:567"}


def test_ancestors_of_walks_to_top():
    parents = _toy_parents()
    assert ancestors_of("MBA:754", parents) == {"MBA:698", "MBA:567"}
    assert ancestors_of("MBA:567", parents) == set()


# ── bucket_index ──────────────────────────────────────────────────────────────


def test_bucket_index_endpoints_and_floor():
    n = len(RAMP)
    assert bucket_index(0.0, 1.0) == 0          # zero floors to lowest
    assert bucket_index(-1.0, 1.0) == 0          # negative floors to lowest
    assert bucket_index(1.0, 1.0) == n - 1       # max hits top bucket
    assert bucket_index(0.5, 0.0) == 0           # vmax<=0 floors to lowest


def test_bucket_index_monotonic_non_decreasing():
    vmax = 1.0
    seq = [bucket_index(v / 10, vmax) for v in range(0, 11)]
    assert seq == sorted(seq)
    assert seq[0] == 0 and seq[-1] == len(RAMP) - 1


# ── render_lines ──────────────────────────────────────────────────────────────


def test_render_sorts_children_by_descending_value_and_shows_pct():
    children = {"MBA:567": {"MBA:698", "MBA:477"}}
    keep = {"MBA:567", "MBA:698", "MBA:477"}
    values = {"MBA:567": 0.5, "MBA:698": 0.35, "MBA:477": 0.10}
    labels = {
        "MBA:567": "Cerebrum",
        "MBA:698": "Olfactory areas",
        "MBA:477": "Striatum",
    }
    lines = render_lines(["MBA:567"], children, keep, values, labels, vmax=0.5)
    plain = [_strip(line) for line in lines]
    # Root first, then higher-value child before lower-value child.
    assert "Cerebrum" in plain[0]
    assert "Olfactory areas" in plain[1]
    assert "Striatum" in plain[2]
    assert "35.0%" in plain[1] and "10.0%" in plain[2]


# ── build_heatmap (temp SQLite fixture) ───────────────────────────────────────


def _make_db(path, *, metric_col="cell_ratio", with_terms=True):
    con = sqlite3.connect(path)
    con.executescript(
        f"""
        CREATE TABLE anat (
          node_id    TEXT NOT NULL,
          anat_id    TEXT NOT NULL,
          anat_label TEXT NOT NULL,
          cell_count INTEGER,
          {metric_col} REAL,
          source_ref TEXT
        );
        CREATE TABLE anat_hierarchy (
          parent_id TEXT NOT NULL,
          child_id  TEXT NOT NULL,
          PRIMARY KEY (parent_id, child_id)
        );
        """
    )
    if with_terms:
        con.executescript(
            """
            CREATE TABLE anat_terms (
              anat_id   TEXT PRIMARY KEY,
              label     TEXT NOT NULL,
              uberon_id TEXT
            );
            """
        )
        con.executemany(
            "INSERT INTO anat_terms VALUES (?,?,?)",
            [
                ("MBA:997", "brain", None),
                ("MBA:567", "Cerebrum", None),
                ("MBA:698", "Olfactory areas", None),
                ("MBA:754", "Olfactory tubercle", None),
                ("MBA:477", "Striatum", None),
                ("MBA:1009", "fiber tracts", None),
            ],
        )
    con.executemany(
        f"INSERT INTO anat (node_id, anat_id, anat_label, cell_count, {metric_col}) "
        f"VALUES (?,?,?,?,?)",
        [
            ("N1", "MBA:997", "brain", 100, 0.99),  # scaffold above Cerebrum
            ("N1", "MBA:567", "Cerebrum", 96, 0.96),  # scaffold above Cerebrum
            ("N1", "MBA:754", "Olfactory tubercle", 47, 0.35),
            ("N1", "MBA:754", "Olfactory tubercle", 51, 0.40),  # dup edge, max wins
            ("N1", "MBA:477", "Striatum", 39, 0.08),
            ("N1", "MBA:961", "Piriform area", 1, 0.01),  # below 5% cutoff
            ("N1", "MBA:1009", "fiber tracts", 10, 0.10),  # off-root branch
        ],
    )
    con.executemany(
        "INSERT INTO anat_hierarchy VALUES (?,?)",
        [
            ("MBA:997", "MBA:567"),    # brain → Cerebrum (scaffold)
            ("MBA:997", "MBA:1009"),   # brain → fiber tracts (off-root sibling)
            ("MBA:567", "MBA:698"),
            ("MBA:567", "MBA:477"),
            ("MBA:698", "MBA:754"),
            ("MBA:698", "MBA:961"),
        ],
    )
    con.commit()
    con.close()


def test_build_heatmap_prunes_below_cutoff_and_connects_ancestors(tmp_path):
    db = tmp_path / "tax.db"
    _make_db(db)
    lines = build_heatmap(db, "N1", metric="cell_ratio", cutoff=0.05, root="MBA:567")
    plain = "\n".join(_strip(line) for line in lines)
    # Header + present regions + connecting ancestors shown.
    assert "Olfactory tubercle" in plain  # 0.40 ≥ cutoff
    assert "Striatum" in plain            # 0.08 ≥ cutoff
    assert "Cerebrum" in plain            # connecting ancestor
    assert "Olfactory areas" in plain     # connecting ancestor of tubercle
    # Below-cutoff region (and its non-connecting role) dropped.
    assert "Piriform area" not in plain
    # Dup-edge max aggregation reflected in the percentage.
    assert "40.0%" in plain


def test_build_heatmap_root_drops_scaffold_but_keeps_off_root_branch(tmp_path):
    db = tmp_path / "tax.db"
    _make_db(db)
    lines = build_heatmap(db, "N1", cutoff=0.05, root="MBA:567")
    plain = [_strip(line) for line in lines]
    body = "\n".join(plain)
    # Scaffold above the chosen root is dropped (no duplicate Cerebrum subtree).
    assert "brain" not in body
    # Cerebrum appears exactly once, as a render root.
    assert sum(1 for line in plain if "Cerebrum" in line) == 1
    # The off-root branch (fiber tracts, ≥ cutoff, not under Cerebrum) survives
    # as its own root.
    assert "fiber tracts" in body


def test_build_heatmap_missing_metric_column_errors(tmp_path):
    db = tmp_path / "old.db"
    _make_db(db, metric_col="old_ratio")  # no cell_ratio column
    with pytest.raises(ValueError, match="cell_ratio"):
        build_heatmap(db, "N1")


def test_build_heatmap_unknown_node_errors(tmp_path):
    db = tmp_path / "tax.db"
    _make_db(db)
    with pytest.raises(ValueError, match="no `cell_ratio` values"):
        build_heatmap(db, "NOPE")


def test_build_heatmap_all_below_cutoff_errors(tmp_path):
    db = tmp_path / "tax.db"
    _make_db(db)
    with pytest.raises(ValueError, match="no regions clear cutoff"):
        build_heatmap(db, "N1", cutoff=1.0)


def test_metric_columns_match_documented_set():
    # The 100 µm count isn't drawn: it double-counts across neighbouring
    # regions and upstream divides it by the 10x n_cells (#224).
    assert METRIC_COLUMNS == ("cell_ratio",)


# ── flatten_tree / build_heatmap_tree ─────────────────────────────────────────


def _toy_tree():
    return HeatmapTree(
        node_id="N1",
        metric="cell_ratio",
        cutoff=0.05,
        roots=["MBA:567"],
        children={"MBA:567": {"MBA:698", "MBA:477"}, "MBA:698": {"MBA:754"}},
        keep={"MBA:567", "MBA:698", "MBA:477", "MBA:754"},
        values={"MBA:567": 0.9, "MBA:698": 0.4, "MBA:477": 0.6, "MBA:754": 0.3},
        labels={
            "MBA:567": "Cerebrum",
            "MBA:698": "Olfactory areas",
            "MBA:477": "Striatum",
            "MBA:754": "Olfactory tubercle",
        },
        vmax=0.9,
    )


def test_flatten_tree_is_dfs_with_depth_and_value_sort():
    rows = flatten_tree(_toy_tree())
    seq = [(r["depth"], r["label"]) for r in rows]
    # Root, then higher-value child (Striatum 0.6) before lower (Olf areas 0.4),
    # and Olf areas' child nested one level deeper.
    assert seq == [
        (0, "Cerebrum"),
        (1, "Striatum"),
        (1, "Olfactory areas"),
        (2, "Olfactory tubercle"),
    ]


def test_build_heatmap_tree_shapes_match_ansi_path(tmp_path):
    db = tmp_path / "tax.db"
    _make_db(db)
    tree = build_heatmap_tree(db, "N1", cutoff=0.05, root="MBA:567")
    assert tree.roots[0] == "MBA:567"
    assert "MBA:997" not in tree.keep  # scaffold dropped
    assert tree.vmax == max(tree.values.values())
    rows = flatten_tree(tree)
    labels = [r["label"] for r in rows]
    assert "Cerebrum" in labels and "fiber tracts" in labels


# ── prune / count_rows / node_depths ──────────────────────────────────────────


def test_prune_returns_empty_when_nothing_clears_cutoff():
    values = {"MBA:754": 0.02, "MBA:477": 0.01}
    roots, keep = prune(values, {}, _toy_parents(), cutoff=0.05)
    assert roots == [] and keep == set()


def test_count_rows_counts_reachable_kept_nodes():
    children = {"MBA:567": {"MBA:698", "MBA:477"}, "MBA:698": {"MBA:754"}}
    keep = {"MBA:567", "MBA:698", "MBA:477", "MBA:754"}
    assert count_rows(["MBA:567"], children, keep) == 4


def test_node_depths_counts_hops_to_root():
    parents = _toy_parents()
    keep = {"MBA:567", "MBA:698", "MBA:754", "MBA:477"}
    depths = node_depths(keep, parents)
    assert depths["MBA:567"] == 0
    assert depths["MBA:698"] == 1
    assert depths["MBA:754"] == 2
    assert depths["MBA:477"] == 1


def test_node_depths_uses_longest_path_through_dag_shortcuts():
    # The anatomy hierarchy is a DAG: a deep region also links directly to a
    # shallow scaffold node (SCAF). Depth must follow the LONGEST path (the real
    # structural embedding), not collapse through the shortcut.
    #   SCAF(0) -> A(1) -> B(2) -> DEEP(3), plus a shortcut SCAF -> DEEP.
    parents = {
        "A": {"SCAF"},
        "B": {"A"},
        "DEEP": {"B", "SCAF"},  # shortcut to scaffold would give depth 1
        "SCAF": set(),
    }
    keep = {"SCAF", "A", "B", "DEEP"}
    depths = node_depths(keep, parents)
    assert depths["DEEP"] == 3  # longest path, not 1 via the shortcut
    assert depths["DEEP"] > depths["A"]  # child deeper than its ancestor


# ── summarize_distribution / suggest_cutoff ───────────────────────────────────


def test_summarize_reports_breadth_and_recommends_cutoff(tmp_path):
    db = tmp_path / "tax.db"
    _make_db(db)
    graph = load_anat_graph(db, "N1")
    summary = summarize_distribution(graph, root="MBA:567", max_rows=28)
    assert summary["node_id"] == "N1"
    assert summary["max_region"]["id"] == "MBA:997"  # brain, 0.99 (overall max)
    # region counts increase as the cutoff falls.
    counts = summary["region_counts"]
    assert counts["0.50"] <= counts["0.05"]
    # recommended cutoff fits the row budget.
    assert summary["recommended_rows"] <= 28
    assert summary["recommended_cutoff"] in (0.5, 0.25, 0.10, 0.05, 0.02)


def test_summarize_finest_dominant_region_prefers_deeper(tmp_path):
    # Cerebrum (depth 0) and Striatum (depth 2) both ≥ 0.5; deeper wins.
    db = tmp_path / "tax.db"
    con = sqlite3.connect(db)
    con.executescript(
        """
        CREATE TABLE anat (node_id TEXT, anat_id TEXT, anat_label TEXT,
                           cell_count INTEGER, cell_ratio REAL,
                           source_ref TEXT);
        CREATE TABLE anat_hierarchy (parent_id TEXT, child_id TEXT,
                                     PRIMARY KEY(parent_id, child_id));
        """
    )
    con.executemany(
        "INSERT INTO anat (node_id, anat_id, anat_label, cell_count, cell_ratio) "
        "VALUES (?,?,?,?,?)",
        [
            ("N1", "MBA:997", "brain", 100, 0.99),
            ("N1", "MBA:567", "Cerebrum", 90, 0.90),
            ("N1", "MBA:477", "Striatum", 60, 0.60),
        ],
    )
    con.executemany(
        "INSERT INTO anat_hierarchy VALUES (?,?)",
        [("MBA:997", "MBA:567"), ("MBA:567", "MBA:477")],
    )
    con.commit()
    con.close()
    graph = load_anat_graph(db, "N1")
    summary = summarize_distribution(graph)
    assert summary["finest_dominant_region"]["id"] == "MBA:477"  # deepest ≥0.5
    assert summary["finest_dominant_region"]["depth"] == 2


def test_suggest_cutoff_tightens_when_budget_small(tmp_path):
    db = tmp_path / "tax.db"
    _make_db(db)
    graph = load_anat_graph(db, "N1")
    loose = suggest_cutoff(graph, root="MBA:567", max_rows=100)
    tight = suggest_cutoff(graph, root="MBA:567", max_rows=2)
    # A smaller row budget forces an equal-or-higher cutoff.
    assert tight >= loose


def test_build_heatmap_tree_max_rows_guard_errors(tmp_path):
    db = tmp_path / "tax.db"
    _make_db(db)
    with pytest.raises(ValueError, match="broadly distributed"):
        build_heatmap_tree(db, "N1", cutoff=0.05, root="MBA:567", max_rows=1)


# ── CLI default guard (broadly-distributed types) ─────────────────────────────


def _make_broad_db(path, *, n_regions=40):
    """A DB whose node spreads over many regions, each clearing a 5% cutoff —
    a broadly-distributed type that must trip the default row-budget guard."""
    con = sqlite3.connect(path)
    con.executescript(
        """
        CREATE TABLE anat (node_id TEXT, anat_id TEXT, anat_label TEXT,
                           cell_count INTEGER, cell_ratio REAL,
                           source_ref TEXT);
        CREATE TABLE anat_hierarchy (parent_id TEXT, child_id TEXT,
                                     PRIMARY KEY(parent_id, child_id));
        """
    )
    anat = [("N1", "MBA:567", "Cerebrum", 100, 0.90)]
    hier = []
    for i in range(n_regions):
        aid = f"MBA:{2000 + i}"
        anat.append(("N1", aid, f"region {i}", 10, 0.10))
        hier.append(("MBA:567", aid))
    con.executemany("INSERT INTO anat (node_id, anat_id, anat_label, cell_count, cell_ratio) "
        "VALUES (?,?,?,?,?)", anat)
    con.executemany("INSERT INTO anat_hierarchy VALUES (?,?)", hier)
    con.commit()
    con.close()


def test_default_max_rows_guard_is_on(tmp_path):
    # The library constant and the CLI default agree; the guard is a real budget.
    assert DEFAULT_MAX_ROWS == 28


def test_cli_figure_refuses_broad_type_by_default(tmp_path):
    pytest.importorskip("matplotlib")
    db = tmp_path / "broad.db"
    _make_broad_db(db)
    figs = tmp_path / "figs"
    # No --max-rows: the default guard must fire and no figure may be written.
    rc = main(
        ["N1", "CCN20230722", "--db", str(db), "--root", "MBA:567",
         "--figure-dir", str(figs)]
    )
    assert rc == 1
    assert not figs.exists() or not list(figs.glob("*.png"))


def test_cli_figure_max_rows_zero_disables_guard(tmp_path):
    pytest.importorskip("matplotlib")
    db = tmp_path / "broad.db"
    _make_broad_db(db)
    figs = tmp_path / "figs"
    rc = main(
        ["N1", "CCN20230722", "--db", str(db), "--root", "MBA:567",
         "--figure-dir", str(figs), "--max-rows", "0"]
    )
    assert rc == 0
    assert list(figs.glob("*.png"))


# ── figure renderer ───────────────────────────────────────────────────────────


def test_render_anat_heatmap_figure_writes_png_and_sidecar(tmp_path):
    pytest.importorskip("matplotlib")
    from evidencell.figures import render_anat_heatmap_figure

    rows = flatten_tree(_toy_tree())
    out = tmp_path / "figs"
    png, meta = render_anat_heatmap_figure(
        rows, out, "N1",
        taxonomy_id="CCN20230722", metric="cell_ratio", cutoff=0.05, vmax=0.9,
    )
    assert png.exists() and png.suffix == ".png"
    assert meta.exists()
    body = meta.read_text(encoding="utf-8")
    assert "figure_kind: anat_heatmap" in body
    assert "renderer: evidencell.figures.render_anat_heatmap_figure" in body
    # Content-hash naming: same inputs → same filename, second call is a no-op.
    png2, meta2 = render_anat_heatmap_figure(
        rows, out, "N1",
        taxonomy_id="CCN20230722", metric="cell_ratio", cutoff=0.05, vmax=0.9,
    )
    assert png2 == png and meta2 == meta


def test_render_anat_heatmap_figure_empty_rows_errors(tmp_path):
    pytest.importorskip("matplotlib")
    from evidencell.figures import render_anat_heatmap_figure

    with pytest.raises(ValueError, match="empty rows"):
        render_anat_heatmap_figure(
            [], tmp_path, "N1",
            taxonomy_id="CCN20230722", metric="cell_ratio", cutoff=0.05, vmax=1.0,
        )


# ── one spatial dataset per figure (#298) ─────────────────────────────────────

_BIG = "https://doi.org/10.1038/big"
_SMALL = "https://doi.org/10.1038/small"


def _make_two_dataset_db(path):
    """N1 measured by two datasets that disagree: the large one puts most
    cells in Striatum, the 9-cell one puts most in Olfactory tubercle with
    higher ratios everywhere (what a per-region max would wrongly pick)."""
    con = sqlite3.connect(path)
    con.executescript(
        """
        CREATE TABLE anat (node_id TEXT, anat_id TEXT, anat_label TEXT,
                           cell_count INTEGER, cell_ratio REAL,
                           source_ref TEXT);
        CREATE TABLE anat_hierarchy (parent_id TEXT, child_id TEXT,
                                     PRIMARY KEY(parent_id, child_id));
        """
    )
    con.executemany(
        "INSERT INTO anat (node_id, anat_id, anat_label, cell_count, cell_ratio, "
        "source_ref) VALUES (?,?,?,?,?,?)",
        [
            ("N1", "MBA:567", "Cerebrum", 3000, 0.95, _BIG),
            ("N1", "MBA:477", "Striatum", 2000, 0.65, _BIG),
            ("N1", "MBA:754", "Olfactory tubercle", 300, 0.10, _BIG),
            ("N1", "MBA:567", "Cerebrum", 9, 1.0, _SMALL),
            ("N1", "MBA:477", "Striatum", 2, 0.22, _SMALL),
            ("N1", "MBA:754", "Olfactory tubercle", 7, 0.78, _SMALL),
        ],
    )
    con.executemany(
        "INSERT INTO anat_hierarchy VALUES (?,?)",
        [("MBA:567", "MBA:477"), ("MBA:567", "MBA:754")],
    )
    con.commit()
    con.close()


def test_load_anat_graph_uses_one_dataset_with_most_cells(tmp_path):
    db = tmp_path / "tax.db"
    _make_two_dataset_db(db)
    graph = load_anat_graph(db, "N1")
    assert graph.dataset == _BIG
    # Registered total = count ÷ ratio (median: 2000 / 0.65), not the largest count.
    assert graph.n_cells == 3077
    # Every value comes from the large dataset; nothing from the 9-cell one.
    assert graph.values == {"MBA:567": 0.95, "MBA:477": 0.65, "MBA:754": 0.10}
    assert graph.cells_by_dataset == {_BIG: 3077, _SMALL: 9}


def test_load_anat_graph_explicit_dataset(tmp_path):
    db = tmp_path / "tax.db"
    _make_two_dataset_db(db)
    graph = load_anat_graph(db, "N1", dataset=_SMALL)
    assert graph.values["MBA:754"] == 0.78
    assert graph.n_cells == 9
    with pytest.raises(ValueError, match="no `anat` rows for dataset"):
        load_anat_graph(db, "N1", dataset="https://doi.org/10.1038/none")


def test_load_anat_graph_refuses_db_without_source_ref(tmp_path):
    db = tmp_path / "tax.db"
    con = sqlite3.connect(db)
    con.executescript(
        """
        CREATE TABLE anat (node_id TEXT, anat_id TEXT, anat_label TEXT,
                           cell_count INTEGER, cell_ratio REAL);
        CREATE TABLE anat_hierarchy (parent_id TEXT, child_id TEXT);
        INSERT INTO anat VALUES ('N1', 'MBA:567', 'Cerebrum', 10, 1.0);
        """
    )
    con.close()
    with pytest.raises(ValueError, match="source_ref"):
        load_anat_graph(db, "N1")


def test_summary_reports_dataset_and_low_count(tmp_path):
    db = tmp_path / "tax.db"
    _make_two_dataset_db(db)
    big = summarize_distribution(load_anat_graph(db, "N1"))
    assert big["dataset"] == _BIG and big["n_cells"] == 3077
    assert big["low_cell_count"] is False
    small = summarize_distribution(load_anat_graph(db, "N1", dataset=_SMALL))
    assert small["low_cell_count"] is True


def test_figure_names_its_dataset(tmp_path):
    pytest.importorskip("matplotlib")
    from evidencell.figures import render_anat_heatmap_figure

    db = tmp_path / "tax.db"
    _make_two_dataset_db(db)
    tree = build_heatmap_tree(db, "N1", cutoff=0.05)
    _, meta = render_anat_heatmap_figure(
        flatten_tree(tree), tmp_path / "figs", "N1",
        taxonomy_id="T", metric="cell_ratio", cutoff=0.05, vmax=tree.vmax,
        dataset=tree.dataset, n_cells=tree.n_cells,
    )
    body = meta.read_text(encoding="utf-8")
    assert f"dataset: {_BIG}" in body
    assert "n_cells: 3077" in body
    assert "10.1038/big, n=3077" in body  # default caption names the dataset


def test_default_dataset_skips_one_without_values(tmp_path):
    """A dataset with more cells but every ratio NULL can't be drawn; the
    default falls to the dataset that has values."""
    db = tmp_path / "tax.db"
    _make_two_dataset_db(db)
    con = sqlite3.connect(db)
    con.execute("UPDATE anat SET cell_ratio = NULL WHERE source_ref = ?", (_BIG,))
    con.commit()
    con.close()
    graph = load_anat_graph(db, "N1")
    assert graph.dataset == _SMALL
    assert graph.values["MBA:754"] == 0.78


def test_missing_ratio_recovered_from_count(tmp_path):
    """A row with a count but NULL ratio gets count ÷ the node's registered
    total in that dataset, read off the rows that have both."""
    db = tmp_path / "tax.db"
    _make_two_dataset_db(db)
    con = sqlite3.connect(db)
    # Big dataset total = 2000 / 0.65 ≈ 3077; Cerebrum's 3000 → ≈ 0.975.
    con.execute(
        "UPDATE anat SET cell_ratio = NULL WHERE source_ref = ? AND anat_id = 'MBA:567'",
        (_BIG,),
    )
    con.commit()
    con.close()
    graph = load_anat_graph(db, "N1")
    assert graph.dataset == _BIG
    assert graph.values["MBA:567"] == pytest.approx(3000 / (300 / 0.10), rel=0.05)


def test_default_dataset_skips_one_with_only_zero_ratios(tmp_path):
    """Counts with NULL ratios and zeros only on empty regions: no total can
    be recovered, so the dataset isn't drawable even though it has more cells."""
    db = tmp_path / "tax.db"
    _make_two_dataset_db(db)
    con = sqlite3.connect(db)
    con.execute("UPDATE anat SET cell_ratio = NULL WHERE source_ref = ?", (_BIG,))
    con.execute(
        "INSERT INTO anat (node_id, anat_id, anat_label, cell_count, cell_ratio, "
        "source_ref) VALUES ('N1', 'MBA:1009', 'fiber tracts', 0, 0.0, ?)",
        (_BIG,),
    )
    con.commit()
    con.close()
    assert load_anat_graph(db, "N1").dataset == _SMALL


# ── in region / within 100 µm / beyond (location_split) ───────────────────────


def _make_split_db(path):
    """N1 in one dataset, registered total 200 (count ÷ cell_ratio):
    Cerebrum ─ Striatum ─ Caudoputamen (target), Cerebrum ─ Pallidum,
    plus fiber tracts under brain."""
    con = sqlite3.connect(path)
    con.executescript(
        """
        CREATE TABLE anat (node_id TEXT, anat_id TEXT, anat_label TEXT,
                           cell_count INTEGER, cell_ratio REAL,
                           count_in_or_near_100um INTEGER, source_ref TEXT);
        CREATE TABLE anat_hierarchy (parent_id TEXT, child_id TEXT,
                                     PRIMARY KEY(parent_id, child_id));
        """
    )
    con.executemany(
        "INSERT INTO anat VALUES (?,?,?,?,?,?,?)",
        [
            ("N1", "MBA:997", "brain", 198, 0.99, 200, _BIG),
            ("N1", "MBA:567", "Cerebrum", 170, 0.85, 175, _BIG),
            ("N1", "MBA:477", "Striatum", 120, 0.60, 130, _BIG),
            ("N1", "MBA:672", "Caudoputamen", 100, 0.50, 130, _BIG),
            ("N1", "MBA:803", "Pallidum", 50, 0.25, 70, _BIG),
            ("N1", "MBA:1009", "fiber tracts", 20, 0.10, 40, _BIG),
            # another dataset: never mixed in
            ("N1", "MBA:672", "Caudoputamen", 5, 1.0, 5, _SMALL),
        ],
    )
    con.executemany(
        "INSERT INTO anat_hierarchy VALUES (?,?)",
        [
            ("MBA:997", "MBA:567"), ("MBA:997", "MBA:1009"),
            ("MBA:567", "MBA:477"), ("MBA:567", "MBA:803"),
            ("MBA:477", "MBA:672"),
        ],
    )
    con.commit()
    con.close()


def test_location_split_shares_sum_to_one_over_registered_total(tmp_path):
    db = tmp_path / "tax.db"
    _make_split_db(db)
    split = location_split(db, "N1", ["MBA:672"], dataset=_BIG)
    assert split["registered_total"] == 200
    assert split["in_region"] == 0.5
    assert split["within_100um"] == 0.15
    assert split["beyond_100um"] == 0.35
    assert split["reported_target"]["cells_in_or_within_100um"] == 130


def test_location_split_reports_target_with_most_cells_nearby(tmp_path):
    db = tmp_path / "tax.db"
    _make_split_db(db)
    split = location_split(db, "N1", ["MBA:803", "MBA:672"], dataset=_BIG)
    assert split["reported_target"]["id"] == "MBA:672"


def test_location_split_unreached_target_is_all_beyond(tmp_path):
    db = tmp_path / "tax.db"
    _make_split_db(db)
    split = location_split(db, "N1", ["MBA:999"], dataset=_BIG)
    assert split["reported_target"] is None
    assert split["beyond_100um"] == 1.0


def test_off_target_branches_name_the_shared_ancestor(tmp_path):
    db = tmp_path / "tax.db"
    _make_split_db(db)
    graph = load_anat_graph(db, "N1", dataset=_BIG)
    branches = off_target_branches(graph, "MBA:672")
    assert [b["id"] for b in branches] == ["MBA:803", "MBA:1009"]
    assert branches[0]["shared_ancestor"]["label"] == "Cerebrum"
    assert branches[1]["shared_ancestor"]["label"] == "brain"
    # The target's own lineage (Striatum, Cerebrum, brain) is not off-target.
    assert not {"MBA:477", "MBA:567", "MBA:997"} & {b["id"] for b in branches}


def test_cli_summary_with_target_adds_split(tmp_path, capsys):
    import json

    db = tmp_path / "tax.db"
    _make_split_db(db)
    assert main(["N1", "T", "--db", str(db), "--summary", "--target", "MBA:672"]) == 0
    target = json.loads(capsys.readouterr().out)["target"]
    assert target["in_region"] == 0.5
    assert target["off_target_branches"][0]["label"] == "Pallidum"


# ── review fixes on #122 ──────────────────────────────────────────────────────


def test_tied_values_order_by_id():
    """Equal values (e.g. unmeasured connectors at 0) sort by id, so rows and
    the figure's content hash don't depend on set iteration order."""
    tree = HeatmapTree(
        node_id="N1", metric="cell_ratio", cutoff=0.05, roots=["R"],
        children={"R": {"MBA:9", "MBA:10", "MBA:2"}},
        keep={"R", "MBA:9", "MBA:10", "MBA:2"},
        values={"R": 1.0, "MBA:9": 0.2, "MBA:10": 0.2, "MBA:2": 0.2},
        labels={}, vmax=1.0,
    )
    assert [r["anat_id"] for r in flatten_tree(tree)] == ["R", "MBA:10", "MBA:2", "MBA:9"]
    lines = render_lines(
        tree.roots, tree.children, tree.keep, tree.values, tree.labels, vmax=1.0
    )
    assert [line.split()[-1] for line in map(_strip, lines)] == [
        "R", "MBA:10", "MBA:2", "MBA:9"
    ]


def test_custom_caption_keeps_dataset_line_and_changes_hash(tmp_path):
    pytest.importorskip("matplotlib")
    from evidencell.figures import render_anat_heatmap_figure

    db = tmp_path / "tax.db"
    _make_two_dataset_db(db)
    tree = build_heatmap_tree(db, "N1", cutoff=0.05)
    kw = dict(
        taxonomy_id="T", metric="cell_ratio", cutoff=0.05, vmax=tree.vmax,
        dataset=tree.dataset, n_cells=tree.n_cells,
    )
    png_a, meta_a = render_anat_heatmap_figure(
        flatten_tree(tree), tmp_path / "figs", "N1", caption="A target", **kw
    )
    png_b, _ = render_anat_heatmap_figure(
        flatten_tree(tree), tmp_path / "figs", "N1", caption="B target", **kw
    )
    assert png_a != png_b
    body = meta_a.read_text(encoding="utf-8")
    assert "A target" in body and "10.1038/big, n=3077" in body


def test_terminal_view_honours_max_rows(tmp_path, capsys):
    db = tmp_path / "broad.db"
    _make_broad_db(db)
    assert main(["N1", "T", "--db", str(db), "--cutoff", "0.01"]) == 1
    assert "max_rows" in capsys.readouterr().err


def test_missing_db_is_not_created(tmp_path):
    db = tmp_path / "absent.db"
    with pytest.raises(FileNotFoundError):
        load_anat_graph(db, "N1")
    with pytest.raises(FileNotFoundError):
        location_split(db, "N1", ["MBA:1"], dataset=None)
    assert not db.exists()


def test_finest_dominant_depth_counts_unmeasured_ancestors(tmp_path):
    """Depth is taken on the connected tree: an unmeasured intermediate region
    between the root and the dominant region still counts."""
    db = tmp_path / "tax.db"
    _make_split_db(db)
    con = sqlite3.connect(db)
    con.execute("DELETE FROM anat WHERE anat_id = 'MBA:477'")  # Striatum unmeasured
    con.commit()
    con.close()
    summary = summarize_distribution(load_anat_graph(db, "N1", dataset=_BIG))
    assert summary["finest_dominant_region"]["id"] == "MBA:672"
    assert summary["finest_dominant_region"]["depth"] == 3


def test_n_cells_is_registered_total_without_root_row(tmp_path):
    """With no whole-brain row the largest count undercounts; n_cells and the
    split's registered_total agree on count ÷ ratio."""
    db = tmp_path / "tax.db"
    _make_split_db(db)
    con = sqlite3.connect(db)
    con.execute("DELETE FROM anat WHERE anat_id IN ('MBA:997', 'MBA:567')")
    con.commit()
    con.close()
    graph = load_anat_graph(db, "N1", dataset=_BIG)
    split = location_split(db, "N1", ["MBA:672"], dataset=_BIG)
    assert graph.n_cells == split["registered_total"] == 200
