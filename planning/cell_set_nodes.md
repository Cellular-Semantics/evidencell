# External cell sets as nodes — phase 1 design (#317)

Status: **design for review**. No schema or code changes until this is agreed.
Spec: #317. Phase 5 (within-dataset marker checks): #318.
Background: `planning/at_linking_proposal.md` §2, §4;
`planning/mapping_synthesis_and_evidence_quality.md` §3, §4.

## 1. Scope: small, multimodal datasets

Cell-set nodes are for **small datasets whose cells were identified by
something other than clustering**, where the node can carry what the dataset
showed about those cells:

- patch-seq (morphology, firing measured on the sequenced cells);
- retrograde labelling and Epi-Retro-Seq (projection target);
- small datasets dissected from one structure (location from dissection);
- genetic-driver-sorted sets (Cre line).

**Large clustered datasets are not cell-set nodes.** A dataset with its own
multi-level taxonomy and tens to hundreds of labels (Yao 2021 HPF, Hochgerner
2023 amygdala, Kozareva 2021 cerebellum) is a taxonomy. It is ingested with
`ingest-taxonomy` into `kb/taxonomy/{id}/` when we need it, and its labels are
then taxonomy nodes, reached by key like WMBv1's. Until then their
`at_source_sets` entries stay as they are.

Proposed rule of thumb, for the dataset record's review: a dataset goes to
`kb/datasets` when it has **few labels (≲ 20) and its identification basis is
not only clustering**; otherwise it waits for taxonomy ingest. Borderline cases
are decided per dataset and the reason recorded in `dataset.yaml`.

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

**Thalamus (current priority).** Location comes from the authors'
dissection whatever the labels are, so a dataset with DERIVED labels can still
give good location evidence. Two things are kept apart: the **cell set** (which
may be a dissection, a label, or both) and the **label origin**.

- **Bakken 2021 LGN (GSE182211): nucleus, the best example.** Each cell carries
  the authors' published cluster *and* its microdissection (`dissection_roi`:
  dLGN core, dLGN shell, LP, LGv). This gives AUTHOR cell sets of three shapes:
  - a published cluster (LABEL), e.g. `LGd`, `Chrna2`, `GABA5`;
  - a dissection (LABEL on `dissection_roi`), e.g. all LGv-dissected cells;
  - an intersection (FILTER, which exists already), e.g. `LGd` ∩ `dLGN - Shell`,
    the "LGd shell" set declared on `dlgn_shell_relay_neuron`. The authors
    call the microdissections enrichments, not clean separations; the node
    says so.

  The poolings in today's runs (`dLGN GABA (Chrna1-3)`, `LGv/IGL GABA
  (GABA3-6)`) become ANY_OF union nodes over AUTHOR clusters, marked DERIVED
  in the members' `parent_hierarchy` — the grouping is ours, the members are
  the authors'.
- **Phillips 2019 (GSE133912): projection.** Each cell's system (motor,
  somatosensory, visual, auditory, prefrontal) is set by the cortical
  injection site, not by its transcriptome: `RETROGRADE_LABEL`, AUTHOR labels,
  5 cell-set nodes plus their union. The nuclei dissected per system are not
  recorded (the run README infers VAL, VB/PO, LG/LP, MGB, MD from the authors'
  code), so location is weaker than projection and must say so.
- **Li 2020 TRN (GSE145273 / SCP344): nucleus.** TRN dissection, with the
  authors' per-cell types (Spp1+, Ecel1+, DN, DP); the paper places Spp1+ in
  the core and Ecel1+ in the shell. `ANATOMICAL_DISSECTION`, AUTHOR labels.
- **Gao 2023 PVT (GSE208707): dissection plus in-situ position, DERIVED
  labels.** The PVT region was dissected (neighbours MD, Hb, IMD, BSTpr come
  with it). PVT1-5 are not deposited; our labels assign them from the paper's
  marker sets. The paper's multiplex ISH gives each subtype an
  antero-posterior bias (PVT3/4 anterior, PVT1/2 posterior, PVT5 pan-PVT):
  cluster-level `IN_SITU_POSITION` evidence, quote-backed, that sits well on
  DERIVED nodes. The deposited phase-1 labels ("Neurons (1)"…"(8)") are
  AUTHOR.
- **Kapustina 2024 ATN (GSE227627)** is like Gao: AD/AV/AM re-created from
  published markers, so location per label is inferred from markers. It is
  still a cell-set dataset; its nodes are DERIVED.

**What DERIVED rules out.** Labels assigned *from marker expression* (Gao
PVT1-5, Kapustina AD/AV/AM) make within-dataset DE of those markers circular,
so #318 refuses them for marker checks (`DERIVED_FROM_EXPRESSION`). Sets defined by dissection,
projection or the authors' own clustering are not circular. A union of AUTHOR clusters (Bakken GABA3-6, `DERIVED_GROUPING`) is fine: the grouping is ours, the cell
assignments are not.

**Order (thalamus first):** Bakken 2021 and Phillips 2019 as the worked
examples; then Li 2020 TRN, then Gao 2023 and Kapustina 2024 (DERIVED).
Hippocampus patch-seq (Que 2021, Winterer 2019) after.

## 3. Schema changes

All in `schema/celltype_mapping.yaml`. Names are proposals.

### 3.1 `CellSetSpec`: an any-of kind

`CellSetKind` gains **`ANY_OF`**; `CellSetSpec` gains `members: [CellSetSpec]`
(ANY_OF only). The canonical key sorts the members, so `{hBC, vBC}` and
`{vBC, hBC}` are one set. FILTER stays an intersection. The DE store keys on
the same spec, so a DE run on a union set needs nothing else.

```yaml
cell_set:
  kind: ANY_OF
  members:
    - {kind: LABEL, dataset_accession: "GEO:GSE142546", labelset: morphological_type, label: hBC}
    - {kind: LABEL, dataset_accession: "GEO:GSE142546", labelset: morphological_type, label: vBC}
