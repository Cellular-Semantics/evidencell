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

## 4. Worked example: Que 2021

Illustrative; quote keys are from the existing hippocampus store but the
properties are not yet curated (phase 4).

`kb/datasets/dataset_GSE142546/dataset.yaml`

```yaml
id: dataset_GSE142546
record_type: Dataset
accessions: ["GEO:GSE142546"]
describing_paper: "PMID:33398060"
assay: {term: "EFO:0030062", name_in_source: Patch-seq}   # term to be confirmed
species: "NCBITaxon:10090"
dissection:
  - {term: "UBERON:0003881", name_in_source: CA1}         # with sources
n_cells: 128
labelsets:
  - name: morphological_type
    meaning: Morphological class from reconstructed axon and dendrites
    origin: AUTHOR
  - name: morphological_class
    meaning: hBC+vBC → BC, hBIC+vBIC → BIC, as grouped in the paper
    origin: AUTHOR        # DERIVED if the paper never draws BC/BIC as a level
data_files:
  - {relpath: tpm.tsv.gz, location: inputs/datasets/GSE142546_que2021/, keyed_by: gene_symbol, normalisation: TPM}
  - {relpath: family.soft.gz, location: inputs/datasets/GSE142546_que2021/, notes: per-cell labels in Sample_characteristics}
scope_note: Patch-seq; 7 labels identified by morphology. Cell-set dataset.
```

`kb/datasets/dataset_GSE142546/cell_sets.yaml` (two of the nodes)

```yaml
dataset_id: dataset_GSE142546
nodes:
  - id: que2021_bc
    name: Que 2021 basket cell (BC)
    definition_basis: PRIOR_TRANSCRIPTOMIC
    cell_set:
      kind: ANY_OF
      members:
        - {kind: LABEL, dataset_accession: "GEO:GSE142546", labelset: morphological_type, label: hBC}
        - {kind: LABEL, dataset_accession: "GEO:GSE142546", labelset: morphological_type, label: vBC}
    identification_basis: [MORPHOLOGY]
    label_origin: AUTHOR
    runs:
      - {run_id: at_run_20260508_que2021_pvin_mmc_wmbv1, kind: AT}
    morphology:
      axon: perisomatic arbour in stratum pyramidale (n of n cells)
      sources: [{ref: "PMID:33398060", quote_key: 230508306_5a37e659}]

  - id: que2021_vbc
    name: Que 2021 vertical basket cell (vBC)
    definition_basis: PRIOR_TRANSCRIPTOMIC
    cell_set: {kind: LABEL, dataset_accession: "GEO:GSE142546", labelset: morphological_type, label: vBC}
    identification_basis: [MORPHOLOGY]
    label_origin: AUTHOR
    parent_hierarchy:
      - {level: morphological_class, name: BC, node_id: que2021_bc, origin: AUTHOR}
```

Edge in `kb/graphs/hippocampus/pv_basket_cell_hippocampus.yaml`, replacing
the `at_source_sets` entry `(GEO:GSE142546, BC, EXACT)`:

```yaml
- subject_id: pv_basket_cell_hippocampus
  object_id: que2021_bc
  predicate: skos:exactMatch
  evidence:
    - {evidence_type: LITERATURE, ref: "PMID:33398060", quote_key: 230508306_5a37e659}
  property_comparisons:
    - {property: morphology, alignment: CONSISTENT, notes: perisomatic axon in both}
```

The AT evidence then reaches the classical node through the cell-set node's
`runs`, and `at-landing` still finds it from the atlas side.

## 5. Open questions for review

1. The §1 rule of thumb for "cell-set dataset vs taxonomy".
2. One `IdentificationBasis` enum shared with the marker rubric, or two.
3. Whether the correspondence edge lives in the classical node's graph file
   (as above) or with the dataset.
4. `runs` on the node vs resolving AT by `cell_set` key at read time. Principle
   3 says reference directly; the cost is updating nodes when runs are added.
5. Que's BC/BIC: AUTHOR level or DERIVED grouping — to check in the paper.
6. The three `LabelOrigin` values (§3.2), in particular whether
   `DERIVED_FROM_EXPRESSION` nodes belong in the KB at all or only in AT runs.
