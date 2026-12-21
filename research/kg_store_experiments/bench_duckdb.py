"""Experiment B′: query set Q1–Q10 against the DuckDB store from build_duckdb.py.

Copies kb.duckdb to kb_bench.duckdb, adds the derived pieces a real build
would add (ontology closure, FTS index, quote-ref view) with their setup
times, then runs each query once cold (fresh connection) and 5 times warm.

  uv run --no-project --with duckdb python bench_duckdb.py --db <out>/kb.duckdb \
      [--oak-dir ~/.data/oaklib] [--closure attach|copy]
"""

from __future__ import annotations

import argparse
import json
import shutil
import statistics
import time
from pathlib import Path

import duckdb

CLOSURE_PREDICATES = "('rdfs:subClassOf', 'BFO:0000050')"

# ── setup steps (derived structures a build would add) ─────────────────────

SETUP_COPY = """
CREATE TABLE closure AS
  SELECT subject, predicate, object, 'uberon' AS src FROM uberon.entailed_edge
   WHERE predicate IN {p}
  UNION ALL
  SELECT subject, predicate, object, 'mba' FROM mba.entailed_edge
   WHERE predicate IN {p}
  UNION ALL
  SELECT subject, predicate, object, 'cl' FROM cl.entailed_edge
   WHERE predicate IN {p} AND subject LIKE 'CL:%';
CREATE INDEX closure_obj ON closure(object);
""".format(p=CLOSURE_PREDICATES)

SETUP_ATTACH_VIEW = """
CREATE VIEW closure AS
  SELECT subject, predicate, object, 'uberon' AS src FROM uberon.entailed_edge
   WHERE predicate IN {p}
  UNION ALL
  SELECT subject, predicate, object, 'mba' FROM mba.entailed_edge
   WHERE predicate IN {p}
  UNION ALL
  SELECT subject, predicate, object, 'cl' FROM cl.entailed_edge
   WHERE predicate IN {p} AND subject LIKE 'CL:%';
""".format(p=CLOSURE_PREDICATES)

# every quote_key cited anywhere inside a lit node or edge, wherever it is nested
SETUP_QUOTE_REFS = """
CREATE TABLE quote_refs AS
  SELECT 'node' AS kind, n.id AS holder, unnest(regexp_extract_all(
           to_json(n)::VARCHAR, '"quote_key":"([^"]+)"', 1)) AS quote_key
    FROM lit_nodes n
  UNION ALL
  SELECT 'edge', e.id, unnest(regexp_extract_all(
           to_json(e)::VARCHAR, '"quote_key":"([^"]+)"', 1))
    FROM edges e;
"""

SETUP_FTS = """
CREATE TABLE text_docs AS
  SELECT 'node:' || id AS doc_id, 'node' AS kind, id AS holder,
         concat_ws(' ', name, notes, morphology.description,
                   electrophysiology.description,
                   array_to_string(list_transform(synonyms, lambda s: s.term), ' ')) AS text
    FROM lit_nodes
  UNION ALL
  SELECT DISTINCT ON (quote_key) 'quote:' || quote_key, 'quote', quote_key, text
    FROM quotes;            -- the same quote can sit in several region stores
PRAGMA create_fts_index('text_docs', 'doc_id', 'text', overwrite=1);
"""

# ── queries ────────────────────────────────────────────────────────────────

