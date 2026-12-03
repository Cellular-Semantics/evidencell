"""Rewrite quote files into the #290 vocabulary (schema/references.yaml v0.3.0).

Applies `quote_vocab.normalise_quote` to every quote under
`references/**/quotes/` and writes back only the files that change. Idempotent:
a second run changes nothing. The read path applies the same mapping, so this
exists to make the committed files say what readers already see.

Prints a transition table (old source_method, old status) -> (new
source_method, new status, verified_against) so the result can be checked
against the counts in issue #290.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from evidencell.paths import repo_root
from evidencell.quote_vocab import normalise_quote


def migrate(root: Path, *, dry_run: bool = False) -> tuple[Counter, int]:
    """Migrate every quote file under `root/references`.

    Returns (transitions, files_changed). A transition is keyed on the old
    (source_method, status) and the new (source_method, status,
    verified_against), all as stored strings.
    """
    transitions: Counter = Counter()
    changed_files = 0
    for qfile in sorted((root / "references").rglob("quotes/*.json")):
        quotes = json.loads(qfile.read_text(encoding="utf-8"))
        if not isinstance(quotes, dict):
            continue
        out = {}
        for key, q in quotes.items():
            if not isinstance(q, dict):
                out[key] = q
                continue
            new = normalise_quote(q)
            transitions[(
                (q.get("source_method"), q.get("status")),
                (new["source_method"], new["status"], new.get("verified_against")),
            )] += 1
            out[key] = new
        if out != quotes:
            changed_files += 1
            if not dry_run:
                qfile.write_text(
                    json.dumps(out, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
    return transitions, changed_files


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="migrate-quote-vocab",
        description="Rewrite quote files into the #290 source_method/status vocabulary.",
    )
    ap.add_argument("--dry-run", action="store_true", help="report only; write nothing")
    args = ap.parse_args(argv)

    transitions, changed = migrate(repo_root(), dry_run=args.dry_run)
    by_target: Counter = Counter()
    for ((old_m, old_s), new), n in sorted(
        transitions.items(), key=lambda kv: (-kv[1], str(kv[0]))
    ):
        by_target[new] += n
        if (old_m, old_s) != new[:2]:
            print(f"{n:5}  {old_m!s:.40} / {old_s}  ->  {new[0]} / {new[1]}"
                  + (f" against {new[2]}" if new[2] else ""))
    print()
    for (m, s, v), n in sorted(by_target.items(), key=lambda kv: -kv[1]):
        print(f"{n:5}  {m} / {s}" + (f" against {v}" if v else ""))
    total = sum(transitions.values())
    verb = "would change" if args.dry_run else "changed"
    print(f"\n{total} quotes; {verb} {changed} file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
