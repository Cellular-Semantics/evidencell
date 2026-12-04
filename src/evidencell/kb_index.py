"""In-memory index over every mapping graph under kb/graphs.

The files stay the edit surface; this is a query surface derived from them.
See planning/kb_index_plan.md for the design and phasing.

Three invariants:

1. **Read-only.** Writes go to files and the index is rebuilt; nothing writes
   through it. Records hold the parsed dicts themselves, shared across every
   caller in the process -- treat them as immutable, and copy before editing.
2. **Fail closed.** A file under kb/graphs that will not parse, or whose
   top level is not a mapping, raises KbIndexError naming it. An index built
   from the files that happened to parse would answer as if it had seen them
   all.
3. **Provenance on nodes and edges.** Every record carries its source file.
   Today every edge sits in its lit endpoint's file because
   validate.structural_checks requires in-document endpoints; that is
   enforced, not chosen, so edge provenance is recorded rather than inferred.

The index is rebuilt whenever the set of files or any file's mtime changes,
so it cannot be stale relative to the files it was built from.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from evidencell import paths


class KbIndexError(RuntimeError):
    """A kb/graphs file could not be indexed, so the index cannot be trusted."""


@dataclass(frozen=True)
class NodeRecord:
    node: dict[str, Any]
    source_file: Path
    is_stub: bool


@dataclass(frozen=True)
class EdgeRecord:
    edge: dict[str, Any]
    source_file: Path


@dataclass
class KbIndex:
    # Ids map to lists: atlas stubs legitimately repeat across files, and a
    # duplicated canonical definition must stay visible so callers can reject it.
    nodes: dict[str, list[NodeRecord]] = field(default_factory=dict)
    edges: dict[str, list[EdgeRecord]] = field(default_factory=dict)
    by_lit: dict[str, list[str]] = field(default_factory=dict)
    by_region: dict[str, list[str]] = field(default_factory=dict)
    stubs_by_accession: dict[str, list[NodeRecord]] = field(default_factory=dict)
    # Cell-set nodes from kb/datasets/{dataset_id}/cell_sets.yaml (#317). Kept
    # apart from `nodes`: they are not lit types, have no region, and are
    # never mapped. Lists, so an id defined twice stays visible.
    cell_sets: dict[str, list[NodeRecord]] = field(default_factory=dict)
    files: tuple[Path, ...] = ()


def is_stub(node: dict[str, Any]) -> bool:
    """True for a local placeholder whose real record lives elsewhere.

    Two kinds exist only so edge endpoints resolve in-document (see
    validate.structural_checks): an atlas stub, recognisable from
    definition_basis ATLAS_TRANSCRIPTOMIC because canonical atlas data lives in
    kb/taxonomy/, and a lit stub, which carries its type's real
    definition_basis and so must declare itself with `reference_stub`.
    """
    return bool(node.get("reference_stub")) or node.get("definition_basis") == paths.ATLAS_BASIS


# (stamp, index); stamp is the kb dir plus (path, mtime_ns) for every file.
_CACHE: tuple[tuple, KbIndex] | None = None


def clear_cache() -> None:
    global _CACHE
    _CACHE = None


def _kb_dir() -> Path:
    # Looked up through the module so tests can monkeypatch paths.repo_root.
    return paths.repo_root() / "kb" / "graphs"


def _cell_set_files(kb_dir: Path) -> list[Path]:
    datasets = kb_dir.parent / "datasets"
    return sorted(datasets.glob("*/cell_sets.yaml")) if datasets.is_dir() else []


def get_index() -> KbIndex:
    """Return the index for the current state of kb/graphs and kb/datasets cell sets,
    rebuilding if needed."""
    global _CACHE
    kb_dir = _kb_dir()
    files = sorted(kb_dir.rglob("*.yaml")) if kb_dir.exists() else []
    cs_files = _cell_set_files(kb_dir)
    stamp = (str(kb_dir), tuple((str(f), f.stat().st_mtime_ns) for f in files + cs_files))
    if _CACHE is not None and _CACHE[0] == stamp:
        return _CACHE[1]
    index = _build(kb_dir, files)
    for cs_file in cs_files:
        for node in _load(cs_file).get("nodes") or []:
            if isinstance(node, dict) and node.get("id"):
                index.cell_sets.setdefault(node["id"], []).append(NodeRecord(node, cs_file, False))
    _CACHE = (stamp, index)
    return index


def _load(yaml_file: Path) -> dict[str, Any]:
    try:
        with yaml_file.open() as fh:
            data = yaml.safe_load(fh)
    except Exception as exc:
        raise KbIndexError(f"Cannot parse KB graph file {yaml_file}: {exc}") from exc
    if not isinstance(data, dict):
        raise KbIndexError(
            f"KB graph file {yaml_file} does not hold a mapping at the top level "
            f"(got {type(data).__name__})."
        )
    return data


def _build(kb_dir: Path, files: list[Path]) -> KbIndex:
    index = KbIndex(files=tuple(files))
    stubs: dict[str, list[NodeRecord]] = {}
    for yaml_file in files:
        data = _load(yaml_file)
        region = yaml_file.relative_to(kb_dir).parts[0]
        # Malformed entries (non-dict, missing id) are skipped rather than
        # raised: they cannot be addressed by id, and structural_checks owns them.
        for node in data.get("nodes") or []:
            if not isinstance(node, dict) or not node.get("id"):
                continue
            record = NodeRecord(node, yaml_file, is_stub(node))
            if record.is_stub:
                stubs.setdefault(node["id"], []).append(record)
                accession = node.get("cell_set_accession")
                if accession:
                    index.stubs_by_accession.setdefault(accession, []).append(record)
            else:
                index.nodes.setdefault(node["id"], []).append(record)
                region_ids = index.by_region.setdefault(region, [])
                if node["id"] not in region_ids:
                    region_ids.append(node["id"])
        for edge in data.get("edges") or []:
            if not isinstance(edge, dict) or not edge.get("id"):
                continue
            index.edges.setdefault(edge["id"], []).append(EdgeRecord(edge, yaml_file))
            lit = edge.get("lit_type")
            if lit:
                index.by_lit.setdefault(lit, []).append(edge["id"])
    # Canonical definitions first, then stubs, each in sorted-file order:
    # callers that take the first match must never get a stub when a real
    # definition exists.
    for node_id, records in stubs.items():
        index.nodes.setdefault(node_id, []).extend(records)
    return index


def region_summary(region: str) -> list[dict[str, Any]]:
    """Identity summary of every canonical node in a region, for agents that must
    decide whether a proposed type is new, an existing node, or a subtype of one.

    Region is the kb/graphs subdirectory. Carries identity fields only (name,
    synonyms, definition basis, species, CL term, parents), not properties.
    """
    index = get_index()
    root = paths.repo_root()
    out = []
    for node_id in index.by_region.get(region, []):
        record = index.nodes[node_id][0]
        node = record.node
        cl = (node.get("cl_mapping") or {})
        cl_term = cl.get("cl_term") or {}
        entry: dict[str, Any] = {
            "id": node_id,
            "name": node.get("name"),
            "definition_basis": node.get("definition_basis"),
            "file": str(record.source_file.relative_to(root)),
        }
        if syn := [s.get("term") for s in node.get("synonyms") or [] if isinstance(s, dict)]:
            entry["synonyms"] = syn
        if species := (node.get("species") or {}).get("label"):
            entry["species"] = species
        if cl_term.get("id"):
            entry["cl_mapping"] = f"{cl_term['id']} {cl_term.get('label', '')} ({cl.get('mapping_type')})"
        if parents := [p.get("parent") for p in node.get("subtype_of") or [] if isinstance(p, dict)]:
            entry["subtype_of"] = parents
        out.append(entry)
    return out


def main() -> None:
    import argparse
    import sys

    ap = argparse.ArgumentParser(prog="python -m evidencell.kb_index")
    sub = ap.add_subparsers(dest="cmd", required=True)
    reg = sub.add_parser("region", help="identity summary of a region's canonical nodes (YAML)")
    reg.add_argument("region")
    args = ap.parse_args()
    try:
        summary = region_summary(args.region)
    except KbIndexError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
    print(yaml.safe_dump(summary, sort_keys=False, allow_unicode=True, width=100), end="")


if __name__ == "__main__":
    main()
