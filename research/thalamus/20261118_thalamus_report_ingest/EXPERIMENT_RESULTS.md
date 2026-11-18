# #202 experiment v2: PVT_Glut re-ingest under PR #223 (schema subset + skills)

**Branch:** `experiment/pvt-reingest-202-v2`, a scratch branch that is never merged. It is based on the PR #223 head (`1c4a336`).

**Setup:** the same as v1 (`experiment/pvt-reingest-202`, `research/thalamus/20261117_thalamus_report_ingest/`).
- The three PVT files were reset to their pre-#200 state.
- The KB index snapshot is identical (15 nodes), and so are the Step 1 outputs.
- Step 2 resolved the same 56 quote keys as v1.
- Every subagent was dispatched with the workflow prompt verbatim. The only addition was a working-directory preamble.

**What changed between v1 and v2:**
- Agents read `schema_subset.yaml` (61 KB, raw LinkML) in place of `slice_identity.md` / `slice_properties.md` (questions, ~41 KB).
- `ingest_phase` tags set the fill order.
- The cleaned descriptions are in place.
- Step 4 follows `.claude/skills/cl-mapping.md`.
- Steps 3 and 5 ground terms with `.claude/skills/term-grounding.md`.

## Outcome

| | #200 | v1 (slices + questions) | v2 (subset + skills) |
|---|---|---|---|
| Types: NEW / ENRICH | 2 / 1 | 10 / 1 | 8 / 1 |
| `species` on new nodes | 0 / 2 | 10 / 10 | 8 / 8 |
| Synonyms on non-Gao new nodes | 0 / 2 | 5 / 5 | 3 / 3 |
| Subtype hypotheses | prose in notes | 18 (9 DEF / 9 EMP) | 9 (4 DEF / 5 EMP) |
| Labelled notes headings, new nodes | 9 | 0 | 0 |
| Mean notes length, new nodes | 1278 | 714 | 775 |
| Unplaced findings (plan + Step 5) | none | 3 + 24 | 3 + 16 |
| `snippet` fields | 0 | 0 | 0 |
| ENRICH `pvt_glutamatergic_neuron` | rewrite | +190 / −0 | +215 / −0 |
| `just validate-all` | pass | pass | pass (115 files) |
| Term check (`validate-terms-file`) | — | pass (checked afterwards) | pass |
| Anatomy terms | UBERON | 55 UBERON, 0 MBA | 27 MBA (mouse nodes), 20 UBERON (rat nodes, broad structures) |
| CL mapping | BROAD CL:4023068 | BROAD CL:4023068 ×11 | BROAD CL:4023068 ×9; notes say why not EXACT |
| Inferred (ThalamoSeq) cortical targets | — | WEAK targets on 4 Gao nodes, unplaced on 2 | AXON_TARGET on all 5 Gao nodes, `method: inferred … not direct tracing` |
| `support` grades used | — | 26 (WEAK / PARTIAL) | 0 |
| Subagent tokens | — | ~1.38M (Step 5: 1.08M / 11 nodes) | ~1.31M (Step 5: 0.99M / 9 nodes) |

## Findings

1. **Anatomy grounding is the clearest effect of the PR.**
   - The anatomical_location description told agents to prefer Allen terms in both runs, yet v1 used no MBA terms at all.
   - With term-grounding's ontology-and-tool table, v2 used MBA terms for the mouse nodes (MBA:149 PVT, and MBA cortical areas for the Gao targets). It used UBERON for the rat nodes (anterior and posterior PVT, CeA, NAc), and every label resolves.
2. **CL step:** v1's prompt named a tool that doesn't exist (`mcp__ols4__get_term`). v2 used the skill's tools and reached the same mappings. Its mapping_notes now say what was searched and why the mapping is not EXACT.
3. **Inferred projections are consistent this time.** All five Gao clusters record the ThalamoSeq-inferred targets the same way. The policy is still undecided, though, so this may be chance; it still needs a rule.
4. **`support` is no longer used.** The description says to omit it when support is implicit, and v2 agents stated "inferred" in `method` instead. Inference is still recorded, but the WEAK grade v1 used for inferred targets is gone. If inferred evidence should be graded, the description has to say so.
5. **Type identification varies between runs (Step 3), independent of this PR.** v2 did not propose the anterior and posterior PVT gradient poles, which v1 made nodes; it recorded them as unplaced ("treated as gradient domains"). The type-proposal prompt is identical in both runs, so the type policy decision (classical only, or any characterised type) also decides how reproducible runs are.
6. **New, minor issue: the plan YAML leaves quote keys unquoted.** `251021326_17100715` is all digits and underscores, so PyYAML reads it as the integer 25102132617100715. Three Step 5 agents flagged it as a typo. The ingest_plan template should quote keys.
7. **Transmitter for the Gao clusters:** v2 records Gao's Slc17a6/7+, Gad1/2− selection as *shown* (as a selection criterion), where v1 recorded it as inferred. This follows the new nt_type description, which says each source's method should state shown vs inferred.
8. **Cost:** about 13k more tokens per Step 5 node for the same nodes (mean 98k → 110k). That is the larger subset plus reading a skill. The total fell only because there were fewer nodes.
9. **A gap in this setup, not the PR:** the pre-edit hook loads its ontology databases from the session's project root (`evidencell_main`), which has none. The term check was therefore silently skipped during both v1 and v2. All 20 node files from the two runs passed `just validate-terms-file` when checked afterwards.
