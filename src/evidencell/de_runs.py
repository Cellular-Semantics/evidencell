"""Cell-set comparison run store: kb/de_runs/{run_id}/ (#302).

A run is a panel: cell sets drawn from one scope (a dataset, or several
datasets of a project) and the comparisons between them, each with
differential expression (kind DIFFERENTIAL_EXPRESSION) or expression
summaries (EXPRESSION_COMPARISON). DE from an external service can't be
reproduced on demand, so a run is an immutable snapshot, looked up by what
its cell sets are, never by run id.

Layout:

    kb/de_runs/{run_id}/
      manifest.yaml       DifferentialExpressionRun: scope, cell_sets, comparisons
      de_results.yaml     DifferentialExpressionResultSet (or expr_results.yaml)
      raw/                every tool call's output, verbatim; resolved cell-id lists

Cell sets are typed (LABEL, FILTER, CELL_IDS, REST) and have run-local ids.
A MarkerSource carries self-contained specs (``cell_set``,
``comparator_set``); :func:`canonical` reduces both sides to one key, and
:func:`lookup` finds the comparison.

Rules (CLAUDE_dev.md, "Node access principles"):

- Importing never overwrites a run. The one permitted rewrite is
  :func:`refresh_genes`, which fills gene ids derived from the raw output.
- Nodes never record run ids.
- A run that cannot be read is an error, not a skip.
- Ranking is the citer's choice (MarkerSource.de_ranking); a run holds every
  ranking it fetched, as one rank column each.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.error
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import yaml
from pydantic import ValidationError

from evidencell import paths
from evidencell._models import (
    DifferentialExpressionResultSet,
    DifferentialExpressionRun,
    ExpressionComparisonResultSet,
)

CAP_REST = "all other cells"
REST_ID = "rest"
DE = "DIFFERENTIAL_EXPRESSION"
EXPR = "EXPRESSION_COMPARISON"
DE_EVIDENCE = (DE, EXPR)
RESULTS_FILE = {DE: "de_results.yaml", EXPR: "expr_results.yaml"}

# DERanking → (cap degs sort_by, raw row field, highest first?, rank column)
_RANKINGS = {
    "SCORE": ("score", "score", True, "rank_score"),
    "LOG_FOLD_CHANGE": ("log_fold_change", "logFC", True, "rank_log_fold_change"),
    "P_VALUE": ("p_value", "pValue", False, "rank_p_value"),
}
_CAP_SORT = {v[0]: k for k, v in _RANKINGS.items()}
RANK_FIELD = {k: v[3] for k, v in _RANKINGS.items()}
# Values a gene must have identically in every ranking's fetch.
_VALUE_FIELDS = (("logFC", "log_fold_change"), ("score", "score"), ("pValue", "p_value"))
_SUFFIX_RE = re.compile(r"^(?P<base>.+)-(?P<num>\d+)$")


class DERunError(RuntimeError):
    """A run could not be imported, read or matched."""


def _slug(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ── Gene resolution ──────────────────────────────────────────────────────────


@dataclass
class _GeneResult:
    fields: dict = field(default_factory=dict)  # symbol, gene_id, ncbi_gene_id, gene_id_source
    reason: str | None = None                   # GeneUnresolvedReason when no ncbi_gene_id


def _suffix_gene(con, name: str):
    """CAP disambiguates a duplicated symbol with its Ensembl number
    ("Kctd16-51401" → ENS*G00000051401). Accept only when that id is in the
    taxonomy's gene table and its symbol is the name's base: "Nkx3-1" is a
    real symbol, not Nkx3 + a suffix."""
    from evidencell.gene_identity import _genes, normalise_name

    m = _SUFFIX_RE.match(name)
    if not m:
        return None
    hits = _genes(con, "ensembl_id GLOB ?", (f"ENS*G{int(m['num']):011d}",))
    base = normalise_name(m["base"])
    hits = [g for g in hits if base in (normalise_name(g.stats_symbol or ""),
                                         normalise_name(g.label or ""))]
    return hits[0] if len(hits) == 1 else None


def resolve_run_genes(
    names: list[str], *, taxonomy_id: str | None = None, taxon: str | None = None,
    translator: bool = True,
) -> dict[str, _GeneResult]:
    """Gene ids for a run's gene names, recording how each was found.

    Order: the taxonomy's gene table (exact name, then CAP's Ensembl suffix);
    an Ensembl hit with no NCBI id goes to Translator NodeNormalization; a
    name the table doesn't settle goes to Translator Name Resolver (exact
    label, one candidate, in the species). Translator failures are recorded
    as TRANSLATOR_UNAVAILABLE, never guessed around.
    """
    from evidencell import gene_identity as gi

    out: dict[str, _GeneResult] = {}
    need_ncbi: dict[str, list[str]] = {}   # ensembl id → names
    need_name: list[str] = []

    if taxonomy_id:
        from evidencell.taxonomy_db import read_taxonomy_meta, require_taxonomy_db

        taxon = taxon or read_taxonomy_meta(taxonomy_id).species_id
        import sqlite3

        con = sqlite3.connect(require_taxonomy_db(taxonomy_id))
        try:
            if not gi.has_gene_tables(con):
                raise DERunError(
                    f"taxonomy {taxonomy_id} DB has no gene tables; rebuild it with "
                    f"just build-taxonomy-db {taxonomy_id}."
                )
            for name in dict.fromkeys(names):
                match = gi.resolve_name(con, name)
                gene, source = match.gene, "TAXONOMY_TABLE"
                if gene is None:
                    gene = _suffix_gene(con, name)
                    source = "SUFFIX"
                if gene is None:
                    out[name] = _GeneResult(reason="AMBIGUOUS" if match.method == gi.AMBIGUOUS
                                            else "NO_MATCH")
                    need_name.append(name)
                    continue
                fields = {"symbol": gene.label or gene.stats_symbol, "gene_id": gene.ensembl_id,
                          "gene_id_source": source}
                if gene.ncbi_gene_id:
                    fields["ncbi_gene_id"] = gene.ncbi_gene_id
                    out[name] = _GeneResult(fields)
                else:
                    out[name] = _GeneResult(fields, "NO_NCBI_GENE")
                    need_ncbi.setdefault(gene.ensembl_id, []).append(name)
        finally:
            con.close()
    else:
        for name in dict.fromkeys(names):
            out[name] = _GeneResult(reason="NO_MATCH" if taxon else "NO_TAXON")
            if taxon:
                need_name.append(name)

    if need_ncbi:
        if not translator:
            for names_ in need_ncbi.values():
                for n in names_:
                    out[n].reason = "TRANSLATOR_UNAVAILABLE"
        else:
            try:
                norm = gi.nodenorm([f"ENSEMBL:{e}" for e in need_ncbi], timeout=30, retries=2)
            except (urllib.error.URLError, TimeoutError, ValueError):
                norm = None
            for ens, names_ in need_ncbi.items():
                rec = (norm or {}).get(f"ENSEMBL:{ens}") if norm is not None else None
                for n in names_:
                    if norm is None:
                        out[n].reason = "TRANSLATOR_UNAVAILABLE"
                    elif rec and rec.get("ncbi_gene_id"):
                        out[n].fields.update(ncbi_gene_id=rec["ncbi_gene_id"],
                                             symbol=rec.get("label") or out[n].fields["symbol"],
                                             gene_id_source="TRANSLATOR")
                        out[n].reason = None

    for name in need_name:
        if not translator:
            out[name].reason = "TRANSLATOR_UNAVAILABLE"
            continue
        try:
            cands = gi.nameres_lookup(name, taxon)
        except (urllib.error.URLError, TimeoutError, ValueError):
            out[name].reason = "TRANSLATOR_UNAVAILABLE"
            continue
        exact = [c for c in cands if c.get("label") == name]
        if len(exact) == 1:
            out[name] = _GeneResult({"symbol": name, "ncbi_gene_id": exact[0]["ncbi_gene_id"],
                                     "gene_id_source": "TRANSLATOR"})
        elif len(exact) > 1:
            out[name].reason = "AMBIGUOUS"
    return out


# ── Import (cap degs) ────────────────────────────────────────────────────────


def _row_comparator(raw: dict, row: dict, raw_json: Path, fellback: set[str]) -> str:
    """A row's comparator label, or REST_ID. A row's own ``compared_to`` wins
    over the file's. Refused, because the comparator would be guessed: a
    fellback cell type (CAP couldn't use the requested comparator) whose rows
    don't say what they were compared to, and a row that disagrees with the
    file's ``compared_to`` without being fellback."""
    top = raw.get("compared_to") or None
    own = row.get("compared_to") or None
    if own is None and row["cell_type"] in fellback:
        raise DERunError(
            f"{raw_json}: {row['cell_type']!r} is listed under fellback but its rows "
            "do not say what it was compared to."
        )
    if own and top and own != top and row["cell_type"] not in fellback:
        raise DERunError(
            f"{raw_json}: a {row['cell_type']!r} row is compared to {own!r} but the "
            f"file says compared_to {top!r}."
        )
    comparator = own or top or CAP_REST
    return REST_ID if comparator == CAP_REST else comparator


def _labels_of(entries) -> set[str]:
    out = set()
    for item in entries or []:
        if isinstance(item, dict):
            item = item.get("cell_type") or item.get("label")
        if item:
            out.add(str(item))
    return out


def import_cap_degs(
    raw_files: list[Path],
    *,
    run_id: str,
    dataset_accession: str,
    tool: str,
    taxonomy_id: str | None = None,
    dataset_name: str | None = None,
    rest_description: str | None = None,
    cell_set_ids: dict[str, str] | None = None,
    design: str | None = None,
    commands: dict[str, str] | None = None,
    retrieved_at: str | None = None,
    notes: str | None = None,
    taxon: str | None = None,
    translator: bool = True,
    runs_root: Path | None = None,
    oak_config_path: Path | None = None,
) -> Path:
    """Store the outputs of several ``cap degs`` calls as one panel run.

    Each file is one call: some cell types, one comparator (``--vs`` or all
    other cells), one ranking. Together they must fetch every comparison by
    every ranking used, with the same labelset, limit, max p-value and seed;
    so a gene's null rank means "not in that ranking's top list", exactly.
    A gene's values must be identical in every fetch of its comparison, and
    a comparison must have a single method. Anything else is refused.

    ``rest_description`` is required when any comparison is against all
    other cells. ``cell_set_ids`` maps a label to a short run-local id
    (default: the label slugged). ``commands`` maps a raw file's name to
    the command run. [name](ID) links in descriptions are checked
    (:func:`check_run_links`); a link that can't be checked is printed as a
    warning.
    The run is written to a temporary directory and renamed into place.
    """
    runs_root = runs_root or paths.de_runs_dir()
    run_dir = runs_root / run_id
    if run_dir.exists():
        raise DERunError(f"{run_dir} exists. Runs are immutable; import under a new run id.")
    if not raw_files:
        raise DERunError("no raw files given.")
    raw_files = [Path(f) for f in raw_files]
    if len({f.name for f in raw_files}) != len(raw_files):
        raise DERunError("raw files must have distinct names (they are stored side by side).")

    shared: dict[str, set] = {"labelset": set(), "limit": set(), "max_pvalue": set(),
                              "seed": set(), "dataset_id": set()}
    # (fg label, bg label|REST_ID) → ranking → list of raw rows
    fetched: dict[tuple[str, str], dict[str, list[dict]]] = {}
    fellback_cmp: set[tuple[str, str]] = set()
    n_cells: dict[str, int] = {}

    for raw_json in raw_files:
        try:
            raw = json.loads(raw_json.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise DERunError(f"Cannot read {raw_json}: {exc}") from exc
        for key in ("labelset", "sort_by", "rows"):
            if key not in raw:
                raise DERunError(f"{raw_json}: not `cap degs` JSON output (no {key!r}).")
        ranking = _CAP_SORT.get(raw["sort_by"])
        if ranking is None:
            raise DERunError(f"{raw_json}: unknown sort_by {raw['sort_by']!r}.")
        if raw.get("missing"):
            raise DERunError(
                f"{raw_json}: CAP produced no rows for {raw['missing']!r}. Re-run those cell "
                "types or leave them out of the call; a run doesn't hold partial panels."
            )
        for key in shared:
            shared[key].add(json.dumps(raw.get(key)))
        fellback = _labels_of(raw.get("fellback"))
        for r in raw["rows"]:
            for key in ("cell_type", "gene", "method"):
                if not r.get(key):
                    raise DERunError(f"{raw_json}: a row has no {key!r}.")
            cmp_key = (r["cell_type"], _row_comparator(raw, r, raw_json, fellback))
            if r["cell_type"] in fellback:
                fellback_cmp.add(cmp_key)
            by_rank = fetched.setdefault(cmp_key, {})
            if ranking in by_rank and by_rank[ranking] and by_rank[ranking][0]["_file"] != raw_json:
                raise DERunError(
                    f"{cmp_key[0]!r} vs {cmp_key[1]!r} by {ranking} is in two files "
                    f"({by_rank[ranking][0]['_file'].name}, {raw_json.name})."
                )
            by_rank.setdefault(ranking, []).append({**r, "_file": raw_json})
            if r.get("n_cells") is not None:
                if n_cells.setdefault(r["cell_type"], r["n_cells"]) != r["n_cells"]:
                    raise DERunError(f"{r['cell_type']!r} has two cell counts across files.")

    for key, values in shared.items():
        if len(values) > 1:
            raise DERunError(f"the raw files differ in {key}: {sorted(values)}.")
    labelset = json.loads(next(iter(shared["labelset"])))
    rankings = sorted({rk for by_rank in fetched.values() for rk in by_rank},
                      key=list(_RANKINGS).index)
    for (fg, bg), by_rank in sorted(fetched.items()):
        missing = [rk for rk in rankings if rk not in by_rank]
        if missing:
            raise DERunError(
                f"{fg!r} vs {bg!r} was not fetched by {missing}; every comparison must be "
                f"fetched by every ranking used ({rankings}), or null ranks would be ambiguous."
            )

    # Cell sets.
    labels = sorted({fg for fg, _ in fetched} | {bg for _, bg in fetched if bg != REST_ID})
    cell_set_ids = cell_set_ids or {}
    unknown = sorted(set(cell_set_ids) - set(labels))
    if unknown:
        raise DERunError(f"cell_set_ids names labels not in the raw files: {unknown}.")
    ids = {label: cell_set_ids.get(label) or _slug(label) for label in labels}
    bad = sorted(i for i in ids.values() if not re.fullmatch(r"[a-z0-9_]+", i))
    if bad:
        raise DERunError(f"cell set ids must match [a-z0-9_]+: {bad}.")
    if len(set(ids.values())) != len(ids) or REST_ID in ids.values():
        raise DERunError(f"cell set labels collide as ids: {ids}.")
    uses_rest = any(bg == REST_ID for _, bg in fetched)
    if uses_rest and not (rest_description or "").strip():
        raise DERunError(
            "the run compares against all other cells: pass rest_description (what the rest "
            "of the dataset is, nodes as [name](ID) links)."
        )

    accessions: dict[str, str] = {}
    if taxonomy_id:
        from evidencell.taxonomy_db import (
            TaxonomyDB,
            TaxonomyDBUnavailable,
            require_taxonomy_db,
        )

        try:
            accessions = _resolve_labels(TaxonomyDB(require_taxonomy_db(taxonomy_id)),
                                         set(labels), labelset)
        except TaxonomyDBUnavailable as exc:
            raise DERunError(f"taxonomy {taxonomy_id}: {exc}") from exc

    gene_names = sorted({r["gene"] for by_rank in fetched.values()
                         for rows in by_rank.values() for r in rows})
    genes = resolve_run_genes(gene_names, taxonomy_id=taxonomy_id, taxon=taxon,
                              translator=translator)

    # Comparisons and their gene lists.
    comparisons, results = [], []
    for (fg, bg), by_rank in sorted(fetched.items()):
        cid = f"{ids[fg]}_vs_{ids.get(bg, REST_ID)}"
        comparisons.append({"id": cid, "foreground": ids[fg], "background": ids.get(bg, REST_ID)})
        methods = {r["method"] for rows in by_rank.values() for r in rows}
        if len(methods) > 1:
            raise DERunError(f"{fg!r} vs {bg!r} mixes methods {sorted(methods)}.")
        merged: dict[str, dict] = {}
        for ranking, rows in by_rank.items():
            _, metric, highest_first, rank_field = _RANKINGS[ranking]
            for r in rows:
                if not isinstance(r.get(metric), (int, float)):
                    raise DERunError(f"{fg!r} vs {bg!r}: a row has no numeric {metric!r}.")
            order = sorted(range(len(rows)), key=lambda i: rows[i][metric], reverse=highest_first)
            for rank, i in enumerate(order, start=1):
                r = rows[i]
                row = merged.setdefault(r["gene"], {"name_in_run": r["gene"],
                                                    **genes[r["gene"]].fields})
                for raw_key, key in _VALUE_FIELDS:
                    if key in row and row[key] != r.get(raw_key):
                        raise DERunError(
                            f"{fg!r} vs {bg!r}: {r['gene']} has {key} {row[key]} in one fetch "
                            f"and {r.get(raw_key)} in another; the fetches aren't one computation."
                        )
                    if r.get(raw_key) is not None:
                        row[key] = r[raw_key]
                if rank_field in row:
                    raise DERunError(f"{fg!r} vs {bg!r}: {r['gene']} appears twice by {ranking}.")
                row[rank_field] = rank
        for row in merged.values():
            for rk in rankings:
                row.setdefault(RANK_FIELD[rk], None)
        gene_rows = sorted(merged.values(), key=lambda g: tuple(
            (g[RANK_FIELD[rk]] is None, g[RANK_FIELD[rk]] or 0) for rk in rankings
        ) + (g["name_in_run"],))
        results.append({"comparison": cid, "method": methods.pop(),
                        "fellback": (fg, bg) in fellback_cmp, "genes": gene_rows})

    cell_sets = []
    for label in labels:
        cs = {"id": ids[label], "kind": "LABEL", "labelset": labelset, "label": label,
              "accession": accessions.get(label), "n_cells": n_cells.get(label)}
        cell_sets.append({k: v for k, v in cs.items() if v is not None})
    if uses_rest:
        cell_sets.append({"id": REST_ID, "kind": "REST", "description": rest_description.strip()})

    unresolved = sorted(
        ({"name_in_run": n, "reason": g.reason} for n, g in genes.items() if g.reason),
        key=lambda u: u["name_in_run"],
    )
    commands = commands or {}
    manifest = {
        "id": run_id,
        "record_type": "DifferentialExpressionRun",
        "kind": DE,
        "tool": tool,
        "taxonomy_id": taxonomy_id,
        "scope": {k: v for k, v in {"dataset_accession": dataset_accession,
                                    "dataset_name": dataset_name}.items() if v},
        "cell_sets": cell_sets,
        "design": design or _design(comparisons),
        "comparisons": comparisons,
        "parameters": {k: v for k, v in {
            "rankings_fetched": rankings,
            "limit_per_ranking": json.loads(next(iter(shared["limit"]))),
            "max_pvalue": json.loads(next(iter(shared["max_pvalue"]))),
            "seed": json.loads(next(iter(shared["seed"]))),
        }.items() if v is not None},
        "raw_calls": [{k: v for k, v in {"file": f"raw/{f.name}", "command": commands.get(f.name),
                                         "sha256": _sha256(f)}.items() if v}
                      for f in raw_files],
        "genes_unresolved": unresolved or None,
        "retrieved_at": retrieved_at or datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "notes": notes,
    }
    manifest = {k: v for k, v in manifest.items() if v is not None}
    result_set = {"run_id": run_id, "comparisons": results}

    problems = check_run(manifest, result_set)
    if not problems:
        problems, unchecked = check_run_links(manifest, oak_config_path or _oak_config())
        for u in unchecked:
            print(f"WARNING: link not checked: {u}", file=sys.stderr)
    if problems:
        raise DERunError(f"run {run_id} fails its checks:\n  " + "\n  ".join(problems))

    return write_run(runs_root, manifest, result_set, raw_files)


def write_run(runs_root: Path, manifest: dict, results: dict, raw_files: list[Path]) -> Path:
    """Write a checked run atomically: into a temporary directory, checked
    again with its stored files, then renamed into place. ``raw_files`` are
    copied into raw/ under their own names."""
    run_id = manifest["id"]
    run_dir = runs_root / run_id
    runs_root.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".{run_id}.", dir=runs_root))
    try:
        (tmp / "raw").mkdir()
        for f in raw_files:
            shutil.copyfile(f, tmp / "raw" / f.name)
        _dump(tmp / "manifest.yaml", manifest)
        _dump(tmp / RESULTS_FILE[manifest["kind"]], results)
        problems = check_run(manifest, results, run_dir=tmp)
        if problems:
            raise DERunError(f"run {run_id} fails its checks:\n  " + "\n  ".join(problems))
        if run_dir.exists():
            raise DERunError(f"{run_dir} appeared during import; not overwriting it.")
        os.rename(tmp, run_dir)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return run_dir


