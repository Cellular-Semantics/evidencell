"""Remove one quote from a reference store, if nothing cites it (#266).

`just remove-quote KEY [--region R] [--dry-run]`. Quote files are append-only
(the pre-edit hook refuses a write that drops a key), so retiring a quote
shown to be wrong (not in its paper, misattributed, superseded by a
corrected quote) is a deliberate step of its own.

Refuses while any file under `kb/` or `reports/` mentions the key: re-point
or drop those citations first. The check is a plain text search for the key,
so a mention anywhere (YAML `quote_key`, a report's `<!-- quote_key: -->`
annotation, a note) blocks removal. The paper record stays; git history keeps
the removed quote.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from evidencell.paths import repo_root
from evidencell.references import _QUOTES_DIR, _write_json

# Directories whose files may cite a quote key.
CITING_DIRS = ("kb", "reports")
# Derived binary stores under kb/ (taxonomy SQLite indexes): never cite quotes.
_SKIP_SUFFIXES = {".db", ".sqlite", ".h5", ".h5ad"}


def citing_files(root: Path, key: str) -> list[Path]:
    """Files under kb/ and reports/ whose text contains `key`."""
    needle = key.encode()
    out = []
    for d in CITING_DIRS:
        for f in sorted((root / d).rglob("*")):
            if f.is_file() and f.suffix not in _SKIP_SUFFIXES and needle in f.read_bytes():
                out.append(f)
    return out


def stores_holding(root: Path, key: str) -> list[str]:
    """Regions whose quote store holds `key`."""
    cid = key.split("_")[0]
    out = []
    for qfile in sorted((root / "references").glob(f"*/{_QUOTES_DIR}/{cid}.json")):
        if key in json.loads(qfile.read_text(encoding="utf-8")):
            out.append(qfile.parent.parent.name)
    return out


def remove_quote(root: Path, key: str, *, region: str | None = None,
                 dry_run: bool = False) -> dict:
    """Remove `key` from its region's store. Raises ValueError, naming the
    reason, when the key is cited, absent, or in several regions and no
    `region` is given."""
    cited = citing_files(root, key)
    if cited:
        raise ValueError(
            f"quote {key} is cited by {len(cited)} file(s); re-point or drop those "
            f"citations first:\n" + "\n".join(f"  {f.relative_to(root)}" for f in cited))
    regions = stores_holding(root, key)
    if region is not None:
        if region not in regions:
            raise ValueError(f"quote {key} is not in references/{region}")
        regions = [region]
    if not regions:
        raise ValueError(f"quote {key} is in no reference store")
    if len(regions) > 1:
        raise ValueError(f"quote {key} is in several regions ({', '.join(regions)}); "
                         f"give --region")
    path = root / "references" / regions[0] / _QUOTES_DIR / f"{key.split('_')[0]}.json"
    quotes = json.loads(path.read_text(encoding="utf-8"))
    removed = quotes.pop(key)
    if not dry_run:
        _write_json(path, quotes)
    return {"region": regions[0], "path": path, "quote": removed}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="remove-quote",
        description="Remove one quote from its reference store, if nothing cites it.")
    ap.add_argument("key")
    ap.add_argument("--region", help="the region's store, when the key is in several")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    root = repo_root()
    try:
        r = remove_quote(root, args.key, region=args.region, dry_run=args.dry_run)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    verb = "Would remove" if args.dry_run else "Removed"
    text = " ".join(str(r["quote"].get("text") or "").split())
    print(f"{verb} {args.key} from {r['path'].relative_to(root)}: "
          f"[{r['quote'].get('status')}] \"{text[:120]}\"")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
