"""Heat-map of a taxonomy node's anatomical-location distribution, painted
onto the brain anatomy ontology hierarchy.

For one taxonomy node (cluster/supertype accession) this reads the per-region
soma distribution from the taxonomy SQLite index (`anat` table), prunes the
anatomy ontology tree (`anat_hierarchy` / `anat_terms`) down to the regions
that clear a cutoff plus the ancestors needed to connect them, and renders the
tree with each region coloured by its metric value.

The core logic is factored into pure functions (aggregation, pruning, root
finding, colour bucketing, tree rendering) so it can be unit-tested without a
database and so a non-ANSI renderer can be slotted in for report figures later.

CLI:

    python -m evidencell.anat_heatmap NODE_ID TAXONOMY_ID [--cutoff 0.05]
        [--root MBA:567] [--summary [--target MBA:477 ...]]

The anatomy ontology is the one baked into the taxonomy's `anat_hierarchy` /
`anat_terms` tables at DB-build time; `--root` selects where rendering starts
(e.g. `MBA:567` Cerebrum to drop the universal brain scaffold).
"""

from __future__ import annotations

import sqlite3
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from evidencell.paths import taxonomy_db_path

__all__ = [
    "RAMP",
    "METRIC_COLUMNS",
    "AnatGraph",
    "HeatmapTree",
    "aggregate_metric",
    "prune_to_connected",
    "ancestors_of",
    "find_roots",
    "prune",
    "count_rows",
    "node_depths",
    "bucket_index",
    "flatten_tree",
    "render_lines",
    "load_anat_graph",
    "summarize_distribution",
    "location_split",
    "off_target_branches",
    "suggest_cutoff",
    "build_heatmap_tree",
    "build_heatmap",
    "main",
]

# Metric columns the tree can be coloured by: soma strictly in region. The
# 100 µm count is not drawn: a cell near a boundary counts towards every region
# within 100 µm, so values don't add up the tree, and upstream divides it by
# the 10x n_cells rather than the registered total (#224). It enters the
# summary only through `location_split`.
METRIC_COLUMNS = ("cell_ratio",)

# Default figure row budget. The CLI applies this guard by default so a
# broadly-distributed type can never render a giant figure by accident; pass
# `--max-rows 0` to opt out. The library functions keep max_rows=None
# (unlimited) so programmatic callers stay explicit.
DEFAULT_MAX_ROWS = 28

# Below this many registered cells in the chosen dataset, each cell moves a
# ratio by more than ~3%, so figures and summaries flag the count as low.
MIN_CELLS = 30

# Colour ramp: viridis-ish steps as truecolor RGB, low → high.
RAMP: list[tuple[int, int, int]] = [
    (40, 40, 80),     # very low
    (60, 60, 140),
    (40, 110, 170),
    (50, 160, 160),
    (90, 200, 120),
    (200, 210, 60),
    (240, 160, 40),
    (230, 90, 40),
    (180, 30, 40),    # highest
]

_RESET = "\x1b[0m"
_GAMMA = 0.6  # <1 expands contrast at the low end of the ramp


# ── pure logic ───────────────────────────────────────────────────────────────


def aggregate_metric(
    rows: list[tuple[str, str, float | None]],
) -> tuple[dict[str, float], dict[str, str]]:
    """Aggregate per-region metric values, taking the max over duplicate rows.

    `rows` is an iterable of ``(anat_id, anat_label, value)`` from one spatial
    dataset (callers split by `source_ref` first; never pass rows from several
    datasets). Should a region still repeat, we keep the maximum value seen
    and the last non-empty label.

    Returns ``(values, labels)`` where ``values`` maps anat_id → max value
    (regions with only NULL values are omitted) and ``labels`` maps anat_id →
    label.
    """
    values: dict[str, float] = {}
    labels: dict[str, str] = {}
    for anat_id, label, value in rows:
        if label:
            labels[anat_id] = label
        if value is not None:
            values[anat_id] = max(values.get(anat_id, 0.0), float(value))
    return values, labels


def prune_to_connected(
    present: set[str], parents: dict[str, set[str]]
) -> set[str]:
    """Expand `present` upward to include every ancestor needed to connect it.

    Walks parent links from each present node until no new ancestors are
    found. The returned set is closed under "parent of a kept node".
    """
    keep = set(present)
    frontier = set(present)
    while frontier:
        nxt: set[str] = set()
        for node in frontier:
            for parent in parents.get(node, ()):
                if parent not in keep:
                    keep.add(parent)
                    nxt.add(parent)
        frontier = nxt
    return keep


