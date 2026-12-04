#!/usr/bin/env python
"""Grade quotes against Europe PMC text (JATS body paragraphs + abstract, or the
abstract alone), per sentence as in step 1 (qc_lib.grade).

For the quotes whose attributed paper has no text in the Asta snippet index,
and as a second text for step-1 NOT_FOUND quotes on open-access papers.
Writes ../epmc_results.json. Usage: qc_epmc_grade.py KEY [KEY ...]
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from qc_lib import grade  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent
OUT = RUN_DIR / "epmc_results.json"


def texts(cid: str) -> tuple[list[str], str | None]:
    """Paragraph texts and the source label (EUROPEPMC_FULLTEXT / ABSTRACT_ONLY)."""
    paras, src = [], None
    jx = RUN_DIR / "raw" / f"epmc_{cid}_jats.xml"
    if jx.exists() and jx.stat().st_size > 1000:
        root = ET.fromstring(jx.read_bytes())
        for p in root.iter("p"):
            t = re.sub(r"\s+", " ", "".join(p.itertext())).strip()
            if t:
                paras.append(t)
        if any(True for _ in root.iter("body")):
            src = "EUROPEPMC_FULLTEXT"
    core = RUN_DIR / "raw" / f"epmc_{cid}_core.json"
    if core.exists():
        res = (json.loads(core.read_text()).get("resultList") or {}).get("result") or []
        ab = res[0].get("abstractText") if res else None
        if ab:
            paras.append(re.sub(r"<[^>]+>", " ", ab))
            src = src or "ABSTRACT_ONLY"
    # adjacent-paragraph joins, for quotes spanning a paragraph break
    paras += [a + " " + b for a, b in zip(paras, paras[1:])]
    return paras, src


def main(keys: list[str]) -> None:
    inv = {q["quote_key"]: q for q in json.loads((RUN_DIR / "inventory.json").read_text())}
    res = json.loads(OUT.read_text()) if OUT.exists() else {}
    for k in keys:
        q = inv[k]
        paras, src = texts(q["corpus_id"])
        g = grade(q["text"], paras) if paras else {"verdict": "NO_TEXT", "sentences": [], "min_score": 0}
        used = sorted({s["snippet"] for s in g["sentences"] if s.get("snippet") is not None})
        res[k] = {"text_source": src, "n_paragraphs": len(paras), "verdict": g["verdict"],
                  "min_sentence_score": g["min_score"], "sentences": g["sentences"],
                  "matched_paragraphs": [paras[i] for i in used] if g["verdict"] in ("CLOSE", "PARTIAL") else []}
        print(k, src, len(paras), g["verdict"], g["min_score"])
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