def _design(comparisons: list[dict]) -> str:
    fg = {c["foreground"] for c in comparisons}
    pairs = {(c["foreground"], c["background"]) for c in comparisons}
    all_pairs = {(a, b) for a in fg for b in fg if a != b}
    rest = {(a, REST_ID) for a in fg}
    if pairs == all_pairs | rest and all_pairs:
        return "PAIRWISE_AND_REST"
    if pairs == all_pairs and all_pairs:
        return "PAIRWISE"
    if pairs == rest:
        return "VS_REST"
    return "CUSTOM"


def _resolve_labels(db, labels: set[str], level: str) -> dict[str, str]:
    """Map labels to accessions at one taxonomy level; every label must resolve."""
    found: dict[str, str] = {}
    for label in sorted(labels):
        nodes = db.get_nodes_by_label(label, level)
        if len(nodes) == 1:
            found[label] = nodes[0]["node_id"]
    missing = sorted(labels - found.keys())
    if missing:
        raise DERunError(
            f"{len(missing)} label(s) are not exactly one {level!r} node of the taxonomy: "
            f"{missing[:10]}{' …' if len(missing) > 10 else ''}. Are taxonomy_id and the "
            "labelset right?"
        )
    return found


class _Flow(dict):
    """A mapping written on one line (a gene row)."""


