#!/usr/bin/env python
"""Anachronistic-citation check over every stored literature quote.

A quote attributed to a paper published in year Y cannot cite work published
after Y. If its text contains an in-text author-year citation with year > Y, the
quote is attributed to the wrong paper (it is text from a later paper that
cites, or sits beside, the attributed one).

Deterministic and offline: reads references/*/quotes/*.json and
references/*/papers/*.json; scans kb/**/*.yaml for the quote keys each KB
file cites. Writes anachronistic_quotes.tsv next to this script and prints
summary counts.

Severity:
  CERTAIN   cited year >= paper year + 2
  PROBABLE  cited year == paper year + 1 (could be an "in press" citation or an
            online-first/print-year mismatch; check by hand)

Usage (from the worktree root):
  python research/thalamus/quote_provenance_20261203/clasca/anachronism_check.py [--root .]
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import re
from pathlib import Path

import yaml

# Surname: capitalised token, allowing hyphens, apostrophes, accents, particles
# like "van Groen" / "de la Torre" handled loosely by allowing lower-case
# particle words in front.
_SURNAME = r"(?:(?:van|von|de|del|der|da|di|la|le|du)\s+)*[A-Z][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+"
_AUTHORS = (
    rf"{_SURNAME}"
    rf"(?:\s+(?:et\s+al\.?|(?:and|&)\s+{_SURNAME}))?"
)
_YEAR = r"(?:18|19|20)\d{2}[a-z]?"
# "Jones and Hendry, 1989" / "Jones, 1998, 2001" / "Phillips et al. (2019)" /
# "Rubio-Garrido et al., 2009a" / "Jones 2007"
CITATION_RE = re.compile(
    rf"(?P<authors>{_AUTHORS})\s*,?\s*\(?\s*(?P<years>{_YEAR}(?:\s*[,;]\s*{_YEAR})*)\)?"
)
YEAR_RE = re.compile(r"(18|19|20)\d{2}")

# Capitalised words that precede a year but are not authors.
NOT_AUTHORS = {
    "Figure", "Fig", "Figs", "Table", "Tables", "Supplementary", "Movie", "Video",
    "In", "Since", "By", "From", "Until", "Before", "After", "During", "Between",
    "January", "February", "March", "April", "May", "June", "July", "August",
    "September", "October", "November", "December", "Spring", "Summer", "Autumn",
    "Winter", "Version", "Release", "Atlas", "Ensembl", "GRCm", "GRCh", "Windows",
    "The", "This", "Our", "Its", "As", "At", "On", "Of", "To", "And", "Or",
}


def extract_citations(text: str) -> list[tuple[str, int]]:
    """Return (author string, year) for each in-text author-year citation."""
    out = []
    for m in CITATION_RE.finditer(text):
        authors = m.group("authors").strip()
        first = re.sub(r"^(?:(?:van|von|de|del|der|da|di|la|le|du)\s+)*", "", authors).split()[0]
        first = first.strip("'’-")
        if first in NOT_AUTHORS or len(first) < 2:
            continue
        for y in YEAR_RE.finditer(m.group("years")):
            out.append((authors, int(y.group(0))))
    return out


def kb_usage(root: Path) -> dict[str, list[str]]:
    """quote_key -> ['kb file :: yaml path', ...] for every quote_key in kb/**/*.yaml."""
    uses: dict[str, list[str]] = collections.defaultdict(list)

    def walk(o, path, f):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "quote_key" and isinstance(v, str):
                    uses[v].append(f"{f}::{'/'.join(map(str, path))}")
                else:
                    walk(v, path + [k], f)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, path + [i], f)

    for f in sorted((root / "kb").rglob("*.yaml")):
        if any(p in f.parts for p in ("taxonomy", "de_runs", "annotation_transfer_runs", "correlation_runs")):
            continue
        try:
            d = yaml.safe_load(f.read_text())
        except Exception:
            continue
        walk(d, [], str(f.relative_to(root)))
    return uses


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", help="worktree root")
    ap.add_argument("--out", default=str(Path(__file__).with_name("anachronistic_quotes.tsv")))
    args = ap.parse_args()
    root = Path(args.root).resolve()

    papers = {}
    for f in root.glob("references/*/papers/*.json"):
        p = json.loads(f.read_text())
        papers[(f.parent.parent.name, f.stem)] = p

    uses = kb_usage(root)

    rows = []
    totals = collections.Counter()
    by_region = collections.Counter()
    by_method = collections.Counter()
    by_run = collections.Counter()
    n_quotes = 0
    n_no_year = 0
    for qf in sorted(root.glob("references/*/quotes/*.json")):
        region, cid = qf.parent.parent.name, qf.stem
        paper = papers.get((region, cid))
        quotes = json.loads(qf.read_text())
        for key, q in quotes.items():
            n_quotes += 1
            method = (q.get("source_method") or "").upper()
            run = q.get("added_by") or ""
            totals[(region, "all")] += 1
            totals[("method", method)] += 1
            totals[("run", run)] += 1
            if not paper or not paper.get("year"):
                n_no_year += 1
                continue
            pyear = int(paper["year"])
            cites = extract_citations(q.get("text", ""))
            late = [(a, y) for a, y in cites if y > pyear]
            if not late:
                continue
            delta = max(y for _, y in late) - pyear
            severity = "CERTAIN" if delta >= 2 else "PROBABLE"
            by_region[(region, severity)] += 1
            by_method[(method, severity)] += 1
            by_run[(run, severity)] += 1
            rows.append({
                "region": region,
                "quote_key": key,
                "corpus_id": cid,
                "attributed_to": "; ".join(paper.get("author_keys", [])),
                "paper_year": pyear,
                "max_cited_year": pyear + delta,
                "delta_years": delta,
                "severity": severity,
                "late_citations": "; ".join(sorted({f"{a}, {y}" for a, y in late})),
                "source_method": method,
                "added_by": run,
                "status": q.get("status", ""),
                "n_kb_uses": len(uses.get(key, [])),
                "kb_uses": " | ".join(uses.get(key, [])),
                "text": " ".join(q.get("text", "").split()),
            })

    # ---- Secondary flags (same pass, same data; written to other_attribution_flags.tsv)
    # SELF_CITATION: the quote cites its own attributed paper (first-author surname
    #   + year). A paper does not cite itself by author-year, so the text comes
    #   from a paper that cites the attributed one.
    # MULTI_ATTRIBUTION: identical text stored under >1 corpus ID whose titles
    #   differ (S2 duplicate records of one paper, same title, are ignored).
    import difflib
    import unicodedata

    def fold(s: str) -> str:
        return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()

    anach_keys = {r["quote_key"] for r in rows}
    flags = []
    by_text = collections.defaultdict(list)
    for qf in sorted(root.glob("references/*/quotes/*.json")):
        region, cid = qf.parent.parent.name, qf.stem
        paper = papers.get((region, cid)) or {}
        for key, q in json.loads(qf.read_text()).items():
            text = q.get("text", "")
            by_text[re.sub(r"\W+", " ", fold(text)).strip()].append((region, cid, key, q))
            pyear = paper.get("year")
            first = fold((paper.get("author_keys") or [""])[0].split(" ")[0].rstrip(","))
            if not first or not pyear:
                continue
            for a, y in extract_citations(text):
                if y == int(pyear) and fold(a).split()[0] == first:
                    flags.append(("SELF_CITATION", region, key, cid, f"{a}, {y}", q))
                    break
    for items in by_text.values():
        cids = {(r, c) for r, c, _, _ in items}
        if len(cids) < 2:
            continue
        titles = [fold(papers.get(rc, {}).get("title", "")) for rc in cids]
        if all(difflib.SequenceMatcher(None, titles[0], t).ratio() > 0.9 for t in titles):
            continue
        attributed = "; ".join(sorted("; ".join(papers.get((r, c), {}).get("author_keys", [c])) for r, c in cids))
        for region, cid, key, q in items:
            flags.append(("MULTI_ATTRIBUTION", region, key, cid, attributed, q))

    flag_out = Path(args.out).with_name("other_attribution_flags.tsv")
    with open(flag_out, "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["flag", "region", "quote_key", "corpus_id", "evidence", "also_anachronistic",
                    "source_method", "added_by", "n_kb_uses", "kb_uses", "text"])
        for flag, region, key, cid, ev, q in sorted(flags, key=lambda f: (f[0], f[1], f[2])):
            w.writerow([flag, region, key, cid, ev, key in anach_keys,
                        (q.get("source_method") or "").upper(), q.get("added_by", ""),
                        len(uses.get(key, [])), " | ".join(uses.get(key, [])),
                        " ".join(q.get("text", "").split())])
    flag_counts = collections.Counter((f[0], f[5].get("added_by", "")) for f in flags)
    union = anach_keys | {f[2] for f in flags}

    rows.sort(key=lambda r: (r["severity"] != "CERTAIN", r["region"], r["added_by"], r["quote_key"]))
    with open(args.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["quote_key"], delimiter="\t")
        w.writeheader()
        w.writerows(rows)

    def table(title, counter, denom_kind):
        print(f"\n## {title}")
        print(f"{'group':55s} {'CERTAIN':>8s} {'PROBABLE':>9s} {'of quotes':>10s}")
        groups = sorted({g for g, _ in counter})
        for g in groups:
            denom = totals[(g, "all")] if denom_kind == "region" else totals[(denom_kind, g)]
            print(f"{(g or '(none)'):55s} {counter[(g, 'CERTAIN')]:8d} {counter[(g, 'PROBABLE')]:9d} {denom:10d}")

    n_cert = sum(1 for r in rows if r["severity"] == "CERTAIN")
    n_prob = len(rows) - n_cert
    n_kb = sum(1 for r in rows if r["n_kb_uses"])
    print(f"quotes scanned: {n_quotes}; without a paper year: {n_no_year}")
    print(f"anachronistic: {len(rows)} (CERTAIN {n_cert}, PROBABLE {n_prob}); cited from KB YAML: {n_kb}")
    table("By region", by_region, "region")
    table("By source_method (upper-cased)", by_method, "method")
    table("By added_by run", by_run, "run")
    print("\n## Secondary flags (other_attribution_flags.tsv)")
    for (flag, run), n in sorted(flag_counts.items()):
        print(f"{flag:20s} {run:55s} {n:4d}")
    n_union_kb = sum(1 for k in union if uses.get(k))
    print(f"quotes with any flag (anachronism | self-citation | multi-attribution): {len(union)}; cited from KB: {n_union_kb}")
    print(f"\nwrote {args.out}\nwrote {flag_out}")


if __name__ == "__main__":
    main()
