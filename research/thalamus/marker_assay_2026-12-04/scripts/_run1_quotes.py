"""Run-1 (thalamus) quote writes: extract exact spans from cached JATS/snippets, then
call write_quote.py for each. Kept for the record; not part of the reusable set."""
import json, subprocess, sys
from pathlib import Path
R = Path("research/thalamus/marker_assay_2026-12-04")
AB = "marker_assay_20261204"

def para(pid, start, end_marker=None):
    d = json.loads((R / "raw/epmc" / f"{pid.replace(':','_')}.parsed.json").read_text())
    for p in d["paragraphs"]:
        i = p["text"].find(start)
        if i >= 0:
            t = p["text"][i:]
            if end_marker:
                t = t[: t.index(end_marker) + len(end_marker)]
            return t, p["path"]
    sys.exit(f"not found: {start}")

def w(corpus, pid, text, section, against, hint, claims, extra=()):
    cmd = ["uv", "run", "python", str(R / "scripts/write_quote.py"), str(R), "thalamus", corpus, pid,
           "--text", text, "--section", section, "--against", against, "--added-by", AB,
           "--hint", hint, "--claims", claims, *extra]
    out = subprocess.run(cmd, capture_output=True, text=True)
    print(corpus, "->", out.stdout.strip(), out.stderr.strip()[-300:])

# Q1 Wang 2024 (Asta snippet, STAR+METHODS)
w("269504403", "PMID:38701789",
  "To monitor the calcium activity of TRN Pvalb neurons, PV-Cre mice were unilaterally injected with AAV2/9-EF1a-DIO-GCaMP6s into the TRN and the optical fiber was implanted in the TRN at the same cerebral hemisphere of virus injection.",
  "STAR+METHODS", "EMBEDDED_SNIPPET_SEARCH", "trn_gabaergic_neuron", "defining_markers",
  ["--snippet-label", "a3_wang_q1", "--corpus-meta", "a3_wang_paper"])
# Q2 Li 2020 (JATS Methods)
t, p = para("PMID:32699411", "Using markers extracted from the Smart-seq2 TRN data")
w("220696191", "PMID:32699411", t, p, "EUROPEPMC_FULLTEXT", "trn_gabaergic_neuron", "defining_markers")
# Q3 Chrobok 2024 (JATS Methods)
t, p = para("PMID:39055917", "Following, sections were incubated with Cy3-conjugated ExtrAvidin", "NPY-positive cells of the IGL.15")
w("270730971", "PMID:39055917", t, p, "EUROPEPMC_FULLTEXT", "igl_npy_geniculohypothalamic_neuron",
  "defining_markers,neuropeptides", ["--corpus-meta", "igl_chrobok2024_paper"])
# Q4 Chrobok 2021 (Asta snippet, Discussion)
w("234348311", "PMID:34758124",
  "Interestingly, our RNAscope protocol demonstrated that clock gene expression in the LGN does not co-localize with the mRNA of the enkephalin precursor (Penk). Thus, these directly retinorecipient IGL/VLG cells are not the likely candidates for circadian timekeeping neurons.",
  "Discussion", "EMBEDDED_SNIPPET_SEARCH", "igl_enkephalinergic_geniculogeniculate_neuron", "defining_markers,neuropeptides",
  ["--snippet-label", "igl_penk_q3", "--corpus-meta", "igl_chrobok2021_paper"])
# Q5 Bakken 2021 (JATS Results)
t, p = para("PMID:34473054", "To confirm this anatomical and gene expression heterogeneity in situ",
            "neurons in the core more highly express Pvalb and Scnn1a.")
w("237389962", "PMID:34473054", t, p, "EUROPEPMC_FULLTEXT", "thalamic_glutamatergic_projection_neuron", "defining_markers")
# Q6 LD preprint (Asta snippet, abstract)
w("291827425", "https://doi.org/10.64898/2026.08.31.748331",
  "We combined anterograde Phaseolus vulgaris leucoagglutinin tracing with simultaneous VGluT1 and VGluT2 immunofluorescence to characterize glutamatergic boutons arising from the primary and secondary visual cortices, lateral geniculate nucleus, lateral posterior thalamic nucleus, and superior colliculus in adult mice. Among 2,178 singly labelled boutons, VGluT1 predominated in corticothalamic, corticopontine, corticotectal, corticostriatal, and corticocortical feedback projections. Conversely, thalamocortical, tectothalamic, thalamostriatal, and tectopontine projections were almost exclusively VGluT2-positive.",
  "Abstract", "EMBEDDED_SNIPPET_SEARCH", "laterodorsal_thalamic_nucleus_excitatory_neuron", "defining_markers",
  ["--snippet-label", "ld_q1"])
