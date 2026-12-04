#!/usr/bin/env python
"""Replacement quotes for KB claims that relied on retracted keys.

Each text is asserted verbatim in the text it was taken from:
  - Brock et al. 2022 J Neurosci JATS (Europe PMC PMC9761691, raw/epmc_247159795_jats.xml),
    paragraph texts as qc_epmc_grade.texts() builds them -> EUROPEPMC_FULLTEXT
  - Swanson et al. 1974 indexed snippet (raw/ex_targets_*.json) -> EMBEDDED_SNIPPET_SEARCH
Writes ../replacement_quotes.json {label: {corpus_id, text, source_method, section}}.
"""
import glob
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import asta  # noqa: E402
import qc_epmc_grade  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent.parent
B = "247159795"
REPL = {
    "R1_dorsal_ventral_origin": (B, "Significance Statement",
        "Here, we show that each of these structures has a thalamic (dorsal) as well as prethalamic (ventral) developmental origin."),
    "R2_sox14_defines_thalamic_gaba_projection": (B, "Introduction",
        "Thalamic GABAergic projection neurons are specified during embryonic development within the rostral portion of the second diencephalic prosomere (p2; Puelles and Rubenstein, 1993, 2003; Rubenstein et al., 1994; Vue et al., 2007; Kataoka and Shimogori, 2008; Martinez-Ferre and Martinez, 2012; Nakagawa, 2019; Puelles, 2019) and can be defined by expression of the transcription factor gene Sox14 (Vue et al., 2007; Delogu et al., 2012; Virolainen et al., 2012; Sellers et al., 2014)."),
    "R3_sox14_lines_thalamic_origin": (B, "Results",
        "The Sox14Gfp and Sox14Cre mouse lines are suitable tools to resolve the developmental complexity of the IGL/LGv by restricting genetic labeling and manipulations exclusively to neurons of thalamic origin."),
    "R6_hypothalamus_projecting_sox14": (B, "Results",
        "This modified injection strategy reliably labeled hypothalamus-projecting Sox14+ IGL/LGv, as indicated by the cumulative total number of primary infected neurons from all thalamus-containing sections (three mice) in the target region (Fig. 3B; IGL: 105, LGv: 48), with residual off target labeling observed in Sox14+ neurons in the NOT region (Fig. 3B; two cells)."),
    "R7_geniculohypothalamic_tract": (B, "Introduction",
        "The IGL and LGv are the source of the geniculohypothalamic tract (Harrington, 1997; Moore, 1989; Pu and Pickard, 1996; Morin and Blanchard, 1999, 2001) that enables regulation of the circadian clock in the suprachiasmatic nucleus (SCN; Harrington and Rusak, 1986; Johnson et al., 1989; Shibata and Moore, 1993; Huhman and Albers, 1994; Huhman et al., 1995, 1996; Lewandowski and Usarek, 2002; Hanna et al., 2017; Fernandez et al., 2020)."),
    "R8_efferents_consistent_with_earlier": (B, "Results",
        "Although we did not conduct a detailed analysis of axonal projections, we noted that overall, the pattern of efferent projections of the Sox14+ IGL/LGv neurons was consistent with earlier reports for the anatomically defined IGL and LGv (Moore et al., 2000; Morin and Blanchard, 1995, 1999, 2005)."),
    "R10_lgv_in_gabaergic_prethalamus": (B, "Introduction",
        "Contiguous with the IGL, but within the largely GABAergic prethalamic territory, is the ventral lateral geniculate nucleus (LGv; Monavarfeshani et al., 2017; Moore et al., 2000; Morin and Blanchard, 2005; Sabbagh et al., 2020)."),
    "R11_fig1m_fibers_leave_igl_lgv": (B, "Figure 1 legend",
        "M, Inverted gray scale images from representative rostrocaudal levels of the IGL/LGv, demonstrating the widespread presence of dark GFP labeled fibers (see L for strategy) projecting away from the IGL/LGv and toward other diencephalic and mesencephalic structures."),
    "R12_thalamic_projection_gaba_no_cortex": (B, "Abstract",
        "However, the thalamus also contains projection GABAergic neurons that do not extend axons toward the cortex."),
}


def main() -> None:
    paras, src = qc_epmc_grade.texts(B)
    assert src == "EUROPEPMC_FULLTEXT"
    out = {}
    for lab, (cid, sec, t) in REPL.items():
        assert any(t in p for p in paras), lab
        out[lab] = {"corpus_id": cid, "section": sec, "text": t, "source_method": "EUROPEPMC_FULLTEXT"}
    # Swanson 1974: exact indexed sentence (OCR artefacts kept as indexed)
    sw = None
    for f in sorted(glob.glob(str(RUN_DIR / "raw" / "ex_targets_*.json"))):
        r = json.loads(Path(f).read_text())["result"]
        res = r.get("structuredContent") or json.loads(r["content"][0]["text"])
        for s in asta.snippets(res):
            if s["corpus_id"] == "6613291" and "olivary pretectal nucleus" in s["text"]:
                i = s["text"].index("On the side ipsilateral to the")
                j = s["text"].index("nucleus of the optic tract.", i) + len("nucleus of the optic tract.")
                sw = (s["text"][i:j], s["section"])
    out["R13_swanson_vlgn_opn"] = {"corpus_id": "6613291", "section": sw[1], "text": sw[0],
                                   "source_method": "EMBEDDED_SNIPPET_SEARCH"}
    (RUN_DIR / "replacement_quotes.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for k, v in out.items():
        print(k, "OK", v["text"][:70])


if __name__ == "__main__":
    main()
