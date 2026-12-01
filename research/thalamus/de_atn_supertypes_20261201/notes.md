# DE between the WMB anterior thalamic nucleus supertypes: marker check for the ATN nodes

2026-12-01, evidencell_6, branch `content/thalamus-de-atn-supertypes`. First real use of
the DE run store (#284–#286). No node files are edited here: evidencell_3 has an open branch
on the three ATN children (Kapustina per-nucleus AT). This feeds that PR's gate and the
later gen-report.

Files here:

- `marker_check.py`: reads the 18 runs and `TaxonomyDB.expression()`, and writes `marker_check.tsv`
  (every node marker plus context genes, with ranks in all 18 runs and the mean expression).
- `cap_pct_detected_crosscheck.tsv`: CAP `cap expression` % of cells detected, as a cross-check only.
- `proposed_marker_sources.yaml`: the drafted DE-cited `MarkerSource` entries, ready to apply.

## Runs stored

Dataset: <https://celltype.info/project/803/dataset/2365>. This is "Whole Mouse Brain Taxonomy,
Thalamic excitatory neurons": 115,401 cells, labelset `supertype` with 35 labels, confirmed
with `cap datasets` and `cap labelsets`. Settings: `cap degs` (cap-client 0.4.0), `--limit 200`,
`--max-pvalue 0.01`, `--seed 42`. Imported with `--taxonomy-id CCN20230722`.

| supertype | accession | subclass | cells |
|---|---|---|---|
| 0641 AD Serpinb7 Glut_1 | CS20230722_SUPT_0641 | 147 AD Serpinb7 Glut (only supertype) | 720 |
| 0642 AV Col27a1 Glut_1 | CS20230722_SUPT_0642 | 148 AV Col27a1 Glut (only supertype) | 7,531 |
| 0662 TH Prkcd Grin2c Glut_9 | CS20230722_SUPT_0662 | 151 TH Prkcd Grin2c Glut (one of many; 68,480 cells) | 2,900 |

18 runs, `de_run_20261201_wmb_th_supertype_{A}_vs_{B}_{score|logfc}`:

- pairwise, each direction: `0641_vs_0642`, `0642_vs_0641`, `0641_vs_0662`, `0662_vs_0641`,
  `0642_vs_0662`, `0662_vs_0642`;
- each against all other cells of the partition: `0641_vs_rest`, `0642_vs_rest`, `0662_vs_rest`;
- each of these ranked by SCORE and, as a separate run, by LOG_FOLD_CHANGE.

Method: every run is `on-demand`, except `0642_vs_rest` (both rankings), which is CAP
`precomputed`. Compare log fold changes only within one method, so `0642_vs_rest` logFC values
are not comparable with the other two vs-rest runs. Before this, `just de-lookup` found no runs for
these accessions.

## Per-node marker tables

Columns:

- **expr**: mean expression per supertype from `TaxonomyDB.expression()` (MapMyCells
  `precomputed_stats_ABC_revision_230821.h5`), AD / AV / AM.
- **pct**: CAP % of cells detected, AD / AV / AM (cross-check only).
- **TH rank**: where each nucleus's supertype ranks for that gene among the 35 TH-Glut supertypes.
- **DE**: the runs where the gene appears in the top 200, as rank by score (s) or by
  log fold change (l). "—" means it is in no top-200 list. That does not mean it is absent:
  check expr.

### `anterodorsal_thalamic_nucleus_excitatory_neuron` (AD → 0641)

| marker | expr AD/AV/AM | pct AD/AV/AM | TH rank AD/AV/AM | DE | verdict |
|---|---|---|---|---|---|
| Pvalb | 1.06 / 1.05 / 0.47 | 12.5 / 20.1 / 12.7 | 10 / 11 / 17 (max 0654, 5.77) | — | **not discriminating** |
| Htr2a | 2.88 / 0.01 / 0.00 | 41.4 / 0.3 / 0.3 | **1** / 24 / 32 | AD>AV l45; AD>AM l56; AD>rest l12; no score hits | **supports** |

### `anteroventral_thalamic_nucleus_excitatory_neuron` (AV → 0642)

| marker | expr AD/AV/AM | pct AD/AV/AM | TH rank AD/AV/AM | DE | verdict |
|---|---|---|---|---|---|
| C1ql2 | **8.74** / 1.01 / 0.11 | **98.5** / 13.9 / 1.1 | **1** / 2 / 4 | AD>AV s5 l66; AD>AM s4 l25; AD>rest **s1** l10; AV>AM l10; AV>rest l8 | **contradicts**: an AD gene |
| Bdnf | 6.44 / 3.51 / 4.09 | 82.4 / 46.0 / 48.1 | 3 / 20 / 14 | — | **not discriminating**; AD-biased by expression, but no DE run has it in the top 200 |

### `anteromedial_thalamic_nucleus_excitatory_neuron` (AM → 0662)

| marker | expr AD/AV/AM | pct AD/AV/AM | TH rank AD/AV/AM | DE | verdict |
|---|---|---|---|---|---|
| Rspo2 | 0.01 / 0.00 / 0.03 | 0.1 / 0.1 / 0.2 | max 0664, 0.16 | — | **not detected** |
| Tnnt1 | 0.77 / 3.68 / 6.24 | 12.2 / 47.9 / 82.0 | 25 / 13 / 6 (max 0655, 8.64) | AM>AD s97 l54; AM>AV s85; AV>AD l135; not in AM>rest | **supports** against the ATN siblings; not AM-specific within TH-Glut |

### `anterior_thalamic_nucleus_excitatory_neuron` (ATN parent)

There is no pooled ATN cell set, so these DE runs can't test the parent directly (see feedback).
The table shows whether each parent marker holds in all three child supertypes.

| marker | expr AD/AV/AM | pct AD/AV/AM | DE | verdict |
|---|---|---|---|---|
| Slc17a6 | 9.34 / 9.23 / 9.57 | 100 / 99.9 / 100 | AM>AV s186; AM>rest s65 (trivial) | **not discriminating**: pan-TH-Glut. Consistent with the parent's glutamatergic identity, which is its role here |
| Sox2 | 1.53 / 5.36 / 5.15 | 32.1 / 71.1 / 67.7 | AV>rest s194 | **not discriminating**, and weak in AD (AD ranks 34th of 35 TH-Glut supertypes). As a parent marker, it holds for AV/AM but not AD |
| Cadm1 | 6.33 / 7.69 / 8.23 | 83.6 / 92.9 / 97.6 | AM>AD s122 | **not discriminating**: broad across TH-Glut (max 0648) |

The CAP % values match the coordinator's spot check: C1ql2 98/14/1, Htr2a 41/0.3/0.3,
Tnnt1 12/48/82, Pvalb 12/20/13, Rspo2 ~0, Grp 0.4/14/3.

## Proposed marker changes

Rule applied: remove or move a marker only if the DE **and** the expression agree it is on the
wrong nucleus.

1. **C1ql2: remove from AV, move to AD.** Both agree:
   - DE: rank 1 by score in AD vs rest; ranks 4–5 by score against AV and AM;
   - expression: AD 8.74 vs AV 1.01; 98% vs 14% of cells.

   Adding it to AD needs a literature quote placing it there. The DE drafts in
   `proposed_marker_sources.yaml` are conditional on that quote. Note that the current source
   quote `279797062_7b604467` ("Pvalb for the AD, C1ql2 for the AV, and Rspo2 for the AM") is
   `source_method: ASTA_REPORT`, `status: pending`. **Check it against Hintiryan et al. 2025
   (PMID:40593635, PMC12216302)** before acting: it may be an ASTA misreading. Europe PMC
   full-text retrieval returned nothing from this session.
2. **Htr2a (AD): keep, and add 3 DE sources** (vs AV, vs AM, vs rest; logFC ranking).
3. **Tnnt1 (AM): keep, and add 2 DE sources** (vs AD, vs AV; score ranking). Do not add a vs-rest
   source: Tnnt1 is not AM-specific within TH-Glut.
4. **Pvalb (AD): keep, flag.** It does not discriminate, but no other ATN nucleus clearly has it
   either, so the rule doesn't allow a removal. It comes from the same pending quote as C1ql2;
   re-check that quote.
5. **Bdnf (AV): keep, flag.** By expression it is higher in AD (82%) than AV (46%), but DE does not
   agree (no top-200 hit), so the rule blocks a move. Same pending quote.
6. **Rspo2 (AM): keep, flag.** Undetected in WMB 10x data (≤0.2% of cells in any ATN supertype).
   That points to a detection limit or a wrong quote, not to another nucleus. Same pending quote.
7. **Parent: no change.** Sox2 is weak in AD; flag it for the parent's quote review (PMID:36476860).

None of the AV node's current markers is supported by DE. After proposal 1 it has only Bdnf,
which doesn't discriminate. AV needs literature markers: see the candidates below.

## Candidate new markers (literature quote needed for each)

These are top DE genes where the DE and the expression agree. They are candidates only. Never
add one on DE alone.

| node | gene | evidence (s = score rank, l = logFC rank; pct AD/AV/AM) | note |
|---|---|---|---|
| AD | C1ql2 | see above | move from AV |
| AD | Gpr139 | AD>AV l1; AD>AM l47; AD>rest l40; pct 57/0.3/0.3 | |
| AD | Hcn1 | AD>AV s2; AD>AM s2; AD>rest s4; pct 99/5/16 | |
| AD | Rspo3 | AD>rest s2; AD>AM s8; AD>AV s14; pct 98/27/19 | |
| AD | Serpinb7 | AD>AV l3; AD>rest l13; pct 43/0.4/0.1 | atlas naming gene of 0641 |
| AD | Slco1c1, Steap3, Adcy2, Slc44a5, Prkca | AD-top expression among 35 TH supertypes; DE ranks in marker_check.tsv | |
| AV | **Npsr1** | AV>AD l1 s29; AV>AM l1 s3; AV>rest l1 s5; pct 9/89/5 | strongest AV-specific gene; atlas marker of 0642 |
| AV | Itga4 | AV>AD l7; AV>AM s15; AV>rest s12; pct 6/87/43 | |
| AV | Col27a1 | AV>AM s16; AV>rest l2 s6; pct 85/88/33 | separates AV from AM only; shared with AD |
| AV | Grp | AV>AD l10; AV>rest l5; pct 0.4/14/3 | low prevalence; logFC only |
| AV/AM vs AD | Cntnap5c, Col25a1, Cntnap5a, Cbln1 | top of AV>AD and AM>AD, both rankings | shared by AV and AM: separate them from AD, not from each other |
| AM | **Calb1** | AM>AV s2; AM>AD s14; pct 12/27/97 | already in quote `279797062_289edc65` ("at least one more broadly distributed AM cell type is distinguished by Calb1"); that quote is pending |
| AM | Ramp3 | AM>AV s3; AM>AD s37; pct 17/20/93 | |
| AM | Calca | AM>rest l2 s9; AM>AD l12; pct 1.5/15/73 | atlas naming gene of 0662 |
| AM | Foxp1 | AM>AV s1; AM>rest s8 | broad across TH (max 0674) |

## Ranking caveats

- **The ranking changes which markers you see.** Htr2a appears only by logFC (no score hit in any
  run); C1ql2 is score rank 1–5 but logFC rank 25–66. A gene list from these runs must say which
  ranking it came from.
- **Ceiling block by logFC.** In the on-demand pairwise runs, the logFC top 10–20 is a block at
  ~25–29 of low-expression genes with weak scores (0641 vs 0642: Gpr139, Slco1c1, Serpinb7 …).
  Here some are real (Gpr139 is in 57% of AD cells). Read them against expr/pct, not on trust.
- **vs-rest is against the TH-Glut partition, not the whole brain.** "All other cells" means the
  other 34 TH-Glut supertypes. 0662 is one of many supertypes in subclass 151, and its vs-rest list
  is dominated by genes it shares with them (Cbln1, Rgs6, Slc1a2). Use the pairwise runs to judge
  between siblings.
- **Mixed methods.** `0642_vs_rest` is precomputed and every other run is on-demand: don't compare
  logFC values across them.
- **Small set.** 0641 has 720 cells. Its DE is on-demand (no precomputed DE), so its p-values and
  scores rest on few cells.
- **Circularity.** These runs compare atlas types. They show which supertype a node's own published
  markers point to. They don't rename nodes, and they don't support a marker that has no literature
  quote.

## Tool and schema feedback

1. **A MarkerSource cannot point at a single run.** The schema says the run is "looked up from"
   dataset, labelset, source_label and comparator. But the task's own convention stores two runs
   (score, logfc) per comparison, so lookup by those fields is ambiguous: `de-lookup` refuses
   without `--sort-by`. `MarkerSource` has no ranking field, so the drafts put it in `method` and
   name the run in `notes`. Proposal: a `de_ranking` (DERanking) slot on MarkerSource, or allow a
   `run_ref`.
2. **The comparator is free text, so it can't be used as a lookup key.** `lookup --vs` takes a
   label or accession, but the MarkerSource holds Markdown prose. There is no function that turns a
   MarkerSource into its run rows. That function is what a reviewer or gen-report needs.
3. **The hook doesn't check that DE sources resolve.** A dry run of the drafts through the
   pre-edit hook (simulated Write payloads; no node file changed):
   - `source_label: "0662 TH Prkcd Grin2c Glut_99"` (no such cell set) passes;
   - a DE MarkerSource with no stored run passes;
   - `ref: https://doi.org/10.9999/not-a-paper` passes (URL-form refs skip the references-store
     check);
   - a DE-only source on a new marker passes, although the policy is that DE never stands alone.

   The comparator link check works: it caught a wrong `[name](ID)` pair.
4. **Hook output contradicts itself on failure.** It prints "No issues found / ✅ Validation passed"
   and then "BLOCKING EDIT: Validation failed".
5. **Gene names CAP disambiguated don't resolve.** CAP adds an Ensembl suffix to duplicate
   symbols (`Kctd16-51401`, `Kctd16-118202`, `Nrg1-62991`, `Pakap-38729`). The importer leaves
   them without a gene id, although the suffix names the Ensembl gene (ENSMUSG00000051401 is in the
   genes table). Other genes are also left without an id: `Pde2a` (in the genes table but with no
   NCBI id) and `Rasgef1b`, plus the Gm/Rik genes. 3–24 rows per run are unresolved, and the
   manifest doesn't record which or why.
6. **Fallback and method are not in the manifest.** The raw JSON has `fellback` (on-demand
   because there was no precomputed DE) and a per-row `method`. The manifest has neither, so the
   precomputed/on-demand mix (point "Mixed methods" above) is visible only by reading rows.
7. **No pooled cell sets.** The ATN parent can't be tested: `cap degs` compares single labels, and
   ATN spans three supertypes in three subclasses. If the parent needs DE, it needs a local DE
   source (planned importer) or a CAP pooled-label option.
8. **Expression accessor gives means, not % detected.** The brief asked for expression %, and the
   KB's one accessor (`TaxonomyDB.expression()`) returns means only. % detected (the number the
   cap-gene-expression skill says "settles marker questions") is CAP-only, so it is not
   KB-reproducible. The MapMyCells stats file has `ge1` (cells ≥1). Caching a fraction alongside
   the mean would close this gap.
9. **Environment.** `VIRTUAL_ENV` inherited from evidencell_1's venv. `uv` ignored it, with a warning
   on every call. Harmless, but noisy across parallel clones.
10. **Nothing validates `kb/de_runs/`.**
    - `just validate-all` / `just qc` only walk `kb/graphs` (`kb_dir`).
    - `de_runs.py` doesn't validate what it writes.
    - The default target class rejects a manifest ("'nodes' is a required property").

    All 20 runs pass when validated by hand with `validate_batch -C DifferentialExpressionRun`
    (manifests) and `-C DifferentialExpressionResultSet` (results). A `validate-de-runs` step in
    qc/CI would close this.
11. **Small thing.** `de-lookup` exits 1 for "NO_RUN", the normal "check first" outcome, so
    `just` prints a recipe failure.
