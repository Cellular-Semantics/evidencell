"""Run-1 (thalamus) yield rows. Shared request costs are charged to the first row of a group."""
import sys
from pathlib import Path
R = Path("research/thalamus/marker_assay_2026-12-04")
sys.path.insert(0, str(R / "scripts"))
from yield_log import add, summary
Y = R / "yield.tsv"
if Y.exists():
    Y.unlink()
T, S, I, IN, IE, D, U, L = ("trn_gabaergic_neuron", "trn_spp1_core_neuron", "igl_gabaergic_neuron",
    "igl_npy_geniculohypothalamic_neuron", "igl_enkephalinergic_geniculogeniculate_neuron",
    "dlgn_gabaergic_interneuron", "thalamic_glutamatergic_projection_neuron",
    "laterodorsal_thalamic_nucleus_excitatory_neuron")
NS = "not_found_kept_not_stated"
rows = [
 (T, "marker", "Pvalb", "PMID:24929424", "review_citation", 2, 2, "no_oa+not_indexed", NS, "", "",
  "cites ref 4 De Biasi 1994 (guinea pig PV IHC, J Comp Neurol): no PMC copy, empty in Asta. Marker already has PROTEIN+TRANSCRIPT sources"),
 (T, "marker", "Pvalb", "PMID:41622438", "review_citation+jats_methods", 0, 4, "oa_jats+supp_only", "skipped", "", "",
  "review cites Klimczak 2024 (PMID:39448557), already on the marker as PROTEIN; its antibodies are listed in Table S1 (supplement)"),
 (T, "marker", "Pvalb", "PMID:39024916", "review_citation+asta_methods", 2, 3, "no_oa+body_indexed", "marker_type_set",
  "PMID:38701789", "TRANSGENE_REPORTER", "preview -> Wang 2024 (no PMC copy); STAR Methods snippet: PV-Cre mice used to target TRN Pvalb neurons"),
 (T, "marker", "Gad1", "PMID:41622438", "review_citation+jats_methods", 0, 0, "oa_jats", NS, "", "",
  "review gives no citation for GAD67; Klimczak, Li 2020, Martinez-Garcia 2020 name no GAD67 reagent. Marker already has TRANSCRIPT (PMID:9053794)"),
 (T, "marker", "Sst", "PMID:35687680", "review_citation+jats_methods", 0, 6, "oa_jats", "marker_type_set",
  "PMID:32699410;PMID:32699411", "TRANSCRIPT+TRANSGENE_REPORTER",
  "refs 23-24: Martinez-Garcia ISH + SOM-Cre x tdT (reused stored quotes), Li 2020 Smart-seq2 Sst (new quote). Sst is an edge-zone subset, not pan-TRN (curator)"),
 (T, "negative_marker", "Gabra4", "PMID:24550784", "review_citation+fulltext_pdf+asta_methods", 1, 4, "no_oa+body_indexed", NS, "", "",
  "Cope 2005 (no OA) -> Wisden 1992 / Pirker 2000 / Jia 2005. Wisden indexed but OCR garbles alpha subunits; PDF 403 at EPMC and jneurosci; Jia/Pirker return nothing"),
 (T, "negative_marker", "Gabrd", "PMID:24550784", "review_citation+fulltext_pdf+asta_methods", 2, 5, "no_oa+body_indexed", NS, "", "",
  "Wisden 1992 ISH: '6 mRNA ... absent from the reticular nucleus' (6 = delta by OCR); not written. PDF-pass candidate"),
 (S, "marker", "Spp1", "PMID:41622438", "review_citation+jats_methods", 0, 0, "oa_jats", "skipped", "", "",
  "review cites Li 2020, already on the marker as TRANSCRIPT (RNA-FISH quote 220696191_4670cd19)"),
 (I, "neuropeptide", "Npy", "PMID:23103793", "jats_methods", 1, 7, "abstract_only+oa_jats", "marker_type_set", "PMID:39055917", "PROTEIN",
  "cited IGL papers abstract-only; EPMC OA search -> Sanetra 2024 STAR Methods anti-NPY, 'NPY-positive cells of the IGL' (rat, landmark use)"),
 (I, "neuropeptide", "Penk", "PMID:23103793", "asta_open+asta_methods", 4, 6, "abstract_only+body_indexed", "marker_type_set", "PMID:34758124", "TRANSCRIPT",
  "2 OA papers had no IGL Penk text (Sanetra Penk RNAscope result only in a supp figure); Asta -> Chrobok 2021 Discussion: RNAscope Penk in retinorecipient IGL/VLG cells"),
 (I, "neuropeptide", "Penk", "PMID:30803080", "asta_open", 0, 0, "abstract_only", "marker_type_set", "PMID:34758124", "TRANSCRIPT", "same marker as the row above"),
 (IN, "marker", "Npy", "PMID:23103793", "jats_methods", 0, 0, "abstract_only", "marker_type_set", "PMID:39055917", "PROTEIN", "shared with igl_gabaergic Npy"),
 (IN, "marker", "Npy", "PMID:27916729", "jats_methods", 0, 0, "abstract_only", "marker_type_set", "PMID:39055917", "PROTEIN", "shared"),
 (IN, "marker", "Npy", "PMID:28041911", "jats_methods", 0, 0, "abstract_only", "marker_type_set", "PMID:39055917", "PROTEIN", "shared"),
 (IN, "neuropeptide", "Npy", "PMID:23103793", "jats_methods", 0, 0, "abstract_only", "marker_type_set", "PMID:39055917", "PROTEIN", "shared"),
 (IE, "marker", "Penk", "PMID:23103793", "asta_open", 0, 0, "abstract_only", "marker_type_set", "PMID:34758124", "TRANSCRIPT", "shared with igl_gabaergic Penk"),
 (IE, "marker", "Penk", "PMID:27916729", "asta_open", 0, 0, "abstract_only", "marker_type_set", "PMID:34758124", "TRANSCRIPT", "shared"),
 (IE, "marker", "Penk", "PMID:30803080", "asta_open", 0, 0, "abstract_only", "marker_type_set", "PMID:34758124", "TRANSCRIPT", "shared"),
 (IE, "neuropeptide", "Penk", "PMID:23103793", "asta_open", 0, 0, "abstract_only", "marker_type_set", "PMID:34758124", "TRANSCRIPT", "shared"),
 (IE, "neuropeptide", "Penk", "PMID:30803080", "asta_open", 0, 0, "abstract_only", "marker_type_set", "PMID:34758124", "TRANSCRIPT", "shared"),
 (D, "marker", "Grm5", "PMID:23392677", "review_citation+asta_methods", 1, 3, "no_oa+body_indexed", "skipped", "", "",
  "mGluR5 sentence cites Godwin 1996, already on the marker as PROTEIN (PMID:8987843)"),
 (D, "marker", "Grm5", "PMID:17192427", "asta_open", 1, 2, "no_oa+body_indexed", NS, "", "",
  "pharmacology only (pilot); NOT_STATED is correct. Open search for an ISH source found only Godwin 1996"),
 (U, "marker", "Pvalb", "PMID:37824646", "review_citation", 0, 1, "no_oa", NS, "", "",
  "cites Jones (primate IHC), not reached; marker already has TRANSCRIPT (Phillips 2019, Bakken 2021)"),
 (U, "marker", "Calb1", "PMID:42320642", "jats_methods", 0, 1, "abstract_only", "marker_type_set", "PMID:34473054", "TRANSCRIPT",
  "MD Calb1 paper abstract-only; marker now carries Bakken 2021 RNA ISH (shared with next two rows)"),
 (U, "marker", "Calb1", "PMID:37824646", "jats_methods", 0, 1, "no_oa", "marker_type_set", "PMID:34473054", "TRANSCRIPT",
  "Bakken 2021 JATS: scRNA-seq validated by multiplexed RNA ISH, Calb1 higher in dLGN shell"),
 (U, "marker", "Calb1", "PMID:36867023", "jats_methods", 0, 3, "oa_jats", "marker_type_set", "PMID:34473054", "TRANSCRIPT",
  "Gao 2023 cites Jones & Hendry 1989; Gao's own Calb1 sentence (PVT2edge/PVT5pan) names no assay, so not used; Phillips 2019 preprint has no EPMC full text"),
 (L, "marker", "Slc17a6", "https://doi.org/10.64898/2026.08.31.748331", "asta_methods", 1, 1, "abstract_only", "marker_type_set",
  "https://doi.org/10.64898/2026.08.31.748331", "PROTEIN", "same preprint's abstract names VGluT2 immunofluorescence; terminals of LGN/LP projections, LD not named"),
]
cols = ["node", "claim_type", "claim", "prior_source", "route", "asta_calls", "epmc_requests", "access_state",
        "outcome", "new_ref", "marker_type", "notes"]
for r in rows:
    add(Y, **dict(zip(cols, r)))
print(summary(Y))
