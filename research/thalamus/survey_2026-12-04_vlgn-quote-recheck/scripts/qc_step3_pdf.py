#!/usr/bin/env python
"""Step 3: find each quote in its report PDF's Evidence blocks (pdftotext -layout).

For every quote in ../inventory.json (run on all quotes, not only unsettled
ones: it is offline and cheap), report:
  - pdf_text_match: FULL (normalised quote is a substring of the PDF text),
    SENTENCES (every sentence found, not contiguous), SOME, NONE
  - occurrences: each place the quote's first findable sentence sits, with the
    Evidence-block heading above it (author_key + title line)
  - heading_matches_paper: the heading title matches the attributed paper's title
Writes ../step3_pdf.json.
"""
from __future__ import annotations

import bisect
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from qc_lib import norm, sentences  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent
LINES = [None]
HEAD = re.compile(r"^\s{0,4}\(([A-Z][^()]*?,\s*\d{4}[a-z]?)\)\s*$")


def load_pdf(name: str):
    lines = (RUN_DIR / "pdf_text" / f"{Path(name).stem}.txt").read_text().splitlines()
    heads = []  # (line_no, author_key, title)
    for i, line in enumerate(lines):
        m = HEAD.match(line)
        if m:
            nxt = [x.strip() for x in lines[i + 1:i + 4] if x.strip()]
            title = nxt[0] if nxt and not nxt[0].startswith(('"', "\u201c", ". ")) else ""
            heads.append((i, m.group(1), title))
    starts, parts, pos = [], [], 0
    for line in lines:
        n = norm(line)
        starts.append(pos)
        parts.append(n)
        pos += len(n) + 1
    text = " ".join(parts)
    # rejoin words hyphenated across lines ("dendro- dendritic")
    return lines, heads, text, starts


def where(starts, heads, idx):
    ln = bisect.bisect_right(starts, idx) - 1
    hs = [h for h in heads if h[0] <= ln]
    h = hs[-1] if hs else (None, None, None)
    raw = LINES[0][ln]
    # Evidence quotes are indented and sit after a heading with no prose line between
    in_evidence = raw.startswith("  ") and h[0] is not None
    return {"line": ln + 1, "heading": h[1], "heading_title": h[2], "in_evidence_block": in_evidence}


def main() -> None:
    inv = json.loads((RUN_DIR / "inventory.json").read_text())
    cache, out = {}, {}
    for q in inv:
        if not q["report_pdf"] or not q["to_check"]:
            continue
        if q["report_pdf"] not in cache:
            cache[q["report_pdf"]] = load_pdf(q["report_pdf"])
        lines, heads, text, starts = cache[q["report_pdf"]]
        LINES[0] = lines
        nq = norm(q["text"])
        sents = [norm(s) for s in sentences(q["text"])]
        found = [s in text for s in sents]
        if nq in text:
            match = "FULL"
        elif all(found):
            match = "SENTENCES"
        elif any(found):
            match = "SOME"
        else:
            match = "NONE"
        anchor = nq if match == "FULL" else next((s for s, f in zip(sents, found) if f), None)
        occ = []
        if anchor:
            i = text.find(anchor)
            while i != -1:
                occ.append(where(starts, heads, i))
                i = text.find(anchor, i + 1)
        pt = norm(q["title"] or "")
        for o in occ:
            ht = norm(o["heading_title"] or "")
            o["heading_matches_paper"] = (pt.startswith(ht[:40]) or ht.startswith(pt[:40])) if ht else None
        # same test on the PDF text with lines joined before normalising, so words
        # broken across a line end ("W-" / "like") rejoin
        joined = norm(" ".join(x.strip() for x in lines))
        jmiss = [x for x in sentences(q["text"]) if norm(x) not in joined]
        match_joined = "FULL" if nq in joined else ("SENTENCES" if not jmiss else
                                                    f"MISSING {len(jmiss)} sentence(s)")
        out[q["quote_key"]] = {
            "pdf_text_match_joined_lines": match_joined,
            "pdf": q["report_pdf"],
            "pdf_text_match": match,
            "sentences_found": f"{sum(found)}/{len(found)}",
            "occurrences": occ,
            "any_heading_mismatch": any(o["heading_matches_paper"] is False and o["in_evidence_block"] for o in occ),
        }
    (RUN_DIR / "step3_pdf.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    from collections import Counter
    print(Counter(v["pdf_text_match"] for v in out.values()))
    print("heading mismatches:", [k for k, v in out.items() if v["any_heading_mismatch"]])
    print("no occurrences:", [k for k, v in out.items() if not v["occurrences"]])


if __name__ == "__main__":
    main()