QUERIES: dict[str, tuple[str, str]] = {
    "Q1a": ("Everything about lit node X, with its edges and their atlas targets", """
SELECT n.*,
       (SELECT list({edge: e.id, target: e.taxonomy_type, target_name: a.name,
                     level: a.taxonomy_level, relationship: e.relationship,
                     confidence: e.confidence})
          FROM edges e LEFT JOIN atlas_nodes a ON a.cell_set_accession = e.taxonomy_type
         WHERE e.lit_type = n.id) AS edges
  FROM lit_nodes n
 WHERE n.id = 'dg_mature_granule_neuron'
"""),
    "Q1b": ("Atlas node by accession: hierarchy, markers, top-5 regions, incoming edges", """
SELECT a.cell_set_accession, a.name, a.taxonomy_level, a.parent_hierarchy,
       list_transform(a.markers, lambda m: m.name_in_source) AS markers,
       a.cl_mapping.cl_term.label AS cl,
       (SELECT list({region: l.label, ratio: l.cell_ratio} ORDER BY l.cell_ratio DESC)[1:5]
          FROM unnest(a.anatomical_location) t(l)) AS top_regions,
       (SELECT list({lit: e.lit_type, confidence: e.confidence})
          FROM edges e WHERE e.taxonomy_type = a.cell_set_accession) AS incoming
  FROM atlas_nodes a
 WHERE a.cell_set_accession = 'CS20230722_SUPT_0216'
"""),
    "Q2a": ("Lit nodes with defining marker NCBIGene:20604 (Sst), all regions", """
SELECT n.id, n._region, m.symbol, len(m.sources) AS n_sources
  FROM lit_nodes n, unnest(n.defining_markers) t(m)
 WHERE m.ncbi_gene_id = 'NCBIGene:20604'
 ORDER BY n._region, n.id
"""),
    "Q2b": ("Atlas nodes listing Sst as a metadata marker, via the gene identity table", """
SELECT a.taxonomy_level, count(*) AS n_nodes
  FROM atlas_nodes a, unnest(a.markers) t(m)
  JOIN genes g ON g.taxonomy_id = a.taxonomy_id AND g.stats_symbol = m.name_in_source
 WHERE g.ncbi_gene_id = 'NCBIGene:20604'
 GROUP BY ALL ORDER BY 1
"""),
    "Q3a": ("Everything citing PMID:36867023 — generic JSON containment over nodes + edges", """
SELECT 'node' AS kind, id FROM lit_nodes n WHERE contains(to_json(n)::VARCHAR, 'PMID:36867023')
UNION ALL
SELECT 'edge', id FROM edges e WHERE contains(to_json(e)::VARCHAR, 'PMID:36867023')
"""),
    "Q3b": ("Every quote from that paper and what cites it (papers → quotes → quote_refs)", """
SELECT p.author_keys[1] AS paper, q.quote_key, r.kind, r.holder, left(q.text, 60) AS text
  FROM papers p
  JOIN quotes q ON q.corpus_id = p.corpus_id AND q._region = p._region
  JOIN quote_refs r ON r.quote_key = q.quote_key
 WHERE p.pmid = '36867023'
 ORDER BY r.holder
"""),
    "Q4": ("Reverse: everything landing on supertype CS20230722_SUPT_0216 (edges, AT, DE)", """
SELECT 'edge' AS kind, e.lit_type AS from_id, e.confidence AS detail, NULL::DOUBLE AS f1
  FROM edges e WHERE e.taxonomy_type = 'CS20230722_SUPT_0216'
UNION ALL
SELECT 'at_row', r.run_id || ' / ' || r.source_label,
       (SELECT string_agg(n.id, ',') FROM lit_nodes n, unnest(n.at_source_sets) t(s)
         JOIN at_runs ar ON ar.id = r.run_id
         WHERE s.dataset_accession = ar.source_dataset_accession
           AND s.source_label = r.source_label), r.f1
  FROM at_rows r WHERE r.target_accession = 'CS20230722_SUPT_0216' AND r.f1 > 0.05
UNION ALL
SELECT 'de_run', d.id, d.kind, NULL FROM de_runs d
 WHERE contains(to_json(d)::VARCHAR, 'CS20230722_SUPT_0216')
ORDER BY kind, f1 DESC NULLS LAST
"""),
    "Q5": ("Lit nodes located in hippocampal formation (UBERON or MBA, part_of/is_a closure)", """
WITH hf AS (
  SELECT subject FROM closure WHERE object = 'UBERON:0002421'
  UNION                                   -- MBA terms whose UBERON parent is in HF
  SELECT m.subject FROM closure m JOIN closure u ON u.subject = m.object
   WHERE m.src = 'mba' AND u.object = 'UBERON:0002421'
)
SELECT n._region, count(DISTINCT n.id) AS n_nodes, list(DISTINCT l.label) AS via
  FROM lit_nodes n, unnest(n.anatomical_location) t(l)
 WHERE l.id IN (SELECT subject FROM hf)
 GROUP BY 1 ORDER BY 2 DESC
"""),
    "Q5b": ("Lit nodes whose CL anchor is under CL:0000099 (interneuron)", """
SELECT n.id, n.cl_mapping.cl_term.label AS cl, n.cl_mapping.mapping_type
  FROM lit_nodes n
  JOIN closure c ON c.subject = n.cl_mapping.cl_term.id AND c.src = 'cl'
 WHERE c.object = 'CL:0000099' AND c.predicate = 'rdfs:subClassOf'
 ORDER BY 1
"""),
    "Q6": ("Gap: AT-best target (per level) with no edge from the lit node", """
WITH src AS (
  SELECT n.id AS lit, s.dataset_accession AS ds, s.source_label AS lbl
    FROM lit_nodes n, unnest(n.at_source_sets) t(s)),
ranked AS (
  SELECT src.lit, r.run_id, r.taxonomy_level, r.target_accession, r.f1,
         row_number() OVER (PARTITION BY src.lit, r.taxonomy_level ORDER BY r.f1 DESC) AS rk
    FROM src JOIN at_runs ar ON ar.source_dataset_accession = src.ds
             JOIN at_rows r ON r.run_id = ar.id AND r.source_label = src.lbl)
SELECT lit, taxonomy_level, target_accession, round(f1, 3) AS f1, run_id
  FROM ranked
 WHERE rk = 1 AND NOT EXISTS (SELECT 1 FROM edges e
                               WHERE e.lit_type = ranked.lit
                                 AND e.taxonomy_type = ranked.target_accession)
 ORDER BY lit, taxonomy_level
"""),
    "Q7": ("Per edge: lit defining markers vs atlas target metadata markers (overlap)", """
SELECT e.lit_type, e.taxonomy_type, e.confidence,
       list_intersect(list_transform(n.defining_markers, lambda m: m.symbol),
                      list_transform(a.markers, lambda m: m.name_in_source)) AS shared,
       len(n.defining_markers) AS n_lit, len(a.markers) AS n_atlas
  FROM edges e
  JOIN lit_nodes n ON n.id = e.lit_type
  JOIN atlas_nodes a ON a.cell_set_accession = e.taxonomy_type
 ORDER BY len(shared) DESC, e.lit_type
"""),
    "Q8": ("Full-text: 'fast spiking interneuron' over lit node text + quotes (BM25)", """
SELECT kind, holder, round(score, 2) AS score, left(text, 70) AS text
  FROM (SELECT *, fts_main_text_docs.match_bm25(doc_id, 'fast spiking interneuron') AS score
          FROM text_docs)
 WHERE score IS NOT NULL
 ORDER BY score DESC LIMIT 15
"""),
    "Q9": ("Rollup: every edge landing anywhere under subclass CS20230722_SUBC_053 (Sst Gaba)", """
SELECT a.taxonomy_level, e.lit_type, e.taxonomy_type, a.name, e.confidence
  FROM edges e
  JOIN atlas_nodes a ON a.cell_set_accession = e.taxonomy_type
 WHERE a.cell_set_accession = 'CS20230722_SUBC_053'
    OR list_contains(list_transform(a.parent_hierarchy, lambda p: p.cell_set_accession),
                     'CS20230722_SUBC_053')
 ORDER BY a.taxonomy_level, e.lit_type
"""),
    "Q10": ("Dentate gyrus (MBA:726 + parts): atlas supertypes by MERFISH cells vs lit nodes located there, with edge status", """
WITH reg AS (SELECT subject FROM closure WHERE object = 'MBA:726' AND src = 'mba'),
atl AS (
  SELECT a.cell_set_accession AS acc, a.name, max(l.cell_count) AS cells
    FROM atlas_nodes a, unnest(a.anatomical_location) t(l)
   WHERE a.taxonomy_level = 'SUPERTYPE' AND l.id IN (SELECT subject FROM reg)
   GROUP BY ALL HAVING max(l.cell_count) >= 500),
lit AS (
  SELECT DISTINCT n.id FROM lit_nodes n, unnest(n.anatomical_location) t(l)
   WHERE l.id IN (SELECT subject FROM reg)
      OR l.id IN (SELECT subject FROM closure WHERE object = 'UBERON:0001885'))
SELECT lit.id AS lit, list({acc: atl.acc, name: atl.name, cells: atl.cells}
                           ORDER BY atl.cells DESC)
                      FILTER (WHERE e.id IS NOT NULL) AS mapped_dg_supertypes,
       count(e.id) AS n_edges_to_dg_supertypes, (SELECT count(*) FROM atl) AS n_dg_supertypes
  FROM lit CROSS JOIN atl
  LEFT JOIN edges e ON e.lit_type = lit.id AND e.taxonomy_type = atl.acc
 GROUP BY lit.id ORDER BY 3 DESC, 1
"""),
}