class _Dumper(yaml.SafeDumper):
    pass


_Dumper.add_representer(
    _Flow, lambda d, data: d.represent_mapping("tag:yaml.org,2002:map", data, flow_style=True)
)

_ROW_LISTS = ("genes", "rows", "comparisons")


def _flowed(data, key: str | None = None):
    """Gene rows (and comparison references) one line each: a panel run is
    thousands of rows, and block style makes it ten times longer."""
    if isinstance(data, dict):
        return {k: _flowed(v, k) for k, v in data.items()}
    if isinstance(data, list):
        if key in ("genes", "rows") or (key == "comparisons" and data and "foreground" in data[0]):
            return [_Flow(x) if isinstance(x, dict) else x for x in data]
        return [_flowed(x) for x in data]
    return data


def _dump(path: Path, data: dict) -> None:
    path.write_text(
        yaml.dump(_flowed(data), Dumper=_Dumper, sort_keys=False, allow_unicode=True,
                  width=10_000),
        encoding="utf-8",
    )


# ── Gene refresh (the one permitted rewrite) ─────────────────────────────────


def refresh_genes(run_id: str, *, taxon: str | None = None, translator: bool = True,
                  runs_root: Path | None = None) -> int:
    """Fill gene ids for a run's unresolved genes. Gene ids are derived from
    the raw output, which never changes, so this doesn't alter what the run
    measured. A run with no taxonomy_id needs ``taxon`` (the manifest
    doesn't record the one given at import). A gene that comes back
    TRANSLATOR_UNAVAILABLE keeps its recorded reason: nothing was learned.
    Returns the number of genes newly resolved."""
    runs_root = runs_root or paths.de_runs_dir()
    run_dir = runs_root / run_id
    manifest = _read(run_dir / "manifest.yaml")
    results_path = run_dir / RESULTS_FILE[manifest.get("kind", DE)]
    results = _read(results_path)
    recorded = {u["name_in_run"]: u["reason"] for u in manifest.get("genes_unresolved") or []}
    pending = list(recorded)
    if not pending:
        return 0
    if not manifest.get("taxonomy_id") and not taxon:
        raise DERunError(f"run {run_id} has no taxonomy_id: pass the species as taxon "
                         "(--taxon NCBITaxon:…), or every gene would become NO_TAXON.")
    genes = resolve_run_genes(pending, taxonomy_id=manifest.get("taxonomy_id"), taxon=taxon,
                              translator=translator)
    fixed = {n for n, g in genes.items() if not g.reason}
    rows = ([g for c in results.get("comparisons") or [] for g in c["genes"]]
            if manifest.get("kind", DE) == DE else results.get("rows") or [])
    for row in rows:
        if row["name_in_run"] in fixed:
            row.update(genes[row["name_in_run"]].fields)
    still = [{"name_in_run": n,
              "reason": recorded[n] if genes[n].reason == "TRANSLATOR_UNAVAILABLE"
              else genes[n].reason}
             for n in pending if n not in fixed]
    if still:
        manifest["genes_unresolved"] = still
    else:
        manifest.pop("genes_unresolved", None)
    problems = check_run(manifest, results, run_dir=run_dir)
    if problems:
        raise DERunError("refusing to write a run that fails its checks:\n  " + "\n  ".join(problems))
    _dump(run_dir / "manifest.yaml", manifest)
    _dump(results_path, results)
    return len(fixed)


