"""Write the verified quotes of this follow-up to references/thalamus/.

Every quote is located verbatim in a Europe PMC JATS paragraph (raw/epmc/*.xml)
before it is written; the script stops if a sentence is not found. Written via
write_quote_to_refs, then set VERIFIED against EUROPEPMC_FULLTEXT (the text it
was read from). Keys are saved to quotes_written.json.
"""
import json, sys
from pathlib import Path
RUN = Path(__file__).resolve().parents[1]
ROOT = RUN.parents[2]
sys.path.insert(0, str(RUN / "scripts"))
import epmc  # noqa: E402
from evidencell.references import write_quote_to_refs  # noqa: E402

REGION = ROOT / "references" / "thalamus"
ADDED_BY = "followup_pvt_atn_20261204"
GAO2020_META = {
    "title": "Two genetically, anatomically and functionally distinct cell types segregate across anteroposterior axis of paraventricular thalamus",
    "year": 2020,
    "authors": ["Claire Gao", "Yan Leng", "Jun Ma", "Victoria Rooke", "Shakira Rodriguez-Gonzalez",
                "Charu Ramakrishnan", "Karl Deisseroth", "Mario A. Penzo"],
    "pmid": "31932767", "doi": "10.1038/s41593-019-0572-3", "resolution_confidence": "HIGH",
}

QUOTES = {
    # name: (corpus_id, pmcid, verbatim text — may span adjacent sentences of one paragraph)
    "gao2020_gal_rnascope": ("210166537", "PMC7007348",
        "To directly assess this possibility, we performed multiplexed RNAScope experiments to contrast the antero-posterior distribution of Gal mRNA with that of Drd2 in the PVT (Extended Data Fig. 3c–h). In contrast to Drd2 mRNA, Gal mRNA was most abundant in the aPVT and only mildly present in the pPVT (Extended Data Fig. 3c–g)."),
    "gao2020_typeII_IL": ("210166537", "PMC7007348",
        "Similarly, Type I neurons innervate the prelimbic (PL) region of the mPFC, whereas Type II neurons mainly target the infralimbic area (IL; Fig. 1d; Extended Data Fig. 2)."),
    "gao2020_typeII_aPVT": ("210166537", "PMC7007348",
        "Specifically, while Type I neurons are largely restricted to the pPVT and collectively signal aversive states, Type II neurons predominate in the aPVT and are modulated by arousal."),
    "curtis_methods_ish": ("231597608", "PMC7873951",
        "To identify neuropeptides in the rodent PVT, we used in situ hybridization data from the Allen Brain Atlas (Allen Institute, 2004)."),
    "curtis_gad": ("231597608", "PMC7873951",
        "While a biochemical marker of GABAergic neurons, Gad1, is not detectable in the PVT, another marker for GABAergic neurons, Gad2, is present in the dorsolateral part of the most anterior portion of the PVT (Allen Institute, 2004)."),
    "curtis_gal": ("231597608", "PMC7873951",
        "With galanin cells being most dense in the anterior PVT and becoming progressively less dense across the antero-posterior axis, galanin expression in the most anterior PVT is found more in the lateral part of this subregion but becomes more medially restricted in posterior portions of the PVT (Allen Institute, 2004)."),
    "curtis_crh": ("231597608", "PMC7873951",
        "Corticotropin-releasing hormone (CRH), also called corticotropin-releasing factor, is found across the antero-posterior axis of the PVT (Allen Institute, 2004). Cells expressing this gene are slightly more dense in the posterior compared to anterior PVT, and expression in both subregions is largely medial and also denser than in the middle antero-posterior subregion of the PVT (Allen Institute, 2004)."),
}

out = {}
for name, (cid, pmc, text) in QUOTES.items():
    xml = (RUN / "raw" / "epmc" / f"{pmc}.xml").read_text()
    hits = [(s, p) for s, p in epmc.paragraphs(xml) if text in p]
    if not hits:
        raise SystemExit(f"{name}: text not found verbatim in {pmc}")
    section = hits[0][0].replace("body > ", "").replace(" > ", " — ")
    key = write_quote_to_refs(REGION, cid, text, section, "EUROPEPMC_FULLTEXT", ADDED_BY,
                              paper_meta=GAO2020_META if cid == "210166537" else None)
    out[name] = {"quote_key": key, "corpus_id": cid, "pmcid": pmc, "section": section}

# verified against the JATS text the passage was read from
for cid in {v["corpus_id"] for v in out.values()}:
    f = REGION / "quotes" / f"{cid}.json"
    d = json.loads(f.read_text())
    for v in out.values():
        if v["corpus_id"] == cid:
            q = d[v["quote_key"]]
            q["status"], q["verified_against"] = "VERIFIED", "EUROPEPMC_FULLTEXT"
    f.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")

(RUN / "quotes_written.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
