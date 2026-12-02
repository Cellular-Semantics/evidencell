"""Check candidate Kapustina et al. 2024 quotes are verbatim in the version of record.

The VOR PDF (Cell Rep 43:113842, CC BY-NC-ND 4.0) is kept locally under the
gitignored inputs/papers/open_access/kapustina2024_celrep/. Text is extracted
with `pdftotext` (poppler) and whitespace-normalised; a quote passes only if it
is an exact substring of that text. Quotes that cross a PDF line-break hyphen or
a mis-decoded glyph (e.g. the >= sign) are not used.

Usage (from the clone root):
  python3 -I <this script> PDF candidate_quotes.json verification.tsv
"""

from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path


def pdf_text(pdf: Path) -> str:
    raw = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    return re.sub(r"\s+", " ", raw)


def main(pdf: Path, candidates: Path, out: Path) -> None:
    text = pdf_text(pdf)
    quotes = json.loads(candidates.read_text())
    n_ok = 0
    with out.open("w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["id", "section", "verbatim", "quote"])
        for q in quotes:
            ok = q["text"] in text
            n_ok += ok
            w.writerow([q["id"], q["section"], ok, q["text"]])
            print(f"{'OK  ' if ok else 'FAIL'} {q['id']}")
    print(f"{n_ok}/{len(quotes)} verbatim")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
