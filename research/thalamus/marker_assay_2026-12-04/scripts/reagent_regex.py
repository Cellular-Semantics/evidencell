"""Reagent-wording regexes for marker-assay upgrades.

A marker source states its assay when the gene (or its protein / alias) is
named next to reagent wording: an antibody, an ISH probe, a Cre line, a
reporter. This module builds, per gene:

  name_re      any spelling of the gene: symbol (any case), protein names,
               aliases from the gene file. Short all-caps aliases (PV, CB, ENK)
               are matched case-sensitively and as whole words only.
  assay hits   name_re within WINDOW characters of a reagent cue, each cue
               labelled with the marker_type it implies:
                 PROTEIN            antibody, anti-X, immunohisto/-fluor/-reactiv,
                                    IHC, -ir, Western
                 TRANSCRIPT         in situ, ISH, FISH, RNAscope, riboprobe,
                                    probe, mRNA, cRNA, HCR, sc/snRNA-seq
                 TRANSGENE_REPORTER -Cre, Cre line, IRES-Cre, -GFP, -tdTomato,
                                    reporter, knock-in, BAC transgenic, Ai14/Ai9

The regex only *proposes* a marker_type; the curator (or agent) reads the
passage and records the type from its wording.

The gene file (YAML) maps symbol -> list of aliases, e.g.

    Pvalb: [parvalbumin, PV, PVALB]
    Penk:  [enkephalin, ENK, met-enkephalin, "Met-ENK", preproenkephalin, PENK]

Asta queries: `asta_queries(gene, aliases, place)` returns the two reagent-
wording queries the method allows (Cre/reporter; antibody/ISH).

CLI:
    python reagent_regex.py GENES.yaml Pvalb "text to scan"
    python reagent_regex.py GENES.yaml Pvalb --queries "thalamic reticular nucleus"
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

WINDOW = 120  # characters either side of the gene name

CUES: dict[str, list[str]] = {
    "PROTEIN": [
        r"antibod(?:y|ies)", r"\banti-", r"antiserum|antisera", r"immuno(?:histo|cyto)?chem\w*",
        r"immunofluoresc\w*", r"immunoreactiv\w*", r"immunolabel\w*", r"immunostain\w*",
        r"\bIHC\b", r"\bIF\b", r"-ir\b", r"\bwestern blot", r"\bRRID:AB_",
    ],
    "TRANSCRIPT": [
        r"in[\s-]situ", r"\bISH\b", r"\bFISH\b", r"smFISH", r"RNAscope", r"riboprobe",
        r"\bprobes?\b", r"\bmRNA\b", r"\bcRNA\b", r"\bHCR\b", r"hybridi[sz]\w*",
        r"(?:sc|sn|single[\s-](?:cell|nucleus))[\s-]?RNA[\s-]?seq\w*", r"transcript\w*",
        r"MERFISH", r"Allen (?:Mouse )?Brain Atlas",
    ],
    "TRANSGENE_REPORTER": [
        r"-?\bCre\b", r"IRES-?Cre", r"Cre[\s-]?(?:line|driver|mice|recombinase)", r"-GFP\b",
        r"\bGFP\b", r"EGFP", r"tdTomato|tdT\b", r"reporter", r"knock-?in", r"\bBAC\b",
        r"\bAi(?:9|14|32|75)\b", r"Flp(?:o)?\b", r"transgenic",
    ],
}
_CUE_RE = {k: re.compile("|".join(v), re.I) for k, v in CUES.items()}


@dataclass
class Hit:
    gene: str
    marker_type: str
    cue: str
    name: str
    start: int
    context: str


def load_genes(path: Path | str) -> dict[str, list[str]]:
    return {str(k): [str(a) for a in (v or [])] for k, v in yaml.safe_load(Path(path).read_text()).items()}


def name_regex(gene: str, aliases: list[str]) -> re.Pattern:
    """One regex for every spelling of the gene.

    Mixed/lower-case names (symbol, protein names) match case-insensitively;
    short all-caps aliases (<= 4 chars, e.g. PV, CB, ENK, NPY) match
    case-sensitively, as whole words — "pv" in "upvoted" or "Cb" in "Cbln"
    must not hit.
    """
    ci, cs = {gene}, set()
    for a in aliases:
        (cs if (a.isupper() and len(a) <= 4) else ci).add(a)
    parts = [r"(?i:\b" + re.escape(x) + r"(?:[-\s]?(?:positive|\+))?\b)" for x in sorted(ci, key=len, reverse=True)]
    parts += [r"\b" + re.escape(x) + r"\b" for x in sorted(cs, key=len, reverse=True)]
    return re.compile("|".join(parts))


def scan(text: str, gene: str, aliases: list[str], window: int = WINDOW) -> list[Hit]:
    hits: list[Hit] = []
    for m in name_regex(gene, aliases).finditer(text):
        lo, hi = max(0, m.start() - window), min(len(text), m.end() + window)
        ctx = text[lo:hi]
        for mt, cre in _CUE_RE.items():
            for c in cre.finditer(ctx):
                hits.append(Hit(gene, mt, c.group(0), m.group(0), m.start(), ctx.replace("\n", " ")))
                break
    return hits


def summarise(hits: list[Hit]) -> dict[str, int]:
    out: dict[str, int] = {}
    for h in hits:
        out[h.marker_type] = out.get(h.marker_type, 0) + 1
    return out


def asta_queries(gene: str, aliases: list[str], place: str) -> list[str]:
    """The two reagent-wording Asta queries the method allows per marker."""
    prot = next((a for a in aliases if a.islower() and len(a) > 4), gene)
    return [
        f"{gene}-Cre {gene}-IRES-Cre reporter mice {prot} {place}",
        f"anti-{prot} antibody immunohistochemistry {gene} in situ hybridization probe {place}",
    ]


def main(argv=None):
    argv = argv or sys.argv[1:]
    genes = load_genes(argv[0])
    gene = argv[1]
    if argv[2] == "--queries":
        for q in asta_queries(gene, genes.get(gene, []), argv[3]):
            print(q)
        return
    for h in scan(argv[2], gene, genes.get(gene, [])):
        print(f"{h.marker_type:20s} cue={h.cue!r} name={h.name!r} :: {h.context}")


if __name__ == "__main__":
    main()
