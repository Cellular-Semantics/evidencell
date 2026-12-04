"""Cell-set nodes and dataset records under kb/datasets/{dataset_id}/ (#317).

A dataset directory holds ``dataset.yaml`` (class Dataset: accessions and the
labelsets cell sets are built from) and ``cell_sets.yaml`` (class
CellSetCollection: SELECTED_CELL_SET nodes). A cell-set node is cells chosen
by an observation, or a union of a dataset's sets; a dataset's author clusters
are a small taxonomy under kb/taxonomy/{taxonomy_id}/, never cell-set nodes.

The checks here go beyond the schema: they need the dataset's labelset kinds,
the small taxonomies and the stored runs. The pre-edit hook and qc-content
both call them. Every check returns a list of messages; empty means OK.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from evidencell import paths

SELECTED = "SELECTED_CELL_SET"
DATASET_FILE = "dataset.yaml"
CELL_SETS_FILE = "cell_sets.yaml"

# Derived kinds of a cell-set node (not stored; see set_kind).
OBSERVATION_SET = "OBSERVATION_SET"
OBSERVATION_WITHIN_CLUSTER = "OBSERVATION_WITHIN_CLUSTER"
OBSERVATION_UNION = "OBSERVATION_UNION"
CLUSTER_GROUPING = "CLUSTER_GROUPING"
_OBSERVATION_KINDS = {OBSERVATION_SET, OBSERVATION_WITHIN_CLUSTER, OBSERVATION_UNION}


class CellSetError(ValueError):
    """A cell set can't be classified against its dataset."""


# ── Reading ────────────────────────────────────────────────────────────────

def datasets_dir(root: Path | None = None) -> Path:
    return (root or paths.repo_root()) / "kb" / "datasets"


def dataset_file_kind(file_path: Path) -> str | None:
    """'dataset' or 'cell_sets' for kb/datasets/{id}/{dataset,cell_sets}.yaml, else None."""
    parts = file_path.parts
    if "kb" not in parts:
        return None
    rest = parts[parts.index("kb") + 1:]
    if len(rest) != 3 or rest[0] != "datasets":
        return None
    return {DATASET_FILE: "dataset", CELL_SETS_FILE: "cell_sets"}.get(rest[2])


