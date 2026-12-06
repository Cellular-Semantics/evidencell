# Spatial pilot: thalamus — findings so far (steps 1, 2, 5)

Each step is in its own script and summary file here. Inputs and their
provenance are in `inputs/`. Nothing under `kb/` has been changed yet.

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