# ── Integrity ────────────────────────────────────────────────────────────────


def check_run(manifest: dict, results: dict | None, *, run_dir: Path | None = None) -> list[str]:
    """Problems with one run: schema conformance, references between cell
    sets and comparisons, kind-specific fields, the REST rules, results
    matching the manifest, and (with ``run_dir``) stored files and hashes.
    Offline; [name](ID) links in descriptions are checked by
    :func:`check_run_links`."""
    problems: list[str] = []
    try:
        DifferentialExpressionRun(**manifest)
    except (ValidationError, TypeError) as exc:
        return [f"manifest does not conform to DifferentialExpressionRun: {exc}"]
    kind = manifest.get("kind", DE)
    if results is not None:
        cls = DifferentialExpressionResultSet if kind == DE else ExpressionComparisonResultSet
        try:
            cls(**results)
        except (ValidationError, TypeError) as exc:
            return [f"{RESULTS_FILE[kind]} does not conform to {cls.__name__}: {exc}"]

    rid = manifest["id"]
    scope = manifest.get("scope") or {}
    single_dataset = bool(scope.get("dataset_accession")) and not scope.get("project_accession")
    if bool(scope.get("dataset_accession")) == bool(scope.get("project_accession")):
        problems.append("scope must set exactly one of dataset_accession, project_accession.")
    if scope.get("datasets") and not scope.get("project_accession"):
        problems.append("scope.datasets is for a project scope only.")

    sets: dict[str, dict] = {}
    for cs in manifest.get("cell_sets") or []:
        if cs["id"] in sets:
            problems.append(f"cell set id {cs['id']!r} is defined twice.")
        sets[cs["id"]] = cs
    for cs in sets.values():
        problems += [f"cell set {cs['id']!r}: {p}" for p in _cell_set_shape(cs, sets)]
        if cs["kind"] == "REST" and not single_dataset:
            problems.append(f"cell set {cs['id']!r}: REST needs a single-dataset scope; "
                            "make the background explicit.")
    problems += _exclude_cycles(sets)

    cmp_ids: set[str] = set()
    for c in manifest.get("comparisons") or []:
        if c["id"] in cmp_ids:
            problems.append(f"comparison id {c['id']!r} is defined twice.")
        cmp_ids.add(c["id"])
        for side in ("foreground", "background"):
            if c[side] not in sets:
                problems.append(f"comparison {c['id']!r}: {side} {c[side]!r} is not a cell set "
                                "of this run.")
        if sets.get(c["foreground"], {}).get("kind") == "REST":
            problems.append(f"comparison {c['id']!r}: REST can't be a foreground.")
        if c["foreground"] == c["background"]:
            problems.append(f"comparison {c['id']!r}: foreground and background are the same.")

    rankings = (manifest.get("parameters") or {}).get("rankings_fetched") or []
    if kind == DE and not rankings:
        problems.append("parameters.rankings_fetched is required for a DE run.")
    no_ncbi: set[str] = set()
    if results is not None:
        if results.get("run_id") != rid:
            problems.append(f"{RESULTS_FILE[kind]} run_id {results.get('run_id')!r} is not {rid!r}.")
        if kind == DE:
            seen = [r["comparison"] for r in results.get("comparisons") or []]
            if sorted(seen) != sorted(cmp_ids):
                problems.append(
                    f"comparisons in {RESULTS_FILE[kind]} {sorted(seen)} don't match the "
                    f"manifest's {sorted(cmp_ids)}."
                )
            for r in results.get("comparisons") or []:
                problems += [f"comparison {r['comparison']!r}: {p}"
                             for p in _gene_rows(r["genes"], rankings)]
                no_ncbi |= {g["name_in_run"] for g in r["genes"] if not g.get("ncbi_gene_id")}
        else:
            for row in results.get("rows") or []:
                if row["cell_set"] not in sets:
                    problems.append(f"row {row['name_in_run']}: cell set {row['cell_set']!r} "
                                    "is not in this run.")
                if row["n_detected"] > row["n_cells"]:
                    problems.append(f"row {row['cell_set']}/{row['name_in_run']}: "
                                    "n_detected exceeds n_cells.")
                if not row.get("ncbi_gene_id"):
                    no_ncbi.add(row["name_in_run"])
        listed = {u["name_in_run"] for u in manifest.get("genes_unresolved") or []}
        if listed != no_ncbi:
            problems.append(
                "genes_unresolved must list exactly the genes with no ncbi_gene_id: "
                f"unlisted {sorted(no_ncbi - listed)[:10]}, listed but resolved "
                f"{sorted(listed - no_ncbi)[:10]}."
            )

    if run_dir is not None:
        stored = [(c.get("file"), c.get("sha256"), "raw call")
                  for c in manifest.get("raw_calls") or []]
        for cs in sets.values():
            for key in ("resolved", "cells"):
                if cs.get(key):
                    stored.append((cs[key]["file"], cs[key]["sha256"], f"cell set {cs['id']!r}"))
        for rel, sha, what in stored:
            p = run_dir / rel
            if not p.is_file():
                problems.append(f"{what}: {rel} is not in the run directory.")
            elif sha and _sha256(p) != sha:
                problems.append(f"{what}: {rel} does not match its sha256.")
    return problems