def timed(con: duckdb.DuckDBPyConnection, sql: str) -> float:
    t0 = time.perf_counter()
    con.execute(sql)
    return round(time.perf_counter() - t0, 4)


def attach_oak(con: duckdb.DuckDBPyConnection, oak: Path) -> None:
    con.execute("LOAD sqlite")
    for name in ("uberon", "mba", "cl"):
        con.execute(f"ATTACH '{oak / (name + '.db')}' AS {name} (TYPE sqlite, READ_ONLY)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", type=Path, required=True)
    ap.add_argument("--oak-dir", type=Path, default=Path.home() / ".data/oaklib")
    ap.add_argument("--closure", choices=("attach", "copy"), default="copy")
    ap.add_argument("--repeats", type=int, default=5)
    a = ap.parse_args()

    bench_db = a.db.with_name(f"kb_bench_{a.closure}.duckdb")
    shutil.copy(a.db, bench_db)
    con = duckdb.connect(str(bench_db))
    setup: dict[str, float] = {}
    con.execute("LOAD fts")
    attach_oak(con, a.oak_dir)
    setup["closure"] = timed(con, SETUP_COPY if a.closure == "copy" else SETUP_ATTACH_VIEW)
    if a.closure == "copy":
        for name in ("uberon", "mba", "cl"):
            con.execute(f"DETACH {name}")
    setup["quote_refs"] = timed(con, SETUP_QUOTE_REFS)
    setup["fts_index"] = timed(con, SETUP_FTS)
    con.execute("CHECKPOINT")
    con.close()

    results = {}
    for qid, (desc, sql) in QUERIES.items():
        # cold-ish: a fresh connection per query (OS page cache stays warm)
        con = duckdb.connect(str(bench_db), read_only=True)
        con.execute("LOAD fts")
        if a.closure == "attach":
            attach_oak(con, a.oak_dir)
        t0 = time.perf_counter()
        try:
            rel = con.execute(sql)
        except duckdb.Error as exc:
            results[qid] = {"description": desc, "error": str(exc).splitlines()[0]}
            con.close()
            continue
        rows = rel.fetchall()
        cold = round(time.perf_counter() - t0, 4)
        cols = [d[0] for d in rel.description]
        warm = []
        for _ in range(a.repeats):
            t0 = time.perf_counter()
            con.execute(sql).fetchall()
            warm.append(time.perf_counter() - t0)
        con.close()
        results[qid] = {
            "description": desc,
            "rows": len(rows),
            "cold_s": cold,
            "warm_median_s": round(statistics.median(warm), 4),
            "sql_lines": len(sql.strip().splitlines()),
            "columns": cols,
            "sample": [list(map(lambda v: str(v)[:160], r)) for r in rows[:8]],
        }
    report = {
        "closure_mode": a.closure,
        "db_mb": round(bench_db.stat().st_size / 1e6, 1),
        "setup_s": setup,
        "queries": results,
    }
    out = a.db.with_name(f"bench_report_{a.closure}.json")
    out.write_text(json.dumps(report, indent=2))
    print(json.dumps({"setup_s": setup, "db_mb": report["db_mb"],
                      **{q: r.get("error") or (r["rows"], r["cold_s"], r["warm_median_s"])
                         for q, r in results.items()}},
                     indent=1))


if __name__ == "__main__":
    main()
