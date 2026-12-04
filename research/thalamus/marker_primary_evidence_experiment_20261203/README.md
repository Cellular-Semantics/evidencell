# Marker primary-evidence experiment (thalamus, 2026-12-03)

Question: can targeted ASTA (Semantic Scholar) snippet searches cheaply find
**primary** evidence that states the assay (TRANSCRIPT / PROTEIN /
TRANSGENE_REPORTER) for marker sources currently recorded as `NOT_STATED`?

Inputs were read from `origin/content/thalamus-de-atn-supertypes`
(`kb/graphs/thalamus/*.yaml` and `references/thalamus/`). The branch has 41
NOT_STATED marker sources. Nothing was written to `kb/` or `references/`.
Per-marker results, with verbatim snippets, are in `findings.yaml`.

## Test set

- **ATN (6 markers):** Slc17a6 (Clascá 2012 review), plus Pvalb (AD), C1ql2 and Bdnf
  (AV), and Rspo2 and Tnnt1 (AM), all from Hintiryan 2025.
- **Review-sourced (5 marker assertions from 3 reviews):**
  - TRN Pvalb and TRN Spp1, from the Flores 2026 review. One recent review, citing named primary papers.
  - TRN negative markers Gabrd and Gabra4, from Lee & Maguire 2014. The review cites
    electrophysiology papers, which tests whether S3 can follow a two-hop chain.
  - PVT Calb1, from the Clascá 2012 review citing Frassoni 1998. Tests an old review citing old IHC.

## Method

- **S1, same paper:** `snippet_search` with `paper_ids=CorpusId:<cited paper>`.
- **S2, open search:** `snippet_search` with no filter, using gene/protein + nucleus phrasings.
- **S3, citation-targeted:** take the cited works, either from `get_paper(fields=references)`
  or from the `refMentions[].matchedPaperCorpusId` annotations on a returned
  snippet, then run `snippet_search` restricted to those IDs.

Calls ran one at a time with limits of 3–6. Two calls failed with ECONNRESET and were retried.

### Call counts (successful calls; 27 including the 2 retried failures)

| Strategy | Calls | Notes |
|---|---|---|
| S1 | 6 | Hintiryan ×4, Clascá ×2 |
| S2 | 12 | includes 2 exact-quote "find the real source" searches |
| S3 | 7 | 1 `get_paper(references)`, 2 title look-ups to resolve broken references, 4 restricted snippet searches |
| **Total** | **25** | well under the 60-call budget |

## Hit-rate table (useful hit = an accepted candidate that states the assay or gives usable negative evidence)

| Marker / node | S1 | S2 | S3 | Outcome |
|---|---|---|---|---|
| Slc17a6 / ATN exc | no | **yes** (Herzog 2001; Geisler 2007, class-level ISH) | n/a | NEW_PRIMARY_FOUND (medium) |
| Pvalb / AD | no (Hintiryan); Clascá gave a contradicting statement | **yes, contradicts** (Jager 2021; weak: Kim 2017, Cork 2015) | – | CONTRADICTION_FOUND |
| C1ql2 / AV | no | no | no (Phillips 2019 body not indexed) | NOTHING_FOUND |
| Bdnf / AV | no | **yes, contradicts** (Conner 1997, rat ISH+IHC) | – | CONTRADICTION_FOUND |
| Rspo2 / AM | no | no | – | NOTHING_FOUND |
| Tnnt1 / AM | no | no | no | NOTHING_FOUND |
| Pvalb / TRN | n/a | – | **yes** (Martinez-Garcia 2020: IHC+ISH+PV-Cre; Li 2020) | NEW_PRIMARY_FOUND |
| Spp1 / TRN core | n/a | – | **yes** (Li 2020 RNA-FISH) | NEW_PRIMARY_FOUND |
| Gabrd (neg) / TRN | n/a | pointer only | **yes, 2 hops** (Wisden 1992 ISH) | NEW_PRIMARY_FOUND (OCR caveat) |
| Gabra4 (neg) / TRN | n/a | pointer only | candidate unreadable (OCR) | NOTHING_FOUND |
| Calb1 / PVT | no | **yes** (Gao 2023 snRNA-seq) | not completed | NEW_PRIMARY_FOUND |

