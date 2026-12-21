"""Experiment B′: load the KB + taxonomies into one DuckDB file, nested.

YAML → JSONL (one file per collection) → DuckDB ``read_json`` with full-file
type inference. Nested structures are kept as STRUCT / LIST columns; nothing
is normalised.

Layers:
  taxonomy  kb/taxonomy/*/{class,subclass,supertype,cluster,neurotransmitter}.yaml[.gz]
            → cached JSONL keyed on a sha256 of the source files
  kb        kb/graphs (lit nodes + edges; atlas stubs dropped, kept only to
            check that every edge target resolves), datasets, AT / DE /
            correlation runs, references (papers + quotes)

Lit and atlas nodes share one ``nodes`` table (both are CellTypeNode).
Joins between them go through ``cell_set_accession``: edges and stubs use the
bare accession, taxonomy YAML ids are CURIEs (``WMB:CS20230722_…``).

Run (no project env needed):
  uv run --no-project --with duckdb --with pyyaml python build_duckdb.py \
      --kb-root <worktree> --out <dir> [--force-taxonomy]
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import time
from pathlib import Path

import duckdb
import yaml

LOADER = yaml.CSafeLoader
TAX_FILES = ("class", "subclass", "supertype", "cluster", "neurotransmitter")


class Timer:
    def __init__(self) -> None:
        self.marks: dict[str, float] = {}

    def __call__(self, label: str):
        timer = self

        class _T:
            def __enter__(self):
                self.t0 = time.perf_counter()

            def __exit__(self, *exc):
                timer.marks[label] = round(time.perf_counter() - self.t0, 3)

        return _T()


def load_yaml(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as fh:
        return yaml.load(fh, Loader=LOADER)


def sha_files(paths: list[Path]) -> str:
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(str(p).encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def write_jsonl(path: Path, records: list[dict]) -> None:
    with open(path, "w") as fh:
        for r in records:
            fh.write(json.dumps(r, default=str))
            fh.write("\n")


# ── taxonomy layer ──────────────────────────────────────────────────────────

def taxonomy_sources(root: Path) -> list[Path]:
    out = []
    for tdir in sorted((root / "kb/taxonomy").iterdir()):
        if not tdir.is_dir():
            continue
        for stem in TAX_FILES:
            for p in (tdir / f"{stem}.yaml", tdir / f"{stem}.yaml.gz"):
                if p.exists():
                    out.append(p)
        if (tdir / "taxonomy_meta.yaml").exists():
            out.append(tdir / "taxonomy_meta.yaml")
    return out


def build_taxonomy_layer(root: Path, cache: Path, force: bool, timer: Timer) -> dict:
    srcs = taxonomy_sources(root)
    digest = sha_files(srcs)
    stamp = cache / "taxonomy.sha256"
    nodes_f, meta_f = cache / "taxonomy_nodes.jsonl", cache / "taxonomies.jsonl"
    if not force and stamp.exists() and stamp.read_text() == digest and nodes_f.exists():
        return {"cached": True, "sha256": digest}
    nodes, metas = [], []
    with timer("taxonomy.parse_yaml"):
        for p in srcs:
            d = load_yaml(p)
            rel = str(p.relative_to(root))
            if p.name == "taxonomy_meta.yaml":
                metas.append({**d, "_source_file": rel})
                continue
            for n in d.get("nodes", []):
                n["_source_file"] = rel
                n["_layer"] = "taxonomy"
                nodes.append(n)
    with timer("taxonomy.write_jsonl"):
        write_jsonl(nodes_f, nodes)
        write_jsonl(meta_f, metas)
    stamp.write_text(digest)
    return {"cached": False, "sha256": digest, "n_nodes": len(nodes)}


# ── kb layer ────────────────────────────────────────────────────────────────

def build_kb_layer(root: Path, cache: Path, timer: Timer) -> dict:
    coll: dict[str, list[dict]] = {
        k: []
        for k in (
            "lit_nodes", "stubs", "edges", "graph_files", "datasets", "cell_sets",
            "at_runs", "at_rows", "de_runs", "de_comparisons", "corr_runs",
            "papers", "quotes",
        )
    }
    srcs: list[Path] = []
    with timer("kb.parse_yaml"):
        for p in sorted((root / "kb/graphs").rglob("*.yaml")):
            srcs.append(p)
            d = load_yaml(p) or {}
            rel = str(p.relative_to(root))
            region = p.parent.name
            for n in d.get("nodes", []):
                n["_source_file"], n["_region"] = rel, region
                # same rule as kb_index.is_stub: atlas stubs + lit `reference_stub`s
                if n.get("reference_stub") or n.get("definition_basis") == "ATLAS_TRANSCRIPTOMIC":
                    coll["stubs"].append(n)
                else:
                    n["_layer"] = "kb"
                    coll["lit_nodes"].append(n)
            for e in d.get("edges", []):
                e["_source_file"], e["_region"] = rel, region
                coll["edges"].append(e)
            coll["graph_files"].append(
                {k: v for k, v in d.items() if k not in ("nodes", "edges")}
                | {"_source_file": rel, "_region": region}
            )

        ds_root = root / "kb/datasets"
        for p in sorted(ds_root.rglob("*.yaml")):
            srcs.append(p)
            d = load_yaml(p) or {}
            rel = str(p.relative_to(root))
            if p.name == "cell_sets.yaml":
                for cs in d.get("nodes", d.get("cell_sets", [])):
                    cs["_source_file"] = rel
                    coll["cell_sets"].append(cs)
            else:
                coll["datasets"].append({**d, "_source_file": rel})

        for run in sorted((root / "kb/annotation_transfer_runs").glob("*/manifest.yaml")):
            srcs.append(run)
            m = load_yaml(run)
            coll["at_runs"].append({**m, "_source_file": str(run.relative_to(root))})
            res = run.parent / "at_results.yaml"
            if res.exists():
                srcs.append(res)
                r = load_yaml(res)
                for row in r.get("rows", []):
                    coll["at_rows"].append({"run_id": r.get("run_id", m.get("id")), **row})

        for run in sorted((root / "kb/de_runs").glob("*/manifest.yaml")):
            srcs.append(run)
            m = load_yaml(run)
            coll["de_runs"].append({**m, "_source_file": str(run.relative_to(root))})
            res = run.parent / "de_results.yaml"
            if res.exists():
                srcs.append(res)
                r = load_yaml(res)
                for c in r.get("comparisons", []):
                    coll["de_comparisons"].append({"run_id": r.get("run_id", m.get("id")), **c})

        for run in sorted((root / "kb/correlation_runs").glob("*/manifest.yaml")):
            srcs.append(run)
            coll["corr_runs"].append({**load_yaml(run), "_source_file": str(run.relative_to(root))})

    with timer("kb.parse_references"):
        for region_dir in sorted((root / "references").iterdir()):
            if not region_dir.is_dir():
                continue
            for p in sorted((region_dir / "papers").glob("*.json")):
                srcs.append(p)
                coll["papers"].append({**json.loads(p.read_text()), "_region": region_dir.name})
            for p in sorted((region_dir / "quotes").glob("*.json")):
                srcs.append(p)
                for key, q in json.loads(p.read_text()).items():
                    coll["quotes"].append(
                        {"quote_key": key, "corpus_id": p.stem, "_region": region_dir.name, **q}
                    )

    with timer("kb.write_jsonl"):
        for name, recs in coll.items():
            write_jsonl(cache / f"{name}.jsonl", recs)
    return {
        "sha256": sha_files(srcs),
        "n_source_files": len(srcs),
        "counts": {k: len(v) for k, v in coll.items()},
    }


# ── load ────────────────────────────────────────────────────────────────────

def read_json_sql(*paths: Path) -> str:
    files = ", ".join(f"'{p}'" for p in paths)
    return (
        f"read_json([{files}], format='newline_delimited', sample_size=-1, "
        "union_by_name=true, maximum_object_size=104857600)"
    )


def load_duckdb(root: Path, cache: Path, db_path: Path, tax: dict, kb: dict, timer: Timer) -> dict:
    if db_path.exists():
        db_path.unlink()
    con = duckdb.connect(str(db_path))
    tables: dict[str, float] = {}
    json_fallback: dict[str, str] = {}

    def create(name: str, sql: str) -> None:
        t0 = time.perf_counter()
        try:
            con.execute(f"CREATE TABLE {name} AS {sql}")
        except duckdb.NotImplementedException as exc:
            # struct auto-detection failed (e.g. keys differing only in case):
            # keep each record as one JSON value instead
            json_fallback[name] = str(exc).splitlines()[0]
            src = sql.split("read_json(", 1)[1].split("]", 1)[0] + "]"
            con.execute(f"CREATE TABLE {name} AS SELECT json AS doc FROM read_json_objects({src})")
        tables[name] = round(time.perf_counter() - t0, 3)

    with timer("load.total"):
        # lit + atlas nodes in one table
        create("nodes", f"SELECT * FROM {read_json_sql(cache / 'taxonomy_nodes.jsonl', cache / 'lit_nodes.jsonl')}")
        create("taxonomies", f"SELECT * FROM {read_json_sql(cache / 'taxonomies.jsonl')}")
        for name in ("edges", "stubs", "graph_files", "datasets", "cell_sets", "at_runs",
                     "at_rows", "de_runs", "de_comparisons", "corr_runs", "papers", "quotes"):
            if kb["counts"].get(name):
                create(name, f"SELECT * FROM {read_json_sql(cache / f'{name}.jsonl')}")
        genes = sorted((root / "kb/taxonomy").glob("*/gene_ids.tsv.gz"))
        if genes:
            create("genes", "SELECT *, regexp_extract(filename, 'taxonomy/([^/]+)/', 1) AS taxonomy_id "
                   f"FROM read_csv([{', '.join(repr(str(g)) for g in genes)}], filename=true)")
        con.execute("CREATE VIEW lit_nodes AS SELECT * FROM nodes WHERE _layer = 'kb'")
        con.execute("CREATE VIEW atlas_nodes AS SELECT * FROM nodes WHERE _layer = 'taxonomy'")
        con.execute(
            "CREATE TABLE _meta AS SELECT ? AS taxonomy_sha256, ? AS kb_sha256, now() AS built_at",
            [tax["sha256"], kb["sha256"]],
        )
    with timer("load.checkpoint"):
        con.execute("CHECKPOINT")

    report = {"table_load_s": tables, "loaded_as_json_fallback": json_fallback}
    report["row_counts"] = {
        t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in tables
    }
    # columns whose type fell back to JSON (type drift across records)
    report["json_typed_columns"] = [
        f"{t}.{c}" for t, c, ty in con.execute(
            "SELECT table_name, column_name, data_type FROM information_schema.columns "
            "WHERE table_schema = 'main'"
        ).fetchall() if "JSON" in ty
    ]
    report["column_counts"] = dict(con.execute(
        "SELECT table_name, count(*) FROM information_schema.columns "
        "WHERE table_schema='main' GROUP BY 1 ORDER BY 1"
    ).fetchall())
    # edge endpoints: do targets resolve to taxonomy nodes, sources to lit nodes?
    report["edges_unresolved_target"] = [r[0] for r in con.execute(
        "SELECT DISTINCT e.taxonomy_type FROM edges e "
        "LEFT JOIN atlas_nodes a ON a.cell_set_accession = e.taxonomy_type "
        "LEFT JOIN lit_nodes l ON l.id = e.taxonomy_type "
        "WHERE a.cell_set_accession IS NULL AND l.id IS NULL ORDER BY 1"
    ).fetchall()]
    report["edges_unresolved_source"] = [r[0] for r in con.execute(
        "SELECT DISTINCT e.lit_type FROM edges e LEFT JOIN lit_nodes l ON l.id = e.lit_type "
        "LEFT JOIN atlas_nodes a ON a.cell_set_accession = e.lit_type "
        "WHERE l.id IS NULL AND a.cell_set_accession IS NULL ORDER BY 1"
    ).fetchall()]
    report["stubs_unresolved"] = [r[0] for r in con.execute(
        "SELECT DISTINCT s.id FROM stubs s "
        "LEFT JOIN atlas_nodes a ON a.cell_set_accession = s.cell_set_accession "
        "LEFT JOIN lit_nodes l ON l.id = s.id "
        "WHERE a.cell_set_accession IS NULL AND l.id IS NULL ORDER BY 1"
    ).fetchall()]
    report["lit_stubs"] = con.execute(
        "SELECT count(*) FROM stubs WHERE definition_basis <> 'ATLAS_TRANSCRIPTOMIC'"
    ).fetchone()[0]
    report["lit_ids_in_multiple_files"] = dict(con.execute(
        "SELECT id, list(_source_file) FROM lit_nodes GROUP BY id HAVING count(*) > 1 ORDER BY 1"
    ).fetchall())
    report["edges_atlas_to_atlas"] = con.execute(
        "SELECT count(*) FROM edges e JOIN atlas_nodes a ON a.cell_set_accession = e.lit_type"
    ).fetchone()[0]
    con.close()
    report["db_size_mb"] = round(db_path.stat().st_size / 1e6, 1)
    return report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kb-root", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--force-taxonomy", action="store_true")
    a = ap.parse_args()
    root, out = a.kb_root.resolve(), a.out.resolve()
    cache = out / "jsonl"
    cache.mkdir(parents=True, exist_ok=True)
    timer = Timer()
    t0 = time.perf_counter()
    with timer("taxonomy.total"):
        tax = build_taxonomy_layer(root, cache, a.force_taxonomy, timer)
    with timer("kb.total"):
        kb = build_kb_layer(root, cache, timer)
    report = load_duckdb(root, cache, out / "kb.duckdb", tax, kb, timer)
    report = {
        "duckdb_version": duckdb.__version__,
        "wall_s": round(time.perf_counter() - t0, 3),
        "timings_s": timer.marks,
        "taxonomy": tax,
        "kb": kb,
        **report,
    }
    (out / "build_report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
