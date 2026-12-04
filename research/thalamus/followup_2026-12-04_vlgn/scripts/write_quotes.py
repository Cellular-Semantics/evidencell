#!/usr/bin/env python
"""Write the new quotes of the vLGN follow-up (#338 / #340) to references/thalamus.

Each text is asserted verbatim (exact substring) in the text it was read from:
  - Europe PMC JATS paragraphs (epmc.paras)          -> EUROPEPMC_FULLTEXT
  - the Europe PMC abstract only (no OA full text)   -> ABSTRACT_ONLY
then written through write_quote_to_refs and marked VERIFIED against that text.
Writes ../new_quotes.json {label: {key, corpus_id, pmid, section, source_method, text}}.
Usage: write_quotes.py [--dry-run]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import epmc  # noqa: E402
from evidencell.references import compute_quote_key, write_quote_to_refs  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent
REFS = Path("references/thalamus")
ADDED_BY = "vlgn_followup_20261204"

QUOTES = {
    # Brock et al. 2022 (#340 Sox14): the Sox14Gfp reporter labels the thalamic IGL/LGv lineage
    "Q1_brock_sox14gfp_reporter": ("247159795", "36280260", "Results", "EUROPEPMC_FULLTEXT",
        "Using the Sox14Gfp/+ (Delogu et al., 2012) and the Dlx5/6Cre;R26lsl-nGFP reporter lines "
        "to label thalamic and prethalamic IGL/LGv lineages, respectively, we noted a similar "
        "proportion of Calb1+ IGL/LGv neuron subsets in both developmental classes."),
    # Salay et al. 2021 (#340 Gad2): Gad2-Cre retrograde switch virus from SC
    "Q2_salay_gad2cre_sc": ("238410529", "34610302", "Results", "EUROPEPMC_FULLTEXT",
        "To explore the cell types of vLGN neurons that project to the SC, we injected a retrograde "
        "color-flipping switch virus AAVretro-Nucflox(mCherry)-EGFP into the SC of Gad2-Cre mice, "
        "which expresses mCherry in Cre-negative cells (Gad2−; in pink), but inverts to express GFP "
        "in Cre-positive cells (Gad2+; in green; Figures 6B–6D). We found that approximately "
        "two-thirds (~65%) of vLGN cells that project to the SC were Gad2+ cells."),
    # Salay et al. 2021 (#340 Slc32a1): Vgat-Cre retrograde switch virus from SC
    "Q3_salay_vgatcre_sc": ("238410529", "34610302", "Results", "EUROPEPMC_FULLTEXT",
        "We also injected this retrograde color-flipping switch virus into the SC of Vgat-Cre and "
        "Vglut2-Cre mice. The majority of vLGN cells that project to the SC were Vgat+ (~90%; i.e., "
        "GABAergic), which consists of both Gad2 and Gad1 cell types"),
    # Horvath 1998 (#338 SPZ on the pooled node): abstract only
    "Q4_horvath_efferents": ("17373858", "9454860", "Abstract", "ABSTRACT_ONLY",
        "Within the hypothalamus, Phaseolus vulgaris leucoagglutinin-labeled, lateral geniculate "
        "efferents were observed in the suprachiasmatic nucleus, subparaventricular area, "
        "periventricular nuclei, medial preoptic areas, and between the arcuate and ventromedial nuclei."),
    "Q5_horvath_retrograde_igl": ("17373858", "9454860", "Abstract", "ABSTRACT_ONLY",
        "After injection of the retrograde tracer fluorogold into these hypothalamic projection sites "
        "in parallel with bilateral enucleation, retrogradely labeled perikarya were restricted to the "
        "intergeniculate leaflet."),
}

PAPER_META = {
    "17373858": {"pmid": "9454860", "doi": "10.1523/JNEUROSCI.18-04-01546.1998", "year": 1998,
                 "authors": ["Tamas L. Horvath"], "author_keys": ["Horvath, 1998"],
                 "title": "An alternate pathway for visual signal integration into the "
                          "hypothalamo-pituitary axis: retinorecipient intergeniculate neurons "
                          "project to various regions of the hypothalamus and innervate "
                          "neuroendocrine cells including those producing dopamine"},
}


def main(dry: bool) -> None:
    out = {}
    for lab, (cid, pmid, sec, sm, text) in QUOTES.items():
        paras = epmc.paras(pmid)
        pool = [t for s, t in paras if (s == "EPMC abstract") == (sm == "ABSTRACT_ONLY")]
        assert any(text in t for t in pool), f"{lab}: not verbatim in {sm} text of PMID:{pmid}"
        key = compute_quote_key(cid, text)
        out[lab] = {"key": key, "corpus_id": cid, "pmid": pmid, "section": sec,
                    "source_method": sm, "text": text}
        print(lab, key)
        if dry:
            continue
        nk = write_quote_to_refs(REFS, cid, text, sec, sm, ADDED_BY, PAPER_META.get(cid))
        assert nk == key
        path = REFS / "quotes" / f"{cid}.json"
        d = json.loads(path.read_text())
        d[key].update(status="VERIFIED", verified_against=sm)
        path.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    (RUN_DIR / "new_quotes.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main("--dry-run" in sys.argv)