def _cell_set_shape(cs: dict, sets: dict) -> list[str]:
    kind = cs["kind"]
    allowed = {"LABEL": {"labelset", "label", "accession"},
               "FILTER": {"where", "exclude", "resolved"},
               "CELL_IDS": {"cells"},
               "REST": set(),
               "ANY_OF": set()}[kind]
    specific = {"labelset", "label", "accession", "where", "exclude", "resolved", "cells"}
    out = [f"{kind} doesn't take {k!r}." for k in sorted(specific - allowed) if cs.get(k)]
    if kind == "LABEL" and not (cs.get("labelset") and cs.get("label")):
        out.append("LABEL needs labelset and label.")
    if kind == "FILTER":
        if not cs.get("where"):
            out.append("FILTER needs where clauses.")
        if not cs.get("resolved"):
            out.append("FILTER needs resolved (the cell ids it resolved to).")
        for ex in cs.get("exclude") or []:
            if ex not in sets:
                out.append(f"exclude {ex!r} is not a cell set of this run.")
            elif sets[ex]["kind"] == "REST":
                out.append("can't exclude REST.")
    if kind == "CELL_IDS" and not cs.get("cells"):
        out.append("CELL_IDS needs cells.")
    if kind == "REST" and not (cs.get("description") or "").strip():
        out.append("REST needs a description.")
    if kind == "ANY_OF":
        out.append("ANY_OF is not a run cell set yet; state the union as a FILTER or CELL_IDS set.")
    return out


def _exclude_cycles(sets: dict) -> list[str]:
    out, state = [], {}

    def visit(sid: str, stack: list[str]) -> None:
        if state.get(sid) == "done" or sid not in sets:
            return
        if state.get(sid) == "open":
            out.append("exclude cycle: " + " → ".join(stack[stack.index(sid):] + [sid]))
            return
        state[sid] = "open"
        for ex in sets[sid].get("exclude") or []:
            visit(ex, stack + [sid])
        state[sid] = "done"

    for sid in sets:
        visit(sid, [])
    return out


def _gene_rows(genes: list[dict], rankings: list[str]) -> list[str]:
    out = []
    fields = {RANK_FIELD[rk] for rk in rankings}
    names = [g["name_in_run"] for g in genes]
    if len(names) != len(set(names)):
        out.append("a gene is listed twice.")
    for rank_field in RANK_FIELD.values():
        ranks = [g.get(rank_field) for g in genes if g.get(rank_field) is not None]
        if rank_field not in fields and ranks:
            out.append(f"{rank_field} is set but that ranking wasn't fetched.")
        if len(ranks) != len(set(ranks)):
            out.append(f"{rank_field} has duplicate ranks.")
    for g in genes:
        if not any(g.get(f) is not None for f in fields):
            out.append(f"{g['name_in_run']} has no rank in any ranking fetched.")
    return out


def _oak_config() -> Path:
    return paths.repo_root() / "conf" / "oak_config.yaml"


def check_run_links(manifest: dict, oak_config_path: Path) -> tuple[list[str], list[str]]:
    """[name](ID) links in cell set descriptions: each resolves, its name
    matches, and an atlas node belongs to the run's taxonomy (so a REST
    description can't name a node from elsewhere). Returns (errors,
    unchecked) like validate.check_identifier_links."""
    from evidencell.validate import check_link_texts

    texts = [(f"cell_sets[{cs['id']}].description", cs["description"])
             for cs in manifest.get("cell_sets") or [] if cs.get("description")]
    return check_link_texts(texts, oak_config_path, taxonomy_id=manifest.get("taxonomy_id"))


# ── Reading ──────────────────────────────────────────────────────────────────


