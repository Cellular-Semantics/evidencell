# DE between the WMB anterior thalamic nucleus supertypes: marker check for the ATN nodes

2026-12-01, evidencell_6, branch `content/thalamus-de-atn-supertypes` (PR #295). First real use
of the DE run store. Reworked 2026-12-02 for DE runs v2 (#302/#304): the 18 v1 runs are now one
panel run, and the citations use `cell_set` / `comparator_set` / `de_ranking`. The analysis is
unchanged: `marker_check.py`, re-pointed at the panel run, reproduces `marker_check.tsv` byte for
byte.

Files here:

- `marker_check.py`: reads the panel run and `TaxonomyDB.expression()`, and writes
  `marker_check.tsv` (every node marker plus context genes, with ranks in all 9 comparisons × 2
  rankings and the mean expression).
- `cap_pct_detected_crosscheck.tsv`: CAP `cap expression` % of cells detected, as a cross-check only.
- `proposed_marker_sources.yaml`: the DE-cited `MarkerSource` entries in v2 shape, each marked
  APPLIED (on the node in this PR) or CONDITIONAL.

## Run stored

`kb/de_runs/de_run_20261201_wmb_th_atn_supertype_panel/`, one panel run (kind
DIFFERENTIAL_EXPRESSION, design PAIRWISE_AND_REST).

Dataset: <https://celltype.info/project/803/dataset/2365>, "Whole Mouse Brain Taxonomy,
Thalamic excitatory neurons": 115,401 cells, which is exactly class 18 TH Glut
(CS20230722_CLAS_18); labelset `supertype` with 35 labels. Settings, the same for every call:
`cap degs` (cap-client 0.4.0), `--limit 200`, `--max-pvalue 0.01`, `--seed 42`, each comparison
fetched by `score` and by `log_fold_change`. Imported with `--taxonomy-id CCN20230722`.

Cell sets:

| id | kind | supertype | accession | subclass | cells |
|---|---|---|---|---|---|
| `st0641` | LABEL | 0641 AD Serpinb7 Glut_1 | CS20230722_SUPT_0641 | 147 AD Serpinb7 Glut (only supertype) | 720 |
| `st0642` | LABEL | 0642 AV Col27a1 Glut_1 | CS20230722_SUPT_0642 | 148 AV Col27a1 Glut (only supertype) | 7,531 |
| `st0662` | LABEL | 0662 TH Prkcd Grin2c Glut_9 | CS20230722_SUPT_0662 | 151 TH Prkcd Grin2c Glut (one of many; 68,480 cells) | 2,900 |
| `rest` | REST | the other 34 supertypes of class 18 TH Glut | | | |

The ids are neutral (`st0662`, not `am`) on purpose: the run is about atlas types, and which KB
node each maps to is a mapping hypothesis.

Comparisons (9): `st0641_vs_st0642`, `st0641_vs_st0662`, `st0641_vs_rest`, `st0642_vs_st0641`,
`st0642_vs_st0662`, `st0642_vs_rest`, `st0662_vs_st0641`, `st0662_vs_st0642`, `st0662_vs_rest`.

Method, recorded per comparison in `de_results.yaml`: all `on-demand` except `st0642_vs_rest`,
which is CAP `precomputed`. `st0641_vs_rest` and `st0662_vs_rest` have `fellback: true` (no
precomputed DE for those labels). Compare log fold changes only within one method.

The 18 raw files are the v1 runs' `raw/cap_degs.json`, byte-identical (git records them as
renames), named `{A}_vs_{B}_{score|logfc}.json`. No re-fetch was needed: the v2 importer reads
the same `cap degs` output. 81 genes are unresolved (77 NO_NCBI_GENE, Gm/Rik genes; 4 NO_MATCH),
listed in the manifest.

Looking a citation up, e.g. Htr2a on AD against AV:

```
just de-lookup --dataset https://celltype.info/project/803/dataset/2365 --labelset supertype \
  --label "0641 AD Serpinb7 Glut_1" --vs "0642 AV Col27a1 Glut_1" --ranking LOG_FOLD_CHANGE
```

## Per-node marker tables

Columns:

- **expr**: mean expression per supertype from `TaxonomyDB.expression()` (MapMyCells
  `precomputed_stats_ABC_revision_230821.h5`), AD / AV / AM.
- **pct**: CAP % of cells detected, AD / AV / AM (cross-check only).
- **TH rank**: where each nucleus's supertype ranks for that gene among the 35 TH-Glut supertypes.
- **DE**: the comparisons of the panel run where the gene appears in the top 200, as rank by
  score (s) or by log fold change (l). "AD>AV" is comparison `st0641_vs_st0642`, "AD>rest" is
  `st0641_vs_rest`, and so on. "—" means it is in no top-200 list. That does not mean it is
  absent: check expr.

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

There is no pooled ATN cell set, so this panel can't test the parent directly (feedback item 7, still open).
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
wrong nucleus. In this PR only additive changes are made (evidencell_3 has an open branch on the
three ATN child files).

1. **C1ql2 on AV: reported, not moved.** DE and expression agree it is an AD gene:
   - DE: AD>rest rank 1 by score; AD>AV 5 and AD>AM 4 by score;
   - expression: AD 8.74 vs AV 1.01; 98% vs 14% of cells.

   The AV node's C1ql2 rests on quote `279797062_7b604467` ("Pvalb for the AD, C1ql2 for the AV,
   and Rspo2 for the AM"), `source_method: ASTA_REPORT`, `status: pending`. Pvalb/AD, C1ql2 and
   Bdnf/AV, and Rspo2/AM all rest on it, so the fix belongs to whichever PR verifies that quote
   against Hintiryan et al. 2025 (PMID:40593635, PMC12216302). It may be an ASTA misreading.
   The AD-side DE sources are drafted (CONDITIONAL) for when a literature quote places C1ql2 on AD.
2. **Htr2a (AD): keep, 3 DE sources added** (vs 0642, vs 0662, vs rest; LOG_FOLD_CHANGE).
3. **Tnnt1 (AM): keep, 2 DE sources added** (vs 0641, vs 0642; SCORE). No vs-rest source:
   Tnnt1 is not AM-specific within TH-Glut (0662 ranks 6th of 35).
4. **Pvalb (AD): keep, flag.** It does not discriminate, but no other ATN nucleus clearly has it
   either, so the rule doesn't allow a removal. Same pending quote.
5. **Bdnf (AV): keep, flag.** By expression it is higher in AD (82%) than AV (46%), but DE does not
   agree (no top-200 hit), so the rule blocks a move. Same pending quote.
6. **Rspo2 (AM): keep, flag.** Undetected in WMB 10x data (≤0.2% of cells in any ATN supertype).
   That points to a detection limit or a wrong quote, not to another nucleus. Same pending quote.
7. **Parent: no change.** Sox2 is weak in AD; flag it for the parent's quote review (PMID:36476860).

None of the AV node's current markers is supported by DE. AV needs literature markers: see the
candidates below.

## Candidate new markers (literature quote needed for each)

These are top DE genes where the DE and the expression agree. They are candidates only. Never
add one on DE alone.

| node | gene | evidence (s = score rank, l = logFC rank; pct AD/AV/AM) | note |
|---|---|---|---|
| AD | C1ql2 | see above | AV's listed marker; see proposal 1 |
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
- **Mixed methods.** `st0642_vs_rest` is precomputed and every other comparison is on-demand
  (now recorded per comparison in `de_results.yaml`): don't compare logFC values across them.
- **Small set.** 0641 has 720 cells. Its DE is on-demand (no precomputed DE), so its p-values and
  scores rest on few cells.
- **Circularity.** These runs compare atlas types. They show which supertype a node's own published
  markers point to. They don't rename nodes, and they don't support a marker that has no literature
  quote.

## Tool and schema feedback

### v1 items (2026-12-01), status under v2

Checked by importing the panel and by piping simulated Edit payloads for the AD node to the
pre-edit hook (no node file changed by the test).

| # | v1 item | v2 status |
|---|---|---|
| 1 | A MarkerSource can't point at one run; no ranking field | **Fixed.** `de_ranking` on MarkerSource; the hook checks the gene is ranked under it (Htr2a cited by SCORE vs AV is blocked: NOT_RANKED) |
| 2 | The comparator is free text, not a lookup key | **Fixed.** `comparator_set` (CellSetSpec) is the key; prose `comparator` stays and its `[name](ID)` links must be the comparator set's accessions (a wrong link is blocked) |
| 3a | A source_label with no such cell set passes | **Fixed.** Blocked: NO_RUN |
| 3b | A DE source with no stored run passes | **Fixed.** Blocked: NO_RUN |
| 3c | `ref: https://doi.org/10.9999/not-a-paper` passes | **Open.** URL-form refs still skip the reference-store check. The WMBv1 paper is not in `references/thalamus`; this PR cites it by DOI URL, as cerebellum and BG do |
| 3d | A DE-only marker passes | **Fixed.** Blocked: "DE supports a literature marker; it never introduces one" |
| 4 | Hook prints "Validation passed" then "BLOCKING EDIT" | **Fixed.** On failure it prints the per-check lines and the block, no overall pass line |
| 5 | CAP's suffixed names (`Kctd16-51401`) unresolved; unresolved genes not listed | **Fixed.** 17 rows resolve by `gene_id_source: SUFFIX`; Rasgef1b via Translator; Pde2a gets its Ensembl id (no NCBI record). The manifest lists the 81 left, with a reason |
| 6 | Fallback and method not in the manifest | **Fixed**, in `de_results.yaml` per comparison (`method`, `fellback`) rather than the manifest |
| 7 | No pooled cell sets (ATN parent untestable) | **Open.** FILTER / CELL_IDS are in the schema; the cap importer writes LABEL and REST only, pending cap_skills#11 |
| 8 | Expression accessor gives means, not % detected | **Open.** EXPRESSION_COMPARISON runs are in the schema (cap_skills#12) with no importer yet; `TaxonomyDB.expression()` is still means only |
| 9 | `VIRTUAL_ENV` from another clone's venv | **Open** (environment, not v2): every `uv run` still warns |
| 10 | Nothing validates `kb/de_runs/` | **Fixed.** `just check-de-runs`, also run by qc-content |
| 11 | `de-lookup` exits 1 for NO_RUN | **Fixed.** Exit 0 |

### New, from the v2 conversion

- **Converting a v1 set is easy once the raws are uniform.** The importer took all 18 v1 raw
  files unchanged. It would help to say in `planning/differential_expression.md` that v1 raw
  outputs import as-is (the CB run's migration note says so, but only there).
- **`--command` is optional and was left out**: the v1 runs didn't record the command line, and
  the raw JSON carries every parameter that matters (labelset, comparator, sort, limit, p, seed).
