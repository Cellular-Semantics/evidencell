"""Parse an ASTA report's Evidence blocks from `pdftotext -layout` output.

An Evidence block is a heading line "(Author et al., Year)", a title line (may
wrap), then quoted passages "..." until the next heading. Returns a list of
{author_key, title, passages:[text], line} in document order; the same paper
may head several blocks (one per report section).

locate(quote, blocks): every block passage that contains the quote (normalised,
citations stripped), with the block's heading; falls back to best per-sentence
coverage when there is no exact hit.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from qc_lib import coverage, norm, sentences, tokens  # noqa: E402

HEAD = re.compile(r"^\s*\(([^()]+?,\s*\d{4}[a-z]?)\)\s*$")


def parse(path):
    lines = Path(path).read_text().splitlines()
    blocks, cur, buf, inq = [], None, [], False
    for i, ln in enumerate(lines):
        m = HEAD.match(ln)
        if m and not inq:
            if cur:
                blocks.append(cur)
            cur = {"author_key": m.group(1).strip(), "title": "", "passages": [], "line": i + 1}
            continue
        if cur is None:
            continue
        s = ln.strip()
        if not s:
            continue
        if not inq and not cur["passages"] and not s.startswith(("\"", "“")) and not buf:
            cur["title"] = (cur["title"] + " " + s).strip()
            continue
        if not inq and s.startswith(("\"", "“")):
            inq, buf = True, [s[1:]]
        elif inq:
            buf.append(s)
        else:
            # prose after the evidence block ends the block
            blocks.append(cur)
            cur = None
            continue
        if inq and buf[-1].rstrip().endswith(("\"", "”")):
            txt = " ".join(buf).rstrip()[:-1]
            cur["passages"].append(txt)  # hyphenation is handled by qc_lib.tokens
            inq, buf = False, []
    if cur:
        blocks.append(cur)
    return blocks


def locate(quote, blocks):
    nq = norm(quote)
    hits = [{"author_key": b["author_key"], "title": b["title"], "line": b["line"], "exact": True, "coverage": 1.0}
            for b in blocks for p in b["passages"] if nq and nq in norm(p)]
    if hits:
        return hits
    best = None
    for b in blocks:
        for p in b["passages"]:
            pt = tokens(p)
            c = sum(coverage(tokens(s), pt) * len(tokens(s)) for s in sentences(quote)) / max(1, len(tokens(quote)))
            if best is None or c > best["coverage"]:
                best = {"author_key": b["author_key"], "title": b["title"], "line": b["line"], "exact": False,
                        "coverage": round(c, 3), "passage": p}
    return [best] if best else []


if __name__ == "__main__":
    bl = parse(sys.argv[1])
    print(len(bl), "blocks;", sum(len(b["passages"]) for b in bl), "passages")
    for b in bl[:400]:
        print(b["line"], b["author_key"], "|", b["title"][:70], "|", len(b["passages"]))
