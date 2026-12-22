# THALMANAC spatial domains — exploration notes (2026-12-21)

Exploratory only; nothing here writes to `kb/`.

## Source

- Email from Meghan Turner (Allen), 2026-12-21: `~/Downloads/Re- THALMANAC data [EXT].pdf`.
- Code Ocean capsule: https://codeocean.allenneuraldynamics.org/capsule/8437936/tree/v5
  - `/data/merfish_638850_spagcn` — parquet holding an AnnData: per-cell SpaGCN domain
    calls (~35 domains, ids 0–34) for the ~80k thalamus cells of MERFISH-C57BL6J-638850.
    Index `cell_label` = ABC Atlas cell ids for that specimen.
  - `/code/6_view_spagcn_results.ipynb` — plots domains, relates each domain to CCF
    structure(s) via the specimen's existing CCF labels (similarity-index heatmap, CCF
    nucleus × domain; in the email).
- Paper: Turner et al. 2025, bioRxiv 10.1101/2025.09.30.679413 — already in
  `references/thalamus/papers/282311854.json` and cited on 5 thalamus graphs.
  Related: Sun et al. 2025/2026 (SAC consensus on the same thalamus MERFISH data) notes
  that CCF registration misaligns nucleus borders (VPM example) and that spatial-domain
  borders track marker expression better.

## Status

