# Triage and release plan — 2026-12-21

Hand-off note written so a fresh session can pick this up if the current one is
force-closed (system updates have been closing sessions on Tuesdays). Read this
first; resume the session that owns a thread rather than redoing its work.

Source: triage session `8b8d8cc0-3f2a-473d-86fc-f199bfe8f97b` (cwd
`evidencell_wt/`), which read the transcripts and git/PR state below. State as
of 21 Dec; `origin/main` has not moved since 6 Dec (#364). Local `main` is 7
commits behind — pull before acting.

## 0. Status of this plan

Housekeeping done 21 Dec: merged PRs and experiment worktrees cleared, archives pushed (§3). Priorities set (§3 intro): WMB + pipeline + domain-calling import first; schema extensions next; NS-Forest and BG deferred. Pending decisions (§6) are the user's.

## 1. Rescue first — work that exists in one place only

- [ ] `ad-calretinin`: 4 unpushed commits (50b8abff, 92568ead, c9a117df,
      98460a3c — Hijazi 2025 ingest, AD CR+/CR− split). Remote stops at eba94584.
- [ ] `spatial-pilot-thalamus`: 1 unpushed commit 7c082895 (registration-shift slides).
- [x] `kg-store-experiments`: `research/kg_store_experiments/` (DuckDB
      KB store: README, build_duckdb.py, bench_duckdb.py) committed and pushed
      as `archive/kg-store-experiments` (4c80f7b5), 21 Dec. Worktree removed.
- [ ] atlas-skills worktree `.claude/worktrees/spatial-colocation-scoring`
      (branch `thalamus-shift`): uncommitted r6 nesting analysis and
      `analyses/thalamus-colocation/domain-calling/` report; stray
      `packages/cell-positions/uv.lock`.
- [ ] `pvt-reingest-238` (15 dirty: PVT node YAMLs, quote JSONs,
      `research/thalamus/20261124_thalamus_report_ingest/`) and
      `pvt-reingest-241` (3 dirty). Probably superseded by 51a498e8; archive
      run dirs if the comparison matters.
- [ ] `evidencell_main` uncommitted: `planning/bg_taxonomy_ingest_plan.md`
      edits, untracked `CL_TERM_PROPOSALS.md`, `inputs/deepsearch/dlBSNT_CRF.md`.
- [ ] Slide decks only in `~/Downloads`: discrete_domains_thalamus.pptx (6 Dec),
      registration_shift_thalamus.pptx (7 Dec), thalamus_example_slides.pptx,
      thalamic-nuclei-priors.pptx and -v2 (8 Dec; origin session not traced),
      thalamus_mappings_summary.pptx / _detailed.pptx (6 Dec).
- Online Claude artifacts (hosted, not at risk; sources noted where known):
  Calling Discrete Cell-Type Domains https://claude.ai/artifact/2TJcnQwsSY4KW4Ww6zjvHe
  (source uncommitted: atlas-skills `domain-calling/`); Nested or Overlapping
  https://claude.ai/artifact/2xxwgV7oTyHrtf7j2AeAEN (r6, uncommitted);
  Discrete or Broad https://claude.ai/artifact/EoiQuvTkpMjsAHQzX7NAj3 (r4, #87);
  Thin Nuclei From Neighbourhoods https://claude.ai/artifact/9u16oUsBihiyXNHFMPJ43i;
  Inside Thalamic Nuclei https://claude.ai/artifact/QqJeUF8NBP1H5zSbvpFFYf;
  Thalamic Type Census https://claude.ai/artifact/21S5L3zCmbvaM3jGFSwL2R;
  AD and AV, Traced Through https://claude.ai/artifact/SGoUGC8XJuUX8DWf68MxMX;
  GABA6, Traced Through https://claude.ai/artifact/GHEZ2uAWmTkASFZnTtS68J;
  dLGN Interneuron Markers in 0872 https://claude.ai/artifact/2d9f8cfW2HMxDTrKR8NZT8;
  Thalamus Cell-Type Coverage https://claude.ai/artifact/EmHXFLS5VLcDCx6YDZnDnm.

DONE 21 Dec: the 13 merged worktrees below were removed with their local
branches; pvt-reingest-238's dirty state was committed to local branch
`archive/pvt-reingest-238` (not pushed) and its worktree removed.

Then remove merged worktrees: anat-heatmap-122, anat-source-298,
at-best-edges, at-consistency-288, at-figure-pcf, at-source-sets-backfill-185,
cell-set-schema-317, ci-batch-validation, ci-pytest-xdist, de-runs-v2-302,
local-de-tool, spatial-cell-positions, thalamus-marker-provenance. And
experiment/scratch once rescued: pvt-reingest-202, -202-v2, -238, -241,
subtype-mockups-183, mock-cell-set-nodes.

## 2. Where things stand

Tooling progressed well and mostly landed (spatial plugin 0.4.0 #364, DE runs
#304, local DE #349, cell-set schema #346, AT figures #365, CI #323/#324,
quote vocab #309, ASTA misattribution fix #315, heat-map #122/#301).

Content written under the old content model is the problem. The 6 Dec
overview session (`135d9bbf`) set the right plan — #363 Phase A first, pause
old-model content, close #350–355/#362 (keep branches), keep building tools,
slides synthesis-only with no KB writes — and it was mostly not followed:
#368 and ad-calretinin wrote more edges, #371 ran batch Stage B, the stack is
still open.

#368 and #362 edit the same 9 thalamus graph files (AD, AM, AV, aPVT, pPVT,
PVT1/3/4, TRN core): they cannot both merge.

## 3. Keep / regenerate / ditch

Rule: content (nodes, quotes, dataset records, AT/DE runs) is durable — keep
and fix. Edges and reports are regenerable — regenerate once with a frozen
pipeline, never hand-patch.

Priorities (user, 21 Dec): catch up on WMB work and stabilise the pipeline,
which includes importing the atlas-skills domain-calling skill. Schema
extensions (#363) come after that import. NS-Forest and BG ingest are low
priority until then.

State as of 21 Dec, evening. Merged, closed and archived items are not listed
(`git branch -r --list 'origin/archive/*'` and the PR history have them).

### 3a. Active — WMB and pipeline

| Item | Call | State | Next |
|---|---|---|---|
| atlas-skills domain-calling skill (#87, #88, + uncommitted r6 and domain-calling files) | Land in plugin v0.5, then import (§7) | User working on it in atlas-skills | Merge #87/#88; release; bump the `spatial-cell-positions` pin in evidencell |
| #319 report format | Merge code only | Open, rebased, mergeable; pilot on `archive/report-format-310-pilot` | Merge; reviewer read of pilot; regenerate reports at freeze |
| #337 verify-quotes | Fix review, merge | Open, mergeable | Decide home vs atlas-skills #82 first (§7) |
| #368 spatial pilot | Split after domain-calling import | Open (draft); 1 commit unpushed (7c082895) | **Push now** (rescue). After import: keep DE run, research, FINDINGS.md; drop `[pilot:spatial-location]` edges; re-derive with the plugin |
| `ad-calretinin` (no PR; stacked on #368) | Keep ingest, regenerate mapping | 4 commits unpushed | **Push now** (rescue). Open a PR for the Hijazi ingest + CR± nodes without the hypothesis edges once #368 is split; file "progressive candidate selection" issue |
| #355 cell-set AT regroupings, DE, review | Harvest AT/DE runs only | Open; base PRs merged or closed | **New PR**: AT/DE run artefacts only; then close #355 |
| #362 thalamus cell-set write-back | Close, keep branch | Open, mergeable | Close; its "Fit" section specs #356–361 |
| #353 Gao, #354 Kapustina (closed) | Regenerate | Closed, branches kept | Re-ingest under #363 rules (author-deposited labels only), reusing GEO metadata; after the schema extensions if they need any |
| #371 map-unmapped batch 1, #273 CL NTR drafts | Regenerate later | Open | Regenerate once the pipeline is frozen (after #370 find-candidates, domain-calling import, #319) |

### 3b. Deferred / low priority

| Item | Why deferred | State | Return when |
|---|---|---|---|
| #363 schema extensions (Phase A) | After domain-calling import | Proposal | Domain-calling skill imported |
| #275 NS-Forest | Low priority until WMB catch-up | Open (draft), ~260 behind main | Re-run ingest on current main rather than rebase |
| #181 BG ingest | Low priority until WMB catch-up | Open (draft), ~400 behind main. Local `bg-ingest-180` holds an unpushed rebase (17 Nov; local is 54 ahead / 3 behind origin); BG plan edit uncommitted on main worktree | Decide rebase vs restart; don't delete the worktree before then |
| `kg-store-experiments` (DuckDB store) | Not on the release path; **likely to return to** | Pushed as `archive/kg-store-experiments` (4c80f7b5); worktree removed | With the KB index plan (`kb_index_plan.md` phases 3–5): `git worktree add ../kg-store-experiments archive/kg-store-experiments` |

## 4. Sequence to an Allen review release

1. Rescue + housekeeping (§1).
2. Import the atlas-skills domain-calling skill (plugin v0.5); then #363
   schema extensions. Freeze pipeline: mapping fixes #357, #370,
   #366, present/absent marker scoring; merge #337 and #319; then freeze the
   report path.
3. Content to the bar per region (§5). Hippocampus + MTL/amygdala closest;
   thalamus after #350–352 and #363 rework.
4. Regenerate per region: `refresh-property-comparisons` → `gen-report-region`
   → curator sample read.
5. Index: `gen-toc CCN20230722` with per-entry status and pipeline version.

## 5. Review-ready bar (per node)

Principle: the remaining errors should be ones Allen reviewers are better
placed to catch (taxonomy-side judgement), not ones our own checks catch.

- Content: `qc-content --strict` clean; verify-quotes run, no wrong-paper or
  unverified quotes; bare-PMID gap (#299) closed for the region; markers have
  gene IDs; no pending/draft flags; `cl_mapping` set; at-coverage resolved or
  explicitly none.
- Mapping: edges from current Stage B (stats stamp present); gen-report
  verdicts written back; listed only with a kept edge ≥ MEDIUM on ≥ 2
  independent evidence lines, or an explicit no-match / ambiguous verdict; no
  pilot caveats.
- Report: regenerated after the above, final format, pipeline version
  stamped; hallucination guard passes; current AT figures (25 still old
  style); curator sample read.
- Index: taxonomy-organised; status per entry (review-ready / provisional /
  no match); nodes below the bar omitted.

## 6. Decisions pending (user)

1. Close #362 and split #368 as above?
2. First release: hippocampus + MTL/amygdala now, thalamus later?
3. Allen-facing form: browsable page (reports + taxonomy index) or tagged snapshot?
4. Go-ahead to push the 5 unpushed commits and put uncommitted work on archive branches.

## 7. PoC → production and roadmap

### Headline: spatial domain finding (user, 21 Dec: "the real leap forward in mapping")

Where it lives now — none of it is in the released plugin (0.4.0 = convert,
score-colocation, census, neighbour-matrix, region-profile, resources) and
none is in evidencell except slide scripts importing it by hard-coded path:

| Piece | Location | State |
|---|---|---|
| r1–r3 census / nuclei / modules | atlas-skills main `analyses/thalamus-colocation/` | merged (analysis, not plugin) |
| r4 discrete vs graded vs broad domains | atlas-skills PR #87 | open |
| r5 registration shift vs real offset | PR #88 (stacked on #87); f63be55 unreviewed | open; #89 refinements |
| r6 nesting (domains not cleanly nested) | worktree, uncommitted | exploration |
| Domain-calling technical report (critique: over-calls discreteness 164/190, threshold rarely decides, edge sharpness set by smoothing, no null model) | worktree `domain-calling/`, uncommitted | design doc for v0.5 |
| evidencell use: AD 2614, PVT AP split, TRN Spp1/Ecel1, GABA5 leakage onto 0469 | #368 research dir + slides | draft |

Promotion path:
1. Land the analyses (#87, #88 after f63be55 review, then r6 + domain-calling
   on a branch stacked on #88) so evidencell can pin a commit, not a worktree.
2. Plugin v0.5: a `domains` command from r4 (+ r5 shift check), hardened per
   the domain-calling critique — null-based thresholds, lengths in cell-spacing
   units / multi-scale, L/R/midline as an optional atlas layer — with evals
   for it and for census / neighbour-matrix / resources. Release, bump pin.
3. evidencell representation: domain results as immutable analysis runs
   (like `kb/de_runs/`), conclusions on atlas nodes, edges only compare
   (design left open in session 13ef863c, 8 Dec) — needs a schema issue.
4. Mapping workflow: location-first / domain step in map-cell-type using the
   pilot's lessons ("location narrows, doesn't choose", near-miss threshold,
   rim/shell test).

### atlas-skills has moved on — evidencell pins and local skills are behind

Merged on atlas-skills main 7 and 16–17 Dec (no local transcripts found for
the 16–17 Dec work — likely cloud sessions; git is the record). Evidencell
pins only `cap-tools` 0.4.1 and `spatial-cell-positions` 0.4.0 as plugins, and
`paper-access` as a Python package at `pkg-paper-access--v0.3.3`.

| atlas-skills | State there | evidencell today | Action |
|---|---|---|---|
| paper-access | 0.6.6: resolves references by parts (#77), check-refs flags unconfirmed candidates (#78), field-by-field chimera judging (#79); #102 availability-report redesign and #126 review open | package pin 0.3.3 (asta-snippets full-text fallback) | Bump pin; see whether check-refs covers the bare-PMID gap (#299) |
| gene-identity plugin | evals, hook fail-open fix (#95), 19 NLM-Gene disputes (#114) | local `.claude/skills/gene-id-curation` | Pin the plugin, retire the local copy once at parity |
| dataset-retrieval (ported from evidencell, #90) + remote-h5ad-obs 0.5.x | L0–L4 evals, benchmark | local `retrieve_dataset.md` (evidencell #369) | Pin the plugin, retire the local skill |
| onto-mapping / map-to-ontology | Uberon benchmark 38/42; CL reference seeded from evidencell's cl-mapping (#58) | local `cl-mapping`, `term-grounding` | Decide one home; avoid two diverging CL guides |
| #82 ASTA quote ingest + verification plugin (seeded from evidencell) | issue only | PR #337 verify-quotes (B1) | **Decide where verify-quotes lives before fixing #337's review findings** — risk of building it twice |
| #24 MapMyCells skill from evidencell | issue | `workflows/annotation-transfer.md` | Later; not on the release path |

Wrapper `../skills/` (not a git repo; its CLAUDE.md, SKILL_SPEC.md,
VERSIONING.md and ontology-mapping plans date from Sep–Oct). The local
atlas-skills `main` checkout stops at 4 Dec (4 untracked items) — the 7 and
16–17 Dec work was done elsewhere; pull before using it. Other atlas-skills
worktrees there are Sep–Oct and off the current plan: `atlas-skills-uberon`
(PR #13, open since Oct), `atlas-skills-dev-survey` (14 dirty),
`-ladder` (1 dirty), `-ontology-advice`, `-supp`, `-wt`; `cap_skills` is on
a detached HEAD 1 commit ahead with no upstream.

Release relevance: paper-access check-refs and the #337/#82 decision feed
the "content checked" bar (§5); plugin swaps belong in the pipeline freeze
(§4 step 2) or after the release, not mid-regeneration.

### Other promotions

- Local DE + AT runs as an evidence step (map-cell-type / gen-report);
  cell-set skills after #363.
- DuckDB KB store (`archive/kg-store-experiments`): likely to return to — a
  queryable generated store fits the "KB lives in a generated DB" principle
  and the KB index plan (phases 3–5 undecided). Benchmarks: 23 MB, ~33 s cold
  build, ~4 s rebuild, ms queries; found the same quote key in more than one
  region's store. Not on the release path.
- `ROADMAP.md` is the April version: rewrite around content model (#363) →
  pipeline freeze → region releases → cell-set/DE → spatial. Drop/mark
  cite-traverse, targeted-search, F1 heat-map. CLAUDE.md cites a missing
  `WORKFLOW.md` and has a mangled `retrieve-dataset` row.

## 8. Thread index — resume with `claude --resume <id>` from the listed dir

| Thread | Session id | Dir | Left at |
|---|---|---|---|
| Triage (this plan) | 8b8d8cc0-3f2a-473d-86fc-f199bfe8f97b | evidencell_wt/ | Decisions §6 |
| Spatial plugin + thalamus pilot | 13ef863c-6ddb-4e9a-a71f-5e74fc6400df | evidencell_main | Mid design: spatial domain facts as immutable runs (no issue yet) |
| AD calretinin ingest | 1053992b-b060-4ac5-a06b-66aca65afab1 | ad-calretinin | Edges written, gen-report not run, unpushed |
| Pilot stack setup | 7242396a-4e4d-425a-ad91-7ca7bab1a17e | spatial-pilot-thalamus | Opened #368 |
| 6 Dec overview | 135d9bbf-b12f-4155-a964-1e31965418fc | evidencell_wt/ | Plan in §2, not executed |
| NS-Forest / DE design | c2ea4c00-54f1-4408-8414-8dc4bcc11a4f | NS-Forest-markers | Wrote queued thalamus cell-set prompts |
| DuckDB KB store | f4e1f7c2-960c-4270-8d7b-a17eebd3e68b | kg-store-experiments (removed; branch `archive/kg-store-experiments`) | Pushed PoC; likely to return to |
| AT figures | 17d8eb73-2c47-4725-990e-4d10175859a4 | evidencell_main | #365 merged; 25 figures old style |
| Ingest lit plan / verify-quotes | 88ff62c3-2ea4-48d6-95be-6c90d7639573 | evidencell_main | #337 review findings unfixed |
| Report format / planning | 58234421-7e1d-4446-a318-9d6728818bcd | evidencell_main | #319 conflicting |
| Heat map | 2c795cbe-c6c3-4fc1-92d7-a8a6ce44a701 | evidencell_main | Done |
| atlas-skills spatial (#65/#66) | e3b6fb41-4431-4525-8ca2-7ea340793838 | atlas-skills worktree spatial-colocation-scoring | Domain-calling report uncommitted; asked "commit stacked on #88?" |
| atlas-skills r6 nesting | d265734e-6cb5-40c9-adc8-7b2a5647778d | same | Uncommitted exploration |
| skills wrapper triage | 8cdc93da-7e33-4cc2-84de-65b50e14d237 | skills/ | Opened atlas-skills #102 (paper-access availability report); open questions undecided |
| skills wrapper triage (21 Dec) | 239bf7d0 | skills/ | Session list only |
