# Mapping synthesis and evidence quality — planning

*2026-12-03 · Discussion thread following review of PR #295
(`content/thalamus-de-atn-supertypes`: ATN DE panel run, DE marker citations,
regenerated ATN + TRN reports).*

Four connected threads:

1. Report readability — short term, template-level (§1).
2. Family-level consistency across edges and nodes (§2).
3. Reliability of marker assertions (§3).
4. Integration of non-transcriptomic modalities — morphology, projection,
   ephys — via multimodal data or marker bridges (§4).

Suggested order: §1 → §2 (mechanical layer) → §3 → §4. Rationale at the end.

---

## 1. Report refactor (short term)

Tracked as [#310](https://github.com/Cellular-Semantics/evidencell/issues/310).
Summary of the problem and target here; the detailed plan lives in the issue.

### Problems seen in the PR #295 reports

Using `anterodorsal_thalamic_nucleus_excitatory_neuron_summary.md` as the
worked example (the content is sound; the presentation isn't):

- **Same fact, many homes.** The Htr2a DE result appears in the classical
  details fold, the Results opener, a standalone DE section, the 0641
  candidate block, Methods and the verdict YAML — six places.
- **DE is a bolt-on section**, not part of the marker argument. Cells of the
  DE table are prose ("logFC 6.75, rank 45 by logFC; not in the top 200 by
  score").
- **The Evidence support table is empty of signal** — every row reads
  `ATLAS_METADATA · PARTIAL · atlas-internal`.
- **Non-transcriptomic data are a disclaimer.** The Location note explains
  what MERFISH can't see; projection / morphology / ephys facts held on the
  node are not presented as evidence. Epi-Retro-Seq (projection + seq: RSP-
  projecting thalamic cells in an AD-annotated cluster) is cited only as
  "soma location".
- **Verdict YAML blocks sit in the reader-facing body** (~200 lines of the
  AD report).
- **No up-front summary.** A reader has to reach the Results opener (and the
  Discussion) to learn the answer.

### Target structure

Abstract → Introduction (cell type + properties; available data) → Results
(the mapping) → Discussion → Methods (fold) → References. Supporting quotes
stay in `<details>` folds wherever relevant. See #310 for section-level
spec, the facts-file additions needed, and implementation surfaces.

---

## 2. Family consistency pass

### Motivation

Edges are generated and judged one classical node at a time. Nothing checks
that the edges of related nodes (parent/child, siblings) tell one consistent
story. In the ATN family on PR #295 (`anterior_` parent; `anterodorsal_`,
`anteroventral_`, `anteromedial_` children):

| Pattern | ATN instance |
|---|---|
| Parent targets don't cover children's targets | AD → 0641 `exactMatch`, but the ATN parent has no edge to 0641 (only 0642, 0662) |
| Stale sibling edges | AV keeps LOW `UncertainRelationship` edges to 0641, 2613, 2614 — now claimed MODERATE by AD. AV's Stage B predates AD's report |
| Supertype/child-cluster inconsistency | AV → 0642 `closeMatch`, but 0642's clusters 2615/2616 are LOW uncertain from both AV and the parent |
| Marker points at a sibling's target | C1ql2 is a lit marker on AV; atlas metadata lists C1ql2 as a defining marker of 0641 (AD) and 2613 |
| Boundary spill | 16% of 2613's registered somata in AV |

Atlas nodes claimed MODERATE by two lit nodes are, here, only parent + child
(0642, 0662) — consistent. Sibling collisions exist only at LOW / REFUTED.
That will not hold in denser families (dLGN, PVT, hippocampal interneurons).

### Design — two layers

**Layer A: mechanical checks (code, deterministic).**
Input: a *family* = a set of classical nodes closed under their lit-to-lit
links (is_a / part_of / lit-to-lit edges), all their mapping edges, and the
atlas taxonomy hierarchy. Output: a findings file. Checks:

1. **Claim table** — every atlas node targeted by ≥1 family member, with each
   claimant's relationship + confidence.
2. **Parent coverage** — for each parent P and child C: every non-REFUTED,
   ≥MODERATE target of C is equal to, or a descendant of, some target of P.
   (Flags the missing ATN → 0641 edge.)
3. **Sibling exclusivity** — if sibling A holds `exactMatch`/`closeMatch` to
   X, sibling B's non-REFUTED edges to X or its descendants are flagged
   stale or conflicting.
4. **Hierarchy coherence on the atlas side** — supertype mapped close/exact
   while its clusters are left Uncertain; or clusters claimed by a node that
   does not claim (or is not the child of a node that claims) their parent.
5. **Unclaimed atlas siblings** — atlas nodes under the family's common
   supertype/subclass that nobody claims (candidates for missing lit types
   or for "atlas-only" subtypes).
6. **Family marker matrix** — rows = all lit markers on family members (with
   their source reliability, §3); columns = the family's mapped targets;
   cells = atlas expression + DE rank where a DE run exists. Highlights
   markers whose expression peak lies in a sibling's target (C1ql2).

Must go through the node access path (`node_lookup.get_node()` / KB index),
not open graph files itself (node access principle 6). Report-only; exits
non-zero on any check-2/3 finding so it can gate a region sweep.

**Layer B: family synthesis agent (workflow).**
A new orchestrator (`workflows/family-synthesis.md`), run after the
members' gen-reports. Reads Layer A findings + members' reports + facts.
Produces:

- `reports/{region}/families/{family_id}.md` — the consistent picture
  ("ATN = 0641 ∪ 0642 ∪ 0662; AD exact, AV close, AM close; parent is a
  union"), with the family marker matrix rendered, and a list of
  inconsistencies with proposed resolutions.
- A proposed-edits file (edges to add / refute / re-predicate;
  `reconciliation_note` text per edge). **Never writes edges directly**;
  [GATE] curator approval, then edits are applied by the members' next
  gen-report run or a small apply step.

Open questions:
- How is a family declared — derived from lit-to-lit links, or a curated
  family list per region? (ATN has explicit parent/child; TRN core/shell/
  parent likewise. Others may not.)
- Should Stage B for a node consult siblings' verdicts (avoid emitting stale
  edges), or is post-hoc detection enough?
- Where do family-level conclusions live in the KB (not only in a report)?
  A family node? `reconciliation_note` on each edge?

---

## 3. Marker assertion reliability

### What exists

`MarkerSource.marker_type`: PROTEIN / TRANSCRIPT / TRANSGENE_REPORTER /
NOT_STATED. Across `kb/graphs/thalamus/` on PR #295: TRANSCRIPT 62,
NOT_STATED 41, PROTEIN 14, TRANSGENE_REPORTER 8.

In the ATN family every literature marker except Htr2a is NOT_STATED only
(Pvalb, C1ql2, Bdnf, Rspo2, Tnnt1 from one pending Hintiryan 2025 quote;
Slc17a6 from a review; Sox2/Cadm1 from embryonic scRNA-seq). Tnnt1 and Htr2a
now additionally carry DE citations.

### What's missing

1. **Identification basis** — how the *source* identified the cells it
   reports on as this type. Candidate values: ANATOMICAL_DISSECTION,
   IN_SITU_POSITION (marker measured in situ with soma position known),
   RETROGRADE_LABEL, GENETIC_DRIVER, CLUSTER_ANNOTATION (author's label on
   their own sc/snRNA-seq clusters), MULTIMODAL (patch-seq, Epi-Retro-Seq),
   REVIEW_ASSERTION, NOT_STATED. Today this survives only in free-text
   `method` / `scope`.
2. **Primary vs secondary** — whether the source reports its own data or
   restates others'.
3. **A derived reliability tier** per source, and an aggregate per marker,
   combining (1), (2) and `marker_type`. Roughly:
   - Tier 1: TRANSCRIPT, primary, identification by in-situ position or
     multimodal (e.g. RNAscope in identified nucleus; MERFISH).
   - Tier 2: PROTEIN primary with in-situ identification; TRANSCRIPT from
     cluster annotation or dissection (contamination risk).
   - Tier 3: TRANSGENE_REPORTER (cumulative/ectopic expression risk).
   - Tier 4: NOT_STATED, REVIEW_ASSERTION.
   DE citations are evidence about the atlas side, not about the classical
   type, and stay out of the tier (they already cannot stand alone).

### Use

- **Contradiction protocol** (`gen-report.md` § "Marker contradiction
  protocol"): when papers disagree, or literature disagrees with the atlas
  (C1ql2), the higher-tier source wins by default and the report says why.
- **Report marker table** (§1): tier shown per marker.
- **Stage A scoring**: optionally weight markers by tier.
- **Curation targeting**: list markers resting only on Tier 4 → priority for
  primary-evidence harvest (below).

### Schema change

(1) and (2) are new `MarkerSource` slots → **schema discussion required**
before implementation (CLAUDE_dev.md § Schema changes). Before proposing,
trial the rubric: have an LLM classify existing thalamus sources from their
`method` / `scope` / quote text, and measure how often a curator agrees.

### Source species and orthology

Source species is free text in `scope`. Cross-species genes are matched by
symbol (`PINNED_SYMBOL`), not orthology, and rat sources on mouse nodes
assert orthology implicitly. The rubric needs both structured:

- **Source species:** structured on `MarkerSource`, tracked in #246.
- **Ortholog relation:** read from pinned tables, tracked in #311
  (rat ↔ mouse; mouse ↔ human aligned with Allen; BICAN for the primates).

A contradiction that crosses species (Conner 1997, rat, against a mouse
claim) is weighed knowing both. It is never resolved by a count of sources.

### Testing markers on annotated source datasets

The single-cell datasets we already retrieve for annotation transfer are
annotated by their authors, and those annotations are the classical type's
correspondence (`at_source_sets`: dataset + label). The same data can test a
literature marker directly, without going through the atlas:

- **Within-dataset expression / DE.** For the source cell set (e.g. a
  dataset's "AD" label), compute mean expression, % detected and DE against
  its sibling labels in the same dataset for every marker on the classical
  node. This is a check on the literature claim that does not depend on
  the WMB mapping being right.
- **Multimodal datasets are the strongest case.** In patch-seq,
  Epi-Retro-Seq or projection + seq data the cells are identified by the
  property that defines the classical type (firing pattern, morphology,
  projection target). A marker present in those cells is TRANSCRIPT
  evidence with MULTIMODAL identification: Tier 1 under the rubric above.
  This is where marker ↔ definition links are tested most directly.
- **Two-way diagnostic.** If a source label lacks a literature marker, either
  the marker claim is weak or the label (or its correspondence to the
  classical type) is. Seen together with AT results, this separates the
  two:
  - the marker is absent in the source set *and* in the AT target → the
    marker claim is the problem;
  - the marker is present in the source set but absent in the target → the
    mapping is the problem.
- **Bridging.** A marker confirmed in a multimodal cell set *and* shown to
  be specific in the atlas target is exactly the MARKER_BRIDGE of §4.

Storage follows the run-store pattern: within-dataset DE is a DE run on the
source dataset (`kb/de_runs/`, cell set = dataset + labelset + label;
`de_runs.canonical` already handles typed cell-set specs). Expression
summaries need a defined home. Today that is the open
EXPRESSION_COMPARISON importer gap (cap_skills#12); for non-CAP datasets it
is a local computation from the retrieved h5ad. A marker then cites the run
via `MarkerSource` (`evidence_type: DIFFERENTIAL_EXPRESSION`, cell_set on
the *source* dataset). Per the DE rule, it still needs a literature source
alongside, and it raises that source's credibility rather than replacing
it.

This works best once external cell sets are nodes (§4): markers, DE and
expression are properties of the cell-set node with the run as their
source, and the classical node reaches them through its correspondence
link. That fits node access principles 1 and 3: the facts live on the
stable cell set, not on a mapping edge. Until then, the lookup is by key
(`at_source_sets` → dataset + label → `de_runs.lookup`).

Candidates in the current KB: the Kapustina 2024 ATN dataset (GEO:GSE227627;
no per-cell labels deposited, so ATN-level only), Epi-Retro-Seq (thalamic
RSP-projecting clusters), and any patch-seq sets already used for AT in
hippocampus / cortex. First step: list `at_source_sets` across the KB by
dataset modality and label granularity, to see where this is feasible.

### Harvesting primary evidence for NOT_STATED markers

Many NOT_STATED sources came in under the older ASTA ingest, which took
markers from deep-research report statements and reviews. Strategies:

- **S1 same-paper methods** — search the cited paper's own text for the
  assay (may upgrade the existing source, not add one).
- **S2 open search** — ASTA snippet search for marker × cell type.
- **S3 citation-targeted** — for a cited review, restrict snippet search to
  its references to find the primary source of the claim.

**Experiment (2026-12-03)** run on the ATN NOT_STATED markers plus a few
review-sourced thalamus markers. Results:
`research/thalamus/marker_primary_evidence_experiment_20261203/` — see
"Experiment results" below once complete.

#### Experiment results

Full detail: `research/thalamus/marker_primary_evidence_experiment_20261203/`
(`README.md`, `findings.yaml`; added in PR #315).

**Follow-up (2026-12-03, PR #315).** The investigations that followed found
that the Hintiryan quote behind Pvalb / C1ql2 / Bdnf / Rspo2 / Tnnt1, and 11
of the 12 quotes filed under Clascá 2012, are not in those papers. Our ingest
resolved the citations correctly; the ASTA reports filed the text under the
wrong papers. PR #315 removes the five ATN markers, re-sources Slc17a6, and
marks the 20 quotes `superseded`. Ingest-side prevention: #266 and
Cellular-Semantics/atlas-skills#82. 25 ASTA calls, 11 marker assertions; no KB
writes. Every candidate below still needs curator review before ingest.

| Outcome | Markers |
|---|---|
| New primary source | ATN Slc17a6 (Herzog 2001, Geisler 2007: ISH, all thalamic nuclei, not ATN-specific); TRN Pvalb (Martinez-Garcia 2020: IHC + ISH + PV-Cre; "nearly all cells", against the review's ~70%); TRN Spp1 (Li 2020, RNA-FISH); TRN Gabrd negative (Wisden 1992, ISH; garbled Greek letters, check the PDF); PVT Calb1 (Gao 2023, snRNA-seq) |
| Contradiction | Bdnf / AV: Conner 1997 (rat) finds almost no cell-body BDNF mRNA or protein in AV or AM (fibre staining only). Pvalb / AD: Jager 2021 (P14 mouse) finds Pvalb+ cells in thalamocortical regions to be GABAergic interneurons; Clascá 2012 says virtually no rodent dorsal-thalamus cell expresses Pvalb |
| Nothing found | C1ql2, Rspo2, Tnnt1 (ATN); Gabra4 (unreadable snippet). No literature places C1ql2 in any ATN nucleus, so C1ql2 AD-vs-AV rests on atlas data and the pending Hintiryan quote |

Strategy hit rates: S1 same-paper methods 0/7 (never recovered an assay
statement, or even the stored passage); S2 open search 5/9 with something
found, 2 of them contradictions, but roughly 70–80% of snippets off-target;
S3 citation-targeted 3/5, all TRN. S3 works best by following the citation
links on a returned snippet rather than the review's full reference list.

**The contradictions show why reliability tiers are needed, not just how many
sources there are.** Each needs weighing, not mechanical resolution:
- Conner 1997 is rat, Hintiryan 2025 is mouse.
- Jager 2021 is P14 and about Pvalb+ *cells* in general, while atlas Pvalb
  transcript in the AD supertype 0641 is 1.06 (and 5.77 in 0654). So
  low-level Pvalb transcript in glutamatergic thalamic types and absence
  of PV-immunoreactive relay cells can both be true.
- The Hintiryan marker quote that Pvalb, C1ql2, Bdnf and Rspo2 rest on
  (`279797062_7b604467`) could not be found in the paper. That fits the
  node notes already flagging other Hintiryan passages as not found.

This is a case of choosing a side on evidence of different kinds (protein
vs transcript, species, age), exactly the "which side to take" problem
this section is meant to solve.

**Provenance problem (separate from markers).** Quote `23594973_a7fbdba3`,
attributed to Clascá 2012, cites papers from 2016–2019, so it cannot come
from that paper. A second Clascá quote (`23594973_c1b76e2f`) could not be
retrieved either. This is the problem #266 (sentence-level quote
verification at ingest) targets. The pending Hintiryan quotes look like the
same class of problem.

**Tool gaps:**
- `get_paper(references)` is lossy: missing IDs, and resolution to a
  Publisher Correction.
- Snippet search excludes figure captions and supplements (where marker
  assays often live).
- Some papers have only the abstract indexed, and there is no flag for
  full-text coverage.
- There is no exact gene-symbol matching.
- artl-mcp was unavailable this session; full-text retrieval would likely
  have helped S1.

**Recommendation:** a capped "marker provenance upgrade" step, in
evidence-extraction or the #293 ingest umbrella:
- for review sources, run S3 first;
- run S2 only to screen for contradictions;
- drop S1 until a full-text tool (artl-mcp, or the PMC OA XML) is wired in;
- have a curator review every candidate.

Three of the upgrades (Li 2020, Martinez-Garcia 2020, Gao 2023) cite
papers already in the thalamus reference store and only need new quotes.

---

## 4. Multimodal integration

### Current state

Node properties hold the content (ATN: projections in `morphology`,
head-direction cells in `electrophysiology`, AD1/AD2 and AV1–3 projection
types). gen-report's structure only requires soma location; other modalities
appear as a disclaimer or not at all.

### Target

Every report has a fixed **"Other modalities"** block (Introduction →
Available data, and Results where a bridge exists). Per modality, a bridge
status to the atlas target:

| Bridge | Meaning | Example |
|---|---|---|
| DIRECT | The modality was measured on cells with a transcriptome mapped to the target (patch-seq, Epi-Retro-Seq, projection + seq) | Epi-Retro-Seq RSP-projecting cluster → AT onto WMB → 0641 / 0642 |
| MARKER_BRIDGE | The modality was measured on cells identified by a marker / Cre line whose expression is specific to the target (Tier ≤ 2 marker, §3) | Morphology of Htr2a-Cre AD neurons, if Htr2a is 0641-specific among thalamic types |
| ANATOMICAL | Only shared soma location links them | Head-direction cells in AD → 0641 by nucleus |
| NONE | No link | — |

The marker bridge depends on §3 (reliability) and on atlas specificity (the
DE run tells us whether the marker is specific among siblings).

### Cell-set nodes

The DIRECT row becomes structural once external transcriptomic cell sets
are nodes (`planning/at_linking_proposal.md`): an Epi-Retro-Seq cluster node
carries its projection target as a property with sources, links to WMB by
AT, and can be probed for markers / DE (see §3 "Testing markers on
annotated source datasets"). Facts then reach the atlas node via
correspondence links rather than via a report paragraph (node access
principles 1, 3, 4).

Interim: gen-facts gathers modality properties from the node and its
at_source_sets, and gen-report classifies the bridge per modality.

### Figures

Modality bridges, the family marker matrix (§2) and within-dataset marker
checks (§3) all produce figures. They slot into the report's figure registry
(#310: a fixed slot per evidence type, sidecar-grounded captions), so new
figure types don't force a report re-layout.

---

## Order and rationale

1. **Report refactor** — cheap, visible, template + gen-facts changes; no
   schema change. Also creates the "Available data" and "Other modalities"
   slots that §3 and §4 later fill properly.
2. **Family pass, Layer A** — finds real errors now (missing parent edge,
   stale sibling edges). Layer B after Layer A has run on two families
   (ATN, TRN).
3. **Marker reliability** — rubric trial → schema proposal → harvest step;
   in parallel, a feasibility list of AT source datasets where markers can
   be tested within-dataset. Feeds the contradiction protocol and the
   family marker matrix.
4. **Cell-set nodes + modality bridging** — follows the AT linking proposal.