- Downloaded. The capsule's data assets are public on `s3://aind-open-data/`:
  - SpaGCN: `merfish_638850_spagcn_2025-08-02_00-40-26/` (Code Ocean asset
    50508777-…; code https://github.com/AllenNeuralDynamics/thalamus-merfish-spaGCN @ a9af7f2)
    → local copy `conf/spatial/thalmanac/<same prefix>/` (gitignored).
  - Route found via the app's internal API: `GET /api/capsules?slug=8437936&version=5`
    lists attached assets; `GET /api/datasets/{id}` gives each asset's S3 bucket/prefix;
    `/api/datasets/{id}/folder` lists files.
  - Other v5 assets not yet fetched: `merfish_638850_nsf`, `KimLabDevCCFv001[_resampled]`,
    `KimLabDevCCFv1`, `CCF-templates-resampled`. v1 also had a `realigned` asset
    (6d6baa10-…) — possibly the section-realigned CCF labels; worth checking.
- `spagcn_predicted_domains.parquet`: plain DataFrame (not AnnData), index `cell_label`,
  38,137 cells, columns `res1pt4` (33 domains), `res1pt0` (29), `res0pt7` (20).
  Fewer than the paper's 80,170 — probably a subset (neurons only?); confirm.
- Join: 38,137 / 38,137 ids match the converted 638850 h5ad; sections .30–.45
  (14 sections), all with CCF coords; 319 WMB clusters.
- Join target already exists: specimen 638850 is `spatial/yao2023-wmb-merfish`;
  converted h5ad (3.74M cells; obs `cell_set_accession`, `section_id`,
  `parcellation_index`; obsm `spatial`, `spatial_ccf`) at
  `~/Documents/GitHub/skills/atlas-skills/datasets/data/converted/yao2023-wmb-merfish.h5ad`.
  So domain ↔ WMB cluster ↔ CCF coordinate is a plain index join on cell id.

## Uses for evidencell

1. **Registration-independent anatomy for atlas types.** For each WMB cluster in
   thalamus, compare its distribution over CCF nuclei (registration-derived) with its
   distribution over SpaGCN domains (expression+position derived). Where domain purity is
   high but CCF purity is low, the CCF label is blurring a real boundary. This targets the
   spatial pilot's finding that rim/shell types are penalised by the nucleus-purity gate
   (`spatial-pilot-thalamus: research/thalamus/spatial_pilot_20261206/FINDINGS.md` §2).
2. **Domains as a small dataset taxonomy (#317 pattern).** Author spatial clusters are a
   CLUSTER labelset → `kb/taxonomy/thalmanac-spagcn/` terms `thalmanac-spagcn:{domain}`,
   with the domain → CCF nucleus similarity as the stated correspondence. Gives classical
   nodes an anatomical anchor that is not a CCF mask. Needs a dataset record and a check
   that spatial (not transcriptomic) clusters fit the schema; schema questions → dev issue.
3. **Sub-nuclear structure.** Several nuclei split across domains in the heatmap (e.g. MH
   over ~4 domains; PVT over 2). Evidence for sub-zone classical nodes (MH sub-zones,
   anterior/posterior PVT; the pilot's PVT AP-gradient table) beyond single-nucleus labels.
4. **Masks in CCF space (what was originally asked for).** Not supplied, but derivable:
   per section, domain polygons/alpha shapes from cells' `spatial_ccf` coords; or a
   voxelised majority-domain volume. Lets literature claims "X in nucleus N" be tested
   against a domain-refined N.
5. **Stage B / co-location scoring.** Offer domain membership as an alternative region
   column to `score-colocation` (plugin change → atlas-skills, not this repo).

## First steps once the parquet is local

1. Load parquet → AnnData; check `obs` columns, domain count, overlap with the converted
   h5ad's ids (expect ~80k / 80,170).
2. Reproduce the CCF × domain similarity matrix from the converted h5ad
   `parcellation_index` (sanity check vs email figure).
3. Cluster × domain and cluster × CCF-nucleus contingency for the thalamus WMB clusters;
   rank clusters by (domain purity − CCF purity).
4. Pick 2–3 cases tied to existing KB nodes (TRN rim/core 1598 vs 1604; AD 2613/2614;
   PVT) and see whether domains change the anatomical verdict.

## Results, first pass (2026-12-21) — `explore.py` → `out/`

Run from the atlas-skills `spatial-colocation-scoring` worktree's
`analyses/thalamus-colocation/` (imports its `common`, `r4_discrete`; reads
`results/r4_discrete.json`). Command in the script docstring. Resolution `res1pt4`.

**The subset is neurons only, one hemisphere.** All 38,137 cells are neuronal (vs 37% of
the other cells painted with the same thalamic/ZI structures in those 14 sections); 25% of
those cells are in it. Domain calls cover one hemisphere only.

**Domain ↔ CCF (fig1, `nucleus_domain_jaccard.tsv`).** Clean 1:1 matches: AD↔25
(Jaccard 0.86), LH↔24 (0.63), LGd↔10 (0.60), VPM↔0 (0.59), ZI↔4, AV↔16, PF↔7, RE↔19,
RT↔3 (0.47). Lumped: VPM+VPL → 0; PO+MG → 1; CM/IAD/CL/PCN/PVT/MD spread over midline
domains 2, 5, 14. Split: MH → 13, 20, 29, 32 (medial habenula subdivided).

<img src="out/fig1_jaccard.png" alt="CCF structure vs SpaGCN domain, Jaccard" width="560">

**Per cluster (fig2, `cluster_purity.tsv`).** 128 clusters with at least 50 cells. Median
share in the top CCF structure is 0.66; median share in the top domain is 0.69. The domain
confines a cluster better for 56% of them.
- Largest domain gains are midline/intralaminar types (CM-IAD-CL-PCN Sema5b, PF Fzd5,
  PVT-PT Ntrk1 Glut_4, RE-Xi). These mostly reflect domains 5/7 *lumping* several small
  nuclei, not registration error. Don't read the gain as "CCF is wrong" without checking
  domain size.
- Largest losses are MH Tac2 clusters: they are 100% in MH but split across MH
  sub-domains. That is sub-nuclear structure, not a failure.
- Cases that look like registration error (the domain fits, the CCF label doesn't):
  2616 AV (CCF 78% → domain 100%), 2649 VPM (65% → 83%), 2650 LGd (84% → 96%).

<img src="out/fig2_cluster_purity.png" alt="Cluster confinement: top CCF structure vs top SpaGCN domain" width="480">

**Section maps (fig3)**, sections .33, .38, .43. Left: colour = domain, lines = CCF.
Right: colour = CCF, lines = domain. The CCF outlines are majority labels of the
registered cells, smoothed on a 20 µm grid.

<img src="out/fig3_sections_ccf_vs_spagcn.png" alt="Sections .33/.38/.43: SpaGCN domains vs CCF structures" width="640">

**Against our discrete domains (fig4).** Eight discrete r4 types, one per nucleus. In
each panel: our domain in orange, the type's top SpaGCN domain in teal, the CCF structure
dashed.
- AD 2614, LH 2608 and VPM 2649: all three outlines agree closely.
- AV 2616: our domain and the SpaGCN domain both sit inside the CCF AV outline, which is
  shifted. This is the registration-shift pattern from r5.
- MH 2586: our domain picks out one MH sub-zone, the same scale as the SpaGCN MH
  sub-domains.
- RT 1604: our domain follows the RT sheet; SpaGCN domain 3 takes only part of it.
- PVT 2621: its cells fall across two SpaGCN domains.
- Orange outlines with no cells are the type's domains in the other hemisphere, or in an
  adjacent patch.
- The "in our domain" % comes from r4 and covers all sections and both hemispheres.

<img src="out/fig4_our_domains_vs_spagcn_ccf.png" alt="Our discrete domains vs SpaGCN vs CCF" width="640">

### Open / next
- Measure how much a domain lumps (number of CCF structures per domain, its size), so the
  "gain" stops rewarding lumping. For example, use Jaccard of a cluster against a region,
  not purity.
- Agreement between our r4 domains and the SpaGCN domains, for every discrete type, not
  only the eight hand-picked ones (for example the IoU of the domain masks). Does the r5
  shift estimate agree with the CCF-vs-SpaGCN offset?
- Fetch the other assets: `merfish_638850_nsf` and the possible `realigned` CCF.
- Use for evidencell: a domain-based anatomy check for Stage B / `score-colocation`; MH
  and PVT sub-zone nodes.

## Interactive: SpaGCN layer on report 6 (2026-12-22)

The "Nested or Overlapping" app (https://claude.ai/artifact/2xxwgV7oTyHrtf7j2AeAEN) now
has a SpaGCN toggle (off / 0.7 / 1.0 / 1.4), drawn over our discrete domains and the CCF
nuclei. Code in atlas-skills, branch `thalamus-shift`, `analyses/thalamus-colocation/`
(uncommitted): new `r6_spagcn.py <parquet>` → `results/r6_spagcn.json`; `build_pages.py`
merges it into the page when it exists; `pages_src/r6.html` adds the control, the dashed
outlines and the S# labels.
