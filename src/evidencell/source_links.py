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
not guessed.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from evidencell._refs_models import SourceMethod
from evidencell.paths import repo_root
from evidencell.references import _write_json, source_document_id


def _run_pdfs(root: Path) -> dict[str, str]:
    """run id -> pdf path, from every run_config.json naming one."""
    out: dict[str, str] = {}
    for rc in sorted((root / "research").rglob("run_config.json")):
        try:
            cfg = json.loads(rc.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        if isinstance(cfg, dict) and cfg.get("pdf_file"):
            out.setdefault(rc.parent.name, cfg["pdf_file"])
    return out


def link(root: Path, *, region: str | None = None, dry_run: bool = False) -> dict:
    runs = _run_pdfs(root)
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
            if q.get("source_method") != SourceMethod.DEEPSEARCH_REPORT.value:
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
    return {"linked": linked, "unresolved": unresolved, "created": created}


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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
