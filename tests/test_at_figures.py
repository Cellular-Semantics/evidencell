"""Smoke test for the AT tree figure: Pur / Cov / F1 cell strip per node."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402

from evidencell import at_figures  # noqa: E402

LEVELS = ["subclass", "cluster"]
RANKS = {"subclass": 1, "cluster": 0}
PARENT = {"c1": "s1", "c2": "s1", "c3": "s2"}
LABELS = {"s1": "S1", "s2": "S2", "c1": "C1", "c2": "C2", "c3": "C3"}


def _row(src, level, name, node_id, n, pur, cov):
    f1 = 2 * pur * cov / (pur + cov)
    return {
        "source_label": src, "level": level, "target_name": name,
        "node_id": node_id, "n_cells": n,
        "purity": pur, "coverage": cov, "f1": f1,
    }


@pytest.fixture
def no_db(monkeypatch):
    monkeypatch.setattr(at_figures, "attach_node_ids", lambda rows, tid: None)
    monkeypatch.setattr(
        at_figures, "_rank_for_level", lambda tid, lvl: RANKS[lvl]
    )
    monkeypatch.setattr(
        at_figures,
        "lookup_parent_chain",
        lambda leaf, tid: {
            0: {"node_id": leaf, "label": LABELS[leaf]},
            1: {"node_id": PARENT[leaf], "label": LABELS[PARENT[leaf]]},
        },
    )


def test_render_tree_draws_three_cells_per_node(no_db, tmp_path, monkeypatch):
    rows = [
        _row("A", "subclass", "S1", "s1", 90, 0.5, 0.9),
        _row("A", "subclass", "S2", "s2", 10, 0.2, 0.1),
        _row("A", "cluster", "C1", "c1", 60, 0.9, 0.6),
        _row("A", "cluster", "C2", "c2", 30, 0.4, 0.3),
        _row("A", "cluster", "C3", "c3", 10, 0.1, 0.1),
        _row("B", "subclass", "S2", "s2", 40, 0.8, 1.0),
        _row("B", "cluster", "C3", "c3", 40, 0.8, 1.0),
    ]
    saved = {}
    real_close = plt.close
    monkeypatch.setattr(
        plt, "close", lambda fig: saved.setdefault("fig", fig)
    )
    out = at_figures.render_tree(
        rows, LEVELS, "TEST", out_path=tmp_path / "f.png", title="t"
    )
    assert out.exists()
    fig = saved["fig"]
    texts = [t.get_text() for ax in fig.axes for t in ax.texts]
    # Source A: S1, S2, C1, C2, C3. Source B: C3 only — S2 has the same
    # Pur / Cov as its single child, so it is pruned as redundant. → 6.
    assert sum(t.startswith("Pur ") for t in texts) == 6
    assert sum(t.startswith("Cov ") for t in texts) == 6
    assert sum(t.startswith("F1 ") for t in texts) == 6
    assert "Pur 0.90" in texts and "Cov 0.60" in texts
    # Every node patch (header + strip) stays inside its axes' y-limits.
    for ax in fig.axes[:2]:
        lo, hi = sorted(ax.get_ylim())
        for p in ax.patches:
            y0 = p.get_bbox().y0 if hasattr(p, "get_bbox") else p.get_y()
            y1 = y0 + p.get_height()
            assert lo <= y0 and y1 <= hi
    real_close(fig)


def test_text_color_follows_fill_luminance():
    assert at_figures._text_color_on((1.0, 1.0, 0.8, 1.0)) == "black"
    assert at_figures._text_color_on((0.5, 0.0, 0.15, 1.0)) == "white"
