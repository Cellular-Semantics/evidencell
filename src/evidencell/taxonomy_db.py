"""Taxonomy reference DB: ingest WMB-format taxonomy JSON → YAML + SQLite.

Data flow:
  JSON source → ingest_to_yaml() → kb/taxonomy/{id}/*.yaml  (canonical, versioned)
                                 → TaxonomyDB.build_from_yaml() → {id}.db  (query index)
  Atlas anatomy OBO JSON → TaxonomyDB.build_anat_closure() → anat_terms/hierarchy/closure

The SQLite DB is always derived from the YAML files and can be rebuilt without
the original JSON source.  The anat closure tables require a separate anatomy
ontology JSON fetch (see justfile: fetch-anat-ontology {PREFIX}); which ontology
a taxonomy uses is declared by ``anatomy_ontology`` in its taxonomy_meta.yaml
and must be a key of ``ANATOMY_ONTOLOGIES``.
"""

from __future__ import annotations

import io
import json
import re
import sqlite3
import sys
import urllib.request
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Iterator

import ijson
import yaml

from evidencell.expression_cache import ExpressionLookup, ExpressionUnavailable

# ── Atlas anatomy ontologies ───────────────────────────────────────────────────
#
# Registry of the BICAN atlas anatomy ontologies a taxonomy's ``anat[]`` IDs may
# be drawn from, keyed by CURIE prefix. All are ODK/TDT builds with the same
# Obograph shape (spatial tree = BFO:0000050 part_of + a minority of is_a;
# UBERON link = is_a from the atlas term to a UBERON class), so one parser
# serves all of them — only the prefix and download location differ.
# ``taxonomy_meta.yaml:anatomy_ontology`` must name one of these keys.
ANATOMY_ONTOLOGIES: dict[str, dict[str, str]] = {
    "MBA": {
        "repo": "brain-bican/mouse_brain_atlas_ontology",
        "file": "mbao-full.json",
        "description": "Allen Mouse Brain Atlas (CCFv3) ontology",
    },
    "DHBA": {
        "repo": "brain-bican/developing_human_brain_atlas_ontology",
        "file": "dhbao-full.json",
        "description": "Allen Developing Human Brain Atlas ontology",
    },
    "HBA": {
        "repo": "brain-bican/human_brain_atlas_ontology",
        "file": "hbao-full.json",
        "description": "Allen Human Brain Atlas ontology",
    },
}

# Legacy location of the MBA download, from before the loader was
# parameterised. Still honoured on read so existing checkouts keep working.
_LEGACY_MBA_PATH = Path("conf") / "mba" / "mbao-full.json"


def _anatomy_spec(prefix: str) -> dict[str, str]:
    key = (prefix or "").upper()
    if key not in ANATOMY_ONTOLOGIES:
        raise ValueError(
            f"Unknown anatomy ontology prefix {prefix!r}; known: "
            f"{', '.join(sorted(ANATOMY_ONTOLOGIES))}. Add it to "
            "ANATOMY_ONTOLOGIES in evidencell.taxonomy_db."
        )
    return ANATOMY_ONTOLOGIES[key]


def anatomy_ontology_path(prefix: str, root: Path | None = None) -> Path:
    """Local path of the downloaded OBO JSON for an anatomy ontology prefix.

    Canonical location is ``conf/anatomy/{prefix.lower()}/{file}``. For MBA the
    pre-parameterisation path ``conf/mba/mbao-full.json`` is returned instead
    when it exists and the canonical one does not, so no re-download is forced.
    """
    spec = _anatomy_spec(prefix)
    if root is None:
        from evidencell.paths import repo_root
        root = repo_root()
    canonical = root / "conf" / "anatomy" / prefix.lower() / spec["file"]
    if prefix.upper() == "MBA" and not canonical.exists():
        legacy = root / _LEGACY_MBA_PATH
        if legacy.exists():
            return legacy
    return canonical


def anatomy_ontology_urls(prefix: str) -> list[str]:
    """Download URLs to try in order for an anatomy ontology's OBO JSON.

    The GitHub *latest release* asset is preferred (a tagged, reproducible
    build). Not every ontology attaches assets to its releases (dhbao does not),
    so the raw ``main`` copy is the fallback.
    """
    spec = _anatomy_spec(prefix)
    return [
        f"https://github.com/{spec['repo']}/releases/latest/download/{spec['file']}",
        f"https://raw.githubusercontent.com/{spec['repo']}/main/{spec['file']}",
    ]


def _fetch_latest_ontology_release(prefix: str, timeout: float = 5.0) -> str | None:
    """Return the latest GitHub release tag for an anatomy ontology, or None if unreachable."""
    spec = _anatomy_spec(prefix)
    api = f"https://api.github.com/repos/{spec['repo']}/releases/latest"
    try:
        with urllib.request.urlopen(api, timeout=timeout) as resp:  # noqa: S310
            return json.loads(resp.read())["tag_name"]
    except Exception:
        return None


# ── Taxonomy metadata ──────────────────────────────────────────────────────────

@dataclass
class MapMyCellsMeta:
    """MapMyCells file references for a taxonomy."""
    at_taxonomy_id: str | None = None
    stats_s3_url: str | None = None
    markers_s3_url: str | None = None
    local_stats_path: str | None = None
    local_markers_path: str | None = None


@dataclass
class TaxonomyMeta:
    """Rich metadata for an ingested taxonomy."""
    taxonomy_id: str
    taxonomy_name: str | None = None
    species_id: str | None = None        # NCBITaxon CURIE e.g. NCBITaxon:10090
    species_label: str | None = None     # e.g. "Mus musculus"
    tissue_id: str | None = None         # UBERON CURIE e.g. UBERON:0000955
    tissue_label: str | None = None      # e.g. "brain"
    anatomy_ontology: str | None = None  # ontology used for anat[] IDs — a key of ANATOMY_ONTOLOGIES
    source_query: str | None = None      # .cypher file path for KG-backed taxonomies
    source_file: str | None = None       # JSON/CSV/XLSX path for ad hoc taxonomies
    ingest_date: str | None = None
    level_counts: dict[str, int] = field(default_factory=dict)
    level_hierarchy: list[dict] = field(default_factory=list)  # [{level_name, rank, count, is_terminal}]
    mapmycells: MapMyCellsMeta = field(default_factory=MapMyCellsMeta)
    # PropertySource template stamped onto nt_type.sources of every node whose
    # NT was *derived* at ingest (from a Cypher column or the cluster label)
    # rather than read from an assayed atlas property. Keys: ref (required),
    # method, scope, notes, support. Atlas nodes with a native NT property
    # (WMBv1 nt_type_label) keep sources empty — provenance implicit.
    nt_provenance: dict[str, Any] | None = None