Per-strategy hit rates:

- **S1:** 0 of 7 markers tried. It never recovered an assay statement, and never even
  recovered the stored passage.
- **S2:** 5 of 9 markers tried, of which 2 were contradictions. The 4 Hintiryan-only
  genes (C1ql2, Rspo2, Tnnt1 and the AD part of Pvalb) found nothing supporting.
- **S3:** 3 of 5 markers tried. All 3 hits were on the review-sourced TRN markers.

Overall: 7 of 11 markers gained at least one usable primary candidate or a contradiction.
Only 5 of 11 gained a usable *supporting* primary source.

## Most important findings

1. **Two ATN markers have contradicting primary evidence.**
   - **Bdnf/AV:** Conner 1997 reports "almost no cellular hybridization or
     immunoreactivity" in rat AV and AM; the BDNF there is in afferent fibres.
   - **Pvalb/AD:** Jager 2021 describes Pvalb+ cells in mouse anterior thalamus as a
     "minor population" of GABAergic interneurons (93.9% of Pvalb+ cells in TC
     regions co-express GABA, at P14). Clascá 2012 itself says "virtually no cell in
     the dorsal thalamus expresses parvalbumin" in rodents.
   - These may be species, age or sensitivity effects, but both assertions need review
     against WMB expression (`TaxonomyDB.expression`) before being treated as defining markers.
2. **Provenance error in the store.** Quote `23594973_a7fbdba3` is attributed to Clascá
   2012 but cites Jager 2016 and Phillips 2018/2019, so it cannot come from a 2012
   paper. A second Clascá-attributed quote (`23594973_c1b76e2f`, PVT Calb1) could not
   be retrieved from Clascá either. The Hintiryan 2025 marker quote (`279797062_7b604467`)
   was not returned by four restricted searches, including one using its own wording.
   That may be an index gap, but it is unverified. ASTA-report-ingested quotes need a
   check that the quote is actually present in the attributed paper.
3. **The C1ql2 AD-vs-AV question was not resolved.** No literature snippet mentions C1ql2
   in any ATN nucleus. The only hit was C1QL3, a paralog, which is strongest in AD
   (an HA knock-in); that is a trap for a careless matcher. Settle C1ql2 with atlas
   expression, not literature search.
4. **Some upgrades are free.** Li 2020, Martinez-Garcia 2020 and Gao 2023 are already in
   `references/thalamus/`. The TRN Pvalb, TRN Spp1 and PVT Calb1 assertions could cite
   these primary papers directly; only a new quote is needed. Martinez-Garcia also
   undercuts the review's "~70% of TRN cells are PV+" scope ("nearly all" by IHC, ISH
   and Cre reporter).

## What worked / what didn't

- **Worked:** S3 on recent reviews that name their primary papers. Each TRN marker took
  2–3 calls and found exactly the right passage, with the assay stated.
- **Worked:** following the `refMentions[].matchedPaperCorpusId` annotations on a snippet.
  This beat `get_paper(references)`: it gives the corpus ID attached to the actual
  citation in context. The Lee & Maguire → Cope 2005 → Wisden 1992 chain took 2 calls.
- **Worked, partly:** S2 for well-studied genes (Vglut2, BDNF, PV). Hits are real,
  but they are often old rat mapping studies, nucleus-level, and frequently *negative*.
- **Did not work:** S1. The snippet index is uneven.
  - For Hintiryan 2025, the body text is indexed, but marker passages never surfaced.
  - For Phillips 2019 (green OA), only the abstract and title are indexed.
  - Figure captions are excluded by design, and caption text is often where assay details live.
