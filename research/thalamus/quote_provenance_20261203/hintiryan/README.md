# Provenance of Hintiryan 2025 quotes in the ATN ingest (2026-12-03)

Subject: quote `279797062_7b604467`, the only literature support for the ATN
defining markers Pvalb (AD), C1ql2 and Bdnf (AV), and Rspo2 and Tnnt1 (AM).
The other nine `279797062_*` quotes from `20261115_thalamus_atn_report_ingest`
were checked the same way. Nothing in `kb/` or `references/` was changed.
Proposed actions are in `proposed_fixes.yaml`.

## Verdict

**Root-cause class: ASTA paraphrase or hallucination.** The ASTA report
presents fabricated "evidence quotes" under the Hintiryan 2025 title and
hyperlink. The ingest carried that attribution faithfully. The passages are
not in the paper, and no other source for them was found.

- **Not an ingest mapping error.** The report itself attributes the passage
  to this paper. The ingest copied that attribution correctly.
- **Not an indexing gap.** The publisher full text was read directly from
  Europe PMC, so this does not depend on the snippet index.
- **Not a misattribution we could trace.** No other paper was found that
  contains the passages.
- **Kapustina 2024 is untested.** Its full text could not be read (see below).
  So this check could not confirm or rule out that the passage paraphrases
  Kapustina's nucleus-level markers.

## Step 1: the ASTA report (`inputs/deepsearch/ATN_Glut.pdf`)

- The passage is in the report's **Evidence** blocks. It appears in the
  "Shared cellular properties…" section (p. ~8, text lines 388–437 of the
  `pdftotext -layout` output) and again under "Heterogeneity and subtype
  organization…". The heading above the block is `(Hintiryan et al., 2025)`
  / "Distinct subnetworks of the mouse anterior thalamic nuclei". The report
  shows the 10 Hintiryan snippets as verbatim quotes, each starting with ". ".
- The report cites by author and year, not by citation number. Every title
  word of that evidence heading is hyperlinked to
  `https://www.semanticscholar.org/p/279797062`. This was checked with
  pymupdf `get_links()`: 4 links per word, and all of them go to 279797062.
  The Kapustina block links to 268122794.
- The report's synthesis restates the passage as "A recent ATN cell-type study
  reported the best subnucleus-enriched transcript markers as Pvalb for AD,
  C1ql2 for AV, and Rspo2 for AM … (Hintiryan et al., 2025)". It then adds "so
  the evidence here is transcript-based". That assay inference is ASTA's own;
  the passage names no assay.
- **Ingest mechanism.** See `workflows/asta-report-ingest.md` Step 1 and the
  run's `resolution_report.md`.
  - `extract_asta_report` takes the corpus ID from the PDF hyperlinks and
    keys each quote to the paper under whose evidence heading it sits.
  - The resolver matched author_key "Hintiryan et al., 2025" to 279797062
    with HIGH confidence, on year and surname, with a title tie-break.
  - The run's `extracted_quotes.json` holds the same 10 snippets 4 times, once
    per report section. They dedup to 10 keys.
  - The mapping is correct: 279797062 is the Nat Commun paper,
    PMID:40593635 / PMC12216302.

## Step 2: the attributed paper's text

Source: Europe PMC `fullTextXML` for PMC12216302, which is CC BY. It covers the
abstract, all body sections, figure captions and back matter. The
Supplementary Information PDF was not read.

| Check (whole JATS text) | Hits |
|---|---|
| Pvalb / parvalbumin, C1ql2, Rspo2, Bdnf, Tnnt1, Col5a1, Cacna2d1, Calb1 / calbindin | **0** |
| in situ, RNAscope, MERFISH, transcriptom* | **0** |
| "glutamatergic" | **0** |
| "3.8", "local axon" | **0** |
| AD1/AD2/AV1/AM3/AMdc as type labels | **0** (only "AAV1" matches) |
| "thirteen" | 1, in the editor's summary only |

- The paper is a tract-tracing study combined with MORF3 sparse-labelling and
  morphology work. It defines **connectional domains**, not numbered types:
  - AD.medial and AD.lateral;
  - AV.dorsal, AV.lateral, AV.medial and AV.medial tip;
  - five AMd domains, plus AMv.
- Its morphology results are two K-means types (Type 1 and Type 2). It reports
  no primary-dendrite count.
- No molecular-marker statement exists to cite. Hintiryan does not quote or
  cite Kapustina's markers.
- Asta snippet search agrees:
  - Searches restricted to CorpusId:279797062 return body text, so the body
    is indexed, but none of the marker passages.
  - Unrestricted searches on the exact wording return nothing from any paper.
    That includes "superior marker genes…", "Tnnt1 labels two distinct
    populations…", "AD1 neurons are located in dorsolateral AD…" and "AMV
    neurons (caudal aspect of the AM ventral border)…".
  - Europe PMC full-text search for `"superior marker genes"`, `"Tnnt1 labels"`
    and `"AMdc" AND "Tnnt1"` returns 0 hits.
- The Research Square preprint of Hintiryan (PPR1014396,
  10.21203/rs.3.rs-4356188/v1) has an abstract with no markers either. Its
  full PDF exceeded the fetch limit and was not read.