def find_roots(keep: set[str], parents: dict[str, set[str]]) -> set[str]:
    """Roots of the pruned forest: kept nodes with no kept parent."""
    return {n for n in keep if not (parents.get(n, set()) & keep)}


def ancestors_of(node: str, parents: dict[str, set[str]]) -> set[str]:
    """All proper ancestors of `node` reachable via parent links.

    Used to drop the universal scaffold above a chosen `--root`: a region
    whose only path to the natural root runs through the scaffold becomes a
    new root once the scaffold is removed, so genuine off-root branches still
    render while the scaffold above `root` does not duplicate `root`'s subtree.
    """
    seen: set[str] = set()
    frontier = set(parents.get(node, ()))
    while frontier:
        nxt: set[str] = set()
        for n in frontier:
            if n not in seen:
                seen.add(n)
                nxt |= parents.get(n, set())
        frontier = nxt
    return seen


def prune(
    values: dict[str, float],
    children: dict[str, set[str]],
    parents: dict[str, set[str]],
    cutoff: float,
    root: str | None = None,
) -> tuple[list[str], set[str]]:
    """Prune the anatomy graph to regions clearing `cutoff` + connectors.

    Pure counterpart of the pruning inside `build_heatmap_tree`: returns
    ``(ordered_roots, keep)``. ``ordered_roots`` is empty (and ``keep`` empty)
    when no region clears the cutoff. When `root` is given and kept, its proper
    ancestors are dropped so its subtree renders once.
    """
    present = {a for a, v in values.items() if v >= cutoff}
    if not present:
        return [], set()
    keep = prune_to_connected(present, parents)
    if root and root in keep:
        keep -= ancestors_of(root, parents)
    all_roots = find_roots(keep, parents)
    ordered: list[str] = []
    if root and root in keep:
        ordered.append(root)
    for r in sorted(all_roots - set(ordered), key=lambda x: (-values.get(x, 0.0), x)):
        ordered.append(r)
    return ordered, keep


def count_rows(
    roots: list[str], children: dict[str, set[str]], keep: set[str]
) -> int:
    """Number of rows a pruned forest renders to (one per kept node reached)."""
    seen: set[str] = set()
    stack = list(roots)
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(children.get(node, set()) & keep)
    return len(seen)


def node_depths(
    keep: set[str], parents: dict[str, set[str]]
) -> dict[str, int]:
    """Depth (hops to a kept root) for each kept node.

    The hierarchy is the MBA part_of tree, so each node has one path up and
    its depth is that path's length. Pass a connected set (see
    `prune_to_connected`): an ancestor missing from `keep` shortens the path.
    The longest-path rule and the `stack` cycle guard only matter for a
    hierarchy with several parents per node, such as one built with the MBA
    is_a edges this module no longer uses.
    """
    depth: dict[str, int] = {}

    def of(n: str, stack: frozenset[str]) -> int:
        if n in depth:
            return depth[n]
        kept_parents = (parents.get(n, set()) & keep) - stack
        if not kept_parents:
            depth[n] = 0
        else:
            depth[n] = 1 + max(of(p, stack | {n}) for p in kept_parents)
        return depth[n]

    for n in keep:
        of(n, frozenset())
    return depth


def bucket_index(val: float, vmax: float, n: int = len(RAMP), gamma: float = _GAMMA) -> int:
    """Map a value in [0, vmax] onto a ramp bucket index in [0, n-1].

    Non-positive values or a non-positive vmax bucket to 0 (lowest). A gamma
    < 1 expands contrast at the low end so small regions remain distinguishable.
    """
    if vmax <= 0 or val <= 0:
        return 0
    return min(n - 1, int((val / vmax) ** gamma * (n - 1)))


@dataclass
class AnatGraph:
    """Loaded anatomy data for one node, independent of any cutoff.

    Separating the DB load from pruning lets `summarize_distribution` trial
    several cutoffs without re-querying the DB.
    """

    node_id: str
    metric: str
    values: dict[str, float]   # anat_id → metric value (measured regions)
    labels: dict[str, str]
    children: dict[str, set[str]]
    parents: dict[str, set[str]]
    dataset: str | None = None  # spatial dataset DOI the values come from
    cells_by_dataset: dict[str | None, int] = field(default_factory=dict)

    @property
    def n_cells(self) -> int | None:
        """Registered cells for this node in the chosen dataset (count ÷ ratio)."""
        return self.cells_by_dataset.get(self.dataset)