- **Did not work:** S2 for rare or atlas-derived genes (C1ql2, Rspo2, Tnnt1). Dense
  retrieval matches the nucleus words, not the gene symbol. Results were dominated by
  ATN connectivity papers (e.g. Jankowski 2013 abbreviation lists, c-Fos counts) and by
  paralogs (C1ql1/C1ql3).
- **Noise:** about 70–80% of S2 snippets were off-target: other regions, other genes, or
  methods sections of unrelated papers. Every accepted hit needed a human-level read.
  Simple "gene and nucleus co-occur" filtering would have accepted several false
  positives, e.g. the C1QL3 knock-in, the Jankowski review list of calcium-binding
  proteins in human ATN, and Kim 2017 by omission.
- **OCR:** 1990s J Neurosci PDFs come back with Greek letters mangled ("6 mRNA" for δ,
  "q mRNA" for several α subunits). Verbatim quotes from them need PDF verification,
  and the Gabra4 candidate could not be used at all.

## Tool gaps

1. **`get_paper(fields=references)` is lossy.** For the Flores 2026 review:
   - Li et al. 2020 came back as `{paperId: null, title: "subnetworks"}`.
   - Martinez-Garcia 2020 resolved to its *Publisher Correction* (corpus 221347034), not the paper.
   - S3 driven purely by the reference list would have searched the wrong paper, or none.
   - Workaround used: `search_papers_by_relevance` on the title, at 1 extra call each.
2. **No figure-caption or supplementary text in snippet search.** This blocks S1 for
   most "what assay was this?" questions.
3. **No per-paper full-text coverage flag.** You cannot tell whether "not found in
   paper X" means "X doesn't say it" or "X's body isn't indexed". This matters for the
   provenance check in finding 2.
4. **No exact-phrase or gene-symbol filter.** Rare gene symbols are not weighted in
   retrieval.
5. **Intermittent ECONNRESET:** 2 of 27 calls.
6. **artl-mcp failed to connect this session.** It was not needed, but full-text or PDF
   fetching would close gaps 2 and 3 and the OCR problem.

## Recommendation

Fold this in, but narrowly. Add a **"marker provenance upgrade" sub-step to
`evidence-extraction`**, triggered per NOT_STATED marker source. Policy:

1. **Review-sourced sources → S3 first.**
   - Locate the review's sentence with a restricted snippet search. This also confirms
     the quote really is in the attributed paper, which would have caught the Clascá error.
   - Read the `refMentions` corpus IDs from that snippet.
   - Run one restricted `snippet_search` over those IDs for "<gene> <structure> <assay words>".
   - Follow at most two hops.
   - Prefer papers already in `references/{region}/` (zero ingest cost).
   - Budget: about 3–4 calls per marker. Expect roughly a 60% hit rate on recent reviews.
2. **Primary-paper sources → do not spend calls on S1** while the index lacks captions
   and supplements. Flag them for a full-text/PDF check instead, once a full-text tool
   is available.
3. **S2 only as a contradiction screen, capped at 2 calls per marker.** Its supporting
   hits are low-specificity. It is good at surfacing negative evidence, which matters
   more: 2 contradictions in 6 ATN markers. Route any contradiction to the curator and
   to an atlas expression check; do not auto-write.
4. **Gate every candidate on a human or LLM read.** Check that the snippet asserts
   expression *in that cell population* and names the assay. Reject co-mentions and
   paralogs. Record `marker_type` from the snippet's own wording, never inferred.
5. **Add an ingest-time quote-presence check** (restricted snippet search on the quote
   text) for ASTA-report quotes. File it as a dev request; it is out of scope for curation.

Cost estimate: about 25 calls covered 11 marker assertions. Applying the policy above
to all 41 NOT_STATED sources is about 100–150 calls, plus curator review time, which
dominates.