def _read_meta_input(taxonomy_id: str) -> dict[str, Any]:
    """Read optional metadata input from inputs/taxonomies/{taxonomy_id}_meta.yaml.

    Returns empty dict if file is absent or unparseable — callers treat missing
    fields as null and emit a warning.
    """
    try:
        from evidencell.paths import taxonomy_meta_input_path
        p = taxonomy_meta_input_path(taxonomy_id)
        if not p.exists():
            return {}
        with p.open(encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def read_taxonomy_meta(taxonomy_id: str) -> TaxonomyMeta:
    """Read taxonomy_meta.yaml for a taxonomy and return a TaxonomyMeta object."""
    from evidencell.paths import taxonomy_meta_path
    p = taxonomy_meta_path(taxonomy_id)
    if not p.exists():
        raise FileNotFoundError(
            f"taxonomy_meta.yaml not found at {p}. "
            f"Run: just ingest-taxonomy-yaml <source> {taxonomy_id}"
        )
    with p.open(encoding="utf-8") as fh:
        d = yaml.safe_load(fh) or {}
    mmc_raw = d.get("mapmycells") or {}
    return TaxonomyMeta(
        taxonomy_id=d.get("taxonomy_id", taxonomy_id),
        taxonomy_name=d.get("taxonomy_name"),
        species_id=d.get("species_id"),
        species_label=d.get("species_label"),
        tissue_id=d.get("tissue_id"),
        tissue_label=d.get("tissue_label"),
        anatomy_ontology=d.get("anatomy_ontology"),
        source_query=d.get("source_query"),
        source_file=d.get("source_file"),
        ingest_date=d.get("ingest_date"),
        nt_provenance=d.get("nt_provenance"),
        level_counts=d.get("level_counts", {}),
        level_hierarchy=d.get("level_hierarchy", []),
        mapmycells=MapMyCellsMeta(
            at_taxonomy_id=mmc_raw.get("at_taxonomy_id"),
            stats_s3_url=mmc_raw.get("stats_s3_url"),
            markers_s3_url=mmc_raw.get("markers_s3_url"),
            local_stats_path=mmc_raw.get("local_stats_path"),
            local_markers_path=mmc_raw.get("local_markers_path"),
        ),
    )


def _meta_to_dict(meta: TaxonomyMeta) -> dict[str, Any]:
    """Serialise TaxonomyMeta to a YAML-friendly dict."""
    mmc = meta.mapmycells
    mmc_dict: dict[str, Any] = {}
    for k in ("at_taxonomy_id", "stats_s3_url", "markers_s3_url",
               "local_stats_path", "local_markers_path"):
        v = getattr(mmc, k)
        if v is not None:
            mmc_dict[k] = v
    d: dict[str, Any] = {"taxonomy_id": meta.taxonomy_id}
    for k in ("taxonomy_name", "species_id", "species_label", "tissue_id",
               "tissue_label", "anatomy_ontology", "source_query", "source_file",
               "ingest_date"):
        v = getattr(meta, k)
        if v is not None:
            d[k] = v
    if meta.nt_provenance:
        d["nt_provenance"] = meta.nt_provenance
    if meta.level_hierarchy:
        d["level_hierarchy"] = meta.level_hierarchy
    if meta.level_counts:
        d["level_counts"] = meta.level_counts
    if mmc_dict:
        d["mapmycells"] = mmc_dict
    return d


# ── JSON cleaning ──────────────────────────────────────────────────────────────

def clean_taxonomy_json(path: Path) -> bytes:
    """Return cleaned bytes ready for ijson streaming.

    Fixes three encoding issues found in wmbv1_full.json:
    1. UTF-8 BOM at start of file
    2. Literal \\n / \\r bytes inside JSON string values (invalid JSON)
    3. Double-escaped quotes \\\\" inside prose (should be \\")
    """
    with path.open("rb") as fh:
        raw = fh.read()

    # Strip BOM
    if raw[:3] == b"\xef\xbb\xbf":
        raw = raw[3:]

    # Fix literal newlines/carriage-returns inside strings (byte-level state machine)
    out = bytearray()
    in_string = False
    escape_next = False
    for b in raw:
        if escape_next:
            out.append(b)
            escape_next = False
        elif b == ord("\\") and in_string:
            out.append(b)
            escape_next = True
        elif b == ord('"'):
            out.append(b)
            in_string = not in_string
        elif in_string and b == 0x0A:  # literal \n in string
            out.extend(b"\\n")
        elif in_string and b == 0x0D:  # literal \r in string
            out.extend(b"\\r")
        else:
            out.append(b)

    cleaned = bytes(out)

    # Fix multi-escaped quotes inside prose. Two known variants:
    #   4-byte triple-backslash + quote (\\\"  — current KG export from kg_query.py)
    #   3-byte double-backslash + quote (\\"   — legacy wmbv1_full.json export)
    # Both should normalise to the JSON-valid 2-byte form (\").
    triple_bs_quote = b"\\" * 3 + b'"'
    double_bs_quote = b"\\" * 2 + b'"'
    valid_escaped_quote = b"\\" + b'"'
    cleaned = cleaned.replace(triple_bs_quote, valid_escaped_quote)
    cleaned = cleaned.replace(double_bs_quote, valid_escaped_quote)

    return cleaned


def iter_taxonomy_rows(cleaned: bytes) -> Iterator[dict]:
    """Stream taxonomy rows from cleaned JSON bytes via ijson."""
    yield from ijson.items(io.BytesIO(cleaned), "item")


# ── Node extraction ────────────────────────────────────────────────────────────

@dataclass
class TaxonomyNode:
    node_id: str
    short_form: str
    label: str
    taxonomy_id: str
    taxonomy_level: str
    parent_id: str | None
    cl_id: str | None
    cl_label: str | None
    cell_ontology_term: str | None  # label string when cl object absent
    nt_type: str | None
    # Where nt_type came from: "property" (an assayed atlas property such as
    # WMBv1 nt_type_label), "row_column" (a derived Cypher column routed via
    # field_mapping row_keys.nt_type), or "label" (parsed from the cluster
    # label by _nt_from_label). Anything but "property" is an inference and is
    # emitted with a qualifying PropertySource — see _node_to_dict.
    nt_source: str | None = None
    defining_markers_scoped: list[str] = field(default_factory=list)
    defining_markers: list[str] = field(default_factory=list)
    tf_markers: list[str] = field(default_factory=list)
    merfish_markers: list[str] = field(default_factory=list)
    np_markers: str | None = None
    neighborhood: str | None = None
    circadian_ratio: float | None = None  # Light fraction, only when skewed
    anat: list[dict] = field(default_factory=list)
    rationale: str | None = None
    rationale_dois: list[str] = field(default_factory=list)
    male_female_ratio: float | None = None  # Male/Female cell count ratio, 2 dp
    n_cells: int | None = None  # 10x dataset per-node cell count (sum across regions)
    # class-level extras
    neuronal: bool | None = None
    glial: bool | None = None


# DOI → human-readable method label for spatial (MERFISH) counts on
# AnatomicalLocation.sources. Used during taxonomy ingest where the KG
# carries only the bare DOI on each edge. Add new mappings here as
# additional spatial datasets are ingested upstream.
_SPATIAL_METHOD_BY_DOI: dict[str, str] = {
    "https://doi.org/10.1038/s41586-023-06808-9": "MERFISH (Yao 2024)",
    "https://doi.org/10.1038/s41586-023-06812-z": "MERFISH (Zhuang 2023)",
    # HMBA BG consensus (Johansen, Fu et al. 2025): Group-level
    # spatial_regional_proportions binned to CCF broad regions (EFO:0008992).
    "https://doi.org/10.64898/2025.12.15.694496": "MERFISH (HMBA BG consensus, CCF broad region)",
}


def _spatial_method_from_doi(doi: str | None) -> str:
    if not doi:
        return "MERFISH"
    return _SPATIAL_METHOD_BY_DOI.get(doi, "MERFISH")


def _extract_level(labels: list[str], taxonomy_id: str) -> str:
    """Extract taxonomy level from wmb.labels list by stripping the taxonomy_id prefix."""
    prefix = f"{taxonomy_id}_"
    for lbl in labels:
        if lbl.startswith(prefix):
            return lbl.removeprefix(prefix)
    return "unknown"


def _scalar(val: object) -> str | None:
    """Return a scalar string from a value that may be a single-element list."""
    if val is None:
        return None
    if isinstance(val, list):
        return str(val[0]) if val else None
    return str(val)


def _split_markers(combo: str | list | None) -> list[str]:
    """Split a marker combo field into individual gene symbols.

    Source fields may be a bare comma-separated string ("Sst,Pvalb") or a
    single-element list wrapping one (["Sst,Pvalb"]).  Either way, split on
    commas and return clean gene symbol strings.
    """
    if not combo:
        return []
    if isinstance(combo, list):
        # Flatten: each element may itself be a comma-separated string
        genes: list[str] = []
        for item in combo:
            genes.extend(g.strip() for g in str(item).split(",") if g.strip())
        return genes
    return [g.strip() for g in combo.split(",") if g.strip()]


# ── Neurotransmitter derivation ────────────────────────────────────────────────
#
# Some taxonomies (HMBA BG consensus, CCN20250428) carry no NT property at all;
# NT is only encoded in the cluster label ("STR Cholinergic GABA", "SN SOX6
# Dopa", "CN GABA-Glut"). The token vocabulary below maps label tokens to the
# canonical short names WMBv1's nt_type_label already uses (GABA, Glut, Dopa,
# Chol, Sero, Hist, Glyc) so that NT filters in find_candidates work across
# taxonomies. MSN (D1/D2 medium spiny neuron) is included because MSNs are
# GABAergic by definition and BG labels name them without a GABA token.
_NT_LABEL_TOKENS: dict[str, str] = {
    "GABA": "GABA",
    "Gaba": "GABA",
    "Glut": "Glut",
    "Glu": "Glut",
    "Dopa": "Dopa",
    "Chol": "Chol",
    "Cholinergic": "Chol",
    "Sero": "Sero",
    "Hist": "Hist",
    "Gly": "Glyc",
    "Glyc": "Glyc",
    "MSN": "GABA",
}

# Canonical NT short name → CL term (id, label). Verified against OLS 2026-11-12.
_NT_CL_TERMS: dict[str, tuple[str, str]] = {
    "GABA": ("CL:0000617", "GABAergic neuron"),
    "Glut": ("CL:0000679", "glutamatergic neuron"),
    "Chol": ("CL:0000108", "cholinergic neuron"),
    "Dopa": ("CL:0000700", "dopaminergic neuron"),
    "Sero": ("CL:0000850", "serotonergic neuron"),
    "Hist": ("CL:0011110", "histaminergic neuron"),
    "Glyc": ("CL:1001509", "glycinergic neuron"),
}

_NT_TOKEN_SPLIT = re.compile(r"[\s/\-]+")


def _nt_from_label(label: str | None) -> str | None:
    """Derive a canonical NT string ("GABA", "Dopa-GABA", "Chol-GABA") from a
    cluster label, or None when the label carries no NT token.

    Tokens are matched case-sensitively on whitespace / hyphen / slash
    boundaries, so gene symbols and region acronyms (GAD2, GATA3, STR) do not
    collide. Order of transmitters follows the label; duplicates collapse.
    """
    if not label:
        return None
    found: list[str] = []
    for tok in _NT_TOKEN_SPLIT.split(label):
        canon = _NT_LABEL_TOKENS.get(tok)
        if canon and canon not in found:
            found.append(canon)
    return "-".join(found) if found else None


def _nt_cl_terms(nt_type: str) -> list[dict]:
    """OntologyTerm dicts for each transmitter in a canonical NT string."""
    terms: list[dict] = []
    for part in nt_type.split("-"):
        hit = _NT_CL_TERMS.get(part)
        if hit:
            terms.append({"id": hit[0], "label": hit[1], "name_in_source": part})
    return terms


def _first_prop(props: dict, keys: list[str]) -> object:
    """Return the first non-None value found in props for any of the given keys."""
    for key in keys:
        v = props.get(key)
        if v is not None:
            return v
    return None


def _load_field_config(taxonomy_id: str) -> dict[str, list[str]]:
    """Load source→target field mappings from kb/taxonomy/{id}/field_mapping.json.

    Returns {target_field: [source_wmb_property_key, ...]} — keys to try in order,
    first non-None wins.  Falls back to an empty dict (callers use hardcoded defaults)
    if the file is absent or unparseable.
    """
    try:
        from evidencell.paths import taxonomy_dir
        cfg_path = taxonomy_dir(taxonomy_id) / "field_mapping.json"
        if not cfg_path.exists():
            return {}
        with cfg_path.open(encoding="utf-8") as fh:
            cfg = json.load(fh)
    except Exception:
        return {}

    target_to_keys: dict[str, Any] = {}

    # Top-level row_keys: maps canonical column names → actual row dict keys
    row_keys_raw = cfg.get("row_keys", {})
    if row_keys_raw:
        # Drop documentation-only keys (start with "_")
        target_to_keys["row_keys"] = {
            k: v for k, v in row_keys_raw.items()
            if not k.startswith("_") and isinstance(v, str)
        }

    # nt_type_from_label: derive NT from the cluster label when the source
    # carries no NT property (see _nt_from_label). Opt-in per taxonomy.
    if cfg.get("nt_type_from_label") is True:
        target_to_keys["nt_type_from_label"] = True

    # field_mappings: maps wmb.properties.* source paths → target field names
    for section in cfg.get("field_mappings", {}).values():
        for mapping in section:
            src = mapping.get("source", "")
            tgt = mapping.get("target", "")
            if not src or not tgt:
                continue
            # Only handle wmb.properties.* paths; strip list-index notation e.g. "[0]"
            if src.startswith("wmb.properties."):
                key = src.removeprefix("wmb.properties.").split("[")[0]
                existing = target_to_keys.setdefault(tgt, [])
                if isinstance(existing, list) and key not in existing:
                    existing.append(key)
    return target_to_keys


def _circadian(light: str | None) -> float | None:
    """Return Light fraction only when skewed (>0.7 or <0.3), else None."""
    if light is None:
        return None
    try:
        val = float(light)
    except (ValueError, TypeError):
        return None
    return val if (val > 0.7 or val < 0.3) else None


def _male_female_ratio(props: dict, fc: dict[str, list[str]]) -> float | None:
    """Compute Male/Female cell count ratio from source fractions.

    Returns ratio rounded to 2 dp, or None when either fraction is 0 or absent.
    """
    male_raw = _scalar(_first_prop(props, fc.get("male_fraction", ["Male"])))
    female_raw = _scalar(_first_prop(props, fc.get("female_fraction", ["Female"])))
    if male_raw is None or female_raw is None:
        return None
    try:
        male = float(male_raw)
        female = float(female_raw)
    except (ValueError, TypeError):
        return None
    if female == 0.0 or male == 0.0:
        return None
    return round(male / female, 2)


def _n_cells(props: dict, fc: dict[str, list[str]]) -> int | None:
    """Read the 10x per-node cell count from source props.

    Source values may be a bare int or a single-element list (the KG returns
    `[1452]`).  Returns int or None.
    """
    raw = _scalar(_first_prop(props, fc.get("n_cells", ["cell_count"])))
    if raw is None:
        return None
    try:
        return int(raw)
    except (ValueError, TypeError):
        return None


def _extract_node(row: dict, taxonomy_id: str, fc: dict[str, list[str]]) -> TaxonomyNode:
    """Extract a TaxonomyNode from a raw VFB graph export row.

    fc — field config from _load_field_config(); maps target field name to an ordered
    list of wmb.properties keys to try.  row_keys in fc maps canonical column names
    (node, parent_curie, cl, anat) to the actual keys in the row dict, enabling
    backward compat with WMBv1 JSON (which uses 'wmb' and 'wmb_parent.curie').
    Hardcoded defaults are used as fallbacks so existing taxonomies without a
    field_mapping.json continue to work.
    """
    rk = fc.get("row_keys", {})
    # Accept both canonical (post-2026-04 KG export) and legacy VFB graph export
    # key names. Either may appear in the wild depending on which JSON file is
    # being ingested.
    wmb = (
        row.get(rk.get("node", "node"))
        or row.get("node")
        or row.get("wmb")
        or {}
    )
    props = wmb.get("properties", {})
    labels = wmb.get("labels", [])
    # Prefer explicit `level` from the cypher (post-2026-04 KG rebuild exposes it
    # via has_labelset); fall back to legacy label-prefix extraction for cached
    # JSON exports from older KG snapshots.
    level = row.get(rk.get("level", "level")) or _extract_level(labels, taxonomy_id)

    cl_obj = row.get(rk.get("cl", "cl"))
    cl_props = cl_obj.get("properties", {}) if cl_obj else {}

    # cell_ontology_term is a list in source; take first element
    cot_raw = props.get("cell_ontology_term")
    if isinstance(cot_raw, list):
        cot_raw = cot_raw[0] if cot_raw else None

    # rationale / rationale_dois are lists; take first element for rationale
    rat_raw = props.get("rationale")
    rationale = rat_raw[0] if isinstance(rat_raw, list) and rat_raw else rat_raw

    dois_raw = props.get("rationale_dois")
    rationale_dois = dois_raw if isinstance(dois_raw, list) else []

    # anat — KG returns one merged edge per (cluster, region) with parallel
    # lists indexed by source (DOI):
    #   cell_count[i]              soma strictly in region (legacy count)
    #   cell_ratio[i]              cell_count[i] / cluster cell_count
    #                              (upstream property `obsolete_cell_ratio`,
    #                              aliased to `cell_ratio` in the Cypher)
    #   count_in_or_near_100um[i]  soma in or within 100µm of region
    #                              (current authoritative spatial count)
    #   ratio_in_or_near_100um[i]  count_in_or_near_100um[i] / cluster
    #                              cell_count (precalc'd in Cypher)
    #   source[i]                  DOI of the contributing study
    # Expand into one entry per source so each AnatomicalLocation in the
    # output YAML has a single count + ratio + source DOI. Legacy scalar
    # fields (no list, no source) are still accepted for older fixtures
    # and CAS imports.
    anat_entries = []
    for a in (row.get(rk.get("anat", "anat")) or []):
        anat_id = a.get("anat_id")
        anat_label = a.get("anat_label")
        counts = a.get("cell_count")
        ratios = a.get("cell_ratio")
        counts_100um = a.get("count_in_or_near_100um")
        ratios_100um = a.get("ratio_in_or_near_100um")
        sources = a.get("source")
        # cell_count_completeness is per-edge (one value per (cluster,
        # MBA) edge), not per-source. Painted leaf domains have no
        # tag (treat as authoritative); rollups are tagged 'exact' or
        # 'lower_bound'. Replicate the single value across the
        # per-source unfold.
        completeness_raw = a.get("cell_count_completeness")
        if isinstance(completeness_raw, list):
            completeness_raw = completeness_raw[0] if completeness_raw else None
        # Normalise to parallel lists. Treat scalar inputs (legacy) as length-1.
        counts_list = counts if isinstance(counts, list) else [counts]
        ratios_list = ratios if isinstance(ratios, list) else [ratios]
        counts_100um_list = (
            counts_100um if isinstance(counts_100um, list) else [counts_100um]
        )
        ratios_100um_list = (
            ratios_100um if isinstance(ratios_100um, list) else [ratios_100um]
        )
        sources_list = sources if isinstance(sources, list) else [sources]
        n = max(
            len(counts_list),
            len(ratios_list),
            len(counts_100um_list),
            len(ratios_100um_list),
            len(sources_list),
            1,
        )
        # Coerce numeric types out of ijson's Decimal default — YAML cannot
        # round-trip Decimal safely (it emits a !!python/object tag that
        # safe_load rejects). Ints stay ints, floats become Python floats.
        def _as_int(v: object) -> int | None:
            return int(v) if v is not None else None

        def _as_float(v: object) -> float | None:
            return float(v) if v is not None else None

        for i in range(n):
            anat_entries.append({
                "id": anat_id,
                "label": anat_label,
                "cell_count": _as_int(counts_list[i]) if i < len(counts_list) else None,
                "cell_ratio": _as_float(ratios_list[i]) if i < len(ratios_list) else None,
                "count_in_or_near_100um": (
                    _as_int(counts_100um_list[i]) if i < len(counts_100um_list) else None
                ),
                "ratio_in_or_near_100um": (
                    _as_float(ratios_100um_list[i]) if i < len(ratios_100um_list) else None
                ),
                "source": sources_list[i] if i < len(sources_list) else None,
                "cell_count_completeness": completeness_raw,
            })

    # Neuronal / Glial booleans (class level)
    neuronal = _scalar(_first_prop(props, fc.get("neuronal", ["Neuronal"])))
    glial = _scalar(_first_prop(props, fc.get("glial", ["Glial"])))

    # NT type, in order of standing:
    #   1. a node property (WMBv1 nt_type_label) — assayed, provenance implicit
    #   2. a top-level row column named by row_keys.nt_type — a Cypher-derived
    #      value (e.g. from the CL target's labels); an inference
    #   3. the cluster label, when field_mapping sets nt_type_from_label — an
    #      inference
    # The origin is recorded so _node_to_dict can qualify 2 and 3 with a
    # PropertySource from taxonomy_meta.nt_provenance.
    nt_type = _scalar(_first_prop(props, fc.get("nt_type", ["nt_type_label"])))
    nt_source: str | None = "property" if nt_type else None
    nt_col = rk.get("nt_type") if isinstance(rk, dict) else None
    if nt_type is None and nt_col:
        raw_nt = row.get(nt_col)
        if isinstance(raw_nt, list):
            raw_nt = "-".join(str(x) for x in raw_nt if x) or None
        nt_type = _scalar(raw_nt)
        nt_source = "row_column" if nt_type else None
    if nt_type is None and fc.get("nt_type_from_label"):
        nt_type = _nt_from_label(props.get("label", ""))
        nt_source = "label" if nt_type else None

    return TaxonomyNode(
        node_id=props.get("curie", ""),
        short_form=props.get("short_form", ""),
        label=props.get("label", ""),
        taxonomy_id=taxonomy_id,
        taxonomy_level=level,
        parent_id=(
            row.get(rk.get("parent_curie", "parent_curie"))
            or row.get("parent_curie")
            or row.get("wmb_parent.curie")
        ),
        cl_id=cl_props.get("curie"),
        cl_label=cl_props.get("label"),
        cell_ontology_term=cot_raw if not cl_props.get("curie") else None,
        nt_type=nt_type,
        nt_source=nt_source,
        defining_markers_scoped=_split_markers(_first_prop(
            props,
            fc.get("defining_markers_scoped", [
                "cluster_markers_combo_4within_subclass4",
                "supertype_markers_combo_4within_subclass4",
            ]),
        )),
        defining_markers=_split_markers(_first_prop(
            props,
            fc.get("defining_markers", [
                "cluster_markers_combo",
                "supertype_markers_combo",
                "subclass_markers_combo",
            ]),
        )),
        tf_markers=_split_markers(_first_prop(
            props,
            fc.get("tf_markers", ["cluster_TF_markers_combo", "subclass_tf_markers_combo"]),
        )),
        merfish_markers=_split_markers(_first_prop(
            props,
            fc.get("merfish_markers", ["merfish_markers_combo"]),
        )),
        np_markers=_scalar(_first_prop(props, fc.get("np_markers", ["np_markers"]))),
        neighborhood=_scalar(_first_prop(props, fc.get("neighborhood", ["neighborhood"]))),
        circadian_ratio=_circadian(_scalar(_first_prop(
            props,
            fc.get("circadian_ratio", ["Light"]),
        ))),
        anat=anat_entries,
        rationale=rationale,
        rationale_dois=rationale_dois,
        male_female_ratio=_male_female_ratio(props, fc),
        n_cells=_n_cells(props, fc),
        neuronal=neuronal,
        glial=glial,
    )


def _compute_level_hierarchy(
    nodes: list[TaxonomyNode],
) -> tuple[list[dict], dict[str, int]]:
    """Derive rank assignments from parent relationships.

    Returns (level_hierarchy, level_to_rank) where level_hierarchy is the
    list for taxonomy_meta.yaml and level_to_rank maps level name → int rank.

    Algorithm: build a directed graph of level→parent_level edges from the
    nodes' parent relationships.  Leaf levels (no children) get rank 0,
    then increment toward root.  Levels that appear only as parents of
    themselves (e.g. NEUROTRANSMITTER with no parent) and have no children
    from other levels are excluded (orthogonal annotations).
    """
    # Build {node_id: level} and {level: set(parent_levels)}
    id_to_level: dict[str, str] = {}
    levels: set[str] = set()
    for n in nodes:
        lev = n.taxonomy_level.upper()
        id_to_level[n.node_id] = lev
        levels.add(lev)

    # child_level → set of parent_levels
    parent_of: dict[str, set[str]] = {lev: set() for lev in levels}
    for n in nodes:
        if n.parent_id:
            parent_lev = id_to_level.get(n.parent_id)
            if parent_lev:
                child_lev = n.taxonomy_level.upper()
                if parent_lev != child_lev:
                    parent_of[child_lev].add(parent_lev)

    # Find hierarchical levels: those that appear as child or parent of another level
    hierarchical: set[str] = set()
    for child, parents in parent_of.items():
        if parents:
            hierarchical.add(child)
            hierarchical.update(parents)

    # Topological sort: leaf (no children pointing to it as parent) → root
    # "children" of a level = levels whose parent_of set contains this level
    children_of: dict[str, set[str]] = {lev: set() for lev in hierarchical}
    for child in hierarchical:
        for parent in parent_of.get(child, set()):
            if parent in hierarchical:
                children_of[parent].add(child)

    # Assign ranks bottom-up: leaves first
    level_to_rank: dict[str, int] = {}
    assigned: set[str] = set()

    def _assign(lev: str) -> int:
        if lev in level_to_rank:
            return level_to_rank[lev]
        kids = children_of.get(lev, set())
        if not kids:
            level_to_rank[lev] = 0
            assigned.add(lev)
            return 0
        max_child_rank = max(_assign(c) for c in kids)
        rank = max_child_rank + 1
        level_to_rank[lev] = rank
        assigned.add(lev)
        return rank

    for lev in hierarchical:
        _assign(lev)

    # Count nodes per level
    level_count: dict[str, int] = {}
    for n in nodes:
        lev = n.taxonomy_level.upper()
        level_count[lev] = level_count.get(lev, 0) + 1

    # Build hierarchy list sorted by rank
    hierarchy: list[dict] = []
    for lev, rank in sorted(level_to_rank.items(), key=lambda x: x[1]):
        entry: dict = {
            "level_name": lev,
            "rank": rank,
            "count": level_count.get(lev, 0),
        }
        if rank == 0:
            entry["is_terminal"] = True
        hierarchy.append(entry)

    return hierarchy, level_to_rank


# ── YAML generation ────────────────────────────────────────────────────────────

# Accession type-code → taxonomy level string. Fallback only — the KG export
# carries an explicit `level` column — but keeps cached exports and
# parent_hierarchy inference working. WMBv1 (CS20230722_*) and HMBA BG
# consensus (CS20250428_*) codes; note BG spells SUBCL / CLASS, not SUBC / CLAS.
_ACCESSION_LEVEL_MAP: dict[str, str] = {
    # WMBv1
    "CLUS": "CLUSTER",
    "SUPT": "SUPERTYPE",
    "SUBC": "SUBCLASS",
    "CLAS": "CLASS",
    "NETT": "NEUROTRANSMITTER",
    # HMBA BG consensus
    "GROUP": "GROUP",
    "SUBCL": "SUBCLASS",
    "CLASS": "CLASS",
    "NEIGH": "NEIGHBORHOOD",
}


def _strip_accession_from_label(label: str, short_form: str) -> str:
    """Strip embedded accession suffix from atlas label.

    e.g. '0649 Vip Gaba_7 CS20230722_CLUS_0649' → '0649 Vip Gaba_7'
    """
    if short_form and label.endswith(short_form):
        return label[: -len(short_form)].strip()
    return label


def _infer_level_from_accession(accession: str) -> str:
    """Infer taxonomy level string from a WMBv1 accession code.

    e.g. 'CS20230722_SUPT_0179' → 'SUPERTYPE'. Returns 'UNKNOWN' if no
    recognised type-code is found.
    """
    for part in accession.split("_"):
        if part in _ACCESSION_LEVEL_MAP:
            return _ACCESSION_LEVEL_MAP[part]
    return "UNKNOWN"


def _parse_np_markers(np_markers: str | None) -> list[dict]:
    """Parse packed np_markers string ('Vip:9.2,Penk:6.8') into GeneDescriptor dicts."""
    if not np_markers:
        return []
    entries: list[dict] = []
    for part in np_markers.split(","):
        part = part.strip()
        if not part:
            continue
        if ":" in part:
            sym, score_str = part.rsplit(":", 1)
            try:
                entries.append({"symbol": sym.strip(), "category": "NEUROPEPTIDE",
                                 "expression_score": float(score_str)})
                continue
            except ValueError:
                pass
        entries.append({"symbol": part, "category": "NEUROPEPTIDE"})
    return entries


def _parse_np_markers_symbols(np_markers: str | None) -> list[str]:
    """Extract just the gene symbols from a packed np_markers string."""
    return [e["symbol"] for e in _parse_np_markers(np_markers) if e.get("symbol")]


def _parse_json_list(value: str | None) -> list[str]:
    """Parse a JSON-encoded list-of-strings column (used by the marker
    columns on the nodes table). Empty list when value is None / empty
    / unparseable.
    """
    if not value:
        return []
    try:
        out = json.loads(value)
    except (TypeError, ValueError):
        return []
    if not isinstance(out, list):
        return []
    return [str(x) for x in out if x]


def _node_to_dict(
    n: TaxonomyNode,
    meta: TaxonomyMeta,
    name_lookup: dict[str, str],
    level_to_rank: dict[str, int] | None = None,
) -> dict:
    """Convert a TaxonomyNode to a schema-compliant CellTypeNode dict.

    meta  — used for species fields and the nt_provenance template
    name_lookup — accession/CURIE → clean name, for parent_hierarchy.name
    level_to_rank — level name → integer rank from _compute_level_hierarchy;
        rank 0 is the terminal level. When absent (legacy callers) the
        WMBv1 convention CLUSTER == terminal is used.
    """
    name = _strip_accession_from_label(n.label, n.short_form)
    tax_level = n.taxonomy_level.upper()
    if level_to_rank is not None and tax_level in level_to_rank:
        is_terminal = level_to_rank[tax_level] == 0
    else:
        is_terminal = tax_level == "CLUSTER"

    # Unified markers list
    markers: list[dict] = []
    for sym in n.defining_markers:
        markers.append({"symbol": sym, "category": "DEFINING"})
    for sym in n.defining_markers_scoped:
        markers.append({"symbol": sym, "category": "DEFINING_SCOPED"})
    for sym in n.tf_markers:
        markers.append({"symbol": sym, "category": "TF"})
    for sym in n.merfish_markers:
        markers.append({"symbol": sym, "category": "MERFISH"})
    markers.extend(_parse_np_markers(n.np_markers))

    # NeurotransmitterType. An assayed atlas property ("property") is emitted
    # bare — provenance implicit from atlas + accession. A *derived* NT
    # (row_column / label) is an inference and must not read as if it had the
    # same standing: it gets cl_terms plus one qualifying PropertySource from
    # taxonomy_meta.nt_provenance (method / scope / support / notes), stamped
    # identically across the taxonomy. If the taxonomy declares no
    # nt_provenance the derived value is still emitted but flagged in `notes`
    # so the omission is visible rather than silent.
    nt_type_obj: dict | None = None
    if n.nt_type:
        nt_type_obj = {"name_in_source": n.nt_type}
        if n.nt_source and n.nt_source != "property":
            cl_terms = _nt_cl_terms(n.nt_type)
            if cl_terms:
                nt_type_obj["cl_terms"] = cl_terms
            prov = meta.nt_provenance or {}
            if prov.get("ref"):
                src: dict = {"ref": prov["ref"]}
                for k in ("method", "scope", "notes", "support"):
                    if prov.get(k):
                        src[k] = prov[k]
                src.setdefault(
                    "method",
                    f"inferred from cluster {n.nt_source.replace('_', ' ')}; "
                    "not assayed at cluster level",
                )
                nt_type_obj["sources"] = [src]
            else:
                nt_type_obj["notes"] = (
                    f"nt_type inferred from cluster {n.nt_source.replace('_', ' ')} "
                    "at ingest; no nt_provenance declared in taxonomy meta input"
                )

    # CL mapping (cell type, not NT type)
    # OntologyTerm requires id + label + name_in_source (all three).
    cl_mapping: dict | None = None
    if n.cl_id and n.cl_label:
        cl_term: dict = {
            "id": n.cl_id,
            "label": n.cl_label,
            "name_in_source": n.cell_ontology_term or n.cl_label,
        }
        cl_mapping = {"cl_term": cl_term, "mapping_type": "EXACT"}

    # Anatomical location (soma only). One entry per (region, source DOI):
    # the KG merges spatial sources onto a single edge with parallel lists,
    # but the schema and KB keep them split so each count carries its own
    # PropertySource. Atlas nodes normally leave sources empty (provenance
    # implicit from atlas + cell_set_accession), but spatial counts are an
    # explicit exception — multiple studies (Yao 2024 MERFISH, Zhuang 2023)
    # contribute and must stay attributable.
    anat_locs: list[dict] = []
    for a in n.anat:
        anat_id = a.get("id")
        if not anat_id:
            continue
        loc: dict = {
            "id": anat_id,
            "label": a.get("label", ""),
            "name_in_source": a.get("label", ""),
            "compartment": "SOMA",
        }
        if a.get("cell_count") is not None:
            loc["cell_count"] = a["cell_count"]
        if a.get("cell_ratio") is not None:
            loc["cell_ratio"] = a["cell_ratio"]
        if a.get("count_in_or_near_100um") is not None:
            loc["count_in_or_near_100um"] = a["count_in_or_near_100um"]
        if a.get("ratio_in_or_near_100um") is not None:
            loc["ratio_in_or_near_100um"] = a["ratio_in_or_near_100um"]
        if a.get("cell_count_completeness") is not None:
            loc["cell_count_completeness"] = a["cell_count_completeness"]
        src_doi = a.get("source")
        if src_doi:
            loc["sources"] = [{
                "ref": src_doi,
                "method": _spatial_method_from_doi(src_doi),
            }]
        anat_locs.append(loc)

    # Parent hierarchy (single immediate parent for atlas nodes)
    parent_hierarchy: list[dict] = []
    if n.parent_id:
        parent_acc = n.parent_id.split(":", 1)[-1] if ":" in n.parent_id else n.parent_id
        parent_name = name_lookup.get(parent_acc) or name_lookup.get(n.parent_id) or parent_acc
        parent_hierarchy.append({
            "level": _infer_level_from_accession(parent_acc),
            "name": parent_name,
            "cell_set_accession": parent_acc,
        })

    # Species from taxonomy metadata
    species: dict | None = None
    if meta.species_id or meta.species_label:
        species = {}
        if meta.species_id:
            species["id"] = meta.species_id
        if meta.species_label:
            species["label"] = meta.species_label
            species["name_in_source"] = meta.species_label

    d: dict = {
        "id": n.node_id,
        "name": name,
        "cell_set_accession": n.short_form,
        "taxonomy_id": n.taxonomy_id,
        "taxonomy_level": tax_level,
        "definition_basis": "ATLAS_TRANSCRIPTOMIC",
        "is_terminal": is_terminal,
    }
    if parent_hierarchy:
        d["parent_hierarchy"] = parent_hierarchy
    if nt_type_obj:
        d["nt_type"] = nt_type_obj
    if markers:
        d["markers"] = markers
    if cl_mapping:
        d["cl_mapping"] = cl_mapping
    if anat_locs:
        d["anatomical_location"] = anat_locs
    if n.neighborhood:
        d["neighborhood"] = n.neighborhood
    if n.male_female_ratio is not None:
        d["male_female_ratio"] = n.male_female_ratio
    if n.n_cells is not None:
        d["n_cells"] = n.n_cells
    if species:
        d["species"] = species
    return d


_NT_PROVENANCE_KEYS = ("ref", "method", "scope", "notes", "support")
# Mirrors PropertySource.ref's pattern in schema/celltype_mapping.yaml.
_PROPERTY_SOURCE_REF = re.compile(r"^(PMID:[0-9]+|https://doi\.org/.+)$")


def _validated_nt_provenance(raw: object) -> dict[str, Any] | None:
    """Validate the ``nt_provenance`` block of a taxonomy meta input.

    ``ref`` is required (PropertySource.ref is a required slot) and must match
    the schema's citation pattern — ``PMID:<digits>`` or ``https://doi.org/…``.
    Unknown keys are rejected so a typo cannot silently drop a caveat.
    """
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise ValueError("nt_provenance must be a mapping")
    unknown = set(raw) - set(_NT_PROVENANCE_KEYS)
    if unknown:
        raise ValueError(
            f"nt_provenance has unknown keys {sorted(unknown)}; "
            f"allowed: {list(_NT_PROVENANCE_KEYS)}"
        )
    ref = raw.get("ref")
    if not ref or not isinstance(ref, str):
        raise ValueError("nt_provenance.ref is required (PMID:<digits> or https://doi.org/…)")
    if not _PROPERTY_SOURCE_REF.match(ref):
        raise ValueError(
            f"nt_provenance.ref {ref!r} does not match PropertySource.ref "
            "(PMID:<digits> or https://doi.org/…)"
        )
    return {k: raw[k] for k in _NT_PROVENANCE_KEYS if raw.get(k)}


def ingest_to_yaml(source: Path, taxonomy_id: str, output_dir: Path) -> dict[str, int]:
    """Generate per-level TaxonomyNodeList YAML files from source taxonomy JSON.

    Each output file contains a TaxonomyNodeList with schema-compliant CellTypeNode
    objects, wrapped as:
        taxonomy_id: <id>
        taxonomy_level: <LEVEL>
        nodes: [...]

    Also reads inputs/taxonomies/{taxonomy_id}_meta.yaml (if present) and writes
    an enriched taxonomy_meta.yaml.

    Returns {level: node_count}.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    cleaned = clean_taxonomy_json(source)
    fc = _load_field_config(taxonomy_id)

    # Read metadata early so _node_to_dict can embed species
    meta_input = _read_meta_input(taxonomy_id)
    if not meta_input:
        import sys
        print(
            f"  [info] No metadata input found at inputs/taxonomies/{taxonomy_id}_meta.yaml. "
            "Name, species, tissue, and MapMyCells fields will be null in taxonomy_meta.yaml.",
            file=sys.stderr,
        )
    mmc_raw = meta_input.get("mapmycells") or {}
    meta = TaxonomyMeta(
        taxonomy_id=taxonomy_id,
        taxonomy_name=meta_input.get("taxonomy_name"),
        species_id=meta_input.get("species_id"),
        species_label=meta_input.get("species_label"),
        tissue_id=meta_input.get("tissue_id"),
        tissue_label=meta_input.get("tissue_label"),
        anatomy_ontology=meta_input.get("anatomy_ontology"),
        source_query=meta_input.get("source_query"),
        source_file=source.name,
        ingest_date=str(date.today()),
        nt_provenance=_validated_nt_provenance(meta_input.get("nt_provenance")),
        level_counts={},  # filled below
        mapmycells=MapMyCellsMeta(
            at_taxonomy_id=mmc_raw.get("at_taxonomy_id"),
            stats_s3_url=mmc_raw.get("stats_s3_url"),
            markers_s3_url=mmc_raw.get("markers_s3_url"),
            local_stats_path=mmc_raw.get("local_stats_path"),
            local_markers_path=mmc_raw.get("local_markers_path"),
        ),
    )

    # First pass: extract all TaxonomyNode objects and build name lookup
    all_nodes: list[TaxonomyNode] = []
    for row in iter_taxonomy_rows(cleaned):
        all_nodes.append(_extract_node(row, taxonomy_id, fc))

    # name_lookup: bare accession and CURIE → clean name (for parent_hierarchy)
    name_lookup: dict[str, str] = {}
    for n in all_nodes:
        clean_name = _strip_accession_from_label(n.label, n.short_form)
        if n.short_form:
            name_lookup[n.short_form] = clean_name
        if n.node_id:
            name_lookup[n.node_id] = clean_name

    # Compute level hierarchy and assign ranks to nodes
    level_hierarchy, level_to_rank = _compute_level_hierarchy(all_nodes)

    # Second pass: convert to CellTypeNode dicts grouped by level
    by_level: dict[str, list[dict]] = {}
    for n in all_nodes:
        d = _node_to_dict(n, meta, name_lookup, level_to_rank)
        lev_upper = n.taxonomy_level.upper()
        rank = level_to_rank.get(lev_upper)
        if rank is not None:
            d["taxonomy_rank"] = rank
        by_level.setdefault(n.taxonomy_level, []).append(d)

    # Write one TaxonomyNodeList YAML per level
    counts: dict[str, int] = {}
    for level, nodes in sorted(by_level.items()):
        lev_upper = level.upper()
        header: dict[str, Any] = {
            "taxonomy_id": taxonomy_id,
            "taxonomy_level": lev_upper,
        }
        rank = level_to_rank.get(lev_upper)
        if rank is not None:
            header["taxonomy_rank"] = rank
        header["nodes"] = nodes
        out_file = output_dir / f"{level}.yaml"
        with out_file.open("w", encoding="utf-8") as fh:
            yaml.dump(
                header,
                fh,
                allow_unicode=True,
                sort_keys=False,
                default_flow_style=False,
            )
        counts[level] = len(nodes)

    meta.level_counts = counts
    meta.level_hierarchy = level_hierarchy
    meta_file = output_dir / "taxonomy_meta.yaml"
    with meta_file.open("w", encoding="utf-8") as fh:
        yaml.dump(_meta_to_dict(meta), fh, allow_unicode=True, sort_keys=False)

    return counts


# ── CAS (Cell Annotation Schema) ingest ──────────────────────────────────────


def _is_cas_format(data: dict | list) -> bool:
    """Return True if the JSON data looks like CAS v5+ format."""
    return isinstance(data, dict) and "annotations" in data and "labelsets" in data


def _cas_level_name(labelset_name: str) -> str:
    """Normalise a CAS labelset name to a taxonomy level string.

    CAS labelset names are arbitrary (e.g. "cluster_label", "subclass_label").
    Strip common suffixes to produce a cleaner level name for YAML output.
    """
    # Strip _label suffix if present (common CAS convention)
    name = labelset_name
    if name.endswith("_label"):
        name = name[: -len("_label")]
    return name.upper()


def ingest_cas_to_yaml(
    source: Path, taxonomy_id: str, output_dir: Path
) -> dict[str, int]:
    """Generate per-level TaxonomyNodeList YAML files from CAS-format JSON.

    CAS (Cell Annotation Schema) v5+ format stores annotations as a flat list
    with ``labelset`` indicating the taxonomy level.  Labelset names are
    arbitrary — the ``rank`` field on each labelset definition provides the
    canonical ordering (0 = leaf / most specific).

    Produces the same per-level YAML + taxonomy_meta.yaml output as
    ``ingest_to_yaml()``.

    Returns {level: node_count}.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    with source.open(encoding="utf-8") as fh:
        data = json.load(fh)

    if not _is_cas_format(data):
        raise ValueError(
            f"{source} is not CAS format (expected top-level 'annotations' + 'labelsets')"
        )

    # Build labelset → rank mapping
    labelset_rank: dict[str, int] = {}
    for ls in data["labelsets"]:
        labelset_rank[ls["name"]] = ls.get("rank", 0)

    # Read optional metadata input
    meta_input = _read_meta_input(taxonomy_id)
    if not meta_input:
        print(
            f"  [info] No metadata input found at inputs/taxonomies/{taxonomy_id}_meta.yaml. "
            "Name, species, tissue fields will be null in taxonomy_meta.yaml.",
            file=sys.stderr,
        )

    # Extract reference DOI from first annotation that has one
    # (currently unused — retained for future taxonomy-level citation)
    _ref_doi = None  # noqa: F841
    for ann in data["annotations"]:
        dois = ann.get("rationale_dois", [])
        if dois:
            _ref_doi = dois[0]  # noqa: F841
            break

    mmc_raw = meta_input.get("mapmycells") or {}
    meta = TaxonomyMeta(
        taxonomy_id=taxonomy_id,
        taxonomy_name=meta_input.get("taxonomy_name") or data.get("title"),
        species_id=meta_input.get("species_id"),
        species_label=meta_input.get("species_label"),
        tissue_id=meta_input.get("tissue_id"),
        tissue_label=meta_input.get("tissue_label"),
        anatomy_ontology=meta_input.get("anatomy_ontology"),
        source_file=source.name,
        ingest_date=str(date.today()),
        level_counts={},
        mapmycells=MapMyCellsMeta(
            at_taxonomy_id=mmc_raw.get("at_taxonomy_id"),
            stats_s3_url=mmc_raw.get("stats_s3_url"),
            markers_s3_url=mmc_raw.get("markers_s3_url"),
            local_stats_path=mmc_raw.get("local_stats_path"),
            local_markers_path=mmc_raw.get("local_markers_path"),
        ),
    )

    # Species dict from metadata
    species: dict | None = None
    if meta.species_id or meta.species_label:
        species = {}
        if meta.species_id:
            species["id"] = meta.species_id
        if meta.species_label:
            species["label"] = meta.species_label
            species["name_in_source"] = meta.species_label

    # Build name lookup for parent_hierarchy resolution
    name_lookup: dict[str, str] = {}
    for ann in data["annotations"]:
        acc = ann.get("cell_set_accession", "")
        label = ann.get("cell_label", "")
        if acc and label:
            name_lookup[acc] = label

    # Convert annotations to CellTypeNode dicts grouped by level
    by_level: dict[str, list[dict]] = {}
    for ann in data["annotations"]:
        labelset = ann.get("labelset", "")
        level = _cas_level_name(labelset)
        rank = labelset_rank.get(labelset, 0)
        acc = ann.get("cell_set_accession", "")
        label = ann.get("cell_label", "")
        parent_acc = ann.get("parent_cell_set_accession")

        # Build node CURIE: taxonomy_id prefix + accession
        # CAS accessions are already prefixed (e.g. CS202106160_79)
        # but some use hash-based format (e.g. subclass_label:HASH)
        node_id = f"CTX-HPF:{acc}" if acc else ""

        # Determine if terminal (leaf level = rank 0)
        is_terminal = rank == 0

        # Parent hierarchy
        parent_hierarchy: list[dict] = []
        if parent_acc:
            parent_name = name_lookup.get(parent_acc, parent_acc)
            # Infer parent level from its labelset (look up in annotations)
            parent_level = "UNKNOWN"
            for other in data["annotations"]:
                if other.get("cell_set_accession") == parent_acc:
                    parent_level = _cas_level_name(other.get("labelset", ""))
                    break
            parent_hierarchy.append({
                "level": parent_level,
                "name": parent_name,
                "cell_set_accession": parent_acc,
            })

        # Author annotation fields
        aaf = ann.get("author_annotation_fields", {})

        d: dict = {
            "id": node_id,
            "name": label,
            "cell_set_accession": acc,
            "taxonomy_id": taxonomy_id,
            "taxonomy_level": level,
            "taxonomy_rank": rank,
            "definition_basis": "ATLAS_TRANSCRIPTOMIC",
            "is_terminal": is_terminal,
        }
        if parent_hierarchy:
            d["parent_hierarchy"] = parent_hierarchy
        if species:
            d["species"] = species
        # Preserve rationale DOIs as-is
        dois = ann.get("rationale_dois", [])
        if dois:
            d["rationale_dois"] = dois
        # Preserve designation from author_annotation_fields
        designation = aaf.get("cell_set_designation")
        if designation:
            d["cell_set_designation"] = designation

        by_level.setdefault(level, []).append(d)

    # Write one TaxonomyNodeList YAML per level
    counts: dict[str, int] = {}
    for level, nodes in sorted(by_level.items()):
        # Use rank from first node for filename (levels are arbitrary names)
        safe_name = level.lower().replace("/", "_").replace(" ", "_")
        out_file = output_dir / f"{safe_name}.yaml"
        # Sort nodes by accession for stable output
        nodes.sort(key=lambda n: n.get("cell_set_accession", ""))
        with out_file.open("w", encoding="utf-8") as fh:
            yaml.dump(
                {
                    "taxonomy_id": taxonomy_id,
                    "taxonomy_level": level,
                    "taxonomy_rank": labelset_rank.get(
                        next(
                            (ls for ls in labelset_rank if _cas_level_name(ls) == level),
                            "",
                        ),
                        0,
                    ),
                    "nodes": nodes,
                },
                fh,
                allow_unicode=True,
                sort_keys=False,
                default_flow_style=False,
            )
        counts[level] = len(nodes)

    meta.level_counts = counts
    # Build level_hierarchy from labelset_rank + counts
    cas_hierarchy: list[dict] = []
    for ls_name, ls_rank in sorted(labelset_rank.items(), key=lambda x: x[1]):
        level = _cas_level_name(ls_name)
        if level in counts:
            entry: dict = {"level_name": level, "rank": ls_rank, "count": counts[level]}
            if ls_rank == 0:
                entry["is_terminal"] = True
            cas_hierarchy.append(entry)
    meta.level_hierarchy = cas_hierarchy
    meta_file = output_dir / "taxonomy_meta.yaml"
    with meta_file.open("w", encoding="utf-8") as fh:
        yaml.dump(_meta_to_dict(meta), fh, allow_unicode=True, sort_keys=False)

    return counts


# ── SQLite backend ─────────────────────────────────────────────────────────────

_DDL = """\
CREATE TABLE IF NOT EXISTS nodes (
  node_id                TEXT PRIMARY KEY,
  short_form             TEXT NOT NULL,
  label                  TEXT NOT NULL,
  taxonomy_id            TEXT NOT NULL,
  taxonomy_level         TEXT NOT NULL,
  taxonomy_rank          INTEGER,
  parent_id              TEXT,
  cl_id                  TEXT,
  cl_label               TEXT,
  cell_ontology_term     TEXT,
  nt_type                TEXT,
  defining_markers_scoped TEXT,
  defining_markers       TEXT,
  tf_markers             TEXT,
  merfish_markers        TEXT,
  np_markers             TEXT,
  neighborhood           TEXT,
  circadian_ratio        REAL,
  rationale              TEXT,
  rationale_dois         TEXT,
  male_female_ratio      REAL,
  n_cells                INTEGER
);

CREATE TABLE IF NOT EXISTS anat (
  node_id                  TEXT NOT NULL REFERENCES nodes(node_id),
  anat_id                  TEXT NOT NULL,
  anat_label               TEXT NOT NULL,
  cell_count               INTEGER,
  cell_ratio               REAL,
  count_in_or_near_100um   INTEGER,
  ratio_in_or_near_100um   REAL,
  cell_count_completeness  TEXT
);

-- Expression cache (#189): empty after a build, filled on demand from the
-- MapMyCells stats HDF5 by evidencell.expression_cache.
CREATE TABLE IF NOT EXISTS node_expression (
  node_id         TEXT NOT NULL REFERENCES nodes(node_id),
  symbol          TEXT NOT NULL,
  ensembl_id      TEXT,
  mean_expression REAL NOT NULL,
  PRIMARY KEY (node_id, symbol)
);

CREATE TABLE IF NOT EXISTS expression_genes (
  symbol          TEXT PRIMARY KEY,
  ensembl_id      TEXT,
  status          TEXT NOT NULL,
  source_file     TEXT NOT NULL,
  source_sha256   TEXT NOT NULL,
  loaded_at       TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_nodes_level  ON nodes(taxonomy_level);
CREATE INDEX IF NOT EXISTS idx_nodes_rank   ON nodes(taxonomy_rank);
CREATE INDEX IF NOT EXISTS idx_nodes_cl     ON nodes(cl_id);
CREATE INDEX IF NOT EXISTS idx_nodes_nt     ON nodes(nt_type);
CREATE INDEX IF NOT EXISTS idx_anat_node    ON anat(node_id);
CREATE INDEX IF NOT EXISTS idx_anat_region  ON anat(anat_id);
CREATE INDEX IF NOT EXISTS idx_node_expr_node    ON node_expression(node_id);
CREATE INDEX IF NOT EXISTS idx_node_expr_symbol  ON node_expression(symbol);
"""

_CLOSURE_DDL = """\
CREATE TABLE IF NOT EXISTS anat_terms (
  anat_id   TEXT PRIMARY KEY,
  label     TEXT NOT NULL,
  uberon_id TEXT
);

CREATE TABLE IF NOT EXISTS anat_hierarchy (
  parent_id TEXT NOT NULL,
  child_id  TEXT NOT NULL,
  PRIMARY KEY (parent_id, child_id)
);

CREATE TABLE IF NOT EXISTS anat_closure (
  ancestor_id   TEXT NOT NULL,
  descendant_id TEXT NOT NULL,
  depth         INTEGER NOT NULL,
  PRIMARY KEY (ancestor_id, descendant_id)
);

CREATE INDEX IF NOT EXISTS idx_closure_ancestor   ON anat_closure(ancestor_id);
CREATE INDEX IF NOT EXISTS idx_closure_descendant ON anat_closure(descendant_id);
CREATE INDEX IF NOT EXISTS idx_terms_uberon        ON anat_terms(uberon_id);
"""


# Schema hash — recomputed each module load; written into _meta.schema_hash
# at build time. Used by taxonomy_db_freshness() to detect mismatch when the
# schema has gained a column (or other structural change) since the on-disk
# DB was last built. Hash includes DDL only — index changes don't matter.
def _compute_schema_hash() -> str:
    import hashlib
    return hashlib.sha256((_DDL + _CLOSURE_DDL).encode("utf-8")).hexdigest()[:16]


_SCHEMA_HASH = _compute_schema_hash()


# ── Availability (fail closed) ────────────────────────────────────────────────
# Atlas-side properties (n_cells, parent supertype, taxonomy_level, expression,
# anatomy) live only in the taxonomy DB now that mapping-graph stubs are thin.
# DB files are gitignored, so a fresh worktree has none until
# `just build-taxonomy-db` runs. A missing DB must therefore raise, not read as
# "this node has no such properties".
#
# Read-only / preview paths may opt out with ALLOW_MISSING_DB_ENV=1, and get a
# loud stderr warning per taxonomy. Paths that write KB content never accept
# the opt-out: they call require_taxonomy_db directly.

ALLOW_MISSING_DB_ENV = "EVIDENCELL_ALLOW_MISSING_TAXONOMY_DB"

_MISSING_WARNED: set[str] = set()


class TaxonomyDBUnavailable(RuntimeError):
    """The taxonomy DB a lookup needs is missing or empty."""


def require_taxonomy_db(taxonomy_id: str) -> Path:
    """Return the path of a usable taxonomy DB, or raise TaxonomyDBUnavailable.

    "Usable" is kb_io.usable_sqlite -- not `exists()`, which a 0-byte file left
    behind by an earlier sqlite3.connect() would pass.
    """
    from evidencell.kb_io import usable_sqlite
    from evidencell.paths import taxonomy_db_path

    db_path = taxonomy_db_path(taxonomy_id)
    if usable_sqlite(db_path):
        return db_path
    state = "is empty (0 bytes)" if db_path.is_file() else "does not exist"
    raise TaxonomyDBUnavailable(
        f"Taxonomy DB for {taxonomy_id} {state}: {db_path}. "
        f"Run: just build-taxonomy-db {taxonomy_id}. "
        f"Read-only previews may proceed without atlas-side fields by setting "
        f"{ALLOW_MISSING_DB_ENV}=1."
    )


def missing_db_allowed() -> bool:
    import os
    return os.environ.get(ALLOW_MISSING_DB_ENV) == "1"


def taxonomy_db_or_none(taxonomy_id: str) -> Path | None:
    """require_taxonomy_db for read-only paths that honour the opt-out.

    Raises unless ALLOW_MISSING_DB_ENV=1; with it set, warns once per taxonomy
    on stderr and returns None.
    """
    try:
        return require_taxonomy_db(taxonomy_id)
    except TaxonomyDBUnavailable as exc:
        if not missing_db_allowed():
            raise
        if taxonomy_id not in _MISSING_WARNED:
            _MISSING_WARNED.add(taxonomy_id)
            print(
                f"WARNING: {ALLOW_MISSING_DB_ENV}=1 -- proceeding WITHOUT atlas-side "
                f"fields for {taxonomy_id}. {exc}",
                file=sys.stderr,
            )
        return None


class UnknownTaxonomyError(TaxonomyDBUnavailable):
    """A taxonomy_id has no store under kb/taxonomy/ -- nothing to build a DB from."""


# ── Accession key set (no DB) ─────────────────────────────────────────────────
# The set of node accessions a taxonomy defines, read straight from its YAML --
# the source of record -- so referential-integrity checks run where no DB is
# built (CI, fresh worktrees). A libyaml event scan takes ~12 s for WMBv1
# against ~135 s for a full pure-Python parse.

# tax_dir -> (stamp, accessions); stamp is (path, mtime_ns) over the level files.
_ACCESSION_CACHE: dict[Path, tuple[tuple, frozenset[str]]] = {}


def _node_accessions(stream) -> Iterator[str]:
    """Yield each top-level node's own cell_set_accession from a level file.

    Only `nodes[*].cell_set_accession` counts: cluster nodes also carry
    accessions inside `parent_hierarchy`, and those are references, not
    definitions.
    """
    # Frames: [is_mapping, expecting_key, last_key]
    stack: list[list] = []
    for ev in yaml.parse(stream, Loader=yaml.CSafeLoader):
        if isinstance(ev, (yaml.MappingEndEvent, yaml.SequenceEndEvent)):
            stack.pop()
            continue
        if not isinstance(ev, (yaml.ScalarEvent, yaml.AliasEvent,
                               yaml.MappingStartEvent, yaml.SequenceStartEvent)):
            continue
        parent = stack[-1] if stack else None
        in_mapping = parent is not None and parent[0]
        if in_mapping and parent[1]:
            # A key. Complex (non-scalar) keys do not occur in level files.
            parent[2] = ev.value if isinstance(ev, yaml.ScalarEvent) else None
            parent[1] = False
        elif in_mapping:
            if (
                isinstance(ev, yaml.ScalarEvent)
                and parent[2] == "cell_set_accession"
                and len(stack) == 3
                and stack[0][2] == "nodes"
            ):
                yield ev.value
            parent[1] = True
        if isinstance(ev, yaml.MappingStartEvent):
            stack.append([True, True, None])
        elif isinstance(ev, yaml.SequenceStartEvent):
            stack.append([False, False, None])


def taxonomy_accessions(tax_dir: Path) -> frozenset[str]:
    """Return every node accession the taxonomy at `tax_dir` defines.

    Raises UnknownTaxonomyError if `tax_dir` does not exist, and RuntimeError
    if PyYAML lacks libyaml -- the pure-Python fallback takes minutes, and a
    check that silently takes minutes gets skipped.
    """
    from evidencell.paths import iter_taxonomy_level_files, open_taxonomy_yaml

    if not tax_dir.is_dir():
        raise UnknownTaxonomyError(
            f"Taxonomy '{tax_dir.name}' has no store at {tax_dir}; ingest it "
            "(workflows/ingest-taxonomy.md) before anything can reference it."
        )
    if not hasattr(yaml, "CSafeLoader"):
        raise RuntimeError(
            "PyYAML was built without libyaml; taxonomy_accessions needs "
            "yaml.CSafeLoader. Reinstall PyYAML from a wheel."
        )
    files = list(iter_taxonomy_level_files(tax_dir))
    stamp = tuple((str(f), f.stat().st_mtime_ns) for f in files)
    cached = _ACCESSION_CACHE.get(tax_dir)
    if cached is not None and cached[0] == stamp:
        return cached[1]
    accessions: set[str] = set()
    for level_file in files:
        with open_taxonomy_yaml(level_file) as fh:
            accessions.update(_node_accessions(fh))
    result = frozenset(accessions)
    _ACCESSION_CACHE[tax_dir] = (stamp, result)
    return result


def _freshness_at(db_path: Path, yaml_dir: Path) -> tuple[bool, list[str]]:
    """Path-explicit freshness check (testable).

    Returns (is_stale, reasons). See `taxonomy_db_freshness` for semantics.
    """
    from evidencell.kb_io import usable_sqlite

    if not usable_sqlite(db_path):
        return True, [f"DB not found or empty at {db_path}"]

    reasons: list[str] = []

    # 1. Schema hash check
    try:
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            meta = dict(con.execute(
                "SELECT key, value FROM _meta "
                "WHERE key IN ('schema_hash', 'taxonomy_built_at')"
            ).fetchall())
            stored_hash = meta.get("schema_hash")
        finally:
            con.close()
    except sqlite3.Error as exc:
        return True, [f"DB unreadable ({exc})"]

    if stored_hash is None:
        reasons.append(
            "DB lacks _meta.schema_hash (built before staleness tracking landed)"
        )
    elif stored_hash != _SCHEMA_HASH:
        reasons.append(
            f"schema_hash mismatch (DB={stored_hash[:8]}, "
            f"current={_SCHEMA_HASH[:8]}) — schema gained or changed columns"
        )

    # 2. Source-newer-than-DB check, against the recorded build time. The
    # file mtime is not a build time: the expression cache writes to the DB
    # on use (#189), which would make a stale DB look fresh.
    db_mtime: float | None = None
    built_at = meta.get("taxonomy_built_at")
    if built_at:
        try:
            db_mtime = datetime.fromisoformat(built_at).timestamp()
        except ValueError:
            db_mtime = None
    if db_mtime is None:
        # DBs built before taxonomy_built_at was recorded.
        try:
            db_mtime = db_path.stat().st_mtime
        except OSError:
            return True, reasons + [f"DB mtime unreadable at {db_path}"]
    # Both forms: the largest level ships gzipped (cluster.yaml.gz, to stay
    # under GitHub's file limit), and a *.yaml-only glob never saw it change.
    yaml_files = (
        [*yaml_dir.glob("*.yaml"), *yaml_dir.glob("*.yaml.gz")] if yaml_dir.is_dir() else []
    )
    if yaml_files:
        newest_yaml = max(p.stat().st_mtime for p in yaml_files)
        if newest_yaml > db_mtime:
            yaml_dt = datetime.fromtimestamp(newest_yaml, tz=timezone.utc).isoformat(timespec="seconds")
            db_dt = datetime.fromtimestamp(db_mtime, tz=timezone.utc).isoformat(timespec="seconds")
            reasons.append(
                f"YAML newer than DB (newest YAML {yaml_dt}, DB {db_dt}) — "
                "re-ingest happened after last build"
            )

    return (bool(reasons), reasons)


def taxonomy_db_freshness(taxonomy_id: str) -> tuple[bool, list[str]]:
    """Check whether the on-disk taxonomy DB is fresh relative to the schema
    + the YAML source files.

    Returns (is_stale, reasons). is_stale is True if any check fails;
    reasons explain why. Empty reasons list when fresh.

    Checks performed:
      1. DB exists at kb/taxonomy/{taxonomy_id}/{taxonomy_id}.db
      2. _meta.schema_hash present and equal to current _SCHEMA_HASH
      3. _meta.taxonomy_built_at ≥ newest YAML mtime under
         kb/taxonomy/{taxonomy_id}/ (the DB file's mtime only for DBs that
         predate that key — cache writes change the mtime, not the build)

    Failure mode 2 means the schema gained a column since the DB was built
    (e.g. a new INTEGER field on `nodes`). Failure mode 3 means the YAML
    source files have been edited since the DB was built (re-ingest may
    have populated a new field, or a curator added enrichment).

    Both modes call for `just build-taxonomy-db {taxonomy_id}` and a re-run
    of any `gen-facts` command depending on the DB.
    """
    if not taxonomy_id:
        return False, []
    try:
        from evidencell.paths import taxonomy_dir
    except ImportError:
        return False, []
    tax_dir = taxonomy_dir(taxonomy_id)
    db_path = tax_dir / f"{taxonomy_id}.db"
    return _freshness_at(db_path, tax_dir)


def _iri_to_curie(iri: str) -> str | None:
    """Convert an OBO-graph IRI to a CURIE string.

    https://purl.brain-bican.org/ontology/mbao/MBA_399  →  MBA:399
    http://purl.obolibrary.org/obo/UBERON_0001954       →  UBERON:0001954
    Returns None for any IRI that doesn't fit the pattern.
    """
    term = iri.rstrip("/").rsplit("/", 1)[-1]
    if "_" not in term:
        return None
    prefix, local = term.split("_", 1)
    return f"{prefix}:{local}"


def _parse_anatomy_obograph(
    path: Path, prefix: str
) -> tuple[list[tuple[str, str, str | None]], list[tuple[str, str]]]:
    """Parse a BICAN atlas anatomy OBO JSON (Obograph) file for one CURIE prefix.

    Works for any entry in ANATOMY_ONTOLOGIES (MBA, DHBA, HBA …): the builds
    share one shape — intra-atlas tree via is_a + BFO:0000050 part_of, and a
    UBERON cross-reference as an is_a edge from the atlas term to a UBERON
    class. A ``{prefix}:ENTITY`` pseudo-root, if present, is excluded.

    Returns:
        terms: list of (anat_id, label, uberon_id_or_None)
        edges: list of (parent_id, child_id) for intra-atlas is_a/part_of edges
    """
    pfx = f"{prefix.upper()}:"
    root = f"{pfx}ENTITY"

    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)

    graph = data["graphs"][0]

    terms: list[tuple[str, str, str | None]] = []
    for node in graph.get("nodes", []):
        curie = _iri_to_curie(node.get("id", ""))
        if not curie or not curie.startswith(pfx) or curie == root:
            continue
        label = node.get("lbl", "")
        if node.get("type") != "CLASS" or not label:
            continue
        terms.append((curie, label, None))  # uberon_id filled from edges below

    # uberon_id: first UBERON target of an is_a edge from each atlas term
    uberon_map: dict[str, str] = {}
    tree_edges: list[tuple[str, str]] = []

    _PART_OF = "http://purl.obolibrary.org/obo/BFO_0000050"

    def _intra(sub: str, obj: str) -> bool:
        return sub.startswith(pfx) and obj.startswith(pfx) and obj != root

    for edge in graph.get("edges", []):
        pred = edge.get("pred", "")
        sub = _iri_to_curie(edge.get("sub", ""))
        obj = _iri_to_curie(edge.get("obj", ""))
        if not sub or not obj:
            continue
        if pred == "is_a":
            if _intra(sub, obj):
                tree_edges.append((obj, sub))  # sub is_a obj  ⟹  obj is parent
            elif sub.startswith(pfx) and obj.startswith("UBERON:"):
                uberon_map.setdefault(sub, obj)
        elif pred == _PART_OF:
            if _intra(sub, obj):
                tree_edges.append((obj, sub))  # sub part_of obj  ⟹  obj is spatial parent

    # Splice uberon_id back into terms
    terms = [(anat_id, label, uberon_map.get(anat_id)) for anat_id, label, _ in terms]

    return terms, tree_edges


