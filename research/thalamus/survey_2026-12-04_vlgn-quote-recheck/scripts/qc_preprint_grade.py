#!/usr/bin/env python
"""Grade the Brock et al. quotes against the bioRxiv preprint's JATS
(10.1101/2022.02.24.481804 v1, raw/biorxiv_brock_v1.xml), per sentence as in
step 1. S2 record 247159795 merges the preprint (its publicationDate is the
preprint's, 2022-02-25) with the J Neurosci version, whose text is what the
Asta snippet index and Europe PMC (PMC9761691) hold.
Writes ../preprint_results.json.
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


def paras() -> list[str]:
    root = ET.fromstring((RUN_DIR / "raw" / "biorxiv_brock_v1.xml").read_bytes())
    out = []
    for el in root.iter():
        if el.tag.split("}")[-1] in ("p", "title"):
            t = re.sub(r"\s+", " ", "".join(el.itertext())).strip()
            if t:
                out.append(t)
    return out + [a + " " + b for a, b in zip(out, out[1:])]


def main() -> None:
    ps = paras()
    inv = [q for q in json.loads((RUN_DIR / "inventory.json").read_text())
           if q["corpus_id"] == "247159795" and q["to_check"]]
    res = {}
    for q in inv:
        g = grade(q["text"], ps)
        used = sorted({s["snippet"] for s in g["sentences"] if s["snippet"] is not None})
        res[q["quote_key"]] = {"verdict": g["verdict"], "min_sentence_score": g["min_score"],
                               "sentences": g["sentences"],
                               "matched_paragraphs": [ps[i] for i in used]}
        print(q["quote_key"], g["verdict"], g["min_score"], [s["level"] for s in g["sentences"]])
    (RUN_DIR / "preprint_results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
