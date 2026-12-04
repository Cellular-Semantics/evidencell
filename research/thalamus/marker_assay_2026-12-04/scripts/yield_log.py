"""Yield-log writer for marker-assay upgrade / unsupported-assertion runs.

One TSV per run, same columns in every job (#338 / #340):

    node claim_type claim prior_source route asta_calls epmc_requests
    access_state outcome new_ref marker_type notes

Vocabularies are enforced; `access_state` may combine values with '+'.
`add()` replaces an existing row with the same (node, claim_type, claim, prior_source),
so a script can be re-run. `summary()` tallies by route, claim_type,
outcome and access_state for the PR body.

CLI:
    python yield_log.py YIELD.tsv summary
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

COLUMNS = ["node", "claim_type", "claim", "prior_source", "route", "asta_calls", "epmc_requests",
           "access_state", "outcome", "new_ref", "marker_type", "notes"]
CLAIM_TYPES = {"marker", "negative_marker", "neuropeptide", "projection", "colocation", "synonym", "modifier"}
ROUTES = {"review_citation", "jats_methods", "asta_methods", "asta_open", "cite_traverse", "fulltext_pdf", "none"}
ACCESS = {"oa_jats", "body_indexed", "abstract_only", "not_indexed", "no_oa", "supp_only"}
OUTCOMES = {"supported_restored", "marker_type_set", "contradicted_removed", "not_found_removed",
            "not_found_kept_not_stated", "skipped"}
MARKER_TYPES = {"", "PROTEIN", "TRANSCRIPT", "TRANSGENE_REPORTER", "NOT_STATED"}


def _check(row: dict):
    missing = [c for c in COLUMNS if c not in row]
    if missing:
        raise ValueError(f"missing columns {missing}")
    if row["claim_type"] not in CLAIM_TYPES:
        raise ValueError(f"claim_type {row['claim_type']!r}")
    for r in str(row["route"]).split("+"):
        if r not in ROUTES:
            raise ValueError(f"route {r!r}")
    for a in str(row["access_state"]).split("+"):
        if a not in ACCESS:
            raise ValueError(f"access_state {a!r}")
    if row["outcome"] not in OUTCOMES:
        raise ValueError(f"outcome {row['outcome']!r}")
    for mt in str(row["marker_type"]).split("+"):
        if mt not in MARKER_TYPES:
            raise ValueError(f"marker_type {mt!r}")
    int(row["asta_calls"]); int(row["epmc_requests"])


def read(path: Path | str) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def write(path: Path | str, rows: list[dict]):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: str(r.get(c, "")).replace("\t", " ").replace("\n", " ") for c in COLUMNS})


def add(path: Path | str, **row):
    row = {c: row.get(c, "") for c in COLUMNS}
    _check(row)
    rows = [r for r in read(path)
            if (r["node"], r["claim_type"], r["claim"], r["prior_source"])
            != (row["node"], row["claim_type"], row["claim"], row["prior_source"])]
    rows.append(row)
    write(path, rows)


def summary(path: Path | str) -> str:
    rows = read(path)
    out = [f"rows: {len(rows)}; asta_calls: {sum(int(r['asta_calls']) for r in rows)}; "
           f"epmc_requests: {sum(int(r['epmc_requests']) for r in rows)}"]
    for col in ("route", "claim_type", "outcome", "access_state", "marker_type"):
        out.append(f"\n{col}:")
        for k, n in Counter(r[col] or "-" for r in rows).most_common():
            out.append(f"  {k}\t{n}")
    out.append("\nupgraded (marker_type_set / supported_restored) by route:")
    for k, n in Counter(r["route"] for r in rows
                        if r["outcome"] in ("marker_type_set", "supported_restored")).most_common():
        out.append(f"  {k}\t{n}")
    out.append("\nupgraded by claim_type:")
    tot = Counter(r["claim_type"] for r in rows)
    up = Counter(r["claim_type"] for r in rows if r["outcome"] in ("marker_type_set", "supported_restored"))
    for k in tot:
        out.append(f"  {k}\t{up.get(k, 0)}/{tot[k]}")
    return "\n".join(out)


if __name__ == "__main__":
    print(summary(sys.argv[1]))