def _compute_closure(edges: list[tuple[str, str]]) -> list[tuple[str, str, int]]:
    """Compute transitive closure of a parent→child edge list.

    Returns list of (ancestor_id, descendant_id, depth).
    Also includes reflexive pairs (node, node, 0) for every node.
    """
    children: dict[str, list[str]] = defaultdict(list)
    all_nodes: set[str] = set()
    for parent, child in edges:
        children[parent].append(child)
        all_nodes.add(parent)
        all_nodes.add(child)

    closure: list[tuple[str, str, int]] = []
    for root in all_nodes:
        closure.append((root, root, 0))
        # BFS downward
        queue = [(root, 0)]
        visited: set[str] = {root}
        while queue:
            node, depth = queue.pop(0)
            for child in children[node]:
                if child not in visited:
                    visited.add(child)
                    closure.append((root, child, depth + 1))
                    queue.append((child, depth + 1))

    return closure


# ── Quantitative expression scoring helpers ───────────────────────────────────

# Minimum log₂(CPM+1) value below which expression is considered unreliable
# (likely dropout or ambient RNA rather than real signal).
MIN_DETECTABLE: float = 0.1


def _expression_percentile(val: float, reference: list[float]) -> float:
    """Fraction of reference values strictly less than val (0.0–1.0)."""
    if not reference:
        return 0.0
    return sum(v < val for v in reference) / len(reference)