def _read(path: Path) -> dict:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise DERunError(f"Cannot read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise DERunError(f"{path} is not a mapping.")
    return data


def run_dirs(runs_root: Path | None = None) -> list[Path]:
    runs_root = runs_root or paths.de_runs_dir()
    if not runs_root.is_dir():
        return []
    # Dot-directories are imports in progress (or killed mid-write), not runs.
    return sorted(p for p in runs_root.iterdir() if p.is_dir() and not p.name.startswith("."))


def read_run(run_dir: Path) -> tuple[dict, dict]:
    manifest = _read(run_dir / "manifest.yaml")
    results_path = run_dir / RESULTS_FILE.get(manifest.get("kind", DE), "de_results.yaml")
    if not results_path.is_file():
        raise DERunError(f"{run_dir} lacks {results_path.name}.")
    return manifest, _read(results_path)


def iter_runs(runs_root: Path | None = None):
    """Yield (manifest, results) for every run. Unreadable runs raise."""
    for run_dir in run_dirs(runs_root):
        yield read_run(run_dir)


# run dir → (file stamps, (manifest, results)); a graph's DE sources would
# otherwise re-parse every run once per source.
_CHECKED: dict[Path, tuple[tuple, tuple[dict, dict]]] = {}


def checked_run(run_dir: Path) -> tuple[dict, dict]:
    """read_run, then check_run (without file hashes). A run that fails its
    checks raises DERunError: lookup never indexes into a malformed run.
    Cached on the files' mtimes and sizes."""
    files = [run_dir / "manifest.yaml", *(run_dir / f for f in RESULTS_FILE.values())]
    try:
        stamp = tuple((f.name, f.stat().st_mtime_ns, f.stat().st_size)
                      for f in files if f.exists())
    except OSError as exc:
        raise DERunError(f"Cannot read {run_dir}: {exc}") from exc
    key = run_dir.resolve()
    hit = _CHECKED.get(key)
    if hit and hit[0] == stamp:
        return hit[1]
    manifest, results = read_run(run_dir)
    try:
        problems = check_run(manifest, results)
    except (KeyError, TypeError, AttributeError, StopIteration) as exc:
        problems = [f"malformed ({type(exc).__name__}: {exc})"]
    if problems:
        raise DERunError(
            f"run {run_dir.name} fails its checks ({len(problems)}), e.g. {problems[0]} "
            "See just check-de-runs."
        )
    _CHECKED[key] = (stamp, (manifest, results))
    return manifest, results


# ── Cell-set specs and matching ──────────────────────────────────────────────


def _scope_key(spec: dict) -> tuple:
    if spec.get("project_accession"):
        return ("project", spec["project_accession"])
    return ("dataset", spec.get("dataset_accession"))


def _clause_key(c: dict) -> tuple:
    return (c["labelset"], "term", c["term"]) if c.get("term") else (c["labelset"], "label", c["label"])


def canonical(spec: dict) -> tuple:
    """The matching key of a self-contained cell set spec (CellSetSpec).

    LABEL: scope, labelset, exact label (accession is checked, not keyed).
    FILTER: scope, the where clauses as a set (a clause with a term matches
    on the term), the excluded sets' keys. CELL_IDS: scope and hash. REST:
    scope. ANY_OF: scope and the members' keys as a set. A FILTER's resolved
    hash is never part of the key."""
    kind = spec.get("kind")
    scope = _scope_key(spec)
    if kind == "LABEL":
        return ("LABEL", scope, spec.get("labelset"), spec.get("label"))
    if kind == "FILTER":
        return ("FILTER", scope, frozenset(_clause_key(c) for c in spec.get("where") or []),
                frozenset(canonical({**ex, **_scope_of(spec, ex)})
                          for ex in spec.get("exclude") or []))
    if kind == "CELL_IDS":
        return ("CELL_IDS", scope, spec.get("sha256"))
    if kind == "REST":
        return ("REST", scope)
    if kind == "ANY_OF":
        return ("ANY_OF", scope, frozenset(canonical({**m, **_scope_of(spec, m)})
                                           for m in spec.get("members") or []))
    raise DERunError(f"unknown cell set kind {kind!r}.")


def _scope_of(parent: dict, child: dict) -> dict:
    """An excluded spec inherits its parent's scope unless it states one."""
    if child.get("dataset_accession") or child.get("project_accession"):
        return {}
    return {k: parent[k] for k in ("dataset_accession", "project_accession") if parent.get(k)}


def run_cell_set_spec(manifest: dict, set_id: str) -> dict:
    """A run's cell set as a self-contained spec (excludes expanded)."""
    sets = {cs["id"]: cs for cs in manifest.get("cell_sets") or []}
    scope = manifest.get("scope") or {}

    def build(sid: str) -> dict:
        cs = sets[sid]
        spec = {"kind": cs["kind"],
                **{k: scope[k] for k in ("dataset_accession", "project_accession") if scope.get(k)}}
        for key in ("labelset", "label", "accession", "where"):
            if cs.get(key):
                spec[key] = cs[key]
        if cs.get("exclude"):
            spec["exclude"] = [build(ex) for ex in cs["exclude"]]
        if cs["kind"] == "CELL_IDS":
            spec["sha256"] = (cs.get("cells") or {}).get("sha256")
        return spec

    return build(set_id)


def rest_of(spec: dict) -> dict:
    """The REST spec implied by an absent comparator_set."""
    if spec.get("project_accession") or not spec.get("dataset_accession"):
        raise DERunError("no comparator_set: the rest of a project scope is not defined; "
                         "state the background as a cell set.")
    return {"kind": "REST", "dataset_accession": spec["dataset_accession"]}


@dataclass
class DELookup:
    """The comparison a pair of cell sets resolves to.

    ``run_id`` is None when no run holds it (status NO_RUN). When several
    runs do, the latest by ``(retrieved_at, id)`` is used and
    ``alternatives`` lists the others. ``problems`` are disagreements the
    citer must fix (an accession that isn't the run's)."""

    run_id: str | None
    comparison_id: str | None = None
    manifest: dict = field(default_factory=dict)
    result: dict = field(default_factory=dict)
    alternatives: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def status(self) -> str:
        return "OK" if self.run_id else "NO_RUN"

    def cell_set(self, side: str) -> dict:
        cmp = next(c for c in self.manifest["comparisons"] if c["id"] == self.comparison_id)
        return next(cs for cs in self.manifest["cell_sets"] if cs["id"] == cmp[side])

    def genes(self, ranking: str | None = None) -> list[dict]:
        """Gene rows; by ``ranking``, only those ranked in it, best first."""
        rows = self.result.get("genes") or self.result.get("rows") or []
        if ranking is None:
            return list(rows)
        f = RANK_FIELD[ranking]
        return sorted((g for g in rows if g.get(f) is not None), key=lambda g: g[f])


def _accessions(spec: dict) -> set[str]:
    out = {spec["accession"]} if spec.get("accession") else set()
    out |= {c["accession"] for c in spec.get("where") or [] if c.get("accession")}
    for ex in spec.get("exclude") or []:
        out |= _accessions(ex)
    return out


def lookup(
    cell_set: dict,
    comparator_set: dict | None = None,
    *,
    kind: str = DE,
    runs_root: Path | None = None,
) -> DELookup:
    """The comparison of ``cell_set`` against ``comparator_set`` (None: the
    rest of cell_set's dataset) in the stored runs of ``kind``."""
    background = comparator_set or rest_of(cell_set)
    want = (canonical(cell_set), canonical(background))
    hits: dict[str, tuple[dict, dict, dict]] = {}
    hashes: dict[str, set[str]] = {}   # side → resolved hashes across runs
    for run_dir in run_dirs(runs_root):
        manifest, results = checked_run(run_dir)
        if manifest.get("kind", DE) != kind:
            continue
        for c in manifest.get("comparisons") or []:
            fg = run_cell_set_spec(manifest, c["foreground"])
            bg = run_cell_set_spec(manifest, c["background"])
            if (canonical(fg), canonical(bg)) != want:
                continue
            result = (next((r for r in results.get("comparisons") or []
                            if r["comparison"] == c["id"]), {})
                      if kind == DE else
                      {"rows": [r for r in results.get("rows") or []
                                if r["cell_set"] in (c["foreground"], c["background"])]})
            hits[manifest["id"]] = (manifest, c, result)
            sets = {cs["id"]: cs for cs in manifest["cell_sets"]}
            for side in ("foreground", "background"):
                if sets[c[side]].get("resolved"):
                    hashes.setdefault(side, set()).add(sets[c[side]]["resolved"]["sha256"])
    if not hits:
        return DELookup(None)
    chosen = max(hits, key=lambda rid: (str(hits[rid][0].get("retrieved_at", "")), rid))
    manifest, c, result = hits[chosen]
    out = DELookup(chosen, c["id"], manifest, result, sorted(set(hits) - {chosen}))
    for side, spec in (("foreground", cell_set), ("background", background)):
        run_spec = run_cell_set_spec(manifest, c[side])
        stated, actual = _accessions(spec), _accessions(run_spec)
        if stated - actual:
            out.problems.append(
                f"{side} accession(s) {sorted(stated - actual)} are not the run's "
                f"{sorted(actual) or 'none'} (run {chosen})."
            )
    for side, shas in hashes.items():
        if len(shas) > 1:
            out.warnings.append(f"the {side} cell set resolved to different cells in different "
                                f"runs ({len(shas)} hashes): the dataset was re-annotated.")
    return out


# ── MarkerSource resolution ──────────────────────────────────────────────────


@dataclass
class SourceResolution:
    status: str          # OK, MISSING_FIELDS, NO_RUN, NO_GENE_ID, GENE_NOT_IN_ROWS, NOT_RANKED, MISMATCH, ERROR
    message: str = ""
    lookup: DELookup | None = None
    row: dict | None = None


def resolve_marker_source(source: dict, marker: dict,
                          runs_root: Path | None = None) -> SourceResolution:
    """The stored row a DE / expression-comparison MarkerSource cites."""
    etype = source.get("evidence_type")
    if not source.get("cell_set"):
        return SourceResolution("MISSING_FIELDS", f"{etype} source needs cell_set.")
    if etype == DE and not source.get("de_ranking"):
        return SourceResolution("MISSING_FIELDS", "DIFFERENTIAL_EXPRESSION source needs de_ranking.")
    if etype == EXPR and source.get("de_ranking"):
        return SourceResolution("MISSING_FIELDS", "EXPRESSION_COMPARISON sources take no de_ranking.")
    try:
        found = lookup(source["cell_set"], source.get("comparator_set"), kind=etype,
                       runs_root=runs_root)
    except DERunError as exc:
        return SourceResolution("ERROR", str(exc))
    except (KeyError, TypeError, AttributeError) as exc:
        return SourceResolution("ERROR", f"malformed cell_set / comparator_set "
                                f"({type(exc).__name__}: {exc}).")
    if found.run_id is None:
        return SourceResolution("NO_RUN", "no stored run has this comparison "
                                f"({_describe(source)}).")
    if found.problems:
        return SourceResolution("MISMATCH", "; ".join(found.problems), found)
    ncbi = marker.get("ncbi_gene_id")
    if not ncbi:
        return SourceResolution("NO_GENE_ID", "the marker has no ncbi_gene_id, so its row in the "
                                "run can't be found. Set the gene first.", found)
    rows = [g for g in found.genes() if g.get("ncbi_gene_id") == ncbi]
    if etype == EXPR:
        # The result holds both cell sets' rows; the source cites the foreground's.
        fg = found.cell_set("foreground")["id"]
        rows = [g for g in rows if g.get("cell_set") == fg]
    if not rows:
        return SourceResolution("GENE_NOT_IN_ROWS",
                                f"{ncbi} is not in comparison {found.comparison_id} of run "
                                f"{found.run_id}.", found)
    row = rows[0]
    if etype == DE:
        rank = row.get(RANK_FIELD[source["de_ranking"]])
        if source["de_ranking"] not in found.manifest["parameters"].get("rankings_fetched", []):
            return SourceResolution("NOT_RANKED", f"run {found.run_id} wasn't fetched by "
                                    f"{source['de_ranking']}.", found, row)
        if rank is None:
            return SourceResolution(
                "NOT_RANKED",
                f"{ncbi} is not in the top {found.manifest['parameters'].get('limit_per_ranking')} "
                f"by {source['de_ranking']} in comparison {found.comparison_id} (run "
                f"{found.run_id}); ranked by {_ranked_by(row)}.", found, row)
    return SourceResolution("OK", "", found, row)


def _ranked_by(row: dict) -> str:
    got = [rk for rk, f in RANK_FIELD.items() if row.get(f) is not None]
    return ", ".join(got) or "nothing"


def _describe(source: dict) -> str:
    def one(spec: dict | None) -> str:
        if spec is None:
            return "the rest of the dataset"
        return spec.get("label") or spec.get("kind", "?")
    return f"{one(source.get('cell_set'))} vs {one(source.get('comparator_set'))}"


def check_de_sources(doc: dict, runs_root: Path | None = None,
                     oak_config_path: Path | None = None) -> list[str]:
    """Problems with DE / expression-comparison sources on a graph's markers:
    each resolves to a stored row ranked under its de_ranking, its
    comparator prose links only the comparator's accessions, and no marker
    rests on such sources alone (DE never alone). In comparator links an
    ontology CURIE (a prefix in conf/oak_config.yaml) is exempt; any other
    prefix is an atlas accession's (WMB:CS…) and is checked without it."""
    from evidencell.gene_identity import MARKER_FIELDS
    from evidencell.validate import _CURIE_RE, _LINK_RE, _oak_adapters

    oak_config_path = oak_config_path or _oak_config()
    adapters = _oak_adapters(oak_config_path)
    if adapters is None:
        raise DERunError(f"{oak_config_path} not found: can't tell ontology CURIEs from "
                         "prefixed accessions in comparator links.")
    problems: list[str] = []
    for node in doc.get("nodes") or []:
        if not isinstance(node, dict):
            continue
        nid = node.get("id", "?")
        for key in MARKER_FIELDS:
            for marker in node.get(key) or []:
                if not isinstance(marker, dict):
                    continue
                label = marker.get("symbol") or marker.get("name_in_source") or "?"
                where = f"Node '{nid}' marker '{label}'"
                sources = [s for s in marker.get("sources") or [] if isinstance(s, dict)]
                de_sources = [s for s in sources if s.get("evidence_type") in DE_EVIDENCE]
                if sources and len(de_sources) == len(sources):
                    problems.append(
                        f"{where}: every source is differential expression / expression "
                        "comparison. DE supports a literature marker; it never introduces one. "
                        "Add a literature source, or keep the gene as a candidate in research notes."
                    )
                for i, s in enumerate(sources):
                    if s.get("evidence_type") not in DE_EVIDENCE:
                        stray = [k for k in ("cell_set", "comparator_set", "de_ranking") if s.get(k)]
                        if stray:
                            problems.append(f"{where} source[{i}]: {stray} are for DE / "
                                            "expression-comparison sources only.")
                        continue
                    res = resolve_marker_source(s, marker, runs_root)
                    if res.status != "OK":
                        problems.append(f"{where} source[{i}]: {res.status}: {res.message}")
                        continue
                    allowed = _accessions(run_cell_set_spec(
                        res.lookup.manifest, res.lookup.cell_set("background")["id"]))
                    for name, target in _LINK_RE.findall(s.get("comparator") or ""):
                        if target.startswith(("http://", "https://")):
                            continue
                        acc = target
                        if _CURIE_RE.match(target):
                            prefix, acc = target.split(":", 1)
                            if prefix in adapters:
                                continue
                        if acc not in allowed:
                            problems.append(
                                f"{where} source[{i}]: comparator links [{name}]({target}), "
                                f"which is not the comparator cell set ({sorted(allowed) or 'no accession'})."
                            )
    return problems


# ── CLI ──────────────────────────────────────────────────────────────────────


def _label_spec(dataset: str, labelset: str | None, label: str) -> dict:
    if not labelset:
        raise ValueError("--labelset is required with a label")
    return {"kind": "LABEL", "dataset_accession": dataset, "labelset": labelset, "label": label}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m evidencell.de_runs")
    sub = ap.add_subparsers(dest="cmd", required=True)

    imp = sub.add_parser("import", help="store several `cap degs` outputs as one panel run")
    imp.add_argument("raw_json", type=Path, nargs="+")
    imp.add_argument("--run-id", required=True)
    imp.add_argument("--dataset", required=True, help="dataset URL or accession")
    imp.add_argument("--tool", required=True, help='e.g. "cap-client 0.4.0 (cap degs)"')
    imp.add_argument("--taxonomy-id")
    imp.add_argument("--dataset-name")
    imp.add_argument("--rest-description",
                     help="what 'all other cells' is; required when a call compared to them")
    imp.add_argument("--cell-set-id", action="append", default=[], metavar="LABEL=ID",
                     help="short run-local id for a cell set (repeatable)")
    imp.add_argument("--design", choices=["PAIRWISE_AND_REST", "PAIRWISE", "VS_REST", "CUSTOM"])
    imp.add_argument("--command", action="append", default=[], metavar="FILE=COMMAND",
                     help="the command that produced a raw file (repeatable)")
    imp.add_argument("--retrieved-at", help="ISO date-time of retrieval (default: now)")
    imp.add_argument("--taxon", help="NCBITaxon CURIE for gene resolution without a taxonomy")
    imp.add_argument("--no-translator", action="store_true",
                     help="don't query Translator; genes it would settle are left unresolved")
    imp.add_argument("--notes")

    look = sub.add_parser("lookup", help="DE rows for one LABEL cell set and comparator")
    look.add_argument("--dataset", required=True)
    look.add_argument("--labelset", required=True)
    look.add_argument("--label", required=True)
    look.add_argument("--vs", help="comparator label in the same labelset (default: the rest)")
    look.add_argument("--ranking", choices=list(_RANKINGS), help="order and filter by this ranking")
    look.add_argument("--top", type=int, default=20)

    ref = sub.add_parser("refresh-genes", help="fill gene ids for a run's unresolved genes")
    ref.add_argument("run_id")
    ref.add_argument("--taxon", help="NCBITaxon CURIE; required for a run with no taxonomy_id")
    ref.add_argument("--no-translator", action="store_true")

    chk = sub.add_parser("check", help="check every stored run (or the ones named)")
    chk.add_argument("run_ids", nargs="*")

    args = ap.parse_args(argv)
    try:
        if args.cmd == "import":
            commands = dict(c.split("=", 1) for c in args.command)
            run_dir = import_cap_degs(
                args.raw_json, run_id=args.run_id, dataset_accession=args.dataset,
                tool=args.tool, taxonomy_id=args.taxonomy_id, dataset_name=args.dataset_name,
                rest_description=args.rest_description,
                cell_set_ids=dict(c.rsplit("=", 1) for c in args.cell_set_id),
                design=args.design, commands=commands,
                retrieved_at=args.retrieved_at, taxon=args.taxon,
                translator=not args.no_translator, notes=args.notes,
            )
            manifest = _read(run_dir / "manifest.yaml")
            print(f"Wrote {run_dir}: {len(manifest['comparisons'])} comparisons, "
                  f"{len(manifest.get('genes_unresolved') or [])} unresolved genes")
            return 0
        if args.cmd == "refresh-genes":
            n = refresh_genes(args.run_id, taxon=args.taxon, translator=not args.no_translator)
            print(f"Resolved {n} gene(s) in {args.run_id}")
            return 0
        if args.cmd == "check":
            dirs = ([paths.de_runs_dir() / r for r in args.run_ids] if args.run_ids
                    else run_dirs())
            bad = 0
            for d in dirs:
                manifest, results = read_run(d)
                problems = check_run(manifest, results, run_dir=d)
                if not problems:
                    problems, unchecked = check_run_links(manifest, _oak_config())
                    for u in unchecked:
                        print(f"{d.name}: WARNING: link not checked: {u}")
                for p in problems:
                    print(f"{d.name}: {p}")
                bad += bool(problems)
            print(f"{len(dirs)} run(s) checked, {bad} with problems")
            return 1 if bad else 0
        fg = _label_spec(args.dataset, args.labelset, args.label)
        bg = _label_spec(args.dataset, args.labelset, args.vs) if args.vs else None
        result = lookup(fg, bg)
    except (DERunError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if result.run_id is None:
        # The normal "check first" outcome, not a failure.
        print(f"status: NO_RUN\ncell_set: {args.label}\ncomparator: {args.vs or 'REST'}")
        return 0
    for w in result.warnings + result.problems:
        print(f"WARNING: {w}", file=sys.stderr)
    if result.alternatives:
        print(f"WARNING: also in {result.alternatives}; using the latest.", file=sys.stderr)
    print(yaml.safe_dump(
        {"status": "OK", "run_id": result.run_id, "comparison": result.comparison_id,
         "method": result.result.get("method"), "fellback": result.result.get("fellback"),
         "rankings_fetched": result.manifest["parameters"].get("rankings_fetched"),
         "genes": result.genes(args.ranking)[: args.top]},
        sort_keys=False, allow_unicode=True, width=120,
    ), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
