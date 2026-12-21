"""Facts for the paper-style report beyond the per-edge dump (#310).

``render.extract_node_facts`` calls these to give the synthesis subagent
what the report's Abstract, Introduction ("Available data") and marker
table need, so the agent reads them instead of deriving them:

- every source on every property of the classical node, with the fields that
  say how good it is (``marker_type``, method, scope, DE fields, support);
- a per-marker reliability summary;
- morphology and electrophysiology, with their sources;
- the DE comparisons in stored runs that touch a candidate (``de_matrix``);
- a per-edge ``evidence_matrix``: which lines of evidence exist for that
  candidate and their mechanical reading (soma fractions, marker
  alignments, AT, DE). The at-a-glance table in the Abstract is written
  from it and checked against it;
- an ``available_data`` inventory, with the gaps stated.

Everything here is read from the KB, the AT run store and the DE run store.
Nothing is inferred. A store that can't be read raises (node access
principle 5).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Iterator
from pathlib import Path

from evidencell.gene_identity import marker_display

#: Node marker lists and the role each takes in facts.
MARKER_SLOTS = (
    ("defining_markers", "defining marker"),
    ("negative_markers", "negative marker"),
    ("neuropeptides", "neuropeptide"),
)

#: Non-transcriptomic property profiles on a classical node.
MODALITY_SLOTS = ("morphology", "electrophysiology")

#: MarkerSource fields copied into facts when populated.
_SOURCE_FIELDS = (
    "marker_type", "method", "scope", "evidence_type", "de_ranking", "support",
    "quote_key", "notes",
)


def node_property_sources(node: dict) -> Iterator[tuple[str, dict]]:
    """``(used_for, source)`` for every source on a classical node's
    properties, in report order: location, NT, markers, neuropeptides,
    morphology, electrophysiology, subtype_of, at_source_sets, synonyms.

    The one walk over node sources: the reference index, quote collection and
    the facts below all use it, so a property added here reaches all three.
    """
    for loc in node.get("anatomical_location") or []:
        for src in loc.get("sources") or []:
            yield "soma location", src
    for src in (node.get("nt_type") or {}).get("sources") or []:
        yield "neurotransmitter type", src
    for slot, role in MARKER_SLOTS:
        for m in node.get(slot) or []:
            for src in m.get("sources") or []:
                yield f"{marker_display(m)} {role}", src
    for slot in MODALITY_SLOTS:
        for src in (node.get(slot) or {}).get("sources") or []:
            yield slot, src
    for sub in node.get("subtype_of") or []:
        for src in sub.get("sources") or []:
            yield f"subtype of {sub.get('parent', '')}".strip(), src
    for ats in node.get("at_source_sets") or []:
        for src in ats.get("sources") or []:
            yield "annotation-transfer source set", src
    for syn in node.get("synonyms") or []:
        for src in syn.get("sources") or []:
            yield "synonym", src


def source_fact(src: dict, ref_label: Callable[[str], str]) -> dict:
    """A property source as facts: its ``[n]`` label plus populated fields."""
    out: dict = {"ref_label": ref_label(src["ref"]) if src.get("ref") else ""}
    for key in _SOURCE_FIELDS:
        val = src.get(key)
        if val not in (None, "", [], {}):
            out[key] = val.strip() if isinstance(val, str) else val
    for key in ("cell_set", "comparator_set"):
        if src.get(key):
            out[key] = src[key]
    return out


def marker_reliability(marker: dict) -> dict:
    """How a marker assertion is supported, counted from its sources.

    Literature and DE sources are counted apart: DE describes the atlas
    side and never stands alone. ``detection`` names the literature
    marker types present (``NOT_STATED`` only when no source states an
    assay); ``refuting_sources`` counts sources with ``support: REFUTE``.
    """
    lit = [s for s in marker.get("sources") or [] if not s.get("evidence_type")]
    de = [s for s in marker.get("sources") or [] if s.get("evidence_type")]
    by_type = Counter(s.get("marker_type") or "UNRECORDED" for s in lit)
    stated = sorted(t for t in by_type if t not in ("NOT_STATED", "UNRECORDED"))
    return {
        "literature_sources": len(lit),
        "by_marker_type": dict(sorted(by_type.items())),
        "detection": "+".join(stated) if stated else ("NOT_STATED" if lit else "NONE"),
        "de_sources": len(de),
        "refuting_sources": sum(1 for s in marker.get("sources") or []
                                if s.get("support") == "REFUTE"),
    }


def marker_facts(marker: dict, ref_label: Callable[[str], str]) -> dict:
    """One classical marker: display name, gene, sources and reliability."""
    srcs = marker.get("sources") or []
    out: dict = {
        "marker": marker_display(marker),
        "symbol": marker.get("symbol", ""),
        "ncbi_gene_id": marker.get("ncbi_gene_id", ""),
        "refs": [ref_label(s["ref"]) for s in srcs if s.get("ref")],
        "sources": [source_fact(s, ref_label) for s in srcs],
        "reliability": marker_reliability(marker),
    }
    if marker.get("modifier"):
        out["modifier"] = marker["modifier"]
    return out


def modality_facts(profile: dict | None, ref_label: Callable[[str], str]) -> dict | None:
    """A morphology / electrophysiology profile with its sources, or None."""
    if not profile:
        return None
    return {
        "description": (profile.get("description") or "").strip(),
        "sources": [source_fact(s, ref_label) for s in profile.get("sources") or []],
    }


# ── Differential expression ──────────────────────────────────────────────────


def de_matrix(node: dict, accessions: list[str], runs_root: Path | None = None) -> list[dict]:
    """Every stored DE comparison whose foreground is one of ``accessions``,
    with the row of each of the node's markers in it.

    A marker's entry gives ``rank_score`` / ``rank_log_fold_change`` (None:
    not in that ranking's top N, which is not absence of expression) and the
    values. ``NOT_IN_ROWS``: the gene is in neither ranking's top N.
    ``NO_GENE_ID``: the marker has no ``ncbi_gene_id``, so its row can't be
    found. Comparisons are ordered by foreground accession, then run, then
    comparison id.
    """
    from evidencell import de_runs

    wanted = set(accessions)
    markers = [(role, m) for slot, role in MARKER_SLOTS for m in node.get(slot) or []]
    out: list[dict] = []
    for run_dir in de_runs.run_dirs(runs_root):
        manifest, results = de_runs.checked_run(run_dir)
        if manifest.get("kind", de_runs.DE) != de_runs.DE:
            continue
        sets = {cs["id"]: cs for cs in manifest.get("cell_sets") or []}
        by_cmp = {r["comparison"]: r for r in results.get("comparisons") or []}
        params = manifest.get("parameters") or {}
        for c in manifest.get("comparisons") or []:
            fg, bg = sets[c["foreground"]], sets[c["background"]]
            if fg.get("accession") not in wanted:
                continue
            result = by_cmp.get(c["id"], {})
            rows = {g.get("ncbi_gene_id"): g for g in result.get("genes") or []
                    if g.get("ncbi_gene_id")}
            out.append({
                "run_id": manifest["id"],
                "comparison_id": c["id"],
                "dataset": (manifest.get("scope") or {}).get("dataset_name", ""),
                "dataset_accession": (manifest.get("scope") or {}).get("dataset_accession", ""),
                "foreground": {"label": fg.get("label", ""), "accession": fg.get("accession", "")},
                "background": {"kind": bg.get("kind", ""), "label": bg.get("label", ""),
                               "accession": bg.get("accession", "")},
                "method": result.get("method", ""),
                "fellback": bool(result.get("fellback")),
                "rankings_fetched": params.get("rankings_fetched", []),
                "limit_per_ranking": params.get("limit_per_ranking"),
                "markers": [_de_marker_row(role, m, rows) for role, m in markers],
            })
    return sorted(out, key=lambda r: (r["foreground"]["accession"], r["run_id"], r["comparison_id"]))


def _de_marker_row(role: str, marker: dict, rows: dict) -> dict:
    entry = {"marker": marker_display(marker), "role": role}
    ncbi = marker.get("ncbi_gene_id")
    if not ncbi:
        return {**entry, "status": "NO_GENE_ID"}
    row = rows.get(ncbi)
    if row is None:
        return {**entry, "status": "NOT_IN_ROWS"}
    return {**entry, "status": "RANKED",
            **{k: row.get(k) for k in ("rank_score", "rank_log_fold_change",
                                       "log_fold_change", "score", "p_value")}}


# ── Evidence matrix ──────────────────────────────────────────────────────────


def evidence_matrix(edge: dict, accession: str, de_rows: list[dict]) -> dict:
    """The lines of evidence for one candidate and their mechanical reading.

    ``soma``: Stage A region fractions and the location comparison's
    alignment. ``markers``: comparison alignments per marker and their
    counts. ``annotation_transfer``: per AT evidence item, its support and
    the levels at which this candidate is the best target, plus Stage A's
    ``at_signal``. ``differential_expression``: the DE comparisons with
    this candidate as foreground. ``literature``: LITERATURE evidence items
    by support. ``other_evidence``: any other evidence type by support.
    A line with no data is present with ``available: False``.
    """
    ds = edge.get("discovery_score") or {}
    comps = edge.get("property_comparisons") or []

    loc = next((c for c in comps if c.get("property") == "location"), None)
    soma = {
        "available": loc is not None or ds.get("region_fraction") is not None,
        "region_fraction": ds.get("region_fraction"),
        "region_fraction_100um": ds.get("region_fraction_100um"),
        "region_evidence": ds.get("region_evidence"),
        "alignment": (loc or {}).get("alignment"),
    }

    per_marker = {
        c["property"]: c.get("alignment") for c in comps
        if str(c.get("property", "")).startswith(("marker_", "negative_marker_", "neuropeptide_"))
    }
    markers = {
        "available": bool(per_marker),
        "alignments": per_marker,
        "counts": dict(sorted(Counter(per_marker.values()).items())),
    }

    at_items = []
    for ev in edge.get("evidence") or []:
        if ev.get("evidence_type") != "ANNOTATION_TRANSFER":
            continue
        levels = ev.get("metrics_by_level") or []
        at_items.append({
            "run_ref": ev.get("run_ref", ""),
            "source_cluster_label": ev.get("source_cluster_label", ""),
            "supports": ev.get("supports", ""),
            "query_normalization": ev.get("query_normalization", ""),
            "best_f1_score": ev.get("best_f1_score"),
            "best_target_here_at": [m.get("taxonomy_level") for m in levels
                                    if m.get("best_target_accession") == accession],
        })
    at = {"available": bool(at_items) or bool(ds.get("at_signal")),
          "items": at_items, "at_signal": ds.get("at_signal")}

    de = {"available": bool(de_rows),
          "comparisons": [{"run_id": r["run_id"], "comparison_id": r["comparison_id"],
                           "background": r["background"]} for r in de_rows]}

    lit = Counter(ev.get("supports", "") for ev in edge.get("evidence") or []
                  if ev.get("evidence_type") == "LITERATURE")
    other = Counter(f"{ev.get('evidence_type')}:{ev.get('supports', '')}"
                    for ev in edge.get("evidence") or []
                    if ev.get("evidence_type") not in ("LITERATURE", "ANNOTATION_TRANSFER"))
    return {
        "soma": soma,
        "markers": markers,
        "annotation_transfer": at,
        "differential_expression": de,
        "literature": {"available": bool(lit), "by_support": dict(sorted(lit.items()))},
        "other_evidence": dict(sorted(other.items())),
    }


# ── Available data ───────────────────────────────────────────────────────────


def available_data(
    node: dict,
    ref_label: Callable[[str], str],
    taxonomy_ids: list[str],
    de_rows: list[dict],
    edges: list[dict],
    *,
    at_runs_root: Path | None = None,
) -> dict:
    """What the KB holds for this type, with references, and the gaps.

    ``literature``: ``[n]`` labels per property. ``marker_sources``: counts
    of literature marker sources by ``marker_type``, the markers whose
    literature sources state no assay (``no_assay_stated``) and the markers
    with no literature source at all (``no_source``). ``annotation_transfer``: each
    declared ``at_source_sets`` entry and, per target taxonomy,
    ``resolve_source``'s status and run. ``differential_expression``: the
    stored runs touching a candidate. ``soma_location``: candidates with
    Stage A region fractions. ``modalities``: morphology /
    electrophysiology presence and source labels. ``gaps``: plain-language
    list of what is missing.
    """
    from evidencell.at_metrics import resolve_source

    literature: dict[str, list[str]] = {}
    for used_for, src in node_property_sources(node):
        if src.get("ref") and not src.get("evidence_type"):
            label = ref_label(src["ref"])
            bucket = literature.setdefault(used_for, [])
            if label not in bucket:
                bucket.append(label)

    by_type: Counter = Counter()
    unstated: list[str] = []
    unsourced: list[str] = []
    for slot, _role in MARKER_SLOTS:
        for m in node.get(slot) or []:
            rel = marker_reliability(m)
            by_type.update(rel["by_marker_type"])
            if rel["detection"] == "NOT_STATED":
                unstated.append(marker_display(m))
            elif rel["detection"] == "NONE":
                unsourced.append(marker_display(m))

    at_sets = []
    for ats in node.get("at_source_sets") or []:
        runs = {}
        for tid in taxonomy_ids:
            res = resolve_source(ats.get("dataset_accession", ""), tid,
                                 ats.get("source_label", ""), runs_root=at_runs_root)
            runs[tid] = {"status": res.get("status"), "run_ref": res.get("run_ref")}
        at_sets.append({
            "dataset_accession": ats.get("dataset_accession", ""),
            "source_label": ats.get("source_label", ""),
            "correspondence": ats.get("correspondence", ""),
            "refs": list(dict.fromkeys(ref_label(s["ref"]) for s in ats.get("sources") or []
                                       if s.get("ref"))),
            "runs": runs,
        })

    modalities = {
        slot: {"present": bool(node.get(slot)),
               "refs": literature.get(slot, [])}
        for slot in MODALITY_SLOTS
    }
    soma_candidates = sum(1 for e in edges
                          if (e.get("discovery_score") or {}).get("region_fraction") is not None)
    de_runs_touching = sorted({r["run_id"] for r in de_rows})

    gaps = []
    if not at_sets:
        gaps.append("no annotation-transfer source set declared (at_source_sets)")
    for s in at_sets:
        for tid, r in s["runs"].items():
            if r["status"] != "RESOLVED":
                gaps.append(f"AT source {s['dataset_accession']} / {s['source_label']}: "
                            f"{r['status']} on {tid}")
    if not de_runs_touching:
        gaps.append("no stored DE run has any candidate as foreground")
    for slot in MODALITY_SLOTS:
        if not modalities[slot]["present"]:
            gaps.append(f"no {slot} recorded on the node")
    if unstated:
        gaps.append("markers whose literature sources state no assay: " + ", ".join(unstated))
    if unsourced:
        gaps.append("markers with no literature source: " + ", ".join(unsourced))

    return {
        "literature": literature,
        "marker_sources": {"by_marker_type": dict(sorted(by_type.items())),
                           "no_assay_stated": unstated, "no_source": unsourced},
        "annotation_transfer": at_sets,
        "differential_expression": {"runs": de_runs_touching, "n_comparisons": len(de_rows)},
        "soma_location": {"candidates_with_region_fractions": soma_candidates,
                          "n_candidates": len(edges)},
        "modalities": modalities,
        "gaps": gaps,
    }