# ── Marker tier scoring (Phase 1 follow-up: cohort-relative) ──────────────────

# Cohort-percentile threshold above which a marker call gets the
# "specificity" bonus (positive: +2 instead of +1; negative: −2 instead of −1).
COHORT_SPECIFIC_PCT: float = 0.95


def _score_marker_tier(
    val: float, cohort_pct: float | None, is_negative: bool = False
) -> int:
    """Phase 1 follow-up scoring for a single marker on a single candidate.

    Cohort-relative; replaces the atlas-global / sibling-percentile scheme
    used by `_score_from_percentiles`. Three tiers per direction, anchored
    on the absolute MIN_DETECTABLE noise floor and the cohort percentile
    among surviving candidates.

    Positive markers (defining + neuropeptide):
      val < MIN_DETECTABLE                              → −1 (absent)
      val ≥ MIN_DETECTABLE, cohort_pct < 0.95           → +1 (present)
      val ≥ MIN_DETECTABLE, cohort_pct ≥ 0.95           → +2 (cohort-specific)

    Negative markers (absence confirms expectation):
      val < MIN_DETECTABLE                              → +1 (absent — confirms)
      val ≥ MIN_DETECTABLE, cohort_pct < 0.95           → −1 (present — contradicts)
      val ≥ MIN_DETECTABLE, cohort_pct ≥ 0.95           → −2 (aberrantly high)

    A `cohort_pct` of None (no surviving cohort or gene not in cohort
    distribution) collapses the +2 / −2 bonus to +1 / −1; the call still
    distinguishes presence from absence via MIN_DETECTABLE.
    """
    if val < MIN_DETECTABLE:
        return +1 if is_negative else -1
    is_specific = cohort_pct is not None and cohort_pct >= COHORT_SPECIFIC_PCT
    if is_negative:
        return -2 if is_specific else -1
    return +2 if is_specific else +1


def _coverage_for_gene(
    child_accs: list[str],
    gene: str,
    child_expression_data: dict[str, dict[str, float]],
) -> tuple[float, int]:
    """Return (coverage, n_children_with_data) for ``gene`` across children.

    Coverage = fraction of children with measured expression at-or-above
    ``MIN_DETECTABLE``. Children without any expression data for this gene
    are excluded from both numerator and denominator (no signal either way).

    Used at rank ≥ 1 to detect supertype-level heterogeneity: a strong
    parent mean with low child coverage indicates the marker is concentrated
    in a subset of children and the parent is not a coherent marker target.
    """
    if not child_accs or not child_expression_data:
        return 0.0, 0
    n_with = 0
    n_detected = 0
    for ca in child_accs:
        ce = child_expression_data.get(ca)
        if ce is None:
            continue
        val = ce.get(gene)
        if val is None:
            continue
        n_with += 1
        if val >= MIN_DETECTABLE:
            n_detected += 1
    if n_with == 0:
        return 0.0, 0
    return n_detected / n_with, n_with


# ── Metadata-marker vs expression discrepancies (#189) ───────────────────────
#
# Marker scores come from expression only. The atlas node's metadata marker
# lists (defining_markers_scoped / defining_markers / tf_markers /
# merfish_markers / np_markers) are cross-checked against measured
# expression and disagreements reported; they never change the score.

# Sibling-percentile bands (mid-rank percentile among nodes sharing the
# candidate's parent). Below LOW, a listed marker counts as "not expressed"
# — but only when its value is also under LOW_FRACTION of the highest
# sibling's: when every sibling expresses the gene strongly (Sst across
# Sst Gaba clusters, 10.5–12.7), the lowest one is not "not expressed".
# Above HIGH, an unlisted detectable gene counts as "expressed".
DISCREPANCY_LOW_SIBLING_PCT: float = 0.10
DISCREPANCY_LOW_FRACTION_OF_MAX: float = 0.5
DISCREPANCY_HIGH_SIBLING_PCT: float = 0.90

LISTED_NOT_EXPRESSED = "LISTED_NOT_EXPRESSED"
EXPRESSED_NOT_LISTED = "EXPRESSED_NOT_LISTED"
LISTED_NO_EXPRESSION_DATA = "LISTED_NO_EXPRESSION_DATA"


def _midrank_percentile(val: float, reference: list[float]) -> float | None:
    """Mid-rank percentile of ``val`` in ``reference`` (ties count half).

    Unlike ``_expression_percentile`` (strictly-below), equal values sit at
    the middle, so a gene expressed identically across all siblings reads
    0.5 rather than 0.0 and is not mistaken for the bottom of the band.
    """
    if not reference:
        return None
    below = sum(v < val for v in reference)
    equal = sum(v == val for v in reference)
    return (below + 0.5 * equal) / len(reference)


def _marker_discrepancies(
    genes: list[str],
    listed: set[str],
    node_expr: dict[str, float],
    sibling_vals: dict[str, list[float]],
) -> list[dict]:
    """Compare a candidate's metadata marker lists with measured expression.

    For each queried gene (aliases resolved for the "listed" check):

    - ``LISTED_NOT_EXPRESSED``: in the metadata lists, but mean expression
      is below ``MIN_DETECTABLE``, or in the bottom sibling band and under
      half the highest sibling's value. Points at a metadata error, a
      gene-version difference, or a scope mismatch.
    - ``EXPRESSED_NOT_LISTED``: detectable and in the top sibling band but
      absent from the lists. Informational — metadata lists are short.
    - ``LISTED_NO_EXPRESSION_DATA``: in the lists, but no expression value
      for this node, so the listing can't be checked.
    """
    from evidencell.marker_aliases import resolve_to_canonical_gene_symbol

    out: list[dict] = []
    for g in genes:
        is_listed = g in listed or resolve_to_canonical_gene_symbol(g) in listed
        val = node_expr.get(g)
        if val is None:
            if is_listed:
                out.append({
                    "gene": g, "kind": LISTED_NO_EXPRESSION_DATA,
                    "val": None, "sibling_pct": None,
                })
            continue
        sibs = sibling_vals.get(g, [])
        pct = _midrank_percentile(val, sibs)
        kind: str | None = None
        if is_listed and (
            val < MIN_DETECTABLE
            or (
                pct is not None
                and pct < DISCREPANCY_LOW_SIBLING_PCT
                and val < DISCREPANCY_LOW_FRACTION_OF_MAX * max(sibs)
            )
        ):
            kind = LISTED_NOT_EXPRESSED
        elif (
            not is_listed
            and val >= MIN_DETECTABLE
            and pct is not None
            and pct > DISCREPANCY_HIGH_SIBLING_PCT
        ):
            kind = EXPRESSED_NOT_LISTED
        if kind:
            out.append({
                "gene": g, "kind": kind, "val": round(val, 3),
                "sibling_pct": round(pct, 3) if pct is not None else None,
            })
    return out


