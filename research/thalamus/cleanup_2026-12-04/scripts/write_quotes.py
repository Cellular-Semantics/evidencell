#!/usr/bin/env python
"""Write the new quotes of the thalamus cleanup (2026-12-04) to references/thalamus.

Each quote in ../quotes_in.json is asserted verbatim (exact substring) in the
paragraph text of the full text it was read from (a cached Europe PMC JATS file,
tags stripped, entities unescaped), then written through write_quote_to_refs and
marked VERIFIED against EUROPEPMC_FULLTEXT.

quotes_in.json: {label: {corpus_id, section, jats (path relative to repo root), text}}
Writes ../quotes_written.json {label: {key, corpus_id, section, text}}.
Usage: write_quotes.py [--dry-run]
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

from evidencell.references import compute_quote_key, write_quote_to_refs

RUN_DIR = Path(__file__).resolve().parent.parent
REFS = Path("references/thalamus")
ADDED_BY = "thalamus_cleanup_20261204"
SM = "EUROPEPMC_FULLTEXT"


def paras(jats: Path) -> list[str]:
    x = jats.read_text()
    out = []
    for m in re.finditer(r"<p[ >].*?</p>", x, re.S):
        t = html.unescape(re.sub(r"<[^>]+>", "", m.group(0)))
        out.append(re.sub(r"\s+", " ", t))
    return out


def main(dry: bool) -> None:
    spec = json.loads((RUN_DIR / "quotes_in.json").read_text())
    out_path = RUN_DIR / "quotes_written.json"
    out = json.loads(out_path.read_text()) if out_path.exists() else {}
    for lab, q in spec.items():
        pool = paras(Path(q["jats"]))
        text = q["text"]
        assert any(text in t for t in pool), f"{lab}: not verbatim in {q['jats']}"
        key = compute_quote_key(q["corpus_id"], text)
        out[lab] = {"key": key, "corpus_id": q["corpus_id"], "section": q["section"], "text": text}
        print(lab, key)
        if dry:
            continue
        nk = write_quote_to_refs(REFS, q["corpus_id"], text, q["section"], SM, ADDED_BY, q.get("paper_meta"))
        assert nk == key
        path = REFS / "quotes" / f"{q['corpus_id']}.json"
        d = json.loads(path.read_text())
        d[key].update(status="VERIFIED", verified_against=SM)
        path.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    if not dry:
        out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main("--dry-run" in sys.argv)