@dataclass
class HeatmapTree:
    """Structured result of pruning the anatomy tree for one node.

    Carries everything a renderer (ANSI or figure) needs without touching the
    DB again. `roots` is the render order (chosen root first, then off-root
    branches by descending value).
    """

    node_id: str
    metric: str
    cutoff: float
    roots: list[str]
    children: dict[str, set[str]]
    keep: set[str]
    values: dict[str, float]
    labels: dict[str, str]
    vmax: float
    dataset: str | None = None
    n_cells: int | None = None


def dataset_caption(dataset: str | None, n_cells: int | None) -> str:
    """Short 'which data' note for figure titles: dataset DOI and cell count."""
    doi = dataset.removeprefix("https://doi.org/") if dataset else "dataset unknown"
    count = f"n={n_cells}" if n_cells is not None else "n=?"
    low = " (low count)" if n_cells is not None and n_cells < MIN_CELLS else ""
    return f"{doi}, {count}{low}"


def flatten_tree(tree: HeatmapTree) -> list[dict]:
    """DFS-flatten a HeatmapTree into render rows (same order as the ANSI walk).

    Each row is ``{"depth", "anat_id", "label", "value"}``. Children are
    ordered by descending value, then id (stable across runs, so the figure's
    content hash is too), matching `render_lines`.
    """
    rows: list[dict] = []

    def walk(aid: str, depth: int) -> None:
        rows.append(
            {
                "depth": depth,
                "anat_id": aid,
                "label": tree.labels.get(aid, aid),
                "value": tree.values.get(aid, 0.0),
            }
        )
        kids = sorted(
            tree.children.get(aid, set()) & tree.keep,
            key=lambda k: (-tree.values.get(k, 0.0), k),
        )
        for kid in kids:
            walk(kid, depth + 1)

    for root in tree.roots:
        walk(root, 0)
    return rows


def _ansi_chip(value: float, vmax: float, text: str) -> str:
    """An ANSI truecolor swatch wrapping `text`, coloured by `value`."""
    idx = bucket_index(value, vmax)
    r, g, b = RAMP[idx]
    fg = "0;0;0" if idx >= 5 else "230;230;230"
    return f"\x1b[48;2;{r};{g};{b}m\x1b[38;2;{fg}m{text}{_RESET}"


def render_lines(
    roots: list[str],
    children: dict[str, set[str]],
    keep: set[str],
    values: dict[str, float],
    labels: dict[str, str],
    *,
    vmax: float,
    secondary_metric: dict[str, float] | None = None,
) -> list[str]:
    """Render the pruned tree as ANSI lines, one per kept node.

    Children are sorted by descending metric value, then id. `secondary_metric`, when
    given, is appended in parentheses (e.g. the 100µm-soft ratio alongside the
    strict ratio).
    """
    lines: list[str] = []

    def label_of(aid: str) -> str:
        return labels.get(aid, aid)

    def walk(aid: str, prefix: str, is_last: bool) -> None:
        connector = "└─ " if is_last else "├─ "
        val = values.get(aid, 0.0)
        chip = _ansi_chip(val, vmax, f" {val * 100:5.1f}% ")
        line = f"{prefix}{connector}{chip} {label_of(aid)}"
        if secondary_metric is not None:
            line += f"  (alt {secondary_metric.get(aid, 0.0):.2f})"
        lines.append(line)
        nxt_prefix = prefix + ("   " if is_last else "│  ")
        kids = sorted(
            children.get(aid, set()) & keep,
            key=lambda k: (-values.get(k, 0.0), k),
        )
        for i, kid in enumerate(kids):
            walk(kid, nxt_prefix, i == len(kids) - 1)

    for i, root in enumerate(roots):
        walk(root, "", i == len(roots) - 1)
    return lines


def legend_line(vmax: float) -> str:
    """A one-line ANSI colour legend keyed to the ramp / vmax."""
    parts = ["legend (% cells): "]
    n = len(RAMP)
    for i, (r, g, b) in enumerate(RAMP):
        fg = "0;0;0" if i >= 5 else "230;230;230"
        edge = (i / (n - 1)) ** (1 / _GAMMA) * vmax * 100
        parts.append(
            f"\x1b[48;2;{r};{g};{b}m\x1b[38;2;{fg}m {edge:4.0f} {_RESET}"
        )
    return "".join(parts)


# ── DB access ────────────────────────────────────────────────────────────────