```

### 3.2 New enums

- **`IdentificationBasis`**: how the dataset picked out these cells.
  `MORPHOLOGY`, `ELECTROPHYSIOLOGY`, `RETROGRADE_LABEL`, `GENETIC_DRIVER`,
  `ANATOMICAL_DISSECTION`, `IN_SITU_POSITION`, `CLUSTER_ANNOTATION`.
  This is the vocabulary of `mapping_synthesis_and_evidence_quality.md` §3
  minus `MULTIMODAL`, `REVIEW_ASSERTION` and `NOT_STATED`, which describe a
  marker claim, not a cell set. On the node it is **multivalued**: a
  patch-seq set is `[MORPHOLOGY, ELECTROPHYSIOLOGY]`, Winterer's Sst-OLM is
  `[GENETIC_DRIVER, MORPHOLOGY]`; multimodal = more than one value.
  Open: share one enum with the marker rubric (adding the three marker-only
  values there) or keep two.
- **`LabelOrigin`** (#313):
  - `AUTHOR`: the authors drew this set (a published label, or their
    per-cell dissection or projection metadata);
  - `DERIVED_GROUPING`: our union or intersection of AUTHOR sets (Bakken
    GABA3-6, LGd ∩ shell); the cell assignments are the authors';
  - `DERIVED_FROM_EXPRESSION`: we assigned cells from expression (marker
    sets, re-clustering): Gao PVT1-5, Kapustina AD/AV/AM. Within-dataset
    marker checks (#318) refuse these as circular.

### 3.3 The cell-set node

A `CellTypeNode` with `definition_basis: PRIOR_TRANSCRIPTOMIC` and these new
slots:

| Slot | Range | Meaning |
|---|---|---|
| `cell_set` | `CellSetSpec` | identity; required for cell-set nodes |
| `identification_basis` | `IdentificationBasis`, multivalued | which properties were measured on these very cells |
| `label_origin` | `LabelOrigin` | whether the authors drew this label |
| `runs` | `RunRef`, multivalued | AT, DE and expression runs that analysed this set (principle 3); each checked on write: run exists, has this dataset and label |

`RunRef`: `run_id`, `kind` (AT / DE / EXPRESSION), optional `variant`
(result file, for multi-variant AT runs; #314).

`HierarchyNode` gains `node_id` (the parent cell-set node) and `origin`
(`LabelOrigin`). Cell-set nodes use `parent_hierarchy` exactly as atlas
nodes do: immediate parent to root, meaning "subcluster of". A union node
that the authors did not draw is listed with `origin: DERIVED`.

`prior_dataset_accession` and `prior_cluster_label` are deprecated by
`cell_set` and removed once the cerebellum nodes move (no alias).
`prior_reference` stays as the describing paper.

Properties use the existing slots (`anatomical_location`, `morphology`,
`electrophysiology`, `defining_markers`, `nt_type`, …) with sources from the
describing paper. Single-cell measurements are summarised with counts
("vertical axon arbour in 7 of 7 cells"); per-cell values stay in the data.

### 3.4 The dataset record

`kb/datasets/{dataset_id}/dataset.yaml`, class **`Dataset`** (tree root):

| Field | Notes |
|---|---|
| `id`, `accessions` | e.g. `dataset_GSE142546`, `[GEO:GSE142546]` |
| `describing_paper`, `authors`, `year`, `title` | as `BulkDataset` |
| `assay` | EFO term (#204): patch-seq, Smart-seq2, 10x, TRAP-seq, … |
| `species` | NCBITaxon |
| `dissection` | UBERON term(s), with source |
| `n_cells` | |
| `labelsets` | `[Labelset]`: `name` (obs column / SOFT field), `meaning`, `origin`, `parent_labelset` |
| `data_files` | as `BulkDataFile`, with `location` under `inputs/datasets/` |
| `scope_note` | why this dataset is a cell-set dataset and not a taxonomy (§1) |

`kb/datasets/{dataset_id}/cell_sets.yaml`, class **`CellSetCollection`**:
`dataset_id` + `nodes: [CellTypeNode]` (the cell-set nodes), so the graph
loader reads it like a graph file without edges.

`BulkDataset` and its pools fold into this in phase 2 (a pool is a cell set).
`AnnotationTransferDataset`, never used, is removed.

### 3.5 The correspondence edge

Classical → cell-set node, a `MappingEdge` in the classical node's graph file:

- predicate from `correspondence`: EXACT → `skos:exactMatch`, SUPERSET →
  `skos:broadMatch`, SUBSET → `skos:narrowMatch`, PARTIAL →
  `evidencell:PartialOverlapMatch`;
- evidence: the literature quotes (today's `at_source_sets[].sources`);
- `property_comparisons` of classical against cell-set properties.

Stage B and gen-report skip it: the endpoint's `definition_basis` is
`PRIOR_TRANSCRIPTOMIC`. It is not a mapping hypothesis.

### 3.6 AT run manifest

`AnnotationTransferRun` gains `source_labelset` (the obs column the run
scored) and `source_cell_sets: [CellSetSpec]` (one per scored source group;
an ANY_OF when the run grouped labels). `source_cluster_label` stays as the
free-text description. The ~26 runs are backfilled.

### 3.7 Index and validation

- KB index: cell-set nodes are `kind: cell_set` in `get_node()`
  (`planning/node_info_spec.md` reserves it).
- Referential integrity covers edges from `kb/graphs` to `kb/datasets`.
- The pre-edit hook and `qc-content` validate `kb/datasets/**` (#214).

## 4. Worked examples: Bakken 2021 and Phillips 2019

Illustrative. Labelsets and counts are from the GEO metadata (retrieved
2026-12-04); quote keys are the ones on today's `at_source_sets` entries.
Properties beyond identity are curated in phase 4.

### 4.1 Bakken 2021 LGN (GEO:GSE182211, mouse part)

GEO `mouse_LGN_2021_metadata.csv`, 2,187 cells (73 "Low Quality"). AUTHOR
fields used:

| Field | Values |
|---|---|
| `cluster_label` | 16 clusters: LGd 1012, Chrna2 252, LP 193, Chrna1 146, GABA5 126, GABA6 82, GABA1 54, Chrna3 54, Oligo1 53, GABA3 42, Oligo2 28, GABA2 26, GABA4 19, LGv 15, Oligo3 12, Low Quality 73 |
| `class_label` | Glut 1220, GABA 801, Non-Neuronal 93 |
| `dissection_roi` | dLGN - Core 1244, dLGN - Shell 570, LP 187, LGv 186 |
| `full_genotype` | Snap25-, Slc17a6-, Slc32a1-, Gad2-IRES-Cre × Ai14 (FACS on tdTomato) |
| `old.cluster` | the 2018 analysis, e.g. "RT Inh Pvalb", "vLGN Inh Shox2 Sox14" |

`kb/datasets/dataset_GSE182211_mouse/dataset.yaml` (abridged)

```yaml
id: dataset_GSE182211_mouse
record_type: Dataset
accessions: ["GEO:GSE182211"]
describing_paper: "PMID:34473054"
assay: {name_in_source: SMART-seq v4, term: EFO:0700016}   # term to be confirmed
species: "NCBITaxon:10090"
n_cells: 2187
dissection:
  - {term: "UBERON:...", name_in_source: dLGN core}           # one per dissection_roi
labelsets:
  - {name: class_label,    origin: AUTHOR, meaning: Broad class}
  - {name: cluster_label,  origin: AUTHOR, meaning: Published 2021 cluster, parent_labelset: class_label}
  - {name: dissection_roi, origin: AUTHOR, meaning: Microdissected region the cell was sorted from (an enrichment, not a clean boundary)}
  - {name: full_genotype,  origin: AUTHOR, meaning: Cre driver used for FACS}
data_files:
  - {relpath: GSE182211_mouse_LGN_2021_exon-matrix.csv.gz, location: inputs/datasets/GSE182211_bakken2021/,
     url: "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE182nnn/GSE182211/suppl/GSE182211_mouse_LGN_2021_exon-matrix.csv.gz",
     sha256: fd6148767afee344aa5c169a2d0e5f271b6de0b4811df03dd9ef1182ef5423cb, keyed_by: gene_symbol, normalisation: raw_counts}
  - {relpath: GSE182211_mouse_LGN_2021_metadata.csv.gz, location: inputs/datasets/GSE182211_bakken2021/,
     sha256: c99ab4f2224f357b8c5a8879c53558d40d07594533fa98e388d46bc979f45eee}
scope_note: 2,187 cells, 16 author clusters, per-cell dissection and Cre driver. Cell-set dataset.
```

`cell_sets.yaml`: the three shapes of set

```yaml
nodes:
  # a published cluster
  - id: bakken2021_lgd
    name: Bakken 2021 LGd (dLGN glutamatergic)
    definition_basis: PRIOR_TRANSCRIPTOMIC
    cell_set: {kind: LABEL, dataset_accession: "GEO:GSE182211", labelset: cluster_label, label: LGd}
    identification_basis: [CLUSTER_ANNOTATION, ANATOMICAL_DISSECTION]
    label_origin: AUTHOR
    parent_hierarchy:
      - {level: class_label, name: Glut, node_id: bakken2021_glut, origin: AUTHOR}
    runs:
      - {run_id: at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1, kind: AT}
    anatomical_location:            # from dissection_roi counts, with the paper's caveat
      - {term: "UBERON:...", name_in_source: dLGN, sources: [{ref: "PMID:34473054", quote_key: 237389962_45eeb70e}]}

  # a cluster ∩ a dissection
  - id: bakken2021_lgd_shell
    name: Bakken 2021 LGd cells from the dLGN shell dissection
    definition_basis: PRIOR_TRANSCRIPTOMIC
    cell_set:
      kind: FILTER
      dataset_accession: "GEO:GSE182211"
      where:
        - {labelset: cluster_label,  label: LGd}
        - {labelset: dissection_roi, label: dLGN - Shell}
    identification_basis: [ANATOMICAL_DISSECTION]
    label_origin: DERIVED_GROUPING
    parent_hierarchy:
      - {level: cluster_label, name: LGd, node_id: bakken2021_lgd, origin: AUTHOR}
    runs:
      - {run_id: at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1, kind: AT}

  # a union of published clusters
  - id: bakken2021_lgv_igl_gaba
    name: Bakken 2021 LGv/IGL GABAergic clusters (GABA3-6)
    definition_basis: PRIOR_TRANSCRIPTOMIC
    cell_set:
      kind: ANY_OF
      members:
        - {kind: LABEL, dataset_accession: "GEO:GSE182211", labelset: cluster_label, label: GABA3}
        - {kind: LABEL, dataset_accession: "GEO:GSE182211", labelset: cluster_label, label: GABA4}
        - {kind: LABEL, dataset_accession: "GEO:GSE182211", labelset: cluster_label, label: GABA5}
        - {kind: LABEL, dataset_accession: "GEO:GSE182211", labelset: cluster_label, label: GABA6}
    identification_basis: [CLUSTER_ANNOTATION]
    label_origin: DERIVED_GROUPING
    parent_hierarchy:
      - {level: class_label, name: GABA, node_id: bakken2021_gaba, origin: AUTHOR}
    runs:
      - {run_id: at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1, kind: AT}
```

Each member (`bakken2021_gaba3` … `gaba6`) lists the union in its
`parent_hierarchy` with `origin: DERIVED_GROUPING`, and the class above it
with `origin: AUTHOR`.

Today's eight Bakken `at_source_sets` entries become correspondence edges to
these nodes:

| Classical node | Cell-set node | Predicate |
|---|---|---|
| dlgn_relay_neuron | bakken2021_lgd | exactMatch |
| dlgn_core_relay_neuron / dlgn_shell_relay_neuron | bakken2021_lgd_core / _shell | PartialOverlapMatch |
| dlgn_gabaergic_interneuron | bakken2021_dlgn_gaba (Chrna1-3 union) | exactMatch |
| lgv_igl_gabaergic_neuron | bakken2021_lgv_igl_gaba | narrowMatch |
| vlgn_gabaergic_neuron | bakken2021_gaba3, _gaba5 (narrowMatch); _gaba4 (PartialOverlapMatch) | |

### 4.2 Phillips 2019 (GEO:GSE133912)

GEO `thal_singlecell_metadata.csv`, 1,972 cells (20 flagged `is_ODC`). AUTHOR
fields: `Projection` (Motor 484, Visual 435, Prefrontal 388, Auditory 380,
Somatosensory 285), `cluster` (17, nested in Projection: Mot_1-4, Vis_1-3, …),
`joint_cluster` (9 across systems). No field records the nucleus dissected.

```yaml
nodes:
  - id: phillips2019_visual
    name: Phillips 2019 visual-cortex-projecting thalamic neurons
    definition_basis: PRIOR_TRANSCRIPTOMIC
    cell_set: {kind: LABEL, dataset_accession: "GEO:GSE133912", labelset: Projection, label: Visual}
    identification_basis: [RETROGRADE_LABEL]
    label_origin: AUTHOR
    parent_hierarchy:
      - {level: Projection, name: cortex-projecting (all 5 systems), node_id: phillips2019_all, origin: DERIVED_GROUPING}
    runs:
      - {run_id: at_run_20261115_phillips2019_projection_mmc_wmbv1, kind: AT}
    anatomical_location:
      - name_in_source: visual cortex
        location_type: AXON_TARGET          # the injection site; #213
        sources: [{ref: "PMID:31527803", quote_key: 202579938_...}]
    notes: Nuclei dissected are not recorded; LG/LP is inferred from the authors' code.
```

The per-system clusters (`Vis_1` … `Vis_3`) are child nodes with
`parent_hierarchy` → `phillips2019_visual` (AUTHOR). The union
`phillips2019_all` takes today's `thalamic_glutamatergic_projection_neuron`
entry (narrowMatch). New correspondences become possible, e.g.
`dlgn_relay_neuron` ↔ `phillips2019_visual` (PartialOverlapMatch: Visual also
contains LP cells), which carries **projection** evidence to the dLGN node.

## 5. Open questions for review

1. The §1 rule of thumb for "cell-set dataset vs taxonomy".
2. One `IdentificationBasis` enum shared with the marker rubric, or two.
3. Whether the correspondence edge lives in the classical node's graph file
   (as above) or with the dataset.
4. `runs` on the node vs resolving AT by `cell_set` key at read time. Principle
   3 says reference directly; the cost is updating nodes when runs are added.
5. The three `LabelOrigin` values (§3.2), in particular whether
   `DERIVED_FROM_EXPRESSION` nodes belong in the KB at all or only in AT runs.
