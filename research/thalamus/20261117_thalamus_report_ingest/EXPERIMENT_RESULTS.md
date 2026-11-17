# #202 experiment: PVT_Glut re-ingest under the identify + reconcile workflow

**Branch:** `experiment/pvt-reingest-202`. A scratch branch, never to be merged.

**Workflow under test:** `workflow/ingest-identify-reconcile-202`, built on PR #223's schema questions.

**Baseline:** PR #200, the original ingest of the same PDF (`inputs/deepsearch/PVT_Glut.pdf`).

**Setup:**
- The three KB files #200 touched were reset to their pre-#200 state. #200 added `apvt_crh_neuron` and `apvt_gck_neuron` and enriched `pvt_glutamatergic_neuron`.
- The reference store was left as it was. Step 2 is idempotent, so all 101 quotes deduplicated to existing keys.
- Every subagent step was dispatched with the workflow's prompt verbatim. One deviation, in Step 5 nodes 4–11, is described under Findings.

## Outcome at a glance

| | #200 (old workflow) | This run |
|---|---|---|
| Types proposed | 3: 2 new + 1 enrichment | 11: 10 new + 1 enrichment, 0 duplicate |
| `species` set on new nodes | 0 / 2 | 10 / 10 |
| `synonyms` on new nodes | 0 / 2 | 6 / 10 (the 5 Gao clusters have none in the sources) |
| Subtype relations | prose in notes (`SUBSET OF …`, "the schema has no parent/subtype slot") | 18 structured hypotheses in `ingest_plan.yaml`, each DEFINITIONAL or EMPIRICAL with quote keys |
| Labelled notes headings, new nodes | 9 across 2 nodes | 0 across 10 nodes |
| Mean notes length, new nodes | 1278 chars | 714 chars |
| Unplaced findings (explicit file) | none (went to notes) | 24, in 8 files |
| Hook rejections | not recorded | 0. Every node write passed first time |
| `just validate-all` | pass | pass (117 files) |
| ENRICH of `pvt_glutamatergic_neuron` | rewrite by an off-script agent | +190 / −0 lines; nothing existing changed |

## Like-for-like: the two aPVT types both runs created

| | #200 | This run |
|---|---|---|
| CRF neuron species | null | *Rattus norvegicus* |
| CRF neuron synonyms | none | "aPVTCRF neurons", "CRF positive neurons in the paraventricular thalamus" |
| Crh `marker_type` | TRANSCRIPT (a note says "provisional") | NOT_STATED, which matches the source |
| Gck neuron species | null | *Mus musculus* |
| Gck `marker_type` | TRANSCRIPT | TRANSGENE_REPORTER + TRANSCRIPT, as separate sources |
| Parent relation | notes prose | DEFINITIONAL under `anterior_pvt_glutamatergic_neuron` and `pvt_glutamatergic_neuron`, with quote keys |

The `marker_type` rules from #203 (`NOT_STATED`, `TRANSGENE_REPORTER`) live in the enum value descriptions. The generated slice carried them to the agent unchanged. This was the extra check suggested in the #202 decision comment.

## Findings

1. **What gets proposed as a type changed, and the prompt caused it.**
   - The old Step 1b asked for *classical* cell types. The new Step 3 asks for any type the report characterises.
   - As a result, Gao 2023's five snRNA-seq clusters became `PRIOR_TRANSCRIPTOMIC` nodes (`pvt1_gao` … `pvt5_gao`), and the aPVT/pPVT gradient ends became nodes too. #200 had kept all of these in `SUSPECTED HETEROGENEITY` notes.
   - This is a policy decision for the workflow, not a bug. The schema supports both. #62 (operational variants) and #37 (`proposed_subtypes[]`) bear on it.
   - The prompt needs an explicit rule either way.
2. **The definitional vs empirical split (from #183) worked without help.**
   - The agent marked the Gao clusters EMPIRICAL: they are defined by clustering and reported to fall within PVT.
   - It marked the gradient ends, the marker-defined subsets and the projection-defined subset DEFINITIONAL.
   - It recorded multiple parents (e.g. CRF under both aPVT and PVT) and flagged gradient-pole caveats in `note`.
3. **Unplaced findings cluster into schema gaps.** Grouping the 24 findings:
   - **Afferents / inputs:** ~5 (hypothalamic inputs to Gck+ neurons, VMH input to CRF neurons, CR+ core afferents, DA/orexin/CART fibres). There is no field for inputs; `anatomical_location` covers soma and axon targets only.
   - **Behaviour / function:** ~6 (feeding, reward seeking, approach–avoidance, pain facilitation, passive coping).
   - **Plasticity / pathological physiology:** 2 (increased excitability after nerve injury). Agents correctly kept this out of baseline `electrophysiology`.
   - **Multi-step or inferred projections:** ~4 (vlPAG via CeA; cortical targets inferred from ThalamoSeq, which some agents recorded with `support: WEAK` and others left unplaced).
   - **Graded, unnamed peptides / genes:** ~3.
4. **Agents handle missing evidence honestly.**
   - Fields with no evidence were left empty rather than padded.
   - Inferred NT identity is marked as inferred in each source's `method`.
   - Selection-criterion negatives (Gad1/2 excluded before clustering) are scoped as such.
5. **Inconsistency between Step 5 agents.** Gao's inferred cortical targets were written as `support: WEAK` axon targets for PVT1–4, but left unplaced for pPVT and PVT5. Each choice is reasonable alone, but they need to be consistent. The prompt or the `anatomical_location` question should say how to treat inferred (non-traced) projections.
6. **Prompt gap, now fixed.**
   - A Step 5 agent edited quote `claims` with a Python script, bypassing the pre-edit hook. The shell-write rule was framed around node files only.
   - No damage: the store check found claims-only changes.
   - Fixed in `a7f8abd` on the workflow branch. The prompts for nodes 4–11 in this run already included the fix.
7. **Node ids differ from #200's** (`apvt_crf_neuron` / `gck_apvt_neuron` vs `apvt_crh_neuron` / `apvt_gck_neuron`). Re-ingesting into a KB that already holds #200's nodes would be reconciled by Step 3. But id minting is not deterministic across runs (#154).
8. **`run_quotes.json` repeats quotes**: 101 entries for 56 distinct keys, because the report cites some quotes in several sections. It's harmless, but the Step 2 instructions could deduplicate by key and keep a list of sections.
9. **Schema description conflicts surfaced by the slice**:
   - `PropertySource.snippet` says snippets are "strongly recommended", while the workflow rule is quote keys only.
   - The `prior_cluster_label` description contains text that belongs to `sex_bias`.
   - Both are for the #202 description cleanup.
10. **Cost:**
    - 14 subagent dispatches: Step 2 (sonnet), Step 3 (opus), Step 4 (sonnet), and 11 × Step 5 (opus).
    - About 1.5M subagent tokens in total. Step 5 accounts for about 1.1M, roughly 80–140k per node.
    - Sequential Step 5 took about 25 minutes of wall-clock time.
    - The node count, not the per-node cost, drives the total, so the policy question in finding 1 also decides the cost.

## Run artifacts

| File | Purpose |
|---|---|
| `existing_nodes.yaml` | KB index snapshot at run start (15 nodes) |
| `slice_identity.md`, `slice_properties.md` | Field guidance generated from the schema |
| `run_quotes.json` | Step 2 quote pool |
| `ingest_plan.yaml` | Actions, reconciliation notes, 18 subtype hypotheses, identity-level unplaced findings |
| `cl_mappings.json` | Step 4 artifact |
| `unplaced/*.yaml` | Step 5 findings that fit no field |
