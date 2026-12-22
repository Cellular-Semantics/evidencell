"""Link DEEPSEARCH_REPORT quotes to the report they came from (#266).

`just link-source-documents [--region R] [--dry-run]`. A quote's report is
found through its run: `quote.added_by` names a directory under research/
whose `run_config.json` gives `pdf_file`. Until #266 the store writer had no
`source_document` parameter, so every ingest since the store split left the
link blank, and `verify-quotes` cannot re-read a report it cannot find.

Additive only, and safe to re-run:
- sets `source_document` on a quote that has none; an existing one is never
  changed;
- creates `references/{region}/sources/{id}.json` for a report not yet
  recorded, and adds runs to one that is, leaving its other fields (e.g.
  `recovery_notes`) as they are.

Runs it cannot resolve (no run directory, or no `pdf_file`) are reported,
not guessed. So are run configs that cannot be read, and run names that two
run directories share with different reports: their quotes are left
unlinked, and the command exits non-zero.

`migrate_refs.build_source_documents` is this function; there is one copy of
the run-to-report resolution.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from evidencell._refs_models import SourceMethod
from evidencell.paths import repo_root
from evidencell.quote_vocab import normalise_source_method
from evidencell.references import _write_json, source_document_id


def _run_pdfs(root: Path) -> tuple[dict[str, str], list[str], dict[str, list[str]]]:
    """run id -> pdf path, from every run_config.json naming one.

    Also returns the run configs that could not be read, and the run ids
    whose directories name different reports (left out: which report such a
    run's quotes came from cannot be told).
    """
    found: dict[str, set[str]] = {}
    unreadable: list[str] = []
    for rc in sorted((root / "research").rglob("run_config.json")):
        try:
            cfg = json.loads(rc.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            unreadable.append(f"{rc.relative_to(root)}: {exc}")
            continue
        if isinstance(cfg, dict) and cfg.get("pdf_file"):
            found.setdefault(rc.parent.name, set()).add(cfg["pdf_file"])
    runs = {r: next(iter(p)) for r, p in found.items() if len(p) == 1}
    ambiguous = {r: sorted(p) for r, p in found.items() if len(p) > 1}
    return runs, unreadable, ambiguous


def link(root: Path, *, region: str | None = None, dry_run: bool = False) -> dict:
    runs, unreadable, ambiguous = _run_pdfs(root)
    linked: Counter = Counter()
    unresolved: Counter = Counter()
    docs: dict[tuple[str, str], dict] = {}
    for qfile in sorted((root / "references").glob("*/quotes/*.json")):
        reg = qfile.parent.parent.name
        if region and reg != region:
            continue
        quotes = json.loads(qfile.read_text(encoding="utf-8"))
        changed = False
        for q in quotes.values():
            if (normalise_source_method(q.get("source_method"))
                    is not SourceMethod.DEEPSEARCH_REPORT):
                continue
            run = q.get("added_by") or ""
            pdf = runs.get(run)
            if not pdf:
                if not q.get("source_document"):
                    unresolved[run] += 1
                continue
            sid = source_document_id(pdf)
            doc = docs.setdefault((reg, sid), {"path": pdf, "runs": set()})
            doc["runs"].add(run)
            if not q.get("source_document"):
                q["source_document"] = sid
                linked[sid] += 1
                changed = True
        if changed and not dry_run:
            _write_json(qfile, quotes)

    created = 0
    for (reg, sid), doc in sorted(docs.items()):
        path = root / "references" / reg / "sources" / f"{sid}.json"
        if path.exists():
            rec = json.loads(path.read_text(encoding="utf-8"))
            runs_now = sorted(set(rec.get("runs") or []) | doc["runs"])
            if runs_now == rec.get("runs"):
                continue
            rec["runs"] = runs_now
        else:
            created += 1
            rec = {"source_id": sid, "path": doc["path"],
                   "available": (root / doc["path"]).exists(),
                   "region": reg, "runs": sorted(doc["runs"])}
        if not dry_run:
            _write_json(path, rec)
    return {"linked": linked, "unresolved": unresolved, "created": created,
            "unreadable": unreadable, "ambiguous": ambiguous}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="link-source-documents",
        description="Link DEEPSEARCH_REPORT quotes to their report via their run.")
    ap.add_argument("--region")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    r = link(repo_root(), region=args.region, dry_run=args.dry_run)
    verb = "would link" if args.dry_run else "linked"
    print(f"{sum(r['linked'].values())} quote(s) {verb}; "
          f"{r['created']} new source record(s).")
    for sid, n in r["linked"].most_common():
        print(f"  {n:5}  {sid}")
    if r["unresolved"]:
        print(f"\n{sum(r['unresolved'].values())} quote(s) left unlinked: their run "
              f"names no report.")
        for run, n in r["unresolved"].most_common():
            print(f"  {n:5}  {run or '(no added_by)'}")
    rc = 0
    if r["unreadable"]:
        rc = 1
        print(f"\nERROR: {len(r['unreadable'])} run_config.json file(s) unreadable; "
              f"their runs' quotes were not linked:")
        for line in r["unreadable"]:
            print(f"  {line}")
    if r["ambiguous"]:
        rc = 1
        print(f"\nERROR: {len(r['ambiguous'])} run name(s) name different reports in "
              f"different directories; their quotes were not linked:")
        for run, pdfs in sorted(r["ambiguous"].items()):
            print(f"  {run}: {', '.join(pdfs)}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
