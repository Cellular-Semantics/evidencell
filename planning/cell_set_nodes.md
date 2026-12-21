# External cell sets as nodes — phase 1 design (#317)

Status: Phase 1 implemented (#346). Decisions recorded 2026-12-04.
**Superseded where it conflicts with the content model (#363):**
- Unions are nodes only with `SOURCE_STATES_EQUIVALENT`; `FROM_RESULTS` /
  `CURATOR_JUDGEMENT` pools belong to analysis runs (§1, §3.3, §4.3, decision 6).
- No taxonomy of labels we derived from expression (§1, §2 Gao, Kapustina);
  `DERIVED_FROM_EXPRESSION` applies only if the authors deposited the labels.
- Data-suggested correspondence is a finding or an edge, not `at_source_sets`
  on the node; node-level `CANDIDATE` is interim until phase 2 §3.7 (decision 7, §6).
- Skills (§6) are written from #363's rules, not from the thalamus backfill log.
- §4.5 marker conclusions are findings, not node edits.

Spec: #317. Phase 5 (within-dataset marker checks): #318.
Background: `planning/at_linking_proposal.md` §2, §4;
`planning/mapping_synthesis_and_evidence_quality.md` §3, §4.

## 1. Scope: two kinds of cell set, kept apart

What decides where a set goes is **how its cells were chosen**, not how big the
dataset is.

| | Cells chosen by an observation | Transcriptomic cluster |
|---|---|---|
| Examples | retrograde label (Phillips `Projection`), patch-seq morphology / firing (Que), Cre driver (Winterer), microdissection (Bakken `dissection_roi`) | Bakken `cluster_label` (LGd, GABA4), Phillips `cluster` (Vis_1), Yao 2021 clusters |
| Membership is | a fact about each cell, measured without its transcriptome | an output of analysing the transcriptomes |
| Expression on the set | a **test** when the contrast holds cluster and batch fixed (§1 below) | **descriptive**: clusters are built to differ |
| Lives in the KB as | a **cell-set node** in `kb/datasets/{id}/` (new, §3) | a **taxonomy term** (`PRIOR_TRANSCRIPTOMIC`) in `kb/taxonomy/{id}/`, however small the taxonomy |
| Relation to the other | may be restricted to a cluster (`within`) | may carry counts of an observation (dissection, projection), as WMBv1 terms carry MERFISH counts; may have been clustered inside an observation set (recorded once on the labelset, `within_labelset`) |

So:

- **Clusters are taxonomies at any size.** Bakken's 15 clusters (plus "Low Quality") are a small
  taxonomy, like Yao 2021 (`CS202106160`, already ingested) is a large one.
  Small taxonomies are cheap to ingest from GEO metadata (§4.1).
- **Cell-set nodes are observation-selected sets, and our unions.** A union
  is a node because results computed on the pool (AT purity, DE) cannot be
  rebuilt from its members' results. Its kind follows from its members: a
  union of observation sets is observation-selected (Phillips "projects to
  any of the 5 areas"; Winterer Sst-OLM + Htr3a-OLM); a union with any cluster
  member is a **cluster grouping**, descriptive like its members (Bakken
  GABA3-6). Every union says why it was formed (`grouping_rationale`), and
  whether the reason came from results (§4.3, Winterer).
- **Sets mixing the two keep the parts separate.** "LGd ∩ dLGN-shell
  dissection" is a set chosen by dissection, `within` the cluster LGd.
- **Dissection is the weakest observation.** It is per sample, not per cell,
  and the authors call it an enrichment (§4.1 shows how much it leaks). A
  whole dissection is therefore **not a node**: it is a mixture of clusters, so
  AT and DE on it measure composition. Its evidence goes on cluster terms as
  counts, and it selects cells only within a cluster (LGd ∩ shell).
- **When expression on an observation set is a test.** Only when the
  contrast holds cluster composition and batch fixed: within one cluster
  (LGd shell vs LGd core), or within one batch (Phillips Visual vs others in
  the 2/21/2018 libraries). DE between dissections that differ in cluster
  make-up, or between projection sets across batches, is not a test.
- **Observation plus expression can place what neither does alone** (§4.5):
  Phillips Vis_1 is first-order-relay-like in expression, and visual-cortex
  projecting by retrograde label; together these point at dLGN, which
  neither does on its own.
- **Labels assigned from marker expression** (Gao PVT1-5, Kapustina AD/AV/AM)
  are cluster-like: taxonomy terms with `label_origin:
  DERIVED_FROM_EXPRESSION`, refused by #318 as circular. The dissection
  behind those datasets is still a cell-set node.

## 2. Feasibility list

All datasets with AT runs or `at_source_sets` declarations on main (bbbc997).
"Local data" = expression matrix + per-cell author labels retrieved under
`inputs/datasets/` or in the run folder.

### In scope

| Dataset | Paper | Cells | Identified by | Labels (origin) | AT run | Local data | Declared on |
|---|---|---|---|---|---|---|---|
| GEO:GSE142546 | Que 2021 | 128 (92 pass QC; 88 in the AT run) | patch-seq; axon and dendrite morphology per cell | hBC, vBC, hBIC, vBIC, AAC, UC, Cortical (AUTHOR); BC, BIC groupings | `at_run_20260508_que2021_pvin` (BC/AAC/BIC) | yes: TPM + GEO SOFT characteristics | pv_basket, axo_axonic, bistratified |
| GEO:GSE182211 | Bakken 2021 | 2,187 SMART-seq v4 | per-cell dissection ROI (dLGN core, dLGN shell, LP, LGv) | 15 published clusters (AUTHOR, GEO `cluster_label`); `dissection_roi` (AUTHOR) | 4 runs (cluster run on AUTHOR labels; 3 DERIVED poolings) | not retrieved; GEO | dlgn_gabaergic_interneuron, dlgn_core/shell_relay, vlgn nodes (6 nodes, 8 entries) |
| GEO:GSE124847 | Winterer 2019 | 46 | patch-seq; Sst-Cre / Htr3a-Cre driver | Sst-OLM, Htr3a-OLM (AUTHOR) | `at_run_20260408_winterer_olm` | yes: h5ad + labels in run folder | olm_cell_ca1 (both labels: the union case) |
| GEO:GSE133912 | Phillips 2019 | 1,972 | retrograde label per projection system | 5 projection systems (AUTHOR), per-system clusters | 3 runs (one DERIVED pooled) | not retrieved | thalamic_glutamatergic_projection_neuron (union of all 5) |
| GEO:GSE145273 | Li 2020 | 670 | TRN dissection | Spp1+, Ecel1+, … (AUTHOR) | 2 runs | not retrieved | trn_spp1_core, trn_ecel1_shell, trn_gabaergic |
| GEO:GSE95315 | Hochgerner 2018 | 2,934 | DG dissection | 22 types (AUTHOR) | 1 run | not retrieved | 5 DG nodes |

### Borderline

| Dataset | Why |
|---|---|
| GEO:GSE99888 Harris 2018 (3,663 CA1 inhibitory) | genetic driver + CA1 dissection, but 49 classes in a 3-level hierarchy: closer to a taxonomy. Chamberland subfamilies are DERIVED (#313). |
| GEO:GSE213828 Wang 2023 CeA (1,700) | CeA dissection; labels rule-based (#313). Like Gao: a cell-set dataset with DERIVED nodes. |
| GEO:GSE208707 Gao 2023 PVT, GEO:GSE227627 Kapustina 2024 ATN | in scope for nodes (dissection, ISH position); labels DERIVED from markers, so excluded from #318 marker checks. See the thalamus notes below. |

### Out of scope (taxonomy-sized, or not author labels)

| Dataset | Why |
|---|---|
| GEO:GSE185862 Yao 2021 HPF (17 declarations) | slice of a 1.1 M-cell taxonomy |
| ArrayExpress:E-MTAB-12096 Hochgerner 2023 (10 declarations) | 55 k cells, 144 types |
| SCP:SCP795 Kozareva 2021 (5 cerebellum `PRIOR_TRANSCRIPTOMIC` nodes) | 780 k nuclei; these nodes stay in `kb/graphs` until a taxonomy ingest |
| GEO:GSE280167 Rajebhosale 2025 | label is our own atlas assignment |

Also outside the migration: three other nodes marked `PRIOR_TRANSCRIPTOMIC`
(`arc_pomc_tac2_neuron`, `mea_esr1_neuron`, `poa_aromatase_i2_cluster`) set no
`prior_*` fields; they are literature descriptions of clusters and need a
separate look.

**Thalamus (current priority).** Location and projection come from per-cell
or per-sample observations whatever the cluster labels are.

- **Bakken 2021 LGN (GSE182211).** Taxonomy: 15 author clusters under 3
  classes. Cell-set nodes: the 4 dissections, and dissection within a cluster
  (LGd core, LGd shell). Worked example §4.1.
- **Phillips 2019 (GSE133912).** Cell-set nodes: the 5 projection systems
  (`RETROGRADE_LABEL`) and their union. Taxonomy: 17 per-system clusters,
  each clustered within one projection set, and 9 joint clusters across
  systems. Worked example §4.2.
- **Li 2020 TRN (GSE145273 / SCP344).** Cell-set node: the TRN dissection.
  Taxonomy: Spp1+, Ecel1+, DN, DP (author clusters); the paper's core/shell
  placement is in-situ evidence on those terms.
- **Gao 2023 PVT (GSE208707), Kapustina 2024 ATN (GSE227627).** Cell-set node:
  the dissection. Taxonomy terms for PVT1-5 / AD-AV-AM with `label_origin:
  DERIVED_FROM_EXPRESSION`; the deposited "Neurons (1)…(8)" are AUTHOR terms.
  Gao's multiplex ISH antero-posterior bias is `IN_SITU_POSITION` evidence on
  the terms.

**Order (thalamus first):** Bakken 2021 and Phillips 2019; then Li 2020 TRN;
then Gao 2023 and Kapustina 2024 after #329. Hippocampus patch-seq (Que 2021,
Winterer 2019) after.

## 3. Schema changes

All in `schema/celltype_mapping.yaml`. Names are proposals.

### 3.1 `definition_basis`

- New value **`SELECTED_CELL_SET`**: cells of one dataset chosen by an
  observation (§1). Not a transcriptomic type; Stage B never maps it.
- `PRIOR_TRANSCRIPTOMIC` keeps its meaning (a cluster of a prior dataset) and
  is now used on terms in small author taxonomies.

### 3.2 `CellSetSpec`: an any-of kind

`CellSetKind` gains **`ANY_OF`**; `CellSetSpec` gains `members: [CellSetSpec]`
(ANY_OF only). The canonical key sorts the members. FILTER stays an
intersection. Members may be observation sets or cluster labels; the node's
kind follows from them (§1). AT and DE run manifests record a pooled source
the same way (`source_cell_sets`), so a pooled run attaches to the union node
by key.

### 3.3 New enums

- **`IdentificationBasis`** (cell-set nodes only, inside `identification` with its sources): `MORPHOLOGY`,
  `ELECTROPHYSIOLOGY`, `RETROGRADE_LABEL`, `GENETIC_DRIVER`,
  `ANATOMICAL_DISSECTION`, `IN_SITU_POSITION`. Multivalued (patch-seq is
  `[MORPHOLOGY, ELECTROPHYSIOLOGY]`). No cluster value: a cluster is not a
  cell-set node. A cluster grouping has none; its members say what it is.
- **`GroupingBasis`** (unions): `SOURCE_STATES_EQUIVALENT` (the describing
  paper treats the members as one type), `CURATOR_JUDGEMENT`,
  `FROM_RESULTS` (members behaved alike in a run; the run is named, and
  pooled metrics are read knowing the pool was chosen on them).
  `GroupingRationale` also lists members **excluded**, each with its reason
  and, when decided on results, the run (Bakken GABA2: 24 of 26 cells → ZI
  Pax6 in the cluster run).
- **`LabelOrigin`** (#313): `AUTHOR`; `DERIVED_GROUPING` (our union or
  intersection of AUTHOR sets); `DERIVED_FROM_EXPRESSION` (we assigned cells
  from expression; taxonomy terms only; #318 refuses them).

### 3.4 The cell-set node

A `CellTypeNode` with `definition_basis: SELECTED_CELL_SET` and:

| Slot | Range | Meaning |
|---|---|---|
| `cell_set` | `CellSetSpec` | exact membership; also the key AT/DE runs use |
| `identification` | `CellSetIdentification`: `basis` (`IdentificationBasis`, multivalued), `sources` (required), `notes` | the observation that chose the cells, quoted from the paper's methods or the GEO metadata; `notes` says what the source leaves open |
| `within` | taxonomy term id, multivalued | clusters the set is restricted to. Every FILTER clause on a cluster labelset must be named here; the rest must be observation labelsets (checked against the dataset's `labelsets[].kind`) |
| `label_origin` | `LabelOrigin` | |
| `grouping_rationale` | `GroupingRationale` (unions only, required) | `basis` (`GroupingBasis`, multivalued), `runs` (for `FROM_RESULTS`), `sources`, `notes` |
| `runs` | `RunRef`, multivalued | AT, DE and expression runs on this set |

Not stored, derived by the KB index and shown by reports:

- **`kind`**: observation set / observation set within a cluster /
  observation union / cluster grouping, from `cell_set` and the dataset's
  labelset kinds;
- **AT summary**: best WMBv1 target per level from `runs`, with the purity
  flag and coverage denominator of §3.8.

Notes on today's `at_source_sets` entries (e.g. core/shell "NEGATIVE RESULT …
USE IN MAPPING") move **verbatim** to the cell-set node or correspondence edge.

Properties use the existing slots with sources from the describing paper.
Single-cell measurements are summarised with counts.

### 3.5 Small author taxonomies

`kb/taxonomy/{taxonomy_id}/` as for WMBv1 and Yao 2021, built from the
dataset's metadata (§4.1 shows the files). Differences from a CCN taxonomy:

- no CCN accession: `taxonomy_id` is the dataset id (`GSE182211_mouse`) and
  term ids are `{taxonomy_id}:{label}`;
- `taxonomy_meta.yaml` names the dataset record and the labelset of each level;
- observation counts in `anatomical_location` / projection (`cell_count`,
  `cell_ratio`, method = the metadata field);
- no MapMyCells stats file. Expression on these terms comes from the #318
  expression runs, not `TaxonomyDB.expression()`.

### 3.6 The dataset record

`kb/datasets/{dataset_id}/dataset.yaml`, class **`Dataset`** (tree root):

| Field | Notes |
|---|---|
| `id`, `accessions` | e.g. `dataset_GSE142546`, `[GEO:GSE142546]` |
| `describing_paper`, `authors`, `year`, `title` | as `BulkDataset` |
| `assay` | EFO term (#204): patch-seq, Smart-seq2, 10x, TRAP-seq, … |
| `species` | NCBITaxon |
| `dissection` | UBERON term(s), with source |
| `n_cells` | |
| `labelsets` | `[Labelset]`: `name` (obs column / SOFT field), `meaning`, `origin`, **`kind`** (OBSERVATION / CLUSTER / TECHNICAL, e.g. library batch), `parent_labelset`, `within_labelset` (clusters made separately inside each value of an observation labelset: Phillips `cluster` within `Projection`) |
| `data_files` | as `BulkDataFile`, with `location` under `inputs/datasets/` |
| `scope_note` | which labelsets are observations and which clusters (§1); the small taxonomy, if any |

`kb/datasets/{dataset_id}/cell_sets.yaml`, class **`CellSetCollection`**:
`dataset_id` + `nodes: [CellTypeNode]` (the cell-set nodes), so the graph
loader reads it like a graph file without edges.

`BulkDataset` and its pools fold into this in phase 2 (a pool is a cell set).
`AnnotationTransferDataset`, never used, is removed.

### 3.7 The correspondence edge

Classical node → cell-set node **or** small-taxonomy term, a `MappingEdge` in
the classical node's graph file. Correspondence from today's
`at_source_sets[].correspondence` (EXACT / SUPERSET / SUBSET / PARTIAL, read
source-relative as today: SUBSET = the source set is one part of the classical type); evidence is the literature quotes on today's entries.
One edge per target: a classical node matching four clusters has four edges.
Each edge has a **`basis`**: `LITERATURE` (quote-backed, as today) or
`CANDIDATE` (suggested by data, with the evidence named; never used by
reports as a curated link).

Stage B and gen-report skip edges to either kind; they are not mapping
hypotheses against the community atlas.

### 3.8 AT run manifest

`AnnotationTransferRun` gains `source_labelset` and `source_cell_sets:
[CellSetSpec]` (one per scored source group; ANY_OF when the run pooled
labels). The ~26 runs are backfilled.

Every AT result row gains, computed at import:

- **`purity_informative`**: false when the query holds only cells of this set
  and its siblings, or the set is the whole query. Purity is then a split
  between siblings (Sst-OLM 0.51 / Htr3a-OLM 0.49) or 1 by construction (the
  OLM union), and reports say so instead of quoting it.
- **coverage denominators**: cells in the set, and cells passing the
  bootstrap filter (Phillips Vis_1: 101 cells, 29 reach SUPT_0655, shown today
  as coverage 0.55 of the passing cells).

### 3.10 How AT evidence reaches the classical node

Unchanged in shape: `ANNOTATION_TRANSFER` evidence and `metrics_by_level`
stay on the classical → WMBv1 edges, so Stage B and gen-report work as now.
What changes is the source reference: `source_cluster_label` (free text) is
replaced by **`source_node`**, the cell-set node or small-taxonomy term the
run scored, and the evidence copies the correspondence from the classical →
source edge, as it does today from `at_source_sets`. A PARTIAL or SUPERSET
correspondence is shown beside the metrics, and a run reached only through a
`CANDIDATE` edge is never attached.

### 3.9 Index and validation

- KB index: cell-set nodes are `kind: cell_set`; small-taxonomy terms are
  ordinary taxonomy terms.
- Referential integrity covers edges from `kb/graphs` to `kb/datasets` and to
  small taxonomies, `within`, and `within_labelset`.
- The pre-edit hook and `qc-content` validate `kb/datasets/**` (#214).

## 4. Worked examples: Bakken 2021 and Phillips 2019

Counts are from the GEO metadata (retrieved 2026-12-04). DE results are from
the #318 runs (PR #331): Wilcoxon, top genes by score, log2 fold change in
brackets. Quote keys are illustrative.

### 4.1 Bakken 2021 LGN (GEO:GSE182211, mouse part)

**The data.** Every cell has an author cluster and the microdissection it was
sorted from. Cross-tabulated (2,114 cells, Low Quality removed):

| cluster_label | dLGN core | dLGN shell | LP | LGv |
|---|---|---|---|---|
| LGd | 682 | 330 | 0 | 0 |
| LP | 31 | 7 | 155 | 0 |
| LGv | 0 | 0 | 0 | 15 |
| Chrna1 / Chrna2 / Chrna3 | 126 / 146 / 38 | 19 / 95 / 0 | 1 / 9 / 14 | 0 / 2 / 2 |
| GABA1 / GABA2 | 32 / 20 | 3 / 3 | 0 | 19 / 3 |
| GABA3 / GABA4 | 10 / 0 | 1 / 2 | 0 | 31 / 17 |
| GABA5 / GABA6 | 38 / 42 | 20 / 30 | 3 / 0 | 65 / 10 |
| Oligo1-3 | 41 | 29 | 3 | 20 |
| **total** | 1,206 | 539 | 185 | 184 |

Read by row, it is location evidence *about a cluster* (LGd is two-thirds
core). Read by column, it shows what a dissection catches: the LGv dissection
is only 8% LGv-cluster cells; GABA6 sits mostly in dLGN dissections (72 of
82), and GABA5 is split (65 LGv, 58 dLGN). Both readings go in the KB, in different places.

**(a) The clusters: a small taxonomy.** `kb/taxonomy/GSE182211_mouse/`

```yaml
# taxonomy_meta.yaml
taxonomy_id: GSE182211_mouse
taxonomy_name: Bakken 2021 mouse LGN (SMART-seq v4)
dataset: dataset_GSE182211_mouse          # kb/datasets record
species_id: NCBITaxon:10090
level_hierarchy:
  - {level_name: CLUSTER, rank: 0, labelset: cluster_label, count: 15, is_terminal: true}
  - {level_name: CLASS,   rank: 1, labelset: class_label,   count: 3}
```

```yaml
# cluster.yaml (two of 15 terms)
nodes:
  - id: GSE182211_mouse:LGd
    name: LGd
    taxonomy_id: GSE182211_mouse
    taxonomy_level: CLUSTER
    definition_basis: PRIOR_TRANSCRIPTOMIC
    label_origin: AUTHOR
    parent_hierarchy: [{level: CLASS, name: Glut, node_id: GSE182211_mouse:Glut}]
    anatomical_location:                  # dissection counts summarised on the term
      - {id: "UBERON:...", name_in_source: dLGN - Core,  cell_count: 682, cell_ratio: 0.67,
         sources: [{ref: "PMID:34473054", method: dissection_roi (GEO metadata)}]}
      - {id: "UBERON:...", name_in_source: dLGN - Shell, cell_count: 330, cell_ratio: 0.33,
         sources: [{ref: "PMID:34473054", method: dissection_roi (GEO metadata)}]}
  - id: GSE182211_mouse:GABA4
    name: GABA4
    taxonomy_id: GSE182211_mouse
    taxonomy_level: CLUSTER
    definition_basis: PRIOR_TRANSCRIPTOMIC
    label_origin: AUTHOR
    parent_hierarchy: [{level: CLASS, name: GABA, node_id: GSE182211_mouse:GABA}]
    anatomical_location:
      - {id: "UBERON:...", name_in_source: LGv, cell_count: 17, cell_ratio: 0.89, sources: [...]}
```

DE on a term describes it. `lgd_vs_rest`: Adamts19 (8.3), Eps8l2 (8.2), Car4
(7.9), Scn4b (7.3). `gaba4_vs_rest`: Syt6 (9.2), Kcng1 (7.4), Grp (6.6).
That Sox14 is in 95% of GABA4 cells is a fact about the term GABA4; whether
WMBv1 has a matching type is a taxonomy-to-taxonomy question, which is what the
AT run answers.

**(b) Observation-selected sets: cell-set nodes.**
`kb/datasets/dataset_GSE182211_mouse/cell_sets.yaml`

```yaml
nodes:
  # the shell dissection, within one cluster (a whole dissection is not a node, §1)
  - id: bakken2021_lgd_shell
    name: Bakken 2021 LGd cells from the dLGN shell microdissection
    definition_basis: SELECTED_CELL_SET
    cell_set:
      kind: FILTER
      dataset_accession: "GEO:GSE182211"
      where:
        - {labelset: dissection_roi, label: dLGN - Shell}   # the observation
        - {labelset: cluster_label,  label: LGd}            # = within
    within: [GSE182211_mouse:LGd]
    identification: {basis: [ANATOMICAL_DISSECTION], sources: [...]}
    label_origin: DERIVED_GROUPING
    runs:
      - {run_id: at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1, kind: ANNOTATION_TRANSFER}
      - {run_id: de_run_20261204_bakken2021_lgn_de, kind: DIFFERENTIAL_EXPRESSION}
```

DE between observation sets is a test. `lgd_shell_vs_lgd_core` (same
cluster, different dissection): **Necab1 (3.0)**, Mgat4c (2.2), Trhde (2.0),
Tnc (2.7), Chrm2 (1.7). The reverse: Scnn1a (3.0), Foxp2 (1.9), Etl4 (2.3).
Necab1 is a literature shell marker, so the dissection supports it. Leaky
dissection dilutes such differences; it does not create them.

**(c) Today's eight `at_source_sets` entries become:**

| Classical node | Target | Kind | Correspondence |
|---|---|---|---|
| dlgn_relay_neuron | GSE182211_mouse:LGd | term | EXACT |
| dlgn_core_relay_neuron | bakken2021_lgd_core | cell set | PARTIAL |
| dlgn_shell_relay_neuron | bakken2021_lgd_shell | cell set | PARTIAL |
| dlgn_gabaergic_interneuron | bakken2021_dlgn_gaba (Chrna1-3) | cluster grouping | EXACT |
| lgv_igl_gabaergic_neuron | bakken2021_lgv_igl_gaba (GABA3-6) | cluster grouping | SUBSET |
| vlgn_gabaergic_neuron | :GABA3, :GABA5 (SUBSET); :GABA4 (PARTIAL) | terms | |

The two groupings are cell-set nodes because the pooled AT runs
(`…_dlgnin_…`, `…_lgvigl_…`) have results only for the pool:

```yaml
  - id: bakken2021_lgv_igl_gaba
    name: Bakken 2021 GABA3-6 pooled (LGv/IGL GABAergic)
    definition_basis: SELECTED_CELL_SET
    cell_set:
      kind: ANY_OF
      members:
        - {kind: LABEL, dataset_accession: "GEO:GSE182211", labelset: cluster_label, label: GABA3}
        - ...                                   # GABA4, GABA5, GABA6
    label_origin: DERIVED_GROUPING              # kind: cluster grouping (members are clusters)
    grouping_rationale:
      basis: [CURATOR_JUDGEMENT]
      notes: Clusters enriched in the LGv dissection, pooled to match the classical LGv/IGL GABAergic population.
    runs:
      - {run_id: at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1, kind: ANNOTATION_TRANSFER}
```

### 4.2 Phillips 2019 (GEO:GSE133912)

**The data.** 1,952 cells (20 oligodendrocytes removed), each retrogradely
labelled from one of five cortical areas. The authors then clustered each
projection system separately (`cluster`: Mot_1-4, Som_1-3, Vis_1-3, Aud_1-3,
Pfr_1-4) and all cells together (`joint_cluster` 1-9). The joint clusters
against projection:

| joint_cluster | Aud | Mot | Pfr | Som | Vis |
|---|---|---|---|---|---|
| 3 | 3 | 19 | 3 | 0 | **313** |
| 5 | **289** | 7 | 29 | 1 | 5 |
| 7 | 5 | 26 | **212** | 0 | 16 |
| 9 | 0 | 0 | **99** | 0 | 0 |
| 2 | 1 | **157** | 14 | **133** | 7 |
| 4 | 3 | **190** | 2 | 66 | 2 |
| 1, 6, 8 | mixed | | | | |

Here the relationship is the other way round from Bakken: clusters were made
inside observation sets.

**(a) Observation-selected sets: cell-set nodes.**

```yaml
nodes:
  - id: phillips2019_visual
    name: Phillips 2019 thalamic neurons retrogradely labelled from visual cortex
    definition_basis: SELECTED_CELL_SET
    cell_set: {kind: LABEL, dataset_accession: "GEO:GSE133912", labelset: Projection, label: Visual}
    identification: {basis: [RETROGRADE_LABEL], sources: [...]}
    label_origin: AUTHOR
    anatomical_location:
      - {name_in_source: visual cortex, location_type: AXON_TARGET,    # #213
         sources: [{ref: "PMID:31527803", quote_key: 202579938_...}]}
    runs:
      - {run_id: at_run_20261115_phillips2019_projection_mmc_wmbv1, kind: ANNOTATION_TRANSFER}
      - {run_id: de_run_20261204_phillips2019_projection_de, kind: DIFFERENTIAL_EXPRESSION}
    notes: Nuclei dissected are not recorded. Visual cells with a recorded batch are all in one (399 of 429 in date_lib 2/21/2018; 30 unrecorded).

  - id: phillips2019_cortex_projecting
    name: Phillips 2019 thalamic neurons projecting to any of five cortical areas
    definition_basis: SELECTED_CELL_SET
    cell_set:
      kind: ANY_OF            # a union of observation sets is still one
      members:
        - {kind: LABEL, dataset_accession: "GEO:GSE133912", labelset: Projection, label: Motor}
        - ...                 # Somatosensory, Visual, Auditory, Prefrontal
    identification: {basis: [RETROGRADE_LABEL], sources: [...]}
    label_origin: DERIVED_GROUPING
```

**(b) The clusters: a small taxonomy** `GSE133912`, two levels that are not
nested in each other: `cluster` (17) and `joint_cluster` (9).

```yaml
  - id: GSE133912:Vis_2
    name: Vis_2
    taxonomy_level: CLUSTER
    definition_basis: PRIOR_TRANSCRIPTOMIC
    label_origin: AUTHOR
  - id: GSE133912:joint_3
    name: joint cluster 3
    taxonomy_level: JOINT_CLUSTER
    definition_basis: PRIOR_TRANSCRIPTOMIC
    label_origin: AUTHOR
    anatomical_location:                      # projection counts summarised on the term
      - {name_in_source: visual cortex, location_type: AXON_TARGET, cell_count: 313, cell_ratio: 0.93,
         sources: [{ref: "PMID:31527803", method: Projection (GEO metadata)}]}
```

**What the DE runs say.** Projection sets are a test, but only once batch is
held fixed. `visual_vs_rest` top genes are Hcrt (4.4), Sparcl1, Tenm2 and then
ribosomal and mitochondrial genes (Rplp1, Rpl38, Cox8a): batch. Within the
2/21/2018 libraries, `visual_lib20180221_vs_others`: Sparcl1 (2.7), Tenm2
(1.7), Ptn (2.3), Tenm3 (2.1), Cntn5 (2.8), Zic1 (1.6). Somatosensory within
its batch: Rgs4 (2.5), Pcp4 (1.4), Cnih3 (3.5), **Prkcd** (2.2), Nr2f2 (3.1);
Prkcd is a literature VPM/VB marker, so projection supports it.

**(c) Correspondences.** thalamic_glutamatergic_projection_neuron →
`phillips2019_cortex_projecting` (SUPERSET). New: dlgn_relay_neuron →
`phillips2019_visual` (PARTIAL: Visual includes LP cells), which brings
**projection** evidence to the dLGN node.

### 4.3 Winterer 2019 OLM (GEO:GSE124847): a union decided on results

46 patch-seq cells in two observation sets: OLM-morphology cells from
Sst-Cre (`Sst-OLM`, 23) and Htr3a-Cre (`Htr3a-OLM`, 23) mice. The paper finds
them morphologically, biophysically and transcriptomically indistinguishable.
The AT run (`at_run_20260408_winterer_olm_mmc_wmbv1`) scored them apart:

| Level | Target | Sst-OLM cov / pur | Htr3a-OLM cov / pur |
|---|---|---|---|
| subclass | 053 Sst Gaba | 1.00 / 0.51 | 0.96 / 0.49 |
| supertype | 0216 Sst Gaba_3 | 0.96 / 0.51 | 0.91 / 0.49 |

Purity near 0.5 for each is not a poor match: purity counts the other label
in the same dataset as off-target, and the two split every target. The
union's purity is 1 **by construction**, because the query holds only OLM
cells; it is no more informative than the split, and both carry
`purity_informative: false` (§3.8). What the union adds is one node for the
type the paper describes, with the member rows beside it showing that the
atlas cannot tell the two Cre lines apart (coverage 0.96 / 0.91 at SUPT_0216).

```yaml
  - id: winterer2019_olm
    name: Winterer 2019 OLM cells (Sst-Cre and Htr3a-Cre)
    definition_basis: SELECTED_CELL_SET
    cell_set:
      kind: ANY_OF
      members:
        - {kind: LABEL, dataset_accession: "GEO:GSE124847", labelset: source_label, label: Sst-OLM}
        - {kind: LABEL, dataset_accession: "GEO:GSE124847", labelset: source_label, label: Htr3a-OLM}
    identification: {basis: [GENETIC_DRIVER, MORPHOLOGY], sources: [...]}   # both members: an observation union
    label_origin: DERIVED_GROUPING
    grouping_rationale:
      basis: [SOURCE_STATES_EQUIVALENT, FROM_RESULTS]
      runs: [at_run_20260408_winterer_olm_mmc_wmbv1]
      sources: [{ref: "PMID:31420995", quote_key: 201041756_fe3386da}]
      notes: Members split every target about 50/50; pooled purity is high because they are pooled.
```

`olm_cell_ca1` then has one EXACT edge to `winterer2019_olm` in place of two
EXACT entries, and the report quotes the pooled purity with the member rows
beside it.

### 4.4 What #318 reports, by kind

`marker-check` labels each source value with the kind of set it came from:

| Node | Source set | Kind | Reads as |
|---|---|---|---|
| dlgn_shell_relay_neuron | bakken2021_lgd_shell vs lgd_core | dissection within cluster | test: Necab1 supported |
| dlgn_relay_neuron | GSE182211_mouse:LGd | cluster | descriptive: Pvalb, Calb1 present in the cluster |
| lgv_igl_gabaergic_neuron | :GABA3-6 | clusters | descriptive: Sox14 in GABA4/6 only, absent on the AT target (a mapping question) |
| ventrobasal relay (if curated) | phillips2019_somatosensory, within batch | retrograde | test: Prkcd supported |

The panel specs (`inputs/datasets/*/de_panel.yaml`) gain `selection:
OBSERVATION | CLUSTER | DERIVED_FROM_EXPRESSION` per cell set; in the run
store it goes into each `RunCellSet`'s notes until the schema has a slot.

### 4.5 Observation plus expression: is Phillips Vis_1 dLGN?

The mock (branch `mock-cell-set-nodes`) suggested `dlgn_relay_neuron` ↔
`GSE133912:Vis_1` because both land on WMBv1 SUPT_0655. That is AT agreeing
with AT, so it was tested with expression against a reference anchored by
dissection: Bakken's LGd-vs-LP DE genes (top 25 each way by score). Scores
are mean z(log1p CPM) of LGd-up minus LP-up genes, per Phillips cell.

| Phillips cluster | Projection | Mean score | Cells LGd-like |
|---|---|---|---|
| Som_1 | somatosensory | 1.35 | 100% |
| **Vis_1** | visual | **1.17** | **98%** |
| Mot_1 | motor | 0.78 | 90% |
| Vis_2 | visual | 0.29 | 72% |
| **Vis_3** | visual | **−0.70** | **9%** |
| Pfr_3 | prefrontal | −0.99 | 2% |

Within Visual (one library batch), the batch-matched DE agrees: the top 50 of
Vis_1 vs Vis_3 hold 14 of the 25 LGd-up genes and none of the LP-up genes;
Vis_3 vs Vis_1 holds 10 LP-up genes and no LGd-up ones. Pvalb is in 69% of
Vis_1 cells and 4% of Vis_3.

What this shows:

- The signature is **not dLGN-specific**: Som_1 scores highest. It separates
  first-order relay cells from higher-order ones (the LGd/LP contrast).
- Expression alone cannot say "dLGN" (Som_1 looks the same), and projection
  alone cannot either (Visual includes LP). Together, a first-order profile in
  visual-cortex-projecting cells points at dLGN, the first-order visual relay.
  This is the case for keeping the Phillips projection nodes (§1).
- The KB's dLGN relay markers Calb1 and Necab1 are **higher in the LP-like
  Vis_3** (92%, 94%) than in Vis_1 (59%, 41%). They are shell markers, and do
  not separate dLGN from LP. That is a curation note for `dlgn_relay_neuron`.

The candidate stays `CANDIDATE`: corroborated, not curated. Curating it needs
nucleus-level data (GSE133911) or the paper's own assignment.

## 5. Decisions (2026-12-04)

1. Yes: "how the cells were chosen" is the line, and a dataset's clusters are
   always a small taxonomy.
2. A new `definition_basis` value, `SELECTED_CELL_SET`: it reuses the node's
   slots and keeps the schema change small.
3. Small-taxonomy ids are `{dataset}:{label}`.
4. Observation counts on taxonomy terms go in `anatomical_location` with
   `cell_count`, as WMBv1 MERFISH counts do.
5. Agreed: no whole-dissection nodes; "clustered within" is recorded once,
   on the labelset (`within_labelset`).
6. The `GroupingBasis` values stand. A `FROM_RESULTS` union is read beside
   its members' rows, never alone.
7. Correspondence stays on the classical node for now (`at_source_sets`,
   gaining `source_node` and `basis`; see §7). `runs` are stored on the
   cell-set node and validated when written (exists, same dataset, holds the
   set), per the node access principles in `CLAUDE_dev.md` (§3).
8. `source_node` on today's AT evidence; moving AT evidence onto the source
   node waits.

## 6. Agent guidance: two skills

Both are proper skills (`.claude/skills/{name}/SKILL.md`, laid out like
`gene-id-curation`), called by name from whichever workflow needs them.

| | `cell-set-curation` (grounding) | `cell-set-evidence` (reading) |
|---|---|---|
| Question | What is this cell set, and how do we know? | What can this AT or DE result support? |
| Input | Dataset, describing paper, labelset columns | Cell-set nodes, AT/DE rows, correspondence |
| Work | Read methods and supplements; search full text, GEO series and sample metadata, protocols, companion papers | Apply rules to fields the index computes (`kind`, `purity_informative`, sibling splits) |
| Output | A structured result with quotes: how cells were chosen, what each label means, scope | The wording and limits of each claim |
| Callers | Dataset ingest (annotation-transfer Step 0), evidence-extraction | map-cell-type, gen-report, the #318 marker report |

**What is required at ingest and what can loop back.**

- *Required at ingest, fail closed:* the facts that decide a node's kind or
  what any result on it can mean: how cells were chosen, what each labelset
  is, what clustering was done within, scope exclusions, known batch
  confounds. Each is quoted. The pre-edit hook refuses an OBSERVATION
  labelset or an observation node without sources.
- *Can loop back:* correspondence to classical types (`basis: CANDIDATE`
  until a quote supports it) and author descriptions or markers on
  small-taxonomy terms.
- *Unknown is an answer:* the skill records what the source does not say
  (`identification.notes`, `Labelset.notes`) and never fills it in.

The skills are written after the thalamus backfill, from the log of that
session; the backfill itself is done by hand to the same rules.

## 7. Phasing

- **Phase 1 (schema PR):** `SELECTED_CELL_SET`; `ANY_OF` cell sets; the
  enums of §3.3 plus `LabelsetKind` and `CorrespondenceBasis`;
  `CellSetIdentification`, `GroupingRationale`, `ExcludedMember`,
  `CellSetRunRef`; the node slots of §3.4; `Dataset`, `Labelset`,
  `CellSetCollection`; `at_source_sets[].source_node` and `.basis`
  (CANDIDATE entries ignored by Stage B, Stage A scoring and at-coverage);
  validation of `kb/datasets/{id}/` in the hook and qc-content; cell-set
  nodes in the KB index. `AnnotationTransferDataset` removed.
- **Thalamus backfill:** Bakken and Phillips dataset records, small
  taxonomies and cell-set nodes, done in the pan-thalamus session.
- **Phase 2 (#345):** correspondence as edges (§3.7); AT manifest
  `source_cell_sets`, `purity_informative` and coverage denominators (§3.8);
  `source_node` on AT evidence (§3.10); derived `kind` and AT summary in the
  index; `BulkDataset` folded into `Dataset`; backfill of the remaining
  datasets (Winterer OLM and others); the two skills.