def format_discrepancy_summary(discrepancies: list[dict]) -> str:
    """One-line human summary of a candidate's ``marker_discrepancies``."""
    labels = (
        (LISTED_NOT_EXPRESSED, "listed-not-expressed"),
        (EXPRESSED_NOT_LISTED, "expressed-not-listed"),
        (LISTED_NO_EXPRESSION_DATA, "listed-no-data"),
    )
    parts = []
    for kind, label in labels:
        genes = [d["gene"] for d in discrepancies if d["kind"] == kind]
        if genes:
            parts.append(f"{label}: {', '.join(genes)}")
    return "; ".join(parts) if parts else "no metadata/expression discrepancies"


def _score_from_percentiles(
    sibling_pct: float,
    global_pct: float,
    is_negative: bool = False,
    val: float | None = None,
) -> int:
    """Convert sibling and global percentiles to an integer score contribution.

    When ``val`` is supplied and below ``MIN_DETECTABLE``, the gene is treated
    as absent on the candidate; percentiles are not consulted because the
    underlying value is at noise-floor and the percentile would be ill-defined.

    Positive markers (defining / neuropeptide):
      val < MIN_DETECTABLE → −1  (absence penalty — defining marker not present)
      val ≥ MIN_DETECTABLE:
        sibling_pct ≥ 0.80  → +2  (top 20% among siblings — strong discriminator)
        sibling_pct ≥ 0.50  → +1  (above-median among siblings)
        sibling_pct < 0.50  → +1  (presence credit — gene is on, just non-discriminating)
        global_pct  ≥ 0.90  → +1 additional (only on top of a sibling-passing score
                                              ≥ 0.50; presence-only credit gets no
                                              global bonus)

    Negative markers (inverted — high expression is bad):
      val < MIN_DETECTABLE → +1  (absence confirms negative-marker expectation)
      val ≥ MIN_DETECTABLE:
        sibling_pct ≥ 0.80  → −2
        sibling_pct ≥ 0.50  → −1
        sibling_pct < 0.50  → +1
    """
    if val is not None and val < MIN_DETECTABLE:
        return +1 if is_negative else -1

    if is_negative:
        if sibling_pct >= 0.80:
            return -2
        if sibling_pct >= 0.50:
            return -1
        return +1
    else:
        if sibling_pct >= 0.80:
            score = 2
        elif sibling_pct >= 0.50:
            score = 1
        else:
            # Presence credit: gene is detectable but not a sibling discriminator.
            # Global bonus does not apply here — non-discriminating presence stays
            # below the score of even a single above-median match.
            return 1
        if global_pct >= 0.90:
            score += 1
        return score


def _expression_score(mean_expr: float) -> int:
    """Legacy absolute-threshold score — kept for backward compat with tests.

    Prefer percentile-based scoring via _score_from_percentiles() for new code.
    """
    if mean_expr >= 5.0:
        return 2
    if mean_expr >= 1.0:
        return 1
    if mean_expr >= 0.1:
        return 0
    return -2


def _neg_expression_score(mean_expr: float) -> int:
    """Legacy inverted absolute-threshold score — kept for backward compat with tests."""
    return -_expression_score(mean_expr)


# Registry of optional scoring criteria for find_candidates().
# Each entry maps a criterion name to:
#   column    — DB column on the nodes table
#   max_rank  — highest rank at which the column has data (0 = clusters only)
#   score     — points added on a match
#   test      — callable(column_value, direction_str) → bool
#
# Extend this dict to add new criteria without changing find_candidates() signature.
_OPTIONAL_CRITERIA_REGISTRY: dict[str, dict] = {
    "sex_bias": {
        "column": "male_female_ratio",
        "max_rank": 0,
        # Phase 1 follow-up D: bumped from +1 to +2. Sex_bias is a strong
        # prior for sexually dimorphic classical types — a hypothalamic
        # MALE_BIASED type matched against a cluster with male/female ratio
        # > 3 is more diagnostic than a single +1 marker hit suggests.
        "score": 2,
        "test": lambda mfr, direction: (
            mfr is not None and mfr < 0.3 if direction == "female"
            else mfr is not None and mfr > 3.0 if direction == "male"
            else False
        ),
    },
    # Future entries: "ephys_type": {...}, "morphology_class": {...}
}