def _connect(db_path: Path) -> sqlite3.Connection:
    """Open the taxonomy DB read-only; a missing file is an error, never created."""
    if not Path(db_path).exists():
        raise FileNotFoundError(
            f"taxonomy DB not found: {db_path} (build it with "
            f"`just build-taxonomy-db <id>`)."
        )
    return sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)


def _table_columns(con: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in con.execute(f"PRAGMA table_info({table})")}


# Each ratio metric is a count over the node's registered total in one dataset.
_METRIC_COUNT_COLUMN = {"cell_ratio": "cell_count"}


def _registered_total(
    rows: list[tuple[str, str, float | None, int | None]],
) -> float | None:
    """The registered total behind one (node, dataset)'s ratios: count ÷ ratio,
    median over the rows that have both (they differ only by rounding)."""
    totals = sorted(c / v for _, _, v, c in rows if v and c)
    return totals[len(totals) // 2] if totals else None


def _fill_missing_ratios(
    rows: list[tuple[str, str, float | None, int | None]],
) -> list[tuple[str, str, float | None]]:
    """Recover NULL ratios in one (node, dataset) from their counts.

    Upstream rows sometimes carry a count with a NULL ratio, often on large
    rollups such as MBA:997. Within one node and dataset every ratio is
    count ÷ the same registered total, so that total is read off the rows that
    have both (median, for rounding) and the missing ratios are count ÷ total.
    With no row to read it from, NULLs stay NULL.
    """
    total = _registered_total(rows)
    if total is None:
        return [(a, label, v) for a, label, v, _ in rows]
    return [
        (a, label, v if v is not None or c is None else c / total)
        for a, label, v, c in rows
    ]


def _load_node_metric(
    con: sqlite3.Connection, node_id: str, metric: str, dataset: str | None = None
) -> tuple[dict[str, float], dict[str, str], str | None, dict[str | None, int]]:
    """Load one node's metric values from a single spatial dataset.

    A region measured by several datasets has one `anat` row per dataset
    (`source_ref`, #298); ratios are only comparable within one dataset, so a
    figure never mixes them. `dataset` picks one by DOI; by default the
    dataset with the most registered cells for this node (its largest
    `cell_count`, the root rollup) is used.

    Returns ``(values, labels, dataset, cells_by_dataset)``.
    """
    cols = _table_columns(con, "anat")
    if metric not in cols:
        available = sorted(cols & set(METRIC_COLUMNS))
        raise ValueError(
            f"metric column {metric!r} is not in the `anat` table "
            f"(available: {available or 'none'}). The taxonomy DB may predate "
            f"this column; rebuild it with `just build-taxonomy-db <id>`."
        )
    if "source_ref" not in cols:
        raise ValueError(
            "the `anat` table has no `source_ref` column, so rows from "
            "different spatial datasets can't be told apart (#298). Rebuild "
            "the taxonomy DB with `just build-taxonomy-db <id>`."
        )
    count_col = _METRIC_COUNT_COLUMN[metric]
    rows = con.execute(
        f"SELECT source_ref, anat_id, anat_label, cell_count, {metric}, {count_col} "
        f"FROM anat WHERE node_id = ?",
        (node_id,),
    ).fetchall()
    raw: dict[str | None, list[tuple[str, str, float | None, int | None]]] = defaultdict(list)
    cells: dict[str | None, int] = {}
    for ref, anat_id, label, count, value, metric_count in rows:
        raw[ref].append((anat_id, label, value, metric_count))
        cells[ref] = max(cells.get(ref, 0), count or 0)
    if not raw:
        return {}, {}, None, {}
    # A dataset's cells are its registered total (count ÷ ratio, as in every
    # ratio and in `location_split`); the largest count is only the fallback,
    # and undercounts when the dataset has no root rollup row.
    for ref, rs in raw.items():
        total = _registered_total(rs)
        if total is not None:
            cells[ref] = round(total)
    by_dataset = {ref: _fill_missing_ratios(rs) for ref, rs in raw.items()}
    if dataset is None:
        # Only datasets with a positive value for this metric can be drawn
        # (some carry counts with every ratio NULL, or only zeros on empty
        # regions, and no row to recover the total from).
        drawable = [
            r for r, rs in by_dataset.items() if any(v for _, _, v in rs)
        ] or list(by_dataset)
        chosen = max(drawable, key=lambda r: (cells[r], r or ""))
    elif dataset in by_dataset:
        chosen = dataset
    else:
        raise ValueError(
            f"node {node_id!r} has no `anat` rows for dataset {dataset!r} "
            f"(available: {sorted(str(r) for r in by_dataset)})."
        )
    values, labels = aggregate_metric(by_dataset[chosen])
    return values, labels, chosen, cells


def _load_hierarchy(
    con: sqlite3.Connection,
) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    children: dict[str, set[str]] = defaultdict(set)
    parents: dict[str, set[str]] = defaultdict(set)
    for parent_id, child_id in con.execute(
        "SELECT parent_id, child_id FROM anat_hierarchy"
    ):
        children[parent_id].add(child_id)
        parents[child_id].add(parent_id)
    return children, parents


def _load_term_labels(con: sqlite3.Connection) -> dict[str, str]:
    try:
        return {
            aid: label
            for aid, label in con.execute(
                "SELECT anat_id, label FROM anat_terms"
            )
        }
    except sqlite3.OperationalError:
        return {}


def load_anat_graph(
    db_path: Path,
    node_id: str,
    *,
    metric: str = "cell_ratio",
    dataset: str | None = None,
) -> AnatGraph:
    """Load the per-node anat values, labels, and the ontology hierarchy.

    Values come from one spatial dataset (see `_load_node_metric`).

    Raises ValueError if the metric or `source_ref` column is absent from the
    DB, the requested dataset has no rows for the node, or the node has no
    anat rows for the chosen metric.
    """
    con = _connect(db_path)
    try:
        values, labels, chosen, cells = _load_node_metric(
            con, node_id, metric, dataset
        )
        if not values:
            raise ValueError(
                f"no `{metric}` values for node {node_id!r} in {db_path} "
                f"(check the accession and that the DB is freshly built)."
            )
        children, parents = _load_hierarchy(con)
        # anat_terms gives labels for ancestor scaffold nodes not on the node's
        # own edges; node labels (from `anat`) take precedence.
        term_labels = _load_term_labels(con)
        labels = {**term_labels, **labels}
    finally:
        con.close()
    return AnatGraph(
        node_id=node_id,
        metric=metric,
        values=values,
        labels=labels,
        children=children,
        parents=parents,
        dataset=chosen,
        cells_by_dataset=cells,
    )


# Cutoffs trialled (descending) when summarising breadth / picking a row budget.
_CANDIDATE_CUTOFFS = (0.5, 0.25, 0.10, 0.05, 0.02)


def summarize_distribution(
    graph: AnatGraph,
    *,
    root: str | None = None,
    max_rows: int = DEFAULT_MAX_ROWS,
    candidate_cutoffs: tuple[float, ...] = _CANDIDATE_CUTOFFS,
) -> dict:
    """Describe how concentrated/dispersed a node's soma distribution is.

    Returns a JSON-able dict an agent can read *without* rendering a figure, to
    decide whether a heat-map is informative for identity and at what cutoff:

    - `max_region` / `finest_dominant_region` — where the cells concentrate;
      a deep region holding the majority means a focal, discriminating type,
      while only shallow (large-region) majorities mean a broad type whose
      fine localisation is not identity-informative.
    - `region_counts` — measured regions at increasing cutoffs (a high count at
      a low cutoff signals broad dispersal).
    - `figure_rows_by_cutoff` / `recommended_cutoff` — keep the figure within a
      `max_rows` budget; `recommended_cutoff` is the most detailed cutoff that
      still fits.
    """
    values = graph.values
    fixed_cutoffs = (0.05, 0.10, 0.25, 0.50)

    top_id = max(values, key=lambda k: values[k])
    region_counts = {
        f"{c:.2f}": sum(1 for v in values.values() if v >= c)
        for c in fixed_cutoffs
    }

    # Finest (deepest) region whose ratio ≥ 0.5 — a focal-localisation signal.
    depths = node_depths(prune_to_connected(set(values), graph.parents), graph.parents)
    dominant = [(depths.get(a, 0), values[a], a) for a in values if values[a] >= 0.5]
    finest_dominant = max(dominant) if dominant else None

    rows_by_cutoff: dict[str, int] = {}
    for c in candidate_cutoffs:
        roots, keep = prune(values, graph.children, graph.parents, c, root)
        rows_by_cutoff[f"{c:.2f}"] = count_rows(roots, graph.children, keep)

    # Recommended: most detailed (lowest) cutoff whose figure fits the budget.
    recommended = max(candidate_cutoffs)
    for c in sorted(candidate_cutoffs):
        if rows_by_cutoff[f"{c:.2f}"] <= max_rows:
            recommended = c
            break

    n_cells = graph.n_cells
    return {
        "node_id": graph.node_id,
        "metric": graph.metric,
        "dataset": graph.dataset,
        "n_cells": n_cells,
        "low_cell_count": n_cells is not None and n_cells < MIN_CELLS,
        "cells_by_dataset": {str(k): v for k, v in graph.cells_by_dataset.items()},
        "n_measured_regions": len(values),
        "max_region": {
            "id": top_id, "label": graph.labels.get(top_id, top_id),
            "ratio": round(values[top_id], 4),
        },
        "finest_dominant_region": (
            None if finest_dominant is None else {
                "id": finest_dominant[2],
                "label": graph.labels.get(finest_dominant[2], finest_dominant[2]),
                "ratio": round(finest_dominant[1], 4),
                "depth": finest_dominant[0],
            }
        ),
        "region_counts": region_counts,
        "figure_rows_by_cutoff": rows_by_cutoff,
        "recommended_cutoff": recommended,
        "recommended_rows": rows_by_cutoff[f"{recommended:.2f}"],
        "max_rows_budget": max_rows,
    }


def suggest_cutoff(
    graph: AnatGraph,
    *,
    root: str | None = None,
    max_rows: int = DEFAULT_MAX_ROWS,
    candidate_cutoffs: tuple[float, ...] = _CANDIDATE_CUTOFFS,
) -> float:
    """The most detailed cutoff keeping the figure within `max_rows`."""
    summary = summarize_distribution(
        graph, root=root, max_rows=max_rows, candidate_cutoffs=candidate_cutoffs
    )
    return summary["recommended_cutoff"]


def build_heatmap_tree(
    db_path: Path,
    node_id: str,
    *,
    metric: str = "cell_ratio",
    cutoff: float = 0.05,
    root: str | None = None,
    max_rows: int | None = None,
    dataset: str | None = None,
) -> HeatmapTree:
    """Load and prune the anatomy tree for one node into a HeatmapTree.

    Values come from one spatial dataset (`dataset` DOI, or by default the one
    with the most cells for the node).

    Raises ValueError if the node has no anat rows for the chosen metric, if the
    metric column is absent from the DB, if no region clears the cutoff, or if
    `max_rows` is set and the pruned tree exceeds it (a too-low cutoff for a
    broadly-distributed type — raise rather than emit a giant figure).
    """
    graph = load_anat_graph(db_path, node_id, metric=metric, dataset=dataset)
    ordered, keep = prune(graph.values, graph.children, graph.parents, cutoff, root)
    if not ordered:
        raise ValueError(
            f"no regions clear cutoff {cutoff} for node {node_id!r} "
            f"(max {metric} = {max(graph.values.values()):.3f})."
        )

    n_rows = count_rows(ordered, graph.children, keep)
    if max_rows is not None and n_rows > max_rows:
        raise ValueError(
            f"pruned tree has {n_rows} rows (> max_rows {max_rows}) for node "
            f"{node_id!r} at cutoff {cutoff} — this type is broadly distributed; "
            f"raise --cutoff (see `summarize_distribution` for a recommendation) "
            f"or accept that fine soma localisation is not identity-informative."
        )

    return HeatmapTree(
        node_id=node_id,
        metric=metric,
        cutoff=cutoff,
        roots=ordered,
        children=graph.children,
        keep=keep,
        values=graph.values,
        labels=graph.labels,
        vmax=max(graph.values.values()),
        dataset=graph.dataset,
        n_cells=graph.n_cells,
    )


def build_heatmap(
    db_path: Path,
    node_id: str,
    *,
    metric: str = "cell_ratio",
    cutoff: float = 0.05,
    root: str | None = None,
    dataset: str | None = None,
    max_rows: int | None = None,
) -> list[str]:
    """Build the heat-map for one node as ANSI text lines.

    `max_rows` guards against a giant tree as in `build_heatmap_tree`.
    """
    tree = build_heatmap_tree(
        db_path, node_id, metric=metric, cutoff=cutoff, root=root,
        max_rows=max_rows, dataset=dataset,
    )
    header = (
        f"{tree.node_id} — anatomy heat-map "
        f"({tree.metric} ≥ {tree.cutoff * 100:.0f}%; "
        f"{dataset_caption(tree.dataset, tree.n_cells)})"
    )
    return [header, "", legend_line(tree.vmax), ""] + render_lines(
        tree.roots,
        tree.children,
        tree.keep,
        tree.values,
        tree.labels,
        vmax=tree.vmax,
    )


def location_split(
    db_path: Path,
    node_id: str,
    targets: list[str],
    *,
    dataset: str | None,
) -> dict | None:
    """Split a node's cells between a target region, its 100 µm margin, and
    elsewhere, in one spatial dataset.

    `targets` are the MBA terms the mapping queried (the curator's soma
    location). As in Stage A, the target term with the most cells in or within
    100 µm is the one reported. All three shares are over the node's
    registered total in `dataset` (count ÷ `cell_ratio`, the denominator the
    heat map uses), so they sum to 1:

    - `in_region` — soma strictly in the target;
    - `within_100um` — soma outside it but within 100 µm (boundary scatter or
      registration error);
    - `beyond_100um` — the rest; `off_target_branches` says where they are.

    Returns None when the dataset has no rows the total can be read from.
    Raises ValueError if the DB lacks `count_in_or_near_100um`.
    """
    con = _connect(db_path)
    try:
        if "count_in_or_near_100um" not in _table_columns(con, "anat"):
            raise ValueError(
                "the `anat` table has no `count_in_or_near_100um` column; "
                "rebuild the taxonomy DB with `just build-taxonomy-db <id>`."
            )
        rows = con.execute(
            "SELECT anat_id, anat_label, cell_count, cell_ratio, "
            "count_in_or_near_100um FROM anat "
            "WHERE node_id = ? AND source_ref IS ?",
            (node_id, dataset),
        ).fetchall()
    finally:
        con.close()
    total = _registered_total([(a, lab, v, c) for a, lab, c, v, _ in rows])
    if total is None:
        return None
    strict: dict[str, int] = defaultdict(int)
    near: dict[str, int] = defaultdict(int)
    labels: dict[str, str] = {}
    for anat_id, label, count, _, count_100 in rows:
        if anat_id in targets:
            strict[anat_id] = max(strict[anat_id], count or 0)
            near[anat_id] = max(near[anat_id], count_100 or 0, count or 0)
            labels[anat_id] = label
    if near:
        target = max(near, key=lambda a: (near[a], strict[a], a))
        in_region = strict[target] / total
        within = (near[target] - strict[target]) / total
    else:
        target, in_region, within = None, 0.0, 0.0
    return {
        "targets": list(targets),
        "reported_target": None if target is None else {
            "id": target, "label": labels[target],
            "cells_in_region": strict[target],
            "cells_in_or_within_100um": near[target],
        },
        "registered_total": round(total),
        "in_region": round(in_region, 4),
        "within_100um": round(within, 4),
        "beyond_100um": round(max(0.0, 1.0 - in_region - within), 4),
    }


def off_target_branches(
    graph: AnatGraph, target: str, *, min_ratio: float = 0.05, limit: int = 5
) -> list[dict]:
    """The largest regions outside `target`'s branch of the part_of tree.

    A branch is headed by a region that is neither the target, one of its
    ancestors, nor one of its descendants, and whose parent is an ancestor of
    the target; `shared_ancestor` is that parent — the lowest region holding
    both, a coarse measure of how far away the branch is. A branch's ratio is
    its head's (strict in region, so it includes any cells within 100 µm of the
    target), or its largest measured member when the head isn't measured.
    """
    lineage = ancestors_of(target, graph.parents) | {target}
    branches: dict[str, float] = {}
    for region, value in graph.values.items():
        if region in lineage or target in ancestors_of(region, graph.parents):
            continue
        head = region
        while True:
            up = [p for p in graph.parents.get(head, ()) if p not in lineage]
            if not up:
                break
            head = up[0]
        if not graph.parents.get(head):
            continue  # disconnected from the target's tree
        branches[head] = max(branches.get(head, 0.0), graph.values.get(head, value))
    depths = node_depths(
        prune_to_connected(set(graph.values) | lineage | set(branches), graph.parents),
        graph.parents,
    )
    out = []
    for head, ratio in sorted(branches.items(), key=lambda kv: -kv[1]):
        if ratio < min_ratio or len(out) == limit:
            break
        shared = next(iter(graph.parents[head]))
        out.append({
            "id": head,
            "label": graph.labels.get(head, head),
            "ratio": round(ratio, 4),
            "shared_ancestor": {
                "id": shared,
                "label": graph.labels.get(shared, shared),
                "depth": depths.get(shared, 0),
            },
        })
    return out


# ── CLI ──────────────────────────────────────────────────────────────────────


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(
        prog="python -m evidencell.anat_heatmap",
        description=(
            "Render an ANSI heat-map of a taxonomy node's anatomical-location "
            "distribution painted onto the brain anatomy ontology hierarchy."
        ),
    )
    parser.add_argument("node_id", help="Taxonomy cluster/supertype accession.")
    parser.add_argument(
        "taxonomy_id",
        help="Taxonomy id; resolves the SQLite DB path under kb/taxonomy/.",
    )
    parser.add_argument(
        "--cutoff",
        type=float,
        default=0.05,
        help="Metric threshold for a region to be shown. Default 0.05 (5%%).",
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Ontology node to start rendering from (e.g. MBA:567 Cerebrum).",
    )
    parser.add_argument(
        "--dataset",
        default=None,
        help=(
            "Spatial dataset DOI to draw from (anat.source_ref). Default: the "
            "dataset with the most registered cells for the node. A figure "
            "never mixes datasets."
        ),
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=None,
        help="Override the taxonomy DB path (default: derived from taxonomy_id).",
    )
    parser.add_argument(
        "--figure-dir",
        type=Path,
        default=None,
        help=(
            "Render a PNG report figure (+ .meta.yaml sidecar) into this "
            "directory instead of printing ANSI. Filename is content-hashed."
        ),
    )
    parser.add_argument(
        "--caption",
        default=None,
        help="Caption/title override for the PNG figure.",
    )
    parser.add_argument(
        "--max-rows",
        type=int,
        default=DEFAULT_MAX_ROWS,
        help=(
            f"Refuse to render if the pruned tree exceeds this many rows "
            f"(guards against giant figures for broadly-distributed types). "
            f"Default {DEFAULT_MAX_ROWS}; pass 0 to disable the guard."
        ),
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help=(
            "Emit distribution-breadth JSON (max/finest region, region counts, "
            "rows-by-cutoff, recommended cutoff) instead of rendering. Use this "
            "to decide whether a heat-map is informative and at what cutoff."
        ),
    )
    parser.add_argument(
        "--target",
        action="append",
        default=None,
        help=(
            "With --summary: an MBA term the mapping queried (repeatable). Adds "
            "the in-region / within-100µm / beyond split and the off-target "
            "branches."
        ),
    )
    args = parser.parse_args(argv)

    db_path = args.db or taxonomy_db_path(args.taxonomy_id)
    if not db_path.exists():
        parser.error(f"taxonomy DB not found: {db_path}")

    if args.summary:
        import json

        try:
            graph = load_anat_graph(
                db_path, args.node_id, metric="cell_ratio", dataset=args.dataset
            )
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        # Summary always needs a positive budget to recommend a cutoff; a
        # disabled guard (0) falls back to the default budget for the advice.
        summary = summarize_distribution(
            graph,
            root=args.root,
            max_rows=args.max_rows if args.max_rows > 0 else DEFAULT_MAX_ROWS,
        )
        if args.target:
            try:
                split = location_split(
                    db_path, args.node_id, args.target, dataset=graph.dataset
                )
            except ValueError as exc:
                print(f"error: {exc}", file=sys.stderr)
                return 1
            if split is not None and split["reported_target"] is not None:
                split["off_target_branches"] = off_target_branches(
                    graph, split["reported_target"]["id"]
                )
            summary["target"] = split
        print(json.dumps(summary, indent=2))
        return 0

    if args.figure_dir is not None:
        from evidencell.figures import render_anat_heatmap_figure

        try:
            tree = build_heatmap_tree(
                db_path,
                args.node_id,
                metric="cell_ratio",
                cutoff=args.cutoff,
                root=args.root,
                max_rows=args.max_rows if args.max_rows > 0 else None,
                dataset=args.dataset,
            )
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        png_path, meta_path = render_anat_heatmap_figure(
            flatten_tree(tree),
            args.figure_dir,
            args.node_id,
            taxonomy_id=args.taxonomy_id,
            metric="cell_ratio",
            cutoff=args.cutoff,
            vmax=tree.vmax,
            caption=args.caption,
            dataset=tree.dataset,
            n_cells=tree.n_cells,
        )
        print(png_path)
        print(meta_path)
        return 0

    try:
        lines = build_heatmap(
            db_path,
            args.node_id,
            metric="cell_ratio",
            cutoff=args.cutoff,
            root=args.root,
            dataset=args.dataset,
            max_rows=args.max_rows if args.max_rows > 0 else None,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