## Step 3: Kapustina et al. 2024 (PMID:38427564, corpus 268122794)

**Not verifiable in this session.**

- The paper is not in PMC or Europe PMC full text.
- cell.com and sciencedirect.com return HTTP 403 to automated fetch.
- The Asta index holds only the title and abstract.
- The Chrome extension was not connected.

The only verified text is the abstract, already stored as `268122794_e9176ba6`
and `_d6a861ff`. It states the assays (scRNA-seq, spatial transcriptomics and
multiplexed FISH) and "three discrete excitatory cell-type clusters that
correspond to the known nuclei of the ATN". It says marker genes were
uncovered but names none.

So for Pvalb/AD, C1ql2/AV, Rspo2/AM, Bdnf/AV and Tnnt1/AM, whether Kapustina
states each one is **unknown**. The Tnnt1 → AM3/AMdc passage links markers to
projection-defined types. A nucleus-level transcriptomic paper would not
contain that, and neither does Hintiryan, so that half looks invented,
whatever Kapustina says. A curator with Cell Press access should read
Kapustina's Results and Fig. 1–2 before any REATTRIBUTE.

## Step 4: the other Hintiryan quotes

| Quote key | Content (start) | In PMC12216302? | KB use | Proposed |
|---|---|---|---|---|
| `_33751aaa` | "The anterior thalamic nuclei (ATN), a Papez circuit component…" | **Verbatim (abstract)** | anatomy / subtype_of | KEEP_AND_VERIFY |
| `_6369b05f` | "…small number of primary dendrites (3.8 ± 0.1), absence of local axons…" | Absent | parent morphology | REPLACE (Results › ATN dendritic morphology) |
| `_9833fcee` | "all 13 projection-defined ATN cell types are glutamatergic…" | Absent | nt_type on all 4 nodes | RETRACT |
| `_de94e1f6` | "the resulting 13 ATN neuron types are highly distinct…" | Absent | none | RETRACT |
| `_049553b3` | "the AV contains AV1, AV2 and AV3… AD1 and AD2…" | Absent | AM anatomical_location | REPLACE (Results › AM subnetworks) |
| `_79c8b7ec` | "the AD contains two highly distinct neuron types: AD1 and AD2…" | Absent | AD/AV anatomy + AD/AV/AM morphology | REPLACE (AD/AV subnetworks; dendritic morphology) |
| `_228b8f25` | "13 pathway-defined neuron types… combinations of molecular markers" | Absent | none | RETRACT |
| `_7b604467` | marker genes Pvalb/C1ql2/Rspo2/Bdnf/Tnnt1 | Absent | 5 defining markers | RETRACT (all 5) |
| `_289edc65` | "Tnnt1 labels two distinct populations… AM3… AMdc… Col5a1… Cacna2d1… Calb1" | Absent | Tnnt1 (AM) | RETRACT |
| `_d062691f` | "Using these molecular markers… except AM1" | Absent | none | RETRACT |

**Result: 1 of the 10 quotes is genuine (the abstract).** The other 9 have no
locatable source. They mix true framing (13 populations, AD/AV/AM, cortical
targets) with invented specifics: type names, counts, marker genes and
"glutamatergic".

Node notes also need rewriting. The notes listing AD1/AD2, AV1–AV3 and the
eight AM types should use the paper's domain terms, or be removed.

## Signs this is systematic for the 20261115 ingest run

- In this run, 9 of the 10 Hintiryan quotes are absent from the paper.
- The 2026-12-03 marker experiment (`../../marker_primary_evidence_experiment_20261203/`)
  found two Clascá 2012 quotes (`23594973_a7fbdba3`, `_c1b76e2f`) that are not
  in Clascá. One of them cites papers from 2016–2019, so a 2012 paper cannot
  contain it.
- The parent node's notes already reject `279797062_9833fcee` and
  `23594973_a7fbdba3`.
- So ASTA "Evidence" blocks in this report cannot be treated as verbatim. The
  workflow already marks them `pending`, and nothing downstream gates on the
  status.
- Recommendation: before any `pending` ASTA_REPORT quote supports a KB
  assertion, require a full-text presence check where open full text exists
  (Europe PMC JATS). The check should be exact match after normalisation,
  with a 6-word-shingle fallback.

### Run-wide sweep

The full sweep is in `run_sweep.md`. It checked 81 quotes from this run
against Europe PMC full text:

| Status | Quotes |
|---|---|
| Verbatim | 27 |
| Near (≥ 80% of 6-word shingles found) | 9 |
| Partial | 10 |
| Absent | 11 |
| Not checkable | 24 |

- 9 of the 11 absent quotes are Hintiryan quotes, each with a shingle score of
  0.00. Hintiryan is the only paper whose quotes are wholly absent.
- The other two absent quotes are Li 2012 `18040552_bbed1de8` (score 0.33)
  and Brennan 2020 `221823772_4f6efeb6` (score 0.19). They are not yet
  examined.
- Conclusion: the fabrication looks concentrated on Hintiryan, not on
  extraction across the whole run. Quote fidelity is still unverified for
  about 30% of the run's quotes.
