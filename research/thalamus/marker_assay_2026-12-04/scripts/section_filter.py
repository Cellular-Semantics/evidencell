"""Asta snippet section filter.

`snippet_search` cannot be restricted to a section, but each result carries
`snippetKind` (title / abstract / body) and `section` (the heading text).
`annotate()` adds three keys to a snippet dict:

    _kind           snippetKind (title / abstract / body)
    _section        section heading ('' when absent)
    _methods_like   True when the heading looks like a Methods section
    _ref_corpus_ids refMentions[].matchedPaperCorpusId (for citation hops)

`is_methods_section()` is the one test; extend METHODS_RE, not callers.

CLI (filter a saved raw response):
    python section_filter.py RAW_RESPONSE.json [--all]
"""
from __future__ import annotations

import json
import re
import sys

# Headings that hold assay / reagent detail. Matched case-insensitively
# anywhere in the heading ("2.3 Immunohistochemistry", "STAR★METHODS",
# "Materials and methods", "Key resources table", "In situ hybridization").
METHODS_RE = re.compile(
    r"method|material|\banimals\b|animal (?:care|procedure|husbandry|subject|preparation|housing|use)|\bsubjects\b|histolog|immuno|in[\s-]?situ|hybridi[sz]|"
    r"key[\s-]?resource|reagent|antibod|probe|rnascope|tissue (?:prep|process)|"
    r"perfusion|sectioning|staining|transgenic|mouse (?:lines|strains)|^\s*mice\s*$|"
    r"experimental (?:procedure|design|model)|stereotax|viral|virus|injection|"
    r"single[\s-]?(?:cell|nucle)|library prep|sequencing|imaging|microscop|"
    r"quantification|statistic",
    re.I)

# Headings that look methods-like by the regex but are not.
NOT_METHODS_RE = re.compile(r"^\s*(?:results?|discussion|introduction|abstract)\s*$", re.I)


def is_methods_section(section: str | None, kind: str | None = "body") -> bool:
    if (kind or "body") != "body" or not section:
        return False
    if NOT_METHODS_RE.match(section):
        return False
    return bool(METHODS_RE.search(section))


def annotate(s: dict) -> dict:
    snip = s.get("snippet") if isinstance(s.get("snippet"), dict) else {}
    kind = s.get("snippetKind") or snip.get("snippetKind") or ""
    section = s.get("section") or snip.get("section") or ""
    refs = []
    ann = snip.get("annotations") or s.get("annotations") or {}
    for m in (ann.get("refMentions") or []):
        cid = m.get("matchedPaperCorpusId")
        if cid:
            refs.append(str(cid))
    out = dict(s)
    out["_kind"] = kind
    out["_section"] = section
    out["_methods_like"] = is_methods_section(section, kind)
    out["_ref_corpus_ids"] = sorted(set(refs))
    return out


def main(argv=None):
    argv = argv or sys.argv[1:]
    path = argv[0]
    show_all = "--all" in argv
    sys.path.insert(0, __file__.rsplit("/", 1)[0])
    from asta_client import parse
    res = parse(json.loads(open(path).read()))
    data = res.get("data", res) if isinstance(res, dict) else res
    for s in data or []:
        a = annotate(s)
        if a["_methods_like"] or show_all:
            p = a.get("paper") or {}
            print(f"[{'M' if a['_methods_like'] else ' '}] {p.get('corpusId')} {a['_kind']} {a['_section']!r}")


if __name__ == "__main__":
    main()
