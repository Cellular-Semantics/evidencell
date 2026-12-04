"""Write a verified quote to a region's reference store.

Goes through the single supported path (`write_quote_to_refs`), then marks the
quote VERIFIED only if the text is found verbatim (whitespace-normalised) in
the full text the run already fetched:

  --against EUROPEPMC_FULLTEXT  checks the cached JATS paragraphs/tables
                                (jats_methods.EPMC.fulltext)
  --against EMBEDDED_SNIPPET_SEARCH --snippet-label LABEL
                                checks the saved Asta snippet response

A quote that fails the check is not written. Paper metadata for a new paper
comes from --corpus-meta (a saved Asta get_paper response label) or --pmid/--doi/--title.

    uv run python .../write_quote.py RUN_DIR thalamus 216071449 PMID:32699410 \
        --against EUROPEPMC_FULLTEXT --section "Methods > Immunohistochemistry" \
        --added-by marker_assay_20261204 --claims defining_markers --hint trn_gabaergic_neuron \
        --text "exact text"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asta_client import Asta, parse  # noqa: E402
from jats_methods import EPMC, _norm, verify  # noqa: E402
from evidencell.references import write_quote_to_refs  # noqa: E402


def snippet_texts(run_dir: Path, label: str) -> list[str]:
    res = parse(json.loads((Path(run_dir) / "raw" / "asta" / f"{label}.json").read_text()))
    data = res.get("data", res) if isinstance(res, dict) else res
    out = []
    for s in data or []:
        sn = s.get("snippet")
        out.append(_norm(sn.get("text", "") if isinstance(sn, dict) else str(sn or "")))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir"); ap.add_argument("region"); ap.add_argument("corpus_id"); ap.add_argument("pid")
    ap.add_argument("--text", required=True)
    ap.add_argument("--section", required=True)
    ap.add_argument("--against", required=True, choices=["EUROPEPMC_FULLTEXT", "EMBEDDED_SNIPPET_SEARCH"])
    ap.add_argument("--snippet-label")
    ap.add_argument("--added-by", required=True)
    ap.add_argument("--claims", default="")
    ap.add_argument("--hint", default="")
    ap.add_argument("--property-hint", default="")
    ap.add_argument("--corpus-meta", help="Asta raw label of a get_paper response for a new paper")
    ap.add_argument("--pmid", default=""); ap.add_argument("--doi", default=""); ap.add_argument("--title", default="")
    ap.add_argument("--year", type=int); ap.add_argument("--authors", default="")
    a = ap.parse_args()

    if a.against == "EUROPEPMC_FULLTEXT":
        ft = EPMC(a.run_dir).fulltext(a.pid, "write_quote")
        where = verify(ft, a.text) if ft else None
    else:
        where = "snippet" if any(_norm(a.text) in t for t in snippet_texts(a.run_dir, a.snippet_label)) else None
    if not where:
        sys.exit(f"NOT VERBATIM in {a.against} for {a.pid}; nothing written")

    meta = {}
    if a.corpus_meta:
        meta = Asta(a.run_dir).call("get_paper", {}, a.corpus_meta) or {}
    for k, v in (("pmid", a.pmid), ("doi", a.doi), ("title", a.title)):
        if v:
            meta[k] = v
    if a.year:
        meta["year"] = a.year
    if a.authors:
        meta["authors"] = [x.strip() for x in a.authors.split(";")]
    meta.setdefault("resolution_confidence", "HIGH")

    region_dir = Path("references") / a.region
    key = write_quote_to_refs(region_dir, a.corpus_id, a.text, a.section, a.against, a.added_by, meta)
    qp = region_dir / "quotes" / f"{a.corpus_id}.json"
    d = json.loads(qp.read_text())
    rec = d[key]
    if rec.get("added_by") == a.added_by:
        rec["status"] = "VERIFIED"
        rec["verified_against"] = a.against
        if a.claims:
            rec["claims"] = sorted(set(rec.get("claims") or []) | set(a.claims.split(",")))
        if a.hint:
            rec["cell_type_hint"] = a.hint
        if a.property_hint:
            rec["property_hint"] = a.property_hint
        qp.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    print(key, "|", where)


if __name__ == "__main__":
    main()