class TaxonomyDB:
    """SQLite query index for a taxonomy, built from YAML reference files."""

    def __init__(
        self,
        db_path: Path,
        *,
        stats_path: Path | None = None,
        gene_mapping_path: Path | None = None,
    ) -> None:
        """``stats_path`` / ``gene_mapping_path`` override the registry-derived
        expression sources (``expression_cache.stats_h5_path`` /
        ``gene_mapping_path``); tests use them to point at a fixture file."""
        self.db_path = db_path
        self._stats_path = stats_path
        self._gene_mapping_path = gene_mapping_path

    def build_from_yaml(self, taxonomy_dir: Path) -> None:
        """Populate DB from kb/taxonomy/{taxonomy_id}/*.yaml{,.gz}.
        Idempotent (drops + rebuilds)."""
        from evidencell.paths import iter_taxonomy_level_files, open_taxonomy_yaml
        # Recorded as taxonomy_built_at: the freshness check compares YAML
        # mtimes against it. Taken before the YAML is read, so an edit made
        # during the build still reads as stale.
        built_at = datetime.now(tz=timezone.utc).isoformat()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(self.db_path)
        try:
            con.executescript(
                "DROP TABLE IF EXISTS node_expression;"
                "DROP TABLE IF EXISTS expression_genes;"
                "DROP TABLE IF EXISTS anat;"
                "DROP TABLE IF EXISTS nodes;"
            )
            con.executescript(_DDL)
            for yaml_file in iter_taxonomy_level_files(taxonomy_dir):
                with open_taxonomy_yaml(yaml_file) as fh:
                    data = yaml.safe_load(fh)
                file_rank: int | None = None
                if isinstance(data, dict) and "nodes" in data:
                    # TaxonomyNodeList format (current)
                    nodes = data["nodes"]
                    file_rank = data.get("taxonomy_rank")  # S1: rank from file header
                elif isinstance(data, list):
                    # Legacy flat list (backward compat during migration)
                    nodes = data
                else:
                    continue
                if not isinstance(nodes, list):
                    continue
                for nd in nodes:
                    self._insert_node(con, nd, file_rank=file_rank)
            con.executescript(
                "CREATE TABLE IF NOT EXISTS _meta (key TEXT PRIMARY KEY, value TEXT);"
            )
            con.execute(
                "INSERT OR REPLACE INTO _meta VALUES ('taxonomy_built_at', ?)",
                (built_at,),
            )
            # Pin the schema hash so taxonomy_db_freshness() can detect when
            # the schema has gained or lost a column since this DB was built.
            con.execute(
                "INSERT OR REPLACE INTO _meta VALUES ('schema_hash', ?)",
                (_SCHEMA_HASH,),
            )
            con.commit()
        finally:
            con.close()

    def _insert_node(
        self,
        con: sqlite3.Connection,
        nd: dict,
        file_rank: int | None = None,
    ) -> None:
        """Insert a CellTypeNode dict into the SQLite nodes + anat tables."""
        # node_id stored as bare accession (strip WMB: prefix for SQL join simplicity)
        raw_id = nd.get("id", "")
        node_id = raw_id.split(":", 1)[-1] if ":" in raw_id else raw_id
        short_form = nd.get("cell_set_accession") or node_id
        label = nd.get("name", "")
        tax_id = nd.get("taxonomy_id", "")
        tax_level = (nd.get("taxonomy_level") or "").lower()
        # S1: rank from node, falling back to file-level rank
        tax_rank = nd.get("taxonomy_rank") if nd.get("taxonomy_rank") is not None else file_rank

        # parent_id: bare accession from parent_hierarchy[0]
        parent_hierarchy = nd.get("parent_hierarchy") or []
        parent_id = parent_hierarchy[0].get("cell_set_accession") if parent_hierarchy else None

        # CL mapping
        cl_mapping = nd.get("cl_mapping") or {}
        cl_term = cl_mapping.get("cl_term") or {}
        cl_id = cl_term.get("id")
        cl_label = cl_term.get("label")
        cell_ontology_term = cl_term.get("name_in_source")

        # NT type
        nt_obj = nd.get("nt_type")
        if isinstance(nt_obj, dict):
            nt_type = nt_obj.get("name_in_source")
        elif isinstance(nt_obj, str):
            nt_type = nt_obj
        else:
            nt_type = None

        # Markers by category
        markers = nd.get("markers") or []
        defining_markers = [m["symbol"] for m in markers if m.get("category") == "DEFINING"]
        defining_markers_scoped = [m["symbol"] for m in markers if m.get("category") == "DEFINING_SCOPED"]
        tf_markers = [m["symbol"] for m in markers if m.get("category") == "TF"]
        merfish_markers = [m["symbol"] for m in markers if m.get("category") == "MERFISH"]
        np_pairs = [
            (m["symbol"], m.get("expression_score"))
            for m in markers if m.get("category") == "NEUROPEPTIDE"
        ]
        np_markers: str | None = (
            ",".join(
                f"{sym}:{score}" if score is not None else sym
                for sym, score in np_pairs
            ) or None
        )

        con.execute(
            """INSERT OR REPLACE INTO nodes VALUES (
               :node_id, :short_form, :label, :taxonomy_id, :taxonomy_level,
               :taxonomy_rank, :parent_id, :cl_id, :cl_label,
               :cell_ontology_term, :nt_type,
               :defining_markers_scoped, :defining_markers, :tf_markers,
               :merfish_markers, :np_markers, :neighborhood, :circadian_ratio,
               :rationale, :rationale_dois, :male_female_ratio, :n_cells
            )""",
            {
                "node_id": node_id,
                "short_form": short_form,
                "label": label,
                "taxonomy_id": tax_id,
                "taxonomy_level": tax_level,
                "taxonomy_rank": tax_rank,
                "parent_id": parent_id,
                "cl_id": cl_id,
                "cl_label": cl_label,
                "cell_ontology_term": cell_ontology_term,
                "nt_type": nt_type,
                "defining_markers_scoped": json.dumps(defining_markers_scoped)
                    if defining_markers_scoped else None,
                "defining_markers": json.dumps(defining_markers)
                    if defining_markers else None,
                "tf_markers": json.dumps(tf_markers) if tf_markers else None,
                "merfish_markers": json.dumps(merfish_markers) if merfish_markers else None,
                "np_markers": np_markers,
                "neighborhood": nd.get("neighborhood"),
                "circadian_ratio": None,  # not in CellTypeNode schema
                "rationale": None,        # not in CellTypeNode schema
                "rationale_dois": None,   # not in CellTypeNode schema
                "male_female_ratio": nd.get("male_female_ratio"),
                "n_cells": nd.get("n_cells"),
            },
        )
        for a in nd.get("anatomical_location") or []:
            anat_id = a.get("id")
            if not anat_id:
                continue
            con.execute(
                "INSERT INTO anat VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    node_id,
                    anat_id,
                    a.get("label") or a.get("name_in_source", ""),
                    a.get("cell_count"),
                    a.get("cell_ratio"),
                    a.get("count_in_or_near_100um"),
                    a.get("ratio_in_or_near_100um"),
                    a.get("cell_count_completeness"),
                ),
            )

    def _connect(self) -> sqlite3.Connection:
        # mode=rw, not a plain connect(): a plain connect() on a missing path
        # silently creates an empty DB, which every later exists() guard then
        # passes. rw opens an existing file and raises otherwise. Builds open
        # their own connection, which may create.
        con = sqlite3.connect(f"file:{self.db_path}?mode=rw", uri=True)
        con.row_factory = sqlite3.Row
        return con

    def query_by_region(self, anat_ids: list[str], level: str = "supertype") -> list[dict]:
        """Return nodes present in any of the given anatomy regions."""
        if not anat_ids:
            return []
        placeholders = ",".join("?" * len(anat_ids))
        sql = f"""
            SELECT DISTINCT n.*
            FROM nodes n
            JOIN anat a ON a.node_id = n.node_id
            WHERE a.anat_id IN ({placeholders})
              AND n.taxonomy_level = ?
            ORDER BY n.label
        """
        with self._connect() as con:
            rows = con.execute(sql, [*anat_ids, level]).fetchall()
        return [dict(r) for r in rows]

    def query_by_nt(self, nt_type: str, level: str = "supertype") -> list[dict]:
        """Return nodes matching neurotransmitter type (case-insensitive prefix).

        Note: in WMBv1, nt_type is only populated at cluster level. For supertype
        and above use query_by_nt_propagated() instead.
        """
        sql = """
            SELECT * FROM nodes
            WHERE nt_type LIKE ? AND taxonomy_level = ?
            ORDER BY label
        """
        with self._connect() as con:
            rows = con.execute(sql, [f"{nt_type}%", level]).fetchall()
        return [dict(r) for r in rows]

    def propagate_nt_types(
        self,
        child_level: str = "cluster",
        parent_level: str = "supertype",
    ) -> dict[str, str | None]:
        """Build a {node_id → nt_type} map for parent_level nodes by aggregating child NT.

        A parent is assigned an NT type only when ALL children at child_level share
        exactly one NT type. Returns None for mixed-NT or zero-cluster parents.
        Uses the parent_id foreign key stored in each child row.
        """
        sql = """
            SELECT parent_id,
                   COUNT(DISTINCT nt_type) AS n_types,
                   MAX(nt_type)            AS single_type
            FROM nodes
            WHERE taxonomy_level = ?
              AND parent_id      IS NOT NULL
              AND nt_type        IS NOT NULL
            GROUP BY parent_id
        """
        with self._connect() as con:
            rows = con.execute(sql, [child_level]).fetchall()
        return {
            r["parent_id"]: (r["single_type"] if r["n_types"] == 1 else None)
            for r in rows
        }

    def query_by_nt_propagated(
        self,
        nt_type: str,
        level: str = "supertype",
        child_level: str = "cluster",
    ) -> list[dict]:
        """Return nodes at level where all children share the given NT type.

        Propagates nt_type upward one hop (child_level → level). Useful for
        supertype-level NT queries in WMBv1 where nt_type is only stored on clusters.
        """
        nt_map = self.propagate_nt_types(child_level=child_level, parent_level=level)
        matching = [
            nid for nid, nt in nt_map.items()
            if nt and nt.lower().startswith(nt_type.lower())
        ]
        if not matching:
            return []
        placeholders = ",".join("?" * len(matching))
        with self._connect() as con:
            rows = con.execute(
                f"SELECT * FROM nodes WHERE node_id IN ({placeholders})"
                f"  AND taxonomy_level = ? ORDER BY label",
                [*matching, level],
            ).fetchall()
        return [dict(r) for r in rows]

    def query_by_cl(self, cl_id: str) -> list[dict]:
        """Return all nodes with a direct CL mapping to the given term."""
        with self._connect() as con:
            rows = con.execute(
                "SELECT * FROM nodes WHERE cl_id = ? ORDER BY taxonomy_level, label",
                (cl_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_node_by_accession(self, accession: str) -> dict | None:
        """Look up a single node by its accession.

        Accepts either bare short_form (`CS20230722_SUPT_0206`) or full CURIE
        (`WMB:CS20230722_SUPT_0206`). Returns the row as a dict, or None if no
        match.
        """
        if not accession:
            return None
        with self._connect() as con:
            row = con.execute(
                "SELECT * FROM nodes WHERE node_id = ? OR short_form = ? LIMIT 1",
                (accession, accession),
            ).fetchone()
        return dict(row) if row else None

    def get_parent_hierarchy(self, accession: str) -> list[dict]:
        """Walk the parent_id chain and return ancestors from immediate parent up.

        Each entry: `{level, name, cell_set_accession}`. Empty list if the node
        is missing or has no parent. Cycles are guarded by a visited set.
        """
        chain: list[dict] = []
        seen: set[str] = set()
        cur = self.get_node_by_accession(accession)
        while cur and cur.get("parent_id"):
            parent_id = cur["parent_id"]
            if parent_id in seen:
                break
            seen.add(parent_id)
            parent = self.get_node_by_accession(parent_id)
            if not parent:
                break
            chain.append({
                "level": parent.get("taxonomy_level", ""),
                "name": parent.get("label", ""),
                "cell_set_accession": parent.get("short_form", ""),
            })
            cur = parent
        return chain

    def taxonomy_id(self) -> str:
        """The taxonomy id recorded on this DB's nodes."""
        with self._connect() as con:
            row = con.execute(
                "SELECT taxonomy_id FROM nodes WHERE taxonomy_id IS NOT NULL LIMIT 1"
            ).fetchone()
        if not row:
            raise ValueError(f"No taxonomy_id recorded on any node in {self.db_path}")
        return row[0]

    def expression(
        self,
        symbols: Iterable[str],
        accessions: Iterable[str] | None = None,
        ranks: Iterable[int] | None = None,
    ) -> ExpressionLookup:
        """Mean expression of ``symbols`` on atlas nodes — the one accessor
        every expression consumer goes through (#189).

        Genes not yet cached are read from the MapMyCells stats HDF5 and
        cached in this DB first (see :mod:`evidencell.expression_cache`).
        Restrict nodes with ``accessions`` and/or ``ranks``. Genes that
        can't be measured (no Ensembl mapping, absent from the stats file)
        come back in ``not_measured`` with the reason — never as a silent
        empty result.

        Raises :class:`ExpressionUnavailable` when an uncached gene can't be
        loaded because the stats file or gene mapping is missing.
        """
        from evidencell import expression_cache as ec

        wanted = [s for s in dict.fromkeys(symbols) if s]
        if not wanted:
            return ExpressionLookup()
        tid: str | None = None
        stats = self._stats_path
        mapping = self._gene_mapping_path
        if stats is None or mapping is None:
            tid = self.taxonomy_id()
            stats = stats or ec.stats_h5_path(tid)
            mapping = mapping or ec.gene_mapping_path(tid)
        with self._connect() as con:
            ec.ensure_genes(
                con, tid or self.taxonomy_id(), wanted,
                stats_path=stats, mapping_path=mapping,
            )
            return ec.query(con, wanted, accessions=accessions, ranks=ranks)

    def get_node_marker_categories(
        self,
        accession: str,
    ) -> dict[str, str]:
        """Return ``{symbol: category}`` for an atlas node, where
        category is one of ``DEFINING`` / ``DEFINING_SCOPED`` / ``TF``
        / ``MERFISH`` / ``NEUROPEPTIDE``.

        Sourced from the JSON-encoded marker columns on the ``nodes``
        row (defining_markers, defining_markers_scoped, tf_markers,
        merfish_markers) plus the packed ``np_markers`` string. When a
        symbol appears in multiple categories, the highest-priority
        category wins (DEFINING > DEFINING_SCOPED > TF > MERFISH >
        NEUROPEPTIDE).
        """
        if not accession:
            return {}
        node = self.get_node_by_accession(accession)
        if not node:
            return {}
        out: dict[str, str] = {}
        # Lower-priority categories first; later assignments overwrite.
        for sym in _parse_np_markers_symbols(node.get("np_markers")):
            out[sym] = "NEUROPEPTIDE"
        for sym in _parse_json_list(node.get("merfish_markers")):
            out[sym] = "MERFISH"
        for sym in _parse_json_list(node.get("tf_markers")):
            out[sym] = "TF"
        for sym in _parse_json_list(node.get("defining_markers_scoped")):
            out[sym] = "DEFINING_SCOPED"
        for sym in _parse_json_list(node.get("defining_markers")):
            out[sym] = "DEFINING"
        return out

    def get_node_anat_rows(self, accession: str) -> list[dict]:
        """Return per-(anat_term) rows for an atlas node.

        Each entry: ``{anat_id, anat_label, cell_count, cell_ratio,
        count_in_or_near_100um, ratio_in_or_near_100um,
        cell_count_completeness}``. Empty list when the node has no
        recorded anatomy.

        This is the DB-side replacement for reading
        ``atlas.anatomical_location`` from the taxonomy YAML — same
        data, indexed and fast.
        """
        if not accession:
            return []
        node_id = accession.split(":", 1)[-1] if ":" in accession else accession
        with self._connect() as con:
            rows = con.execute(
                "SELECT anat_id, anat_label, cell_count, cell_ratio, "
                "count_in_or_near_100um, ratio_in_or_near_100um, "
                "cell_count_completeness FROM anat WHERE node_id = ?",
                (node_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def build_anat_closure(self, ontology_json: Path, prefix: str = "MBA") -> None:
        """Populate anat_terms, anat_hierarchy, and anat_closure from an atlas
        anatomy OBO JSON file (any ANATOMY_ONTOLOGIES prefix).

        Idempotent — drops and rebuilds the three closure tables on each call.
        The main nodes/anat tables are untouched. Records the ontology prefix
        and release tag in ``_meta``.
        """
        _anatomy_spec(prefix)  # fail fast on an unknown prefix
        terms, edges = _parse_anatomy_obograph(ontology_json, prefix)
        closure = _compute_closure(edges)

        con = sqlite3.connect(self.db_path)
        try:
            con.executescript(
                "DROP TABLE IF EXISTS anat_closure;"
                "DROP TABLE IF EXISTS anat_hierarchy;"
                "DROP TABLE IF EXISTS anat_terms;"
            )
            con.executescript(_CLOSURE_DDL)
            con.executemany(
                "INSERT INTO anat_terms VALUES (?, ?, ?)", terms
            )
            con.executemany(
                "INSERT OR IGNORE INTO anat_hierarchy VALUES (?, ?)", edges
            )
            con.executemany(
                "INSERT INTO anat_closure VALUES (?, ?, ?)", closure
            )
            con.executescript(
                "CREATE TABLE IF NOT EXISTS _meta (key TEXT PRIMARY KEY, value TEXT);"
            )
            release = _fetch_latest_ontology_release(prefix)
            now = datetime.now(tz=timezone.utc).isoformat()
            con.execute(
                "INSERT OR REPLACE INTO _meta VALUES ('anatomy_closure_ontology', ?)",
                (prefix.upper(),),
            )
            if release is not None:
                con.execute(
                    "INSERT OR REPLACE INTO _meta VALUES ('anatomy_closure_release', ?)",
                    (release,),
                )
            con.execute(
                "INSERT OR REPLACE INTO _meta VALUES ('anatomy_closure_built_at', ?)",
                (now,),
            )
            con.commit()
        finally:
            con.close()

    def get_descendants(self, anat_id: str, include_self: bool = True) -> list[str]:
        """Return all descendant anat_ids for a given region (requires closure tables).

        Raises RuntimeError if closure tables haven't been built yet.
        """
        with self._connect() as con:
            try:
                rows = con.execute(
                    "SELECT descendant_id FROM anat_closure WHERE ancestor_id = ?"
                    + ("" if include_self else " AND depth > 0"),
                    (anat_id,),
                ).fetchall()
            except sqlite3.OperationalError:
                raise RuntimeError(
                    "anat_closure table not found — run build_anat_closure() first "
                    "(justfile: just build-anat-closure)"
                )
        return [r[0] for r in rows]

    def get_anat_parents(self, anat_id: str) -> list[str]:
        """Return immediate-parent atlas anatomy IDs of ``anat_id`` from anat_hierarchy."""
        with self._connect() as con:
            try:
                rows = con.execute(
                    "SELECT parent_id FROM anat_hierarchy WHERE child_id = ?",
                    (anat_id,),
                ).fetchall()
            except sqlite3.OperationalError:
                return []
        return [r[0] for r in rows]

    _ALL_MARKER_COLS: tuple[str, ...] = (
        "defining_markers_scoped", "defining_markers", "tf_markers", "merfish_markers"
    )

    def _propagate_nt_by_rank(
        self,
        child_rank: int = 0,
        parent_rank: int = 1,
    ) -> dict[str, str | None]:
        """Like propagate_nt_types but using rank instead of level names."""
        sql = """
            SELECT p.node_id AS parent_id,
                   COUNT(DISTINCT c.nt_type) AS n_types,
                   MAX(c.nt_type)            AS single_type
            FROM nodes c
            JOIN nodes p ON c.parent_id = p.node_id
            WHERE c.taxonomy_rank = ?
              AND p.taxonomy_rank = ?
              AND c.nt_type IS NOT NULL
            GROUP BY p.node_id
        """
        with self._connect() as con:
            rows = con.execute(sql, [child_rank, parent_rank]).fetchall()
        return {
            r["parent_id"]: (r["single_type"] if r["n_types"] == 1 else None)
            for r in rows
        }

    def find_candidates(
        self,
        anat_ids: list[str] | None = None,
        anat_root_ids: list[str] | None = None,
        nt_type: str | None = None,
        markers: list[str] | None = None,
        negative_markers: list[str] | None = None,
        level: str | None = None,
        rank: int | None = None,
        marker_columns: list[str] | None = None,
        propagate_nt: bool = True,
        optional_criteria: dict[str, str] | None = None,
        expression_data: dict[str, dict[str, float]] | None = None,
        at_bypass: set[str] | None = None,
        at_hits: dict[str, dict] | None = None,
    ) -> list[dict]:
        """Return candidate nodes matching any combination of region, NT, and markers.

        Specify nodes to search via *either* ``rank`` (preferred, taxonomy-agnostic)
        or ``level`` (legacy, taxonomy-specific name string).  ``rank`` takes precedence
        when both are provided.

        anat_ids:          exact anat region IDs (leaf match)
        anat_root_ids:     region IDs resolved transitively via closure tables
        nt_type:           prefix match; propagated from clusters when propagate_nt=True
                           (required for supertype/subclass in WMBv1 where nt_type is null)
        markers:           gene symbols expected to be expressed; scored from expression
        marker_columns:    which metadata marker columns to cross-check against expression
                           (``marker_discrepancies``); defaults to all four
                           (defining_markers_scoped, defining_markers, tf_markers,
                           merfish_markers), plus np_markers. Never scored.
        propagate_nt:      when True (default), fall back to cluster-aggregated NT when the
                           node's own nt_type is null
        rank:              integer rank (0 = leaf). Selects nodes by taxonomy_rank column.
        level:             taxonomy level string (e.g. "cluster", "supertype"). Used when rank
                           is not provided, for backward compatibility.
        optional_criteria: dict mapping criterion name → expected direction string.
                           Supported criteria are declared in _OPTIONAL_CRITERIA_REGISTRY.
                           Each matching criterion adds its registered score bonus.
                           Criteria whose max_rank < current rank are silently skipped.
                           Unknown criteria emit a warning and are skipped.
                           Example: {"sex_bias": "female"}

        negative_markers: gene symbols expected to be absent; penalise candidates
                           where these are expressed.
        expression_data:  ``{node_id: {symbol: mean_expression}}`` for the queried
                          rank (and rank 0, for coverage) — ``TaxonomyDB.expression()``
                          ``.values``. Markers are scored from these values only; a gene
                          with no value on a candidate scores 0 (it is reported as not
                          measured by the caller). Metadata marker lists never score.

        Scoring:
          - Region (graded, from `region_fraction_100um`): +2 if ≥ 0.5,
            +1 if ≥ 0.1, +0.5 if > 0, else 0.
          - Region exact-match bonus: +1 when candidate has cells
            strictly in any of the curator-queried anat terms
            (`cell_count > 0`, not just proximity).
          - NT match (filter only — no explicit point award).
          - Marker scoring: expression only, cohort-relative tiers
            (``_score_marker_tier``), coverage-dampened at rank ≥ 1,
            negative markers inverted. No value on a candidate → 0.
          - Metadata marker lists are cross-checked, not scored: each
            candidate gets ``_marker_discrepancies``.
          - AT signal (if at_hits provided): F1 ≥ 0.5 → +3, ≥ 0.3 → +2,
            ≥ floor → +1.
          - Optional criteria add their registered bonus (default 1).

        Region filter (permissive): a candidate survives if any of its
        anat rows in `anat_ids ∪ anat_root_ids` has `cell_count > 0`
        (strict in-region) OR `count_in_or_near_100um > 0` (soma within
        100µm of the queried region). The 100µm-proximity signal
        replaces the legacy MBA-tree `expanded_anat` walk for
        registration-edge cases (CA1 ↔ subiculum etc.). brain_cell_KG
        materialises closure aggregates upstream, so `effective_anat`
        is the curator's literal term set — no descendant expansion
        on our side (it would double-count parent + descendant
        edges that already share the same rolled-up cells).

        Results sorted descending by score.
        """
        if rank is None and level is None:
            raise ValueError("Either rank or level must be specified")

        _marker_cols = tuple(marker_columns) if marker_columns else self._ALL_MARKER_COLS

        # `effective_anat` is the literal curator-supplied query set —
        # union of `anat_ids` and `anat_root_ids`. brain_cell_KG
        # materialises closure aggregates upstream (a cluster with cells
        # in CA1 stratum oriens has its own edges to Field CA1 AND to
        # Hippocampal formation, with rolled-up counts on each), so we
        # do NOT expand via `get_descendants()` on this side — that
        # would double-count parent + descendant rows. The legacy MBA-
        # tree `expanded_anat` walk (sibling-sublayer rescue via
        # parent-then-redescend) is replaced by physical 100µm
        # proximity: a soma in CA1 stratum oriens is within 100µm of
        # CA1 pyramidale and registers via `count_in_or_near_100um`.
        effective_anat: set[str] = set(anat_ids or []) | set(anat_root_ids or [])

        # Determine whether we're at leaf rank (rank 0) for NT propagation
        is_leaf = rank == 0 if rank is not None else (level == "cluster")

        # Pre-load propagated NT map for non-leaf levels when needed
        _nt_map: dict[str, str | None] = {}
        if nt_type and propagate_nt and not is_leaf:
            if rank is not None:
                # Propagate from rank 0 (leaf) to the target rank's level name
                _nt_map = self._propagate_nt_by_rank(child_rank=0, parent_rank=rank)
            else:
                _nt_map = self.propagate_nt_types(
                    child_level="cluster", parent_level=level,  # type: ignore[arg-type]
                )

        # Resolve current rank integer for optional_criteria rank gating
        effective_rank: int | None = rank  # None only when level-based (legacy path)

        # Validate optional_criteria keys against registry
        _active_criteria: list[tuple[str, str, dict]] = []  # (name, direction, entry)
        if optional_criteria:
            for name, direction in optional_criteria.items():
                entry = _OPTIONAL_CRITERIA_REGISTRY.get(name)
                if entry is None:
                    print(
                        f"  WARNING: optional_criteria key {name!r} not in "
                        "_OPTIONAL_CRITERIA_REGISTRY — skipped",
                        file=sys.stderr,
                    )
                    continue
                if effective_rank is not None and effective_rank > entry["max_rank"]:
                    # Criterion not available at this rank (e.g. sex_bias only at rank 0)
                    continue
                _active_criteria.append((name, direction, entry))

        # Select nodes by rank (preferred) or level
        with self._connect() as con:
            if rank is not None:
                rows = con.execute(
                    "SELECT * FROM nodes WHERE taxonomy_rank = ?", (rank,)
                ).fetchall()
            else:
                rows = con.execute(
                    "SELECT * FROM nodes WHERE taxonomy_level = ?", (level,)
                ).fetchall()

        _at_bypass = at_bypass or set()

        # ── Heterogeneity coverage at rank ≥ 1 ────────────────────────────
        # Coverage = fraction of a candidate's rank-0 (leaf) descendants
        # whose expression of a queried marker meets MIN_DETECTABLE. Used
        # to soft-dampen positive-marker tier scores at non-leaf ranks: a
        # strong parent mean with low leaf coverage indicates a marker
        # concentrated in a subset of leaves rather than a coherent
        # property of the candidate.
        #
        # Phase 1 follow-up C: descent target is rank 0 transitively, not
        # just rank N−1. For a rank-2 (subclass) candidate this collects
        # all leaf clusters under it across the supertype layer; for a
        # rank-1 (supertype) candidate the rank-0 children coincide with
        # its immediate children. Caller (find-candidates CLI) must load
        # rank-0 expression alongside the queried-rank data when rank > 0.
        parent_to_rank0: dict[str, list[str]] = {}
        child_expression_data: dict[str, dict[str, float]] = {}
        compute_coverage = (
            rank is not None and rank > 0 and expression_data is not None
        )
        # parent_to_rank0 (the leaf descendant map) is needed both for
        # heterogeneity coverage scoring AND for the region-filter
        # rank-0-descendant fallback below (the BCKG workaround). Build
        # it unconditionally at rank ≥ 1 — same code, two consumers.
        build_descendant_map = rank is not None and rank > 0
        if build_descendant_map:
            assert rank is not None
            all_parent_to_children: dict[str, list[str]] = defaultdict(list)
            node_rank_map: dict[str, int] = {}
            with self._connect() as con:
                all_rows = con.execute(
                    "SELECT node_id, parent_id, taxonomy_rank FROM nodes"
                ).fetchall()
            for r in all_rows:
                rdict = dict(r)
                pid = rdict.get("parent_id")
                rk = rdict.get("taxonomy_rank")
                nid = rdict["node_id"]
                if pid:
                    all_parent_to_children[pid].append(nid)
                if rk is not None:
                    node_rank_map[nid] = rk

            for row in rows:
                nid = dict(row)["node_id"]
                leaves: list[str] = []
                stack = list(all_parent_to_children.get(nid, []))
                while stack:
                    n = stack.pop()
                    if node_rank_map.get(n) == 0:
                        leaves.append(n)
                    else:
                        stack.extend(all_parent_to_children.get(n, []))
                parent_to_rank0[nid] = leaves

        if compute_coverage:
            assert expression_data is not None
            child_expression_data = expression_data

        # ──────────────────────────────────────────────────────────────────
        # Pass 1: hard filters. Apply region (programmatic only — LLM-adjacency
        # wiring removed in Phase 1 follow-up A) and NT prerequisites, then
        # collect survivors with the per-candidate state needed for scoring.
        # AT-bypassed candidates skip the filters; their direct cell-assignment
        # evidence overrides priors.
        # ──────────────────────────────────────────────────────────────────
        survivors: list[dict] = []
        for row in rows:
            nd = dict(row)
            node_acc = nd.get("node_id", "")
            bypassed = node_acc in _at_bypass

            node_anat_rows = self._get_anat(node_acc) if effective_anat else []
            region_fraction: float | None = None
            region_fraction_100um: float | None = None
            region_exact_match: bool = False
            region_evidence: str | None = None
            region_count_completeness: str | None = None
            if effective_anat:
                # Permissive region filter: candidate keeps its slot if
                # any of its own anat rows in `effective_anat` has either
                # `cell_count > 0` (strict in-region) or
                # `count_in_or_near_100um > 0` (soma within 100µm).
                # Per-source unfold means multiple rows per (cluster,
                # anat_id) — one per registration study (Yao, Zhuang…).
                # Each source is an independent measurement of the same
                # biological population; take MAX (most generous
                # estimate across studies), not SUM (which double-counts).
                strict_in_region: dict[str, int] = defaultdict(int)
                prox_in_region: dict[str, int] = defaultdict(int)
                completeness_in_region: dict[str, str | None] = {}
                for r in node_anat_rows:
                    aid = r.get("anat_id")
                    if aid in effective_anat:
                        strict_in_region[aid] = max(
                            strict_in_region[aid], r.get("cell_count") or 0
                        )
                        prox_in_region[aid] = max(
                            prox_in_region[aid], r.get("count_in_or_near_100um") or 0
                        )
                        # All per-source rows for the same (cluster, anat)
                        # share completeness — last write wins, idempotent.
                        completeness_in_region[aid] = r.get("cell_count_completeness")

                own_strict_hit = any(v > 0 for v in strict_in_region.values())
                own_prox_hit = any(v > 0 for v in prox_in_region.values())
                region_exact_match = own_strict_hit

                # `region_fraction` / `region_fraction_100um` normalise
                # against the candidate's *spatially-registered* cell
                # total — NOT `n_cells` (the 10x transcriptomic count,
                # which is a different sample). With KG closure
                # aggregation, the candidate's highest-ranked anat
                # rollup (typically MBA:997 "brain") carries the sum
                # over all painted descendants — that's the right
                # denominator. Take MAX over all candidate anat rows,
                # which naturally picks the broadest rollup
                # (descendants' counts can't exceed their ancestors').
                # Numerator: MAX over per-source rows at the matched
                # anat term, then MAX across matched terms (closure
                # means parent + descendant rows would overlap; MAX
                # avoids double-counting).
                cluster_total_strict = 0
                cluster_total_prox = 0
                for r in node_anat_rows:
                    cluster_total_strict = max(
                        cluster_total_strict, r.get("cell_count") or 0
                    )
                    cluster_total_prox = max(
                        cluster_total_prox, r.get("count_in_or_near_100um") or 0
                    )
                if strict_in_region and cluster_total_strict > 0:
                    region_fraction = (
                        max(strict_in_region.values()) / cluster_total_strict
                    )
                if prox_in_region and cluster_total_prox > 0:
                    winning_aid = max(prox_in_region, key=lambda k: prox_in_region[k])
                    region_fraction_100um = (
                        prox_in_region[winning_aid] / cluster_total_prox
                    )
                    region_count_completeness = completeness_in_region.get(winning_aid)

                if own_strict_hit or own_prox_hit:
                    region_evidence = "self"
                elif not bypassed:
                    # BCKG over-strip workaround at rank ≥ 1 — see the
                    # notes block below. Apply the same permissive rule
                    # to the union of rank-0-descendant anat rows.
                    descendant_anat_hit = False
                    if build_descendant_map:
                        leaves = parent_to_rank0.get(node_acc, [])
                        if leaves:
                            for leaf in leaves:
                                for lar in self._get_anat(leaf):
                                    aid = lar.get("anat_id")
                                    if aid in effective_anat:
                                        if (
                                            (lar.get("cell_count") or 0) > 0
                                            or (lar.get("count_in_or_near_100um") or 0) > 0
                                        ):
                                            descendant_anat_hit = True
                                            break
                                if descendant_anat_hit:
                                    break
                    if not descendant_anat_hit:
                        continue
                    region_evidence = "descendant_only"
                # NOTE on the BCKG over-strip workaround: brain_cell_KG
                # applies an upstream percent-of-cells cutoff that strips
                # non-dominant regions from non-leaf (rank ≥ 1) anat
                # rollups. Rank-0 (cluster) anat is unaffected, since it
                # comes from the source cluster-cell-anat table. The
                # fallback rescues rank ≥ 1 candidates whose own anat
                # missed entirely. Remove once BCKG ships a complete
                # upstream anat-rollup fix.

            if nt_type and not bypassed:
                node_nt = nd.get("nt_type") or _nt_map.get(node_acc)
                if node_nt:
                    nn, qt = node_nt.lower(), nt_type.lower()
                    if not (nn.startswith(qt) or qt.startswith(nn)):
                        continue

            # Per-candidate metadata-marker set: cross-checked against
            # expression for `_marker_discrepancies`, never scored. Covers
            # the JSON-array marker columns plus parsed np_markers symbols.
            cand_markers: set[str] = set()
            for col in _marker_cols:
                raw = nd.get(col)
                if raw:
                    cand_markers.update(json.loads(raw))
            np_raw = nd.get("np_markers")
            if np_raw:
                for part in np_raw.split(","):
                    sym = part.split(":")[0].strip()
                    if sym:
                        cand_markers.add(sym)

            nd["_node_expr"] = (
                expression_data.get(node_acc, {}) if expression_data else {}
            )
            nd["_node_markers"] = cand_markers
            nd["_bypassed"] = bypassed
            if region_fraction is not None:
                nd["_region_fraction"] = round(region_fraction, 3)
            if region_fraction_100um is not None:
                nd["_region_fraction_100um"] = round(region_fraction_100um, 3)
            if region_count_completeness is not None:
                nd["_region_count_completeness"] = region_count_completeness
            if effective_anat:
                nd["_region_exact_match"] = region_exact_match
                if region_evidence is not None:
                    nd["_region_evidence"] = region_evidence
            survivors.append(nd)

        # ──────────────────────────────────────────────────────────────────
        # Cohort distributions: built from survivors after filtering. The
        # cohort defines the relative-context for percentile scoring; once
        # region+NT remove obvious off-targets, "specific within the cohort"
        # is the meaningful question (not "specific atlas-wide"). Candidates
        # without a value for a queried gene contribute 0.0 so the
        # distribution covers the entire surviving pool.
        # ──────────────────────────────────────────────────────────────────
        queried_genes: set[str] = set(markers or []) | set(negative_markers or [])
        cohort_gene_vals: dict[str, list[float]] = {
            g: [s["_node_expr"].get(g, 0.0) for s in survivors]
            for g in queried_genes
        }

        # Sibling groups (same parent, same rank) for the discrepancy bands.
        # Unlike the cohort, siblings are taken from every node at the rank.
        siblings_of: dict[str | None, list[str]] = defaultdict(list)
        for row in rows:
            rd = dict(row)
            siblings_of[rd.get("parent_id")].append(rd["node_id"])
        discrepancy_genes = list(dict.fromkeys([*(markers or []), *(negative_markers or [])]))

        # ──────────────────────────────────────────────────────────────────
        # Pass 2: score each survivor using the cohort distributions.
        # ──────────────────────────────────────────────────────────────────
        results = []
        for nd in survivors:
            score: float = 0
            node_acc = nd["node_id"]
            node_expr = nd.pop("_node_expr")
            cand_markers = nd.pop("_node_markers")
            nd.pop("_bypassed", None)
            expr_detail: dict[str, dict] = {}
            children = (
                parent_to_rank0.get(node_acc, []) if compute_coverage else []
            )

            # Positive markers (defining + neuropeptide).
            if markers:
                for m in markers:
                    if m in node_expr:
                        val = node_expr[m]
                        reliable = val >= MIN_DETECTABLE
                        cohort_pct = _expression_percentile(
                            val, cohort_gene_vals.get(m, [])
                        )
                        tier = _score_marker_tier(
                            val, cohort_pct, is_negative=False
                        )
                        # Coverage dampening at rank ≥ 1: positive marker
                        # credit on a heterogeneous supertype is reduced by
                        # sqrt(coverage). Negative-tier (absence) propagates
                        # undampened — supertype-level absence stands on
                        # its own.
                        coverage: float | None = None
                        delta: float = float(tier)
                        if compute_coverage and tier > 0 and children:
                            cov, n_with = _coverage_for_gene(
                                children, m, child_expression_data
                            )
                            if n_with > 0:
                                coverage = cov
                                delta = tier * (cov ** 0.5)
                        entry: dict = {
                            "val": val,
                            "reliable": reliable,
                            "cohort_pct": round(cohort_pct, 3),
                            "raw_tier": tier,
                            "score": (
                                round(delta, 3)
                                if isinstance(delta, float)
                                else delta
                            ),
                            "source": "expression",
                        }
                        if coverage is not None:
                            entry["coverage"] = round(coverage, 3)
                        expr_detail[m] = entry
                        score += delta
                    # No value → not measured on this node: scores 0. The
                    # metadata lists never substitute (#189).

            # Negative markers (option A: cohort-relative tier).
            if negative_markers:
                for m in negative_markers:
                    if m in node_expr:
                        val = node_expr[m]
                        reliable = val >= MIN_DETECTABLE
                        cohort_pct = _expression_percentile(
                            val, cohort_gene_vals.get(m, [])
                        )
                        tier = _score_marker_tier(
                            val, cohort_pct, is_negative=True
                        )
                        expr_detail[f"-{m}"] = {
                            "val": val,
                            "reliable": reliable,
                            "cohort_pct": round(cohort_pct, 3),
                            "raw_tier": tier,
                            "score": tier,
                            "source": "expression",
                        }
                        score += tier

            if expr_detail:
                nd["_expression_detail"] = expr_detail

            if discrepancy_genes:
                sib_ids = siblings_of.get(nd.get("parent_id"), [node_acc])
                sibling_vals = {
                    g: [
                        expression_data[sid][g]
                        for sid in sib_ids
                        if expression_data and g in expression_data.get(sid, {})
                    ]
                    for g in discrepancy_genes
                }
                nd["_marker_discrepancies"] = _marker_discrepancies(
                    discrepancy_genes, cand_markers, node_expr, sibling_vals,
                )

            # ── Annotation transfer (Stage A signal) ──────────────────────
            # F1 buckets (rough first cut; review after live data):
            #   F1 ≥ 0.5  → +3  (strong direct cell-assignment evidence)
            #   F1 ≥ 0.3  → +2
            #   F1 ≥ floor → +1
            if at_hits:
                hit = at_hits.get(node_acc)
                if hit:
                    f1 = float(hit.get("f1") or 0.0)
                    if f1 >= 0.5:
                        at_delta = 3
                    elif f1 >= 0.3:
                        at_delta = 2
                    else:
                        at_delta = 1
                    score += at_delta
                    nd["_at_hit"] = {
                        "f1": f1,
                        "n_cells": hit.get("n_cells"),
                        "target_level": hit.get("target_level"),
                        "target_name": hit.get("target_name"),
                        "score": at_delta,
                    }

            # Graded region score from `region_fraction_100um`. Replaces
            # the legacy flat region-survival bonus — a candidate with
            # most of its cells inside/near the queried region scores
            # higher than one with scatter at the edge. With closure
            # aggregation, strict-in-region cells also contribute to
            # the 100µm proximity numerator (a soma inside a region is
            # by definition within 100µm of it), so this signal
            # subsumes "is the candidate located here?" generally.
            #
            # The only zero case is the DESCENDANT_ONLY rescue path:
            # the candidate's own anat has no qualifying hit and the
            # rank-0-children-union rescued it. `_region_fraction_100um`
            # is then None (or 0) and the graded region score is 0 —
            # the `region_evidence: DESCENDANT_ONLY` flag carries the
            # weak-signal record.
            rf100 = nd.get("_region_fraction_100um")
            if rf100 is not None:
                if rf100 >= 0.5:
                    score += 2
                elif rf100 >= 0.1:
                    score += 1
                elif rf100 > 0:
                    score += 0.5

            # Region exact-match bonus (Phase 1 follow-up E, retained):
            # +1 when the candidate has cells strictly (not just
            # proximity) in any curator-queried anat term. Preserves
            # discrimination between candidates centred in the region
            # and those rescued only by 100µm scatter.
            if nd.pop("_region_exact_match", False):
                score += 1

            criteria_applied: list[str] = []
            for name, direction, entry_def in _active_criteria:
                col_val = nd.get(entry_def["column"])
                if entry_def["test"](col_val, direction):
                    score += entry_def["score"]
                    criteria_applied.append(f"{name}={direction}")
            if criteria_applied:
                nd["_criteria_applied"] = criteria_applied

            # Keep candidates with non-negative score. Hard filters above
            # already eliminate region/NT mismatches; a surviving candidate
            # with score == 0 still passed real criteria and deserves a
            # ranking slot. Negative scores indicate net counter-evidence
            # (multiple absent defining markers, off-target negative
            # markers) — drop.
            if score >= 0:
                nd["_score"] = score
                results.append(nd)

        results.sort(key=lambda x: x["_score"], reverse=True)
        return results

    def _get_anat(self, node_id: str) -> list[dict]:
        with self._connect() as con:
            rows = con.execute(
                "SELECT * FROM anat WHERE node_id = ?", (node_id,)
            ).fetchall()
        return [dict(r) for r in rows]


# ── CLI entry point ────────────────────────────────────────────────────────────

def _detect_cas_format(source: Path) -> bool:
    """Peek at a JSON file to check if it's CAS format (has annotations + labelsets)."""
    with source.open(encoding="utf-8") as fh:
        # Read enough to find top-level keys without loading the whole file
        try:
            data = json.load(fh)
        except json.JSONDecodeError:
            return False
    return _is_cas_format(data)


def _classical_positive_markers(classical: dict) -> list[str]:
    """Extract symbols for the positive-marker channel from a classical node.

    Defining markers and neuropeptides are folded into a single list because
    they feed the same Stage A scoring path; the scoring function does not
    distinguish them. Order: defining markers first, then neuropeptides not
    already present (de-duped, defining-priority).

    Protein-name markers (``PV``, ``CB``, ``mGluR1`` …) are left out: see
    :func:`_classical_protein_alias_markers`.
    """
    out: list[str] = []
    for m in classical.get("defining_markers") or []:
        sym = m.get("symbol") if isinstance(m, dict) else m
        if sym and not _is_protein_alias(sym):
            out.append(sym)
    for m in classical.get("neuropeptides") or []:
        sym = m.get("symbol") if isinstance(m, dict) else m
        if sym and sym not in out and not _is_protein_alias(sym):
            out.append(sym)
    return out


def _classical_negative_markers(classical: dict) -> list[str]:
    """Extract symbols for the negative-marker channel from a classical node
    (protein-name markers left out, as for positive markers)."""
    out: list[str] = []
    for m in classical.get("negative_markers") or []:
        sym = m.get("symbol") if isinstance(m, dict) else m
        if sym and not _is_protein_alias(sym):
            out.append(sym)
    return out


def _classical_protein_alias_markers(classical: dict) -> list[str]:
    """Marker symbols Stage A does not score because they are protein names
    that only resolve to a gene through ``marker_aliases``.

    That alias table is an ad hoc stopgap. Scoring through it changed
    rankings (``olm_cell_ca1``, PR #207), so Stage A keeps its pre-#189
    behaviour — these markers contribute nothing — until gene identity is
    resolved properly (#216). Stage B still resolves them for its
    property comparisons, as before.
    """
    out: list[str] = []
    for key in ("defining_markers", "neuropeptides", "negative_markers"):
        for m in classical.get(key) or []:
            sym = m.get("symbol") if isinstance(m, dict) else m
            if sym and _is_protein_alias(sym) and sym not in out:
                out.append(sym)
    return out


def _is_protein_alias(symbol: str) -> bool:
    from evidencell.marker_aliases import resolve_to_canonical_gene_symbol

    return resolve_to_canonical_gene_symbol(symbol) != symbol


def _cmd_ingest(source: str, taxonomy_id: str) -> None:
    from evidencell.paths import taxonomy_dir
    out = taxonomy_dir(taxonomy_id)
    src = Path(source)
    is_cas = _detect_cas_format(src)
    fmt = "CAS" if is_cas else "VFB graph export"
    print(f"Ingesting {source} ({fmt} format) → {out}/")
    if is_cas:
        counts = ingest_cas_to_yaml(src, taxonomy_id, out)
    else:
        counts = ingest_to_yaml(src, taxonomy_id, out)
    total = sum(counts.values())
    for lvl, n in sorted(counts.items()):
        print(f"  {lvl}: {n:,} nodes")
    print(f"  TOTAL: {total:,} nodes")
    print(f"YAML files written to {out}/")


def _cmd_build_db(taxonomy_id: str) -> None:
    from evidencell.paths import taxonomy_dir, taxonomy_db_path
    tdir = taxonomy_dir(taxonomy_id)
    db_path = taxonomy_db_path(taxonomy_id)
    print(f"Building SQLite index from {tdir}/ → {db_path}")
    db = TaxonomyDB(db_path)
    db.build_from_yaml(tdir)
    con = sqlite3.connect(db_path)
    n_nodes = con.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
    n_anat = con.execute("SELECT COUNT(*) FROM anat").fetchone()[0]
    con.close()
    print(f"  nodes: {n_nodes:,}  anat rows: {n_anat:,}")
    print(f"DB written to {db_path}")


def _cmd_sync_mapmycells_paths(taxonomy_id: str) -> None:
    """Sync local_stats_path / local_markers_path from the AT persisted spec into
    taxonomy_meta.yaml, converting absolute paths to repo-relative."""
    from evidencell.paths import taxonomy_meta_path, repo_root
    root = repo_root()

    # Read AT persisted spec
    at_spec_path = root / "annotation_transfer" / "taxonomies" / f"{taxonomy_id}.yaml"
    if not at_spec_path.exists():
        print(f"  No AT persisted spec at {at_spec_path} — nothing to sync.")
        return

    with at_spec_path.open(encoding="utf-8") as fh:
        at_spec = yaml.safe_load(fh)

    stats_abs = at_spec.get("local_stats_path")
    markers_abs = at_spec.get("local_markers_path")

    if not stats_abs and not markers_abs:
        print("  AT spec has no local paths set — nothing to sync.")
        return

    def _to_rel(p: str | None) -> str | None:
        if not p:
            return None
        try:
            return str(Path(p).relative_to(root))
        except ValueError:
            return p  # keep absolute if not under repo root

    stats_rel = _to_rel(stats_abs)
    markers_rel = _to_rel(markers_abs)

    # Update taxonomy_meta.yaml
    meta_path = taxonomy_meta_path(taxonomy_id)
    if not meta_path.exists():
        print(f"  taxonomy_meta.yaml not found at {meta_path} — skipping.")
        return

    with meta_path.open(encoding="utf-8") as fh:
        meta = yaml.safe_load(fh) or {}

    mmc = meta.setdefault("mapmycells", {})
    if stats_rel:
        mmc["local_stats_path"] = stats_rel
    if markers_rel:
        mmc["local_markers_path"] = markers_rel

    with meta_path.open("w", encoding="utf-8") as fh:
        yaml.dump(meta, fh, allow_unicode=True, sort_keys=False)

    print(f"  Updated {meta_path}")
    if stats_rel:
        print(f"    local_stats_path:   {stats_rel}")
    if markers_rel:
        print(f"    local_markers_path: {markers_rel}")


def _cmd_query_gene_expression(
    taxonomy_id: str,
    accessions: list[str],
    genes: list[str],
) -> None:
    """Query precomputed stats HDF5 for mean expression of genes in given clusters.

    genes may be:
      - Gene symbols (looked up case-insensitively against col_names)
      - Ensembl IDs (ENSMUSG… / ENSG…)
      - "Symbol=EnsemblID" pairs (e.g. "Rbfox3=ENSMUSG00000032060")

    Output: JSON with keys = cell_set_accession, values = {label: mean_expr}.
    Genes absent from the H5 col_names are reported as null.

    Reads the stats file directly (only the requested columns), bypassing
    the DB expression cache — a debugging probe, not a scoring path.
    """
    import h5py
    import numpy as np

    from evidencell.expression_cache import stats_h5_path

    try:
        h5_path = stats_h5_path(taxonomy_id)
    except ExpressionUnavailable as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(1)
    if not h5_path.exists():
        print(json.dumps({
            "error": f"Stats file not found: {h5_path}. "
                     f"Run: just fetch-mapmycells {taxonomy_id}"
        }))
        sys.exit(1)

    with h5py.File(h5_path, "r") as f:
        # Datasets are JSON-encoded scalar strings in this format
        col_names: list[str] = json.loads(f["col_names"][()])
        cluster_to_row: dict[str, int] = json.loads(f["cluster_to_row"][()])
        col_idx_map = {c: i for i, c in enumerate(col_names)}
        col_lower = {c.lower(): i for i, c in enumerate(col_names)}

        # Parse gene entries and build label → column index mapping
        gene_indices: dict[str, int | None] = {}
        for g in genes:
            if "=" in g:
                label, ens_id = g.split("=", 1)
                gene_indices[label] = col_idx_map.get(ens_id)
            elif g.startswith("ENSMUSG") or g.startswith("ENSG"):
                gene_indices[g] = col_idx_map.get(g)
            else:
                gene_indices[g] = col_lower.get(g.lower())

        cols = sorted({c for c in gene_indices.values() if c is not None})
        col_pos = {c: i for i, c in enumerate(cols)}
        sums = np.asarray(f["sum"][:, cols], dtype=float) if cols else None
        n_cells = np.asarray(f["n_cells"][:], dtype=float)

    result: dict[str, dict[str, float | None]] = {}
    for acc in accessions:
        row_idx = cluster_to_row.get(acc)
        if row_idx is None or sums is None or n_cells[row_idx] <= 0:
            result[acc] = {g: None for g in gene_indices}
            continue
        expr: dict[str, float | None] = {}
        for label, col_idx in gene_indices.items():
            if col_idx is None:
                expr[label] = None
            else:
                val = float(sums[row_idx, col_pos[col_idx]] / n_cells[row_idx])
                expr[label] = round(val, 4) if val != 0.0 else 0.0
        result[acc] = expr

    print(json.dumps(result, indent=2))


def _cmd_show_meta(taxonomy_id: str) -> None:
    meta = read_taxonomy_meta(taxonomy_id)
    print(f"taxonomy_id:       {meta.taxonomy_id}")
    print(f"taxonomy_name:     {meta.taxonomy_name}")
    print(f"species:           {meta.species_label} ({meta.species_id})")
    print(f"tissue:            {meta.tissue_label} ({meta.tissue_id})")
    print(f"anatomy_ontology:  {meta.anatomy_ontology}")
    print(f"source_query:      {meta.source_query}")
    print(f"source_file:       {meta.source_file}")
    print(f"ingest_date:       {meta.ingest_date}")
    print(f"level_counts:      {meta.level_counts}")
    mmc = meta.mapmycells
    print("mapmycells:")
    print(f"  at_taxonomy_id:  {mmc.at_taxonomy_id}")
    print(f"  stats_s3_url:    {mmc.stats_s3_url}")
    print(f"  markers_s3_url:  {mmc.markers_s3_url}")
    print(f"  local_stats:     {mmc.local_stats_path}")
    print(f"  local_markers:   {mmc.local_markers_path}")


def fetch_anatomy_ontology(prefix: str, dest: Path | None = None) -> Path:
    """Download an atlas anatomy ontology's OBO JSON to its canonical local path
    (or ``dest``). Tries the latest-release asset first, then raw ``main``.
    Returns the path written.
    """
    import urllib.error

    dest_path = dest if dest is not None else anatomy_ontology_path(prefix)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    spec = _anatomy_spec(prefix)
    print(f"Downloading {prefix.upper()} ontology ({spec['description']}) → {dest_path}")
    last_exc: Exception | None = None
    for url in anatomy_ontology_urls(prefix):
        print(f"  URL: {url}")
        try:
            with urllib.request.urlopen(url) as resp:  # noqa: S310
                data = resp.read()
        except urllib.error.HTTPError as exc:
            print(f"    {exc.code} — trying next source")
            last_exc = exc
            continue
        if not data.lstrip().startswith(b"{"):
            print("    response is not JSON (HTML landing page?) — trying next source")
            last_exc = ValueError(f"non-JSON response from {url}")
            continue
        dest_path.write_bytes(data)
        print(f"  Downloaded {len(data) // 1024:,} KB")
        return dest_path
    raise RuntimeError(
        f"Could not download {prefix.upper()} ontology from any known URL"
    ) from last_exc


def _cmd_fetch_anatomy(prefix: str, dest: str | None = None) -> None:
    try:
        fetch_anatomy_ontology(prefix, Path(dest) if dest else None)
    except (ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}")
        raise SystemExit(1)


def _cmd_build_closure(taxonomy_id: str, ontology_json: str | None = None) -> None:
    """Build the anat closure tables for a taxonomy.

    The ontology prefix comes from ``anatomy_ontology`` in the taxonomy's
    taxonomy_meta.yaml; the JSON path defaults to that ontology's canonical
    download location and may be overridden positionally.
    """
    try:
        db_path = require_taxonomy_db(taxonomy_id)
    except TaxonomyDBUnavailable as exc:
        print(f"ERROR: {exc}")
        raise SystemExit(1)
    meta = read_taxonomy_meta(taxonomy_id)
    prefix = (meta.anatomy_ontology or "").upper()
    if not prefix:
        print(
            f"ERROR: taxonomy_meta.yaml for {taxonomy_id} declares no anatomy_ontology; "
            f"set it to one of {sorted(ANATOMY_ONTOLOGIES)} and re-ingest"
        )
        raise SystemExit(1)
    try:
        onto_path = Path(ontology_json) if ontology_json else anatomy_ontology_path(prefix)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        raise SystemExit(1)
    if not onto_path.exists():
        print(
            f"ERROR: {prefix} ontology JSON not found at {onto_path} — "
            f"run: just fetch-anat-ontology {prefix}"
        )
        raise SystemExit(1)
    print(f"Building {prefix} anat closure from {onto_path} → {db_path}")
    db = TaxonomyDB(db_path)
    db.build_anat_closure(onto_path, prefix)
    con = sqlite3.connect(db_path)
    n_terms = con.execute("SELECT COUNT(*) FROM anat_terms").fetchone()[0]
    n_edges = con.execute("SELECT COUNT(*) FROM anat_hierarchy").fetchone()[0]
    n_closure = con.execute("SELECT COUNT(*) FROM anat_closure").fetchone()[0]
    n_uberon = con.execute(
        "SELECT COUNT(*) FROM anat_terms WHERE uberon_id IS NOT NULL"
    ).fetchone()[0]
    con.close()
    print(f"  anat_terms: {n_terms:,}  ({n_uberon:,} with UBERON xref)")
    print(f"  anat_hierarchy edges: {n_edges:,}")
    print(f"  anat_closure rows: {n_closure:,}")


def _resolve_anat_by_name(con: "sqlite3.Connection", name: str) -> list[str]:
    """Fallback: resolve an anatomical location name to atlas anatomy IDs by
    label matching against anat_terms (whichever ontology the closure was
    built from).

    Used when a UBERON ID has no xref in the atlas ontology.  Tries direct
    substring match first, then applies Latin→English layer synonyms and
    hippocampal field prefix normalisation (e.g. "CA1 stratum pyramidale"
    → "Field CA1, pyramidal layer").
    """
    if not name:
        return []

    norm = name.lower().strip()

    # Latin→English layer synonyms (hippocampal nomenclature)
    _LAYER_SYNONYMS = {
        "stratum pyramidale": "pyramidal layer",
        "stratum moleculare": "molecular layer",
    }

    # 1. Direct substring match on the atlas label (also try with commas/punctuation stripped)
    rows = con.execute(
        "SELECT anat_id FROM anat_terms WHERE LOWER(label) LIKE ?",
        (f"%{norm}%",),
    ).fetchall()
    if rows:
        return [r[0] for r in rows]

    # 1b. Try keyword match — all significant words must appear in the label
    words = [w for w in norm.split() if len(w) > 2]
    if len(words) >= 2:
        where = " AND ".join(["LOWER(label) LIKE ?"] * len(words))
        params = [f"%{w}%" for w in words]
        rows = con.execute(
            f"SELECT anat_id FROM anat_terms WHERE {where}", params
        ).fetchall()
        if rows:
            return [r[0] for r in rows]

    # 2. Apply Latin→English synonyms and retry
    norm_sub = norm
    for latin, english in _LAYER_SYNONYMS.items():
        if latin in norm:
            norm_sub = norm.replace(latin, english)
            break

    # 3. Normalise hippocampal field prefixes: "CA1 ..." → "Field CA1, ..."
    _FIELDS = {"ca1": "Field CA1", "ca2": "Field CA2", "ca3": "Field CA3"}
    for abbrev, mba_prefix in _FIELDS.items():
        if norm_sub.startswith(abbrev + " "):
            layer_part = norm_sub[len(abbrev) + 1:]
            pattern = f"{mba_prefix}%{layer_part}%"
            rows = con.execute(
                "SELECT anat_id FROM anat_terms WHERE LOWER(label) LIKE LOWER(?)",
                (pattern,),
            ).fetchall()
            if rows:
                return [r[0] for r in rows]
            break  # only one field prefix possible

    # 4. Try synonym-substituted name without field prefix
    if norm_sub != norm:
        rows = con.execute(
            "SELECT anat_id FROM anat_terms WHERE LOWER(label) LIKE ?",
            (f"%{norm_sub}%",),
        ).fetchall()
        if rows:
            return [r[0] for r in rows]

    return []


def _cmd_find_candidates(
    graph_file: str,
    node_id: str,
    taxonomy_id: str,
    rank: int = 1,
    top_k: int = 10,
) -> None:
    """Extract a classical node's property signature from a KB YAML file
    and query the taxonomy DB for candidate atlas matches at a given rank.

    Outputs a JSON candidate list to stdout.
    """

    graph_path = Path(graph_file)
    if not graph_path.exists():
        print(f"ERROR: graph file not found: {graph_path}", file=sys.stderr)
        sys.exit(1)

    try:
        db_path = require_taxonomy_db(taxonomy_id)
    except TaxonomyDBUnavailable as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    # Preflight: warn (and abort) if DB is stale relative to YAML source
    is_stale, stale_reasons = taxonomy_db_freshness(taxonomy_id)
    if is_stale:
        print("ERROR: taxonomy DB is stale — rebuild before find-candidates:", file=sys.stderr)
        for r in stale_reasons:
            print(f"  {r}", file=sys.stderr)
        print(f"  Run: just build-taxonomy-db {taxonomy_id}", file=sys.stderr)
        sys.exit(1)

    with graph_path.open(encoding="utf-8") as fh:
        doc = yaml.safe_load(fh)

    # Find the classical node
    nodes = doc.get("nodes") or []
    classical = None
    for nd in nodes:
        if nd.get("id") == node_id:
            classical = nd
            break

    if classical is None:
        print(f"ERROR: node '{node_id}' not found in {graph_path}", file=sys.stderr)
        sys.exit(1)

    # Extract property signature via the pure helpers below, so the symbol
    # extraction is testable without a DB fixture.
    markers = _classical_positive_markers(classical)
    neg_markers = _classical_negative_markers(classical)
    alias_markers = _classical_protein_alias_markers(classical)
    if alias_markers:
        print(
            "  NOT SCORED (protein-name markers; gene identity pending #216): "
            + ", ".join(alias_markers),
            file=sys.stderr,
        )

    nt_obj = classical.get("nt_type")
    nt_type: str | None = None
    if isinstance(nt_obj, dict):
        nt_type = nt_obj.get("name_in_source")
    elif isinstance(nt_obj, str):
        nt_type = nt_obj

    # Extract soma locations only (skip AXON_TARGET, DENDRITE)
    soma_locs: list[dict] = []
    anat_ids: list[str] = []
    for loc in classical.get("anatomical_location") or []:
        compartment = loc.get("compartment")
        if compartment in ("AXON_TARGET", "DENDRITE"):
            continue
        loc_id = loc.get("id")
        if loc_id:
            soma_locs.append(loc)
            anat_ids.append(loc_id)

    db = TaxonomyDB(db_path)

    # Expression for every queried gene at the target rank, plus rank 0 so
    # find_candidates can compute leaf coverage (Phase 1 follow-up C).
    # Uncached genes load from the MapMyCells stats HDF5 on first use; if
    # that file is missing, stop with the fix rather than score from
    # metadata (#189).
    queried = list(dict.fromkeys([*markers, *neg_markers]))
    try:
        expr = db.expression(queried, ranks={rank, 0})
    except ExpressionUnavailable as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
    expression_data = expr.values
    if queried:
        print(
            f"  Expression: {len(queried) - len(expr.not_measured)}/{len(queried)} "
            f"queried gene(s) measured in {expr.source_file}",
            file=sys.stderr,
        )
    if expr.not_measured:
        print(
            "  NOT MEASURED (score 0): "
            + ", ".join(f"{g} ({r})" for g, r in sorted(expr.not_measured.items())),
            file=sys.stderr,
        )

    # Resolve UBERON IDs to atlas anatomy IDs (MBA, DHBA, … — whichever
    # ontology the taxonomy's closure was built from) via anat_terms xref
    # lookup, with name fallback
    mba_ids: list[str] = []
    with db._connect() as con:
        for loc in soma_locs:
            aid = loc["id"]
            if not aid.startswith("UBERON:"):
                mba_ids.append(aid)
                continue
            rows = con.execute(
                "SELECT anat_id, label FROM anat_terms WHERE uberon_id = ?", (aid,)
            ).fetchall()
            resolved = [r[0] for r in rows]
            # Sanity check: if the xref-resolved atlas label shares no keywords
            # with the source name, the xref is likely wrong (e.g. UBERON:0005383
            # "stratum oriens" → MBA:672 "Caudoputamen").  Prefer name fallback.
            name = loc.get("name_in_source") or loc.get("label") or ""
            if resolved and name:
                name_words = {w.lower() for w in name.split() if len(w) > 2}
                xref_label = rows[0][1].lower()
                xref_words = {w.strip(",") for w in xref_label.split() if len(w) > 2}
                if not (name_words & xref_words):
                    # No word overlap — likely wrong xref
                    fallback = _resolve_anat_by_name(con, name)
                    if fallback:
                        print(
                            f"  {aid} xref → {resolved} ({rows[0][1]}) — "
                            f"name mismatch with {name!r}, using name fallback: "
                            f"{fallback}",
                            file=sys.stderr,
                        )
                        resolved = fallback
                    else:
                        print(
                            f"  WARNING: {aid} xref → {resolved} ({rows[0][1]}) — "
                            f"name mismatch with {name!r}, but no name fallback found",
                            file=sys.stderr,
                        )
            if resolved:
                mba_ids.extend(resolved)
            else:
                # Fallback: resolve by name_in_source or label
                name = loc.get("name_in_source") or loc.get("label") or ""
                fallback = _resolve_anat_by_name(con, name)
                if fallback:
                    mba_ids.extend(fallback)
                    print(
                        f"  {aid} has no atlas anatomy xref — resolved by name: "
                        f"{name!r} → {fallback}",
                        file=sys.stderr,
                    )
                else:
                    print(
                        f"  WARNING: {aid} ({name}) has no atlas anatomy mapping — skipped",
                        file=sys.stderr,
                    )

    # Extract optional criteria from the classical node
    # sex_bias: MALE_BIASED → "male", FEMALE_BIASED → "female", NOT_DIMORPHIC / absent → skip
    optional_criteria: dict[str, str] | None = None
    sex_bias_raw = classical.get("sex_bias")
    if sex_bias_raw and sex_bias_raw != "NOT_DIMORPHIC":
        direction = sex_bias_raw.lower().split("_")[0]  # "male" or "female"
        optional_criteria = {"sex_bias": direction}

    print(f"Classical node: {node_id} ({classical.get('name', '?')})", file=sys.stderr)
    print(f"  NT type: {nt_type}", file=sys.stderr)
    print(f"  Markers (defining + neuropeptides): {markers}", file=sys.stderr)
    if neg_markers:
        print(f"  Negative markers: {neg_markers}", file=sys.stderr)
    print(f"  Soma locations: {anat_ids}", file=sys.stderr)
    if mba_ids != anat_ids:
        print(f"  Resolved atlas anatomy IDs: {mba_ids}", file=sys.stderr)
    print(f"  Query rank: {rank}", file=sys.stderr)
    print(f"  Taxonomy: {taxonomy_id}", file=sys.stderr)
    if optional_criteria:
        print(f"  Optional criteria: {optional_criteria}", file=sys.stderr)

    # AT signal (issue #126 follow-up): the classical node's curated
    # `at_source_sets` name which external cell sets correspond to this type;
    # the resolved AT run's F1 rows map each source cluster to candidate atlas
    # nodes. Hits above the persistence floor act as a Stage A scoring signal
    # AND exempt their target candidates from region/NT filters (direct
    # cell-assignment evidence overrides priors). Built directly from the
    # curated correspondence — no on-disk _f1.json artifact.
    from evidencell.at_metrics import at_hits_for_node

    at_source_sets = classical.get("at_source_sets") or []
    at_hits: dict[str, dict] | None = None
    at_bypass: set[str] | None = None
    if at_source_sets:
        at_hits = at_hits_for_node(at_source_sets, taxonomy_id) or None
    if at_hits:
        at_bypass = set(at_hits.keys())
        print(
            f"  AT signal: {len(at_hits)} hit(s) from {len(at_source_sets)} "
            f"declared at_source_sets",
            file=sys.stderr,
        )
    elif at_source_sets:
        print(
            "  AT signal: at_source_sets declared but no runs resolved "
            "(proceeding without AT scoring)",
            file=sys.stderr,
        )
    else:
        print(
            "  AT signal: no at_source_sets on node (proceeding without AT scoring)",
            file=sys.stderr,
        )

    # Try transitive anatomy matching (requires anat_closure table from the atlas anatomy ontology).
    # Fall back to no anatomy matching if closure not built.
    query_anat = mba_ids if mba_ids else None
    _fc_kwargs: dict = dict(
        nt_type=nt_type,
        markers=markers,
        negative_markers=neg_markers or None,
        rank=rank,
        optional_criteria=optional_criteria,
        expression_data=expression_data or None,
        at_hits=at_hits,
        at_bypass=at_bypass,
    )
    try:
        candidates = db.find_candidates(
            anat_root_ids=query_anat,
            **_fc_kwargs,
        )
    except RuntimeError as exc:
        if "anat_closure" in str(exc):
            print(
                "  WARNING: anat_closure table not built — anatomy matching disabled. "
                "Run: just fetch-anat-ontology <PREFIX> && just build-anat-closure "
                f"{taxonomy_id}",
                file=sys.stderr,
            )
            candidates = db.find_candidates(**_fc_kwargs)
        else:
            raise

    # Trim to top K. Phase 1: top_k replaces top_n. Conservative default
    # (5) reflects the new gate-free flow — every above-cutoff candidate
    # spawns a Stage B mapping subagent, so K bounds subagent count.
    # If qualifying pool < K, all are emitted.
    candidates = candidates[:top_k]

    print("  Marker discrepancies (metadata lists vs expression; not scored):",
          file=sys.stderr)
    for c in candidates:
        print(
            f"    {c['node_id']} ({c.get('label', '')}): "
            f"{format_discrepancy_summary(c.get('_marker_discrepancies') or [])}",
            file=sys.stderr,
        )

    # Build the SURVIVAL_COHORT filters list from active query parameters.
    # Format is free-text 'key=value' for agent consumption; not for
    # programmatic parsing downstream.
    cohort_filters: list[str] = []
    if mba_ids:
        cohort_filters.append(f"region={','.join(mba_ids)}")
    if nt_type:
        cohort_filters.append(f"nt_type={nt_type}")
    if optional_criteria:
        for k, v in optional_criteria.items():
            cohort_filters.append(f"{k}={v}")

    cohort_size = len(candidates)
    next_best_score = (
        int(candidates[1]["_score"]) if cohort_size >= 2 else 0
    )

    def _build_discovery_score(c: dict, idx: int) -> dict:
        """Assemble the per-candidate discovery_score block matching
        MappingEdge.discovery_score schema. Stage B / backfill copy
        this block verbatim onto created edges; gen-facts forwards it
        to the report-time agent."""
        contexts = [
            {
                "id": "cohort",
                "kind": "SURVIVAL_COHORT",
                "rank": rank,
                "n_members": cohort_size,
                "filters": cohort_filters,
            }
        ]
        flat = c.get("_expression_detail") or {}
        expr_list: list[dict] = []
        for gene_key, entry in flat.items():
            cohort_pct = entry.get("cohort_pct")
            percentiles: list[dict] = []
            if cohort_pct is not None:
                percentiles.append(
                    {"context_id": "cohort", "pct": cohort_pct}
                )
            raw_tier = entry.get("raw_tier")
            applied = entry.get("score")
            gd: dict = {
                "gene": gene_key,
                "val": entry.get("val"),
                "reliable": entry.get("reliable"),
                "raw_tier": raw_tier,
                "applied_score": (
                    float(applied) if applied is not None else None
                ),
                "source": (
                    entry.get("source", "EXPRESSION").upper()
                    if entry.get("source") else "EXPRESSION"
                ),
                "percentiles": percentiles,
            }
            if "coverage" in entry:
                gd["coverage"] = entry["coverage"]
            expr_list.append(gd)

        block: dict = {
            "score": int(c["_score"]),
            "rank_in_cohort": idx + 1,
            "cohort_size": cohort_size,
            "next_best_score": next_best_score,
            "rank": rank,
            "contexts": contexts,
            "expression_detail": expr_list,
        }
        if c.get("_region_fraction") is not None:
            block["region_fraction"] = c["_region_fraction"]
        if c.get("_region_fraction_100um") is not None:
            block["region_fraction_100um"] = c["_region_fraction_100um"]
        if c.get("_region_count_completeness"):
            block["region_count_completeness"] = c["_region_count_completeness"]
        if c.get("_region_evidence"):
            # Internal scoring uses lowercase 'self' / 'descendant_only';
            # the schema enum uses uppercase. Map on emission so
            # at_blind.py's lowercase consumer (which reads the
            # internal `_region_evidence`) is unaffected.
            block["region_evidence"] = c["_region_evidence"].upper()
        if c.get("_at_hit"):
            hit = c["_at_hit"]
            block["at_signal"] = {
                "f1": hit.get("f1"),
                "n_cells": hit.get("n_cells"),
                "target_level": hit.get("target_level"),
                "target_name": hit.get("target_name"),
                "score": hit.get("score"),
            }
        return block

    # Output JSON. Per-candidate `discovery_score` block mirrors the
    # MappingEdge.discovery_score schema verbatim, so Stage B writeback
    # and the backfill module are pure transcription (no transformation).
    output = {
        "classical_node_id": node_id,
        "classical_node_name": classical.get("name", ""),
        "taxonomy_id": taxonomy_id,
        "rank": rank,
        "n_candidates": cohort_size,
        "expression_source": expr.source_file,
        "not_measured_genes": dict(sorted(expr.not_measured.items())),
        "unscored_protein_alias_markers": alias_markers,
        "candidates": [
            {
                "node_id": c["node_id"],
                "label": c["label"],
                "taxonomy_level": c["taxonomy_level"],
                "taxonomy_rank": c.get("taxonomy_rank"),
                "nt_type": c.get("nt_type"),
                "parent_id": c.get("parent_id"),
                **({"male_female_ratio": c["male_female_ratio"]}
                   if c.get("male_female_ratio") is not None else {}),
                **({"criteria_applied": c["_criteria_applied"]}
                   if c.get("_criteria_applied") else {}),
                "discovery_score": _build_discovery_score(c, i),
                "marker_discrepancies": c.get("_marker_discrepancies") or [],
                # Stats file behind this candidate's expression values;
                # Stage B carries it onto the edge's marker comparisons.
                "expression_source": expr.source_file,
            }
            for i, c in enumerate(candidates)
        ],
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python -m evidencell.taxonomy_db ingest <source_json> <taxonomy_id>")
        print("  python -m evidencell.taxonomy_db build-db <taxonomy_id>")
        print("  python -m evidencell.taxonomy_db show-meta <taxonomy_id>")
        print("  python -m evidencell.taxonomy_db sync-mapmycells-paths <taxonomy_id>")
        print("  python -m evidencell.taxonomy_db fetch-anatomy <PREFIX> [dest_path]")
        print("  python -m evidencell.taxonomy_db build-closure <taxonomy_id> [ontology_json]")
        print("  python -m evidencell.taxonomy_db find-candidates <graph_file> <node_id> <taxonomy_id> [rank] [top_k]")
        print("  python -m evidencell.taxonomy_db query-gene-expression <taxonomy_id> <accessions_csv> <genes_csv>")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "ingest" and len(sys.argv) == 4:
        _cmd_ingest(sys.argv[2], sys.argv[3])
    elif cmd == "build-db" and len(sys.argv) == 3:
        _cmd_build_db(sys.argv[2])
    elif cmd == "show-meta" and len(sys.argv) == 3:
        _cmd_show_meta(sys.argv[2])
    elif cmd == "sync-mapmycells-paths" and len(sys.argv) == 3:
        _cmd_sync_mapmycells_paths(sys.argv[2])
    elif cmd == "fetch-anatomy" and len(sys.argv) in (3, 4):
        _cmd_fetch_anatomy(sys.argv[2], sys.argv[3] if len(sys.argv) == 4 else None)
    elif cmd == "build-closure" and len(sys.argv) in (3, 4):
        _cmd_build_closure(sys.argv[2], sys.argv[3] if len(sys.argv) == 4 else None)
    elif cmd == "find-candidates" and len(sys.argv) >= 5:
        _rank = int(sys.argv[5]) if len(sys.argv) > 5 else 1
        _top_k = int(sys.argv[6]) if len(sys.argv) > 6 else 10
        _cmd_find_candidates(sys.argv[2], sys.argv[3], sys.argv[4], _rank, _top_k)
    elif cmd == "query-gene-expression" and len(sys.argv) == 5:
        _accessions = [a.strip() for a in sys.argv[3].split(",") if a.strip()]
        _genes = [g.strip() for g in sys.argv[4].split(",") if g.strip()]
        _cmd_query_gene_expression(sys.argv[2], _accessions, _genes)
    else:
        print(f"Unknown command or wrong arguments: {sys.argv[1:]}")
        sys.exit(1)