def _read(path: Path) -> dict:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise CellSetError(f"can't read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise CellSetError(f"{path} does not hold a mapping.")
    return data


def labelset_kinds(dataset: dict) -> dict[str, str]:
    return {ls["name"]: ls.get("kind") for ls in dataset.get("labelsets") or []
            if isinstance(ls, dict) and ls.get("name")}


# (taxonomy dir) -> ((path, mtime_ns) stamp, term ids); one hook call may ask many times.
_TERM_CACHE: dict[str, tuple[tuple, set[str]]] = {}


def taxonomy_term_ids(taxonomy_id: str, root: Path | None = None) -> set[str] | None:
    """Ids of a small taxonomy's terms, or None when the taxonomy isn't there."""
    tax_dir = (root or paths.repo_root()) / "kb" / "taxonomy" / taxonomy_id
    if not tax_dir.is_dir():
        return None
    level_files = list(paths.iter_taxonomy_level_files(tax_dir))
    stamp = tuple((str(f), f.stat().st_mtime_ns) for f in level_files)
    cached = _TERM_CACHE.get(str(tax_dir))
    if cached is not None and cached[0] == stamp:
        return cached[1]
    ids: set[str] = set()
    for level_file in level_files:
        with paths.open_taxonomy_yaml(level_file) as fh:
            data = yaml.safe_load(fh) or {}
        ids.update(n["id"] for n in data.get("nodes") or [] if isinstance(n, dict) and n.get("id"))
    _TERM_CACHE[str(tax_dir)] = (stamp, ids)
    return ids


def iter_cell_set_nodes(root: Path | None = None):
    """(node, cell_sets.yaml path) for every cell-set node in kb/datasets."""
    base = datasets_dir(root)
    if not base.is_dir():
        return
    for path in sorted(base.glob(f"*/{CELL_SETS_FILE}")):
        for node in _read(path).get("nodes") or []:
            if isinstance(node, dict) and node.get("id"):
                yield node, path


# ── Kind ───────────────────────────────────────────────────────────────────

def _clauses(spec: dict) -> list[tuple[str, str]]:
    """(labelset, label) of a LABEL or FILTER spec; excluded sets don't count."""
    kind = spec.get("kind")
    if kind == "LABEL":
        return [(spec.get("labelset"), spec.get("label"))]
    if kind == "FILTER":
        return [(c.get("labelset"), c.get("label")) for c in spec.get("where") or []]
    return []


def _plain_kind(spec: dict, kinds: dict[str, str]) -> str:
    if spec.get("kind") == "CELL_IDS":
        return OBSERVATION_SET
    if spec.get("kind") not in ("LABEL", "FILTER"):
        raise CellSetError(f"a {spec.get('kind')} set can't be a cell-set node or a member of one.")
    used = set()
    for labelset, _ in _clauses(spec):
        if labelset not in kinds:
            raise CellSetError(f"labelset {labelset!r} is not one of the dataset's labelsets.")
        used.add(kinds[labelset])
    if "OBSERVATION" in used:
        return OBSERVATION_WITHIN_CLUSTER if "CLUSTER" in used else OBSERVATION_SET
    if used == {"CLUSTER"} and len(_clauses(spec)) == 1:
        return "CLUSTER"
    raise CellSetError(
        "a set needs an OBSERVATION labelset clause (a single cluster is a taxonomy "
        "term, and a TECHNICAL labelset only narrows another set).")


def _leaf_kinds(spec: dict, kinds: dict[str, str]) -> set[str]:
    """Kinds of a spec's non-union parts (the spec itself, or a union's members)."""
    if spec.get("kind") == "ANY_OF":
        return set().union(*(_leaf_kinds(m, kinds) for m in spec.get("members") or []))
    try:
        return {_plain_kind(spec, kinds)}
    except CellSetError:
        return set()


def set_kind(cell_set: dict, dataset: dict) -> str:
    """What a cell-set node is, from its cell_set and the dataset's labelset kinds.

    OBSERVATION_SET, OBSERVATION_WITHIN_CLUSTER (an observation restricted to
    clusters), OBSERVATION_UNION (a union with an observation member) or
    CLUSTER_GROUPING (a union of single clusters). Raises CellSetError for a
    set that can't be a node: a single cluster, a technical-only filter.
    """
    kinds = labelset_kinds(dataset)
    if cell_set.get("kind") == "ANY_OF":
        members = cell_set.get("members") or []
        if len(members) < 2:
            raise CellSetError("ANY_OF needs at least two members.")
        member_kinds = []
        for m in members:
            if m.get("kind") == "ANY_OF":
                member_kinds.append(set_kind(m, dataset))
            else:
                member_kinds.append(_plain_kind(m, kinds))
        if all(k in ("CLUSTER", CLUSTER_GROUPING) for k in member_kinds):
            return CLUSTER_GROUPING
        if all(k in _OBSERVATION_KINDS for k in member_kinds):
            return OBSERVATION_UNION
        raise CellSetError(
            "ANY_OF mixes single clusters with observation sets; restrict the "
            "observation sets to the clusters instead (FILTER plus within).")
    kind = _plain_kind(cell_set, kinds)
    if kind == "CLUSTER":
        raise CellSetError(
            f"{_clauses(cell_set)[0]} is a single cluster: it is a small-taxonomy "
            "term, not a cell-set node.")
    return kind


# ── Checks ─────────────────────────────────────────────────────────────────

def check_dataset(doc: dict, dir_name: str | None = None) -> list[str]:
    errors: list[str] = []
    if dir_name and doc.get("id") != dir_name:
        errors.append(f"id {doc.get('id')!r} must be the directory name {dir_name!r}.")
    seen: dict[str, dict] = {}
    for ls in doc.get("labelsets") or []:
        if not isinstance(ls, dict):
            continue
        name = ls.get("name")
        if name in seen:
            errors.append(f"labelset {name!r} is listed twice.")
        seen[name] = ls
    for name, ls in seen.items():
        kind = ls.get("kind")
        if kind == "OBSERVATION" and not ls.get("sources"):
            errors.append(f"labelset {name!r} is OBSERVATION: it needs sources saying "
                          "how its values were assigned.")
        within = ls.get("within_labelset")
        if within is not None:
            if kind != "CLUSTER":
                errors.append(f"labelset {name!r}: within_labelset is for CLUSTER labelsets.")
            elif (seen.get(within) or {}).get("kind") != "OBSERVATION":
                errors.append(f"labelset {name!r}: within_labelset {within!r} must be an "
                              "OBSERVATION labelset of this dataset.")
        parent = ls.get("parent_labelset")
        if parent is not None and (seen.get(parent) or {}).get("kind") != kind:
            errors.append(f"labelset {name!r}: parent_labelset {parent!r} must be a "
                          f"{kind} labelset of this dataset.")
        if ls.get("taxonomy_id") and kind != "CLUSTER":
            errors.append(f"labelset {name!r}: taxonomy_id is for CLUSTER labelsets.")
    return errors


def _all_labelsets(spec: dict) -> list[str]:
    out = [ls for ls, _ in _clauses(spec)]
    for sub in (spec.get("members") or []) + (spec.get("exclude") or []):
        out.extend(_all_labelsets(sub))
    return out


def _accessions_in(spec: dict) -> set[str]:
    out = {spec["dataset_accession"]} if spec.get("dataset_accession") else set()
    for sub in (spec.get("members") or []) + (spec.get("exclude") or []):
        out |= _accessions_in(sub)
    return out


def _cluster_terms(spec: dict, dataset: dict) -> tuple[set[str], list[str]]:
    """Small-taxonomy term ids of a spec's CLUSTER clauses; a union's are its members'."""
    by_name = {ls["name"]: ls for ls in dataset.get("labelsets") or [] if isinstance(ls, dict)}
    terms, errors = set(), []
    for member in spec.get("members") or []:
        member_terms, member_errors = _cluster_terms(member, dataset)
        terms |= member_terms
        errors += member_errors
    for labelset, label in _clauses(spec):
        ls = by_name.get(labelset) or {}
        if ls.get("kind") != "CLUSTER":
            continue
        if not ls.get("taxonomy_id"):
            errors.append(f"CLUSTER labelset {labelset!r} has no taxonomy_id.")
            continue
        terms.add(f"{ls['taxonomy_id']}:{label}")
    return terms, errors


def check_node(node: dict, dataset: dict, root: Path | None = None) -> list[str]:
    """One cell-set node against its dataset, the small taxonomies and the runs."""
    nid = node.get("id", "<no id>")
    errors: list[str] = []

    def err(msg: str) -> None:
        errors.append(f"cell set {nid!r}: {msg}")

    if node.get("definition_basis") != SELECTED:
        err(f"definition_basis must be {SELECTED} in a CellSetCollection.")
    cell_set = node.get("cell_set")
    if not isinstance(cell_set, dict):
        err("needs cell_set.")
        return errors
    if not cell_set.get("dataset_accession"):
        err("cell_set needs dataset_accession.")
    for acc in _accessions_in(cell_set):
        if acc not in (dataset.get("accessions") or []):
            err(f"dataset_accession {acc!r} is not one of the dataset's accessions.")
    kinds = labelset_kinds(dataset)
    for labelset in _all_labelsets(cell_set):
        if labelset not in kinds:
            err(f"labelset {labelset!r} is not one of the dataset's labelsets.")
    try:
        kind = set_kind(cell_set, dataset)
    except CellSetError as exc:
        err(str(exc))
        return errors

    if kind in _OBSERVATION_KINDS and not node.get("identification"):
        err(f"is an {kind}: it needs identification (how the cells were chosen, with sources).")
    basis = set((node.get("identification") or {}).get("basis") or [])
    if basis == {"ANATOMICAL_DISSECTION"} and OBSERVATION_SET in _leaf_kinds(cell_set, kinds):
        err("a whole dissection is not a cell-set node, alone or in a union: dissection "
            "evidence is counts on the clusters, and a dissection selects cells only "
            "within a cluster (within).")
    if kind == CLUSTER_GROUPING and node.get("identification"):
        err("is a grouping of clusters: it has no identification; its members say what it is.")
    if node.get("label_origin") == "DERIVED_FROM_EXPRESSION":
        err("label_origin DERIVED_FROM_EXPRESSION is for taxonomy terms only.")
    if node.get("at_source_sets"):
        err("at_source_sets belong on classical nodes, which point at this node with source_node.")

    # Every CLUSTER clause, members' included, names a small-taxonomy term;
    # within names exactly those of a non-union set.
    terms, term_errors = _cluster_terms(cell_set, dataset)
    for e in term_errors:
        err(e)
    for term in sorted(terms):
        taxonomy_id = term.split(":", 1)[0]
        known = taxonomy_term_ids(taxonomy_id, root)
        if known is None:
            err(f"small taxonomy {taxonomy_id!r} (for {term!r}) is not under kb/taxonomy/.")
        elif term not in known:
            err(f"{term!r} is not a term of small taxonomy {taxonomy_id!r}.")
    if cell_set.get("kind") == "ANY_OF":
        if node.get("within"):
            err("within is for a set restricted to clusters; state the restriction on each member.")
    else:
        within = set(node.get("within") or [])
        if within != terms:
            err(f"within must name exactly the CLUSTER clauses' terms {sorted(terms)} "
                f"(has {sorted(within)}).")

    rationale = node.get("grouping_rationale")
    if cell_set.get("kind") == "ANY_OF":
        if not isinstance(rationale, dict):
            err("an ANY_OF set needs grouping_rationale.")
        else:
            basis = set(rationale.get("basis") or [])
            if "FROM_RESULTS" in basis and not rationale.get("runs"):
                err("grouping basis FROM_RESULTS needs the runs it was decided on.")
            if "SOURCE_STATES_EQUIVALENT" in basis and not rationale.get("sources"):
                err("grouping basis SOURCE_STATES_EQUIVALENT needs the paper's sources.")
            if "CURATOR_JUDGEMENT" in basis and not (rationale.get("notes") or "").strip():
                err("grouping basis CURATOR_JUDGEMENT needs notes giving the reasoning.")
    elif rationale:
        err("grouping_rationale is for ANY_OF sets only.")

    errors.extend(f"cell set {nid!r}: {m}" for m in check_node_runs(node, dataset, root))
    return errors


def check_node_runs(node: dict, dataset: dict, root: Path | None = None) -> list[str]:
    """Each run in ``runs`` exists, is of the node's dataset and holds the node's set."""
    refs = node.get("runs") or []
    if not refs:
        return []
    from evidencell import de_runs
    from evidencell.at_runs import ATRunError, scan_runs

    base = root or paths.repo_root()
    accessions = set(dataset.get("accessions") or [])
    cell_set = node.get("cell_set") or {}
    errors: list[str] = []
    at_runs = None
    for ref in refs:
        run_id, kind = ref.get("run_id"), ref.get("kind")
        if kind == "ANNOTATION_TRANSFER":
            if at_runs is None:
                try:
                    at_runs = scan_runs(base / "kb" / "annotation_transfer_runs")
                except ATRunError as exc:
                    return [f"AT runs can't be read: {exc}"]
            run = at_runs.get(run_id)
            if run is None:
                errors.append(f"AT run {run_id!r} has no run.")
                continue
            if run.dataset_accession not in accessions:
                errors.append(f"AT run {run_id!r} is of {run.dataset_accession!r}, not this dataset.")
            label = ref.get("source_label") or (
                cell_set.get("label") if cell_set.get("kind") == "LABEL" else None)
            if not label:
                errors.append(f"AT run {run_id!r}: name the run's source_label for this set.")
            elif label not in run.all_labels():
                errors.append(f"AT run {run_id!r} has no source label {label!r}.")
        elif kind in ("DIFFERENTIAL_EXPRESSION", "EXPRESSION_COMPARISON"):
            run_dir = base / "kb" / "de_runs" / str(run_id)
            if not (run_dir / "manifest.yaml").is_file():
                errors.append(f"DE run {run_id!r} has no run.")
                continue
            if cell_set.get("kind") == "ANY_OF":
                errors.append(f"DE run {run_id!r}: an ANY_OF set is not a run cell set yet.")
                continue
            manifest, _ = de_runs.read_run(run_dir)
            if manifest.get("kind") != kind:
                errors.append(f"run {run_id!r} is a {manifest.get('kind')} run, not {kind}.")
                continue
            want = de_runs.canonical(cell_set)
            held = {de_runs.canonical(de_runs.run_cell_set_spec(manifest, cs["id"]))
                    for cs in manifest.get("cell_sets") or []}
            if want not in held:
                errors.append(f"DE run {run_id!r} holds no cell set matching this node's cell_set.")
        else:
            errors.append(f"run {run_id!r}: unknown kind {kind!r}.")
    return errors


def check_cell_set_collection(doc: dict, dataset: dict | None, dir_name: str | None = None,
                              root: Path | None = None) -> list[str]:
    if dataset is None:
        return [f"no {DATASET_FILE} beside {CELL_SETS_FILE}: cell sets are checked against "
                "their dataset's labelsets."]
    errors: list[str] = []
    if doc.get("dataset_id") != dataset.get("id"):
        errors.append(f"dataset_id {doc.get('dataset_id')!r} must be the dataset's id "
                      f"{dataset.get('id')!r}.")
    if dir_name and doc.get("dataset_id") != dir_name:
        errors.append(f"dataset_id {doc.get('dataset_id')!r} must be the directory name {dir_name!r}.")
    for node in doc.get("nodes") or []:
        if isinstance(node, dict):
            errors.extend(check_node(node, dataset, root))
    return errors


def _in_graphs(file_path: Path) -> bool:
    parts = file_path.parts
    return "kb" in parts and parts[parts.index("kb") + 1:][:1] == ("graphs",)


def check_kb_file(doc: dict, file_path: Path, root: Path | None = None) -> list[str]:
    """Hook / sweep entry point: the cell-set checks that apply to one KB file.

    kb/datasets/{id}/ files against their dataset; any file's
    at_source_sets[].source_node; and no cell-set node in a kb/graphs file."""
    errors = check_dataset_file(doc, file_path, root) + check_source_nodes(doc, root)
    if _in_graphs(file_path):
        errors += [f"node {n.get('id')!r} is a {SELECTED} node: it belongs in "
                   f"kb/datasets/{{dataset_id}}/{CELL_SETS_FILE}, not a graph file."
                   for n in doc.get("nodes") or []
                   if isinstance(n, dict) and n.get("definition_basis") == SELECTED]
    return errors


def check_dependents(doc: dict, file_path: Path, root: Path | None = None) -> list[str]:
    """For the pre-edit hook: the files that depend on this one still pass with it.

    dataset.yaml: the cell_sets.yaml beside it, checked against the new
    dataset. cell_sets.yaml: no graph's source_node names a node this edit
    removes or renames. (qc-content sweeps every file, so it needs neither.)"""
    which = dataset_file_kind(file_path)
    if which == "dataset":
        cs_path = file_path.parent / CELL_SETS_FILE
        if not cs_path.is_file():
            return []
        return [f"{CELL_SETS_FILE} beside it would fail: {m}" for m in
                check_cell_set_collection(_read(cs_path), doc, file_path.parent.name, root)]
    if which != "cell_sets" or not file_path.is_file():
        return []
    kept = {n.get("id") for n in doc.get("nodes") or [] if isinstance(n, dict)}
    removed = {n.get("id") for n in _read(file_path).get("nodes") or []
               if isinstance(n, dict) and n.get("id") not in kept}
    if not removed:
        return []
    errors = []
    graphs = (root or paths.repo_root()) / "kb" / "graphs"
    for graph in sorted(graphs.rglob("*.yaml")) if graphs.is_dir() else []:
        for node in _read(graph).get("nodes") or []:
            for entry in (node.get("at_source_sets") or []) if isinstance(node, dict) else []:
                if isinstance(entry, dict) and entry.get("source_node") in removed:
                    errors.append(f"cell set {entry['source_node']!r} is removed, but "
                                  f"{graph.relative_to(graphs.parent.parent)} node "
                                  f"{node.get('id')!r} names it as source_node.")
    return errors


def check_dataset_file(doc: dict, file_path: Path, root: Path | None = None) -> list[str]:
    """The checks for a file under kb/datasets/{id}/ (others: none)."""
    which = dataset_file_kind(file_path)
    dir_name = file_path.parent.name
    if which == "dataset":
        return check_dataset(doc, dir_name)
    if which == "cell_sets":
        ds_path = file_path.parent / DATASET_FILE
        dataset = _read(ds_path) if ds_path.is_file() else None
        return check_cell_set_collection(doc, dataset, dir_name, root)
    return []


# ── Classical nodes' at_source_sets ────────────────────────────────────────

def curated_at_source_sets(node: dict) -> list[dict]:
    """A classical node's at_source_sets without CANDIDATE entries.

    A CANDIDATE correspondence is suggested by data only, so it never feeds
    Stage B, Stage A scoring or at-coverage."""
    return [s for s in node.get("at_source_sets") or []
            if isinstance(s, dict) and s.get("basis", "LITERATURE") != "CANDIDATE"]


def check_source_nodes(doc: dict, root: Path | None = None) -> list[str]:
    """Every at_source_sets[].source_node resolves, and a LABEL set matches the entry.

    A source node is a cell-set node in kb/datasets or a small-taxonomy term
    ({taxonomy_id}:{label})."""
    wanted = [(n.get("id"), s) for n in doc.get("nodes") or [] if isinstance(n, dict)
              for s in n.get("at_source_sets") or [] if isinstance(s, dict) and s.get("source_node")]
    if not wanted:
        return []
    try:
        cell_sets = {node["id"]: node for node, _ in iter_cell_set_nodes(root)}
    except CellSetError as exc:
        return [f"cell-set nodes can't be read: {exc}"]
    errors: list[str] = []
    for node_id, entry in wanted:
        ref = entry["source_node"]
        where = f"node {node_id!r} at_source_sets {entry.get('source_label')!r}"
        target = cell_sets.get(ref)
        if target is not None:
            spec = target.get("cell_set") or {}
            if spec.get("dataset_accession") != entry.get("dataset_accession"):
                errors.append(f"{where}: source_node {ref!r} is a set of "
                              f"{spec.get('dataset_accession')}, not {entry.get('dataset_accession')}.")
            elif spec.get("kind") == "LABEL" and spec.get("label") != entry.get("source_label"):
                errors.append(f"{where}: source_node {ref!r} is label {spec.get('label')!r}, "
                              "not the entry's source_label.")
            continue
        if ":" in ref:
            taxonomy_id, label = ref.split(":", 1)
            known = taxonomy_term_ids(taxonomy_id, root)
            if known is not None and ref in known:
                if label != entry.get("source_label"):
                    errors.append(f"{where}: source_node {ref!r} is label {label!r}, "
                                  "not the entry's source_label.")
                ds_path = datasets_dir(root) / taxonomy_id / DATASET_FILE
                if not ds_path.is_file():
                    errors.append(f"{where}: small taxonomy {taxonomy_id!r} has no dataset "
                                  f"record at kb/datasets/{taxonomy_id}/{DATASET_FILE}.")
                elif entry.get("dataset_accession") not in (_read(ds_path).get("accessions") or []):
                    errors.append(f"{where}: source_node {ref!r} is a term of dataset "
                                  f"{taxonomy_id}, whose accessions don't include "
                                  f"{entry.get('dataset_accession')}.")
                continue
        errors.append(f"{where}: source_node {ref!r} is neither a cell-set node in "
                      "kb/datasets nor a small-taxonomy term.")
    return errors
