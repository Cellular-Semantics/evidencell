# Spatial pilot: thalamus — findings so far (steps 1, 2, 3, 5)

Each step is in its own script and summary file here. Inputs and their
provenance are in `inputs/`. Step 3 is the only step that changes `kb/`: it adds edges and caveats, listed below.

## Do location and annotation transfer agree?

Location (step 1) and annotation transfer (AT, step 5) share no data.

| node | location-first candidates passing the gate | AT best cluster (F1) | position (step 2) | reading |
|---|---|---|---|---|
| AD excitatory | 2613, 2614 | 2614 (0.97) | — | agree: 2614 |
| AV excitatory | 2615, 2616 | 2615 (0.66); 2616 (0.62) | — | agree: AV is split across two clusters |
| AM excitatory | 2674, 2675, 2676 | 2676 (0.56); 2674 (0.44) | — | agree on 2676; markers can't separate them (the node has none) |
| TRN Spp1 core | 14 RT clusters | 1604 (0.86) | 1604 is the only Spp1-high RT cluster, and mid-sheet (depth 0.52 / 0.53) | agree: 1604 |
| TRN Ecel1 shell | 14 RT clusters | 1601 (0.34), spread thinly | all 15 other RT clusters are Ecel1-high; slightly nearer the rim on average (0.22–0.58) | the atlas splits the shell across many clusters: a broad match to that group, not one cluster |
| dLGN relay | none (2650 pending) | 2650 (1.00) | — | the gate is too strict: 2650's Yao purity is 0.736 against the 0.75 threshold |
| dLGN core / shell | none (2650 pending) | 2650 (0.80 / 0.51) | not measurable: one cluster covers both | no cluster-level split in the atlas |
| dLGN interneuron | none | 3798 (0.50), under 0872 (main region SC) | — | the atlas groups these with SC interneurons: a broad match, not a cut |
| pPVT, PVT1 | 2617, 2619, 2621, 2623 | 2621 (0.55, 0.64) | 2621 posterior (AP about 6.5–6.8 mm) | agree: 2621 |
| aPVT, PVT3, PVT4 | 2624, 2626 not passing | 2624 (0.50, 0.73), 2626 (0.67) | 2624 / 2626 anterior (AP about 5.8 mm) | position and AT agree; the location gate fails at the anterior PVT boundary |
| PVT2 | — | 2639 CM-IAD (0.71) | AP about 6.1–6.3 mm | AT lands outside PVT: check the source label |

## Step 3: edges in the main graph

Every pilot-target edge carries a caveat of type `OTHER` whose description starts with
`[pilot:spatial-location]`, giving the location gate, the AT numbers, the
position where measured and the marker-based discovery rank (`step3_tag.py`).
To find, harvest or revert them, filter on that prefix.

- **New edges**, from Stage B in hypothesis mode (`stage_b/`; `find-candidates` output filtered to the agreed clusters):
  - pPVT → 2621 and PVT1 → 2621;
  - aPVT → 2624 and 2626;
  - PVT3 → 2624 and PVT4 → 2626.

  All six have NT, location and positive markers CONSISTENT. AT counts as SUPPORT for PVT1, PVT3 and PVT4, and PARTIAL for pPVT and aPVT.
- **Gad1 discordance.** Gad1, a negative marker on pPVT and aPVT, comes out DISCORDANT: it is detected at a low level in these glutamatergic clusters. Possibly an expression-floor effect; it's a marker follow-up.
- **Existing edges, tagged only:** AD → 2614, AV → 2615 and 2616, AM → 2676, TRN Spp1 core → 1604.
- **Markers agree.** Each agreed cluster is marker-based discovery rank 1, except AV 2615 (2) and aPVT's 2624 and 2626 (3 and 7). For AM, rank 1 comes from region and AT, since the node has no markers.
- **Not done:** gen-report on these edges. Predicate and confidence belong to gen-report, and running it rewrites verdicts on a node's other edges too, so it waits until we decide what to keep.
- **Two problems found along the way:**
  - `emit-stage-b --dry-run` crashes: `yaml.safe_dump` meets a ruamel string in the edge.
  - Discovery needs the anatomy closure (`just build-anat-closure`). Without it, nodes located by UBERON fail with `no such table: anat_terms`.

## Lessons for the method

1. **The strict gate is brittle near its threshold.** 2650 (dLGN relay, AT F1 1.00) misses it at purity 0.736. Report near-misses as near-misses, or lower the threshold.
2. **Rim and shell types are penalised.** A type defined by sitting at a nucleus's edge straddles the boundary as registered, so the gate marks it pending or failing (1601, Ecel1 shell). Sub-zone nodes need position within the nucleus (step 2), not purity against it.
3. **Nucleus boundaries can fail the gate where AT and position agree.** The anterior PVT clusters show this.
4. **Location narrows the field; it doesn't choose.** In partitioned nuclei (AM, RT, PVT) location leaves several clusters. AT and position chose here. Markers can't choose for AV and AM, whose nodes have none.
5. **When the atlas lumps or splits differently from the literature, the answer is a broad or narrow match, not a cut:** dLGN interneurons with SC (0872), and the TRN shell split across many clusters.

## For later

Agreed 2026-12-06: some mappings can be strengthened, and some of the
conflicts above resolved, by revisiting the AT source annotations and by more
research on markers. The cases:
- PVT2 lands on CM-IAD;
- the aPVT location-gate failures;
- the Ecel1 shell split across many clusters;
- AV and AM, whose nodes have no or few markers.

## Open question: what ties AD's projections to an atlas type?

The AD node, "Anterodorsal thalamic nucleus (AD) excitatory projection neuron",
gets "projection" from tract tracing recorded as axon targets:
- retrograde tracing from retrosplenial cortex (PMID:35330554, PMID:39814996; review PMID:30833890);
- AD connections with the postsubiculum, from a review (PMID:33069688);
- rabies tracing from ACC (PMID:35240879).

All of these label cells by nucleus. No source in the KB pairs a projection
label with C1ql2, Htr2a or another cell-level marker. The Htr2a source
(PMID:40957902) puts anterior-thalamic input to retrosplenial cortex and AD's
high Htr2a in one passage, but at the level of the nucleus. So the mapping to
2614 rests on location, markers, DE and annotation transfer, while the
projection identity is inherited from AD as a whole. That matters because the
atlas has two AD clusters (2613, 2614), and the node records connectional
domains within AD (Hintiryan 2025) and graded transcriptional variation
(Kapustina 2024).

To close the gap, look for data pairing retrograde labelling with
transcriptomes or in situ hybridisation (retro-seq, Epi-Retro-Seq, tracing with
FISH for C1ql2, Htr2a or the genes that separate 2613 from 2614).
`lit_ad_projection/` holds the search for such data.

### Search result (lit_ad_projection/; leads only, not yet in the KB)

A literature search turned up two leads that tie AD's projections to cell-level
identity. Both passages were checked in the raw API responses.

- **"Granularity of thalamic head direction cells"** (S2 corpus 282314049).
  - Single AD head-direction cells were labelled juxtacellularly, immunostained for calretinin (CR, Calb2), and their axons followed.
  - CR+ cells in medial AD project to the presubiculum and parasubiculum; CR− cells in lateral AD project to dorsal RSC. This matches Hintiryan 2025's medial and lateral AD domains.
  - It notes that Kapustina 2024 excluded Calb2-expressing cells from AD.
- **Epi-Retro-Seq** (S2 corpus 258464391). Retrogradely labelled TH→RSP neurons fall in one molecular AD cluster (cluster 47). The snippets don't name its marker genes.

The atlas fits the calretinin split:
- Calb2 is 4.85 in 2613 and 0.68 in 2614 (atlas mean), and is differentially expressed for 2613 against 2614 (#31 by logFC, 3.1; run de_run_20261206_wmb_th_atn_clusters_2613_2614_2615_2616).
- Kapustina's AD, with Calb2+ cells excluded, lands on 2614 (annotation transfer F1 0.97).

**Hypothesis:**
- 2614 is calretinin-negative lateral AD, projecting to dorsal RSC;
- 2613 is calretinin-positive medial AD, projecting to the presubiculum and parasubiculum.

Position doesn't settle it: 2613 is slightly more medial than 2614 in Yao, but not in ABCA-1. The AD node's axon targets (RSC, postsubiculum, ACC) would then belong partly to each cluster.

**Next, through the standard ingest path only:**
1. Ingest 282314049 and 258464391 into `references/thalamus/`.
2. Extract their quotes with the evidence-extraction workflow, writing to the AD node from the schema slices (`just schema-subset`).
3. Then decide whether AD should split into two subtypes, with calretinin (Calb2) as the distinguishing marker.
