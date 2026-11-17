## CellTypeNode fields: properties phase

### `anatomical_location`

**Question:** Where are this type's cell bodies? If the type is defined partly by where its axon or dendrites go, where do they go? Give the most specific structure the sources support.

Range: AnatomicalLocation (optional, list)

Anatomical location(s) of this cell type. Each entry is an AnatomicalLocation (OntologyTerm + optional compartment). Prefer Allen atlas terms (MBA for mouse; DHBA or HBA for human/primate); use UBERON as fallback. Look up via OLS4. name_in_source carries the region name as written in the source (e.g. "GPi shell region", "GPi"). Multiple entries for types that span regions or are defined relative to multiple structures. Set compartment (SOMA, AXON_TARGET, DENDRITE) when a type has different compartments in different regions (e.g. OLM: soma in SO, axon in SLM). Leave compartment absent when location is not compartment-specific or compartment is unknown.

### `colocated_types`

**Question:** Which other cell types do the sources describe as intermingled with, or adjacent to, this type?

Range: CellTypeColocation (optional, list)

Other cell types that co-localise with or are spatially adjacent to this type. Records relative positional context separately from the anatomical location above (e.g. "adjacent to GPi core neurons").

### `defining_markers`

**Question:** Which genes or proteins do the sources use to identify this type, and how was each one detected in each source?

Range: GeneDescriptor (optional, list)

Markers used to define this type. For classical/literature nodes: markers from the original type description. For atlas nodes: defining markers from the atlas (cluster.markers.combo or equivalent).

### `negative_markers`

**Question:** Which markers do the sources explicitly show to be absent from this type? A marker that is simply not mentioned is not absent.

Range: GeneDescriptor (optional, list)

Markers explicitly shown to be absent (all node types).

### `neuropeptides`

**Question:** Which neuropeptides do the sources report this type expressing?

Range: GeneDescriptor (optional, list)

Neuropeptide co-transmitters expressed by this cell type (all node types). For classical nodes: from literature (populate sources on each GeneDescriptor). For atlas nodes: from atlas np.markers column (sources left empty). Separate from defining_markers because neuropeptide identity is a distinct functional property — though a gene may appear in both lists (e.g. Sst as a defining marker AND as a neuropeptide co-transmitter). Examples: Sst, Vip, Cck, Npy, Pnoc.

### `nt_type`

**Question:** Which neurotransmitter does this type release? Is that shown directly in the sources, or inferred from context?

Range: NeurotransmitterType (optional, single value)

Neurotransmitter type of this cell type. Applies to both classical and atlas terminal nodes (unified field, replaces atlas_nt_type). Carries the naming triple: name_in_source (verbatim source label), cl_terms (CL identifiers), sources (evidence provenance).

### `electrophysiology`

**Question:** How do the sources describe this type's intrinsic electrical properties (firing pattern, sag, adaptation, bursting), and in what preparation were they recorded?

Range: ElectrophysiologyProfile (optional, single value)

Electrophysiological characterisation with nested evidence sources. Replaces former electrophysiology_class (string) + ephys_sources (list) pair.

### `morphology`

**Question:** How do the sources describe this type's soma, dendrites and axon?

Range: MorphologyProfile (optional, single value)

Morphological characterisation with nested evidence sources. Replaces former morphology_notes (string) + morphology_sources (list) pair.

### `definition_references`

**Question:** Which papers first established, or best characterise, this cell type?

Range: string (optional, list)

General source citations for this node's defining properties — the key papers that established or characterised this cell type. DOI or PMID strings. Not property-scoped; for property-specific provenance use the nested sources on electrophysiology, morphology, anatomical_location, nt_type, and marker GeneDescriptors. Not needed for atlas terminal nodes — use metadata_url on AtlasMetadataEvidence instead.

### `notes`

**Question:** What caveats remain that no other field can hold, such as contradictions between sources, claims that differ by species, or suspected heterogeneity? Findings that answer another question belong in that question's field, not here.

Range: string (optional, single value)

Any caveats or observations not captured by other fields

## Shapes of the classes these fields use

### AnatomicalLocation

An anatomical region associated with a cell type, with optional compartment annotation. Inherits id, label, name_in_source from OntologyTerm. When compartment is omitted, the location applies to the whole cell or compartment is unspecified.

- `compartment` (optional, single value; CellCompartment): Which cellular compartment resides in this region. Required when a cell type spans multiple regions with different compartments (e.g. OLM: soma in SO, axon in SLM). Leave absent for atlas terminal nodes (MERFISH captures soma implicitly) and for types where location is not compartment-specific.
  - `SOMA`: Cell body location
  - `AXON_TARGET`: Axonal projection target region
  - `DENDRITE`: Dendritic arbor region
- `cell_count` (optional, single value; integer): Number of cells of this type with soma strictly registered to this anatomical region (legacy in-region count). Populated from atlas MERFISH registration data (e.g. WMBv1 anat cell counts per cluster per region). Enables ranking of anatomical locations by cell abundance. Leave absent for non-atlas nodes.
- `cell_ratio` (optional, single value; float): Legacy BCKG-stored ratio (= cell_count / cluster total cell count). Upstream renamed the source edge property to `obsolete_cell_ratio` (cosmetic churn — same value), retained here under the legacy name for audit and continuity. New region-inclusion logic should prefer `ratio_in_or_near_100um`. Leave absent for non-atlas nodes.
- `count_in_or_near_100um` (optional, single value; integer): Count of cells of this type with soma in or within 100µm of this anatomical region. Per-source contribution (one AnatomicalLocation entry per (region, source DOI) — see `sources`). Currently the authoritative spatial count; `cell_count` is restricted to soma strictly in-region. Populated from upstream brain_cell_KG `countInOrNear100um` spatial-edge property.
- `ratio_in_or_near_100um` (optional, single value; float): Fraction of cluster cells with soma in or within 100µm of this region (= count_in_or_near_100um / cluster total cell count). The active region-inclusion cutoff is applied upstream against this value; evidencell does no further thresholding. Prefer this over `cell_ratio` for new region-presence logic.
- `cell_count_completeness` (optional, single value; CellCountCompleteness): Provenance of `cell_count` / `count_in_or_near_100um` rollup on this anat term. brain_cell_KG materialises three classes of spatial-annotation edges: (a) painted CCF2020 leaf domains carry no completeness tag — counts are authoritative spatial registrations; (b) `exact` rollups group only painted domains (or their descendants); counts are exact sums and are trustworthy; (c) `lower_bound` rollups include some non-painted descendants whose cells aren't captured; counts are floors — non-zero means "at least this many cells here, probably more"; zero is uninformative. Stage B mapping subagents + report-time agents should caveat `lower_bound` rollup citations accordingly. Leave absent for painted-domain entries.
  - `exact`: Rollup whose descendants are all CCF2020 painted domains (or descendants thereof); the count is an exact sum and can be cited without caveat.
  - `lower_bound`: Rollup that includes some non-painted descendants whose cells are not captured; the count is a floor. Non-zero values mean "at least this many cells in the region"; zero is uninformative. Cite with explicit caveat in mapping rationales.
- `sources` (optional, list; PropertySource): Evidence sources for this specific anatomical location assertion. Populate for classical and prior-transcriptomic nodes, especially for sub-regional claims where location is specific or contested. scope is critical where location is context-dependent. Leave empty for atlas terminal nodes (provenance implicit from atlas + cell_set_accession).
- `id` (required, single value; string): Ontology CURIE from a recognised namespace. Pattern enforces a known prefix — add new prefixes here when new ontologies are adopted (e.g. HOMBA when released). Examples: CL:0000540, UBERON:0001950, NCBITaxon:10090, MBA:1031, HBA:12898, DHBA:10344.
- `label` (required, single value; string): Canonical label from the ontology (must match exactly). Required for the validator hook correction loop — the hook verifies id:label pairs against OAK local databases.
- `name_in_source` (required, single value; string): Text as it appears in the source document or atlas. Always record — even when identical to the canonical label — because source context matters for review and traceability. Examples: - source "macaque" → label "Primates" (NCBITaxon:9443) - source "GPi" → label "internal segment of globus pallidus" (UBERON:0002474) - source "GPi shell neuron" → label "internal globus pallidus shell projection neuron" (CL:4310096) - source "internal segment of globus pallidus" → label same (populate identically when no discrepancy)

### CellTypeColocation

A cell type that co-localises with or is spatially associated with the type being described. Used to record relative positional context separately from the absolute anatomical location.

- `neighboring_type` (required, single value; string): Name or local node ID of the colocating cell type, e.g. "GPi core neuron (PVALB+)", "Purkinje cell", "classical_basket"
- `spatial_relationship` (optional, single value; string): Spatial relationship descriptor. Suggested values: ADJACENT, PROXIMAL, DISTAL, INTERSPERSED, SAME_LAYER, LAYER_BORDER. Free text also acceptable.
- `notes` (optional, single value; string): Free-text context or citation supporting this colocation claim

### GeneDescriptor

A gene identified by the universal naming triple (name_in_source | id | label). For genes, symbol fills both the name_in_source and label roles: gene symbols ARE their own canonical labels in scientific usage, and recording the symbol as written in the source preserves species case convention (Sst vs SST) and the exact source wording. ncbi_gene_id is the stable cross-species identifier (the id role). Evidence sources for the marker assertion are recorded in the sources list.

- `symbol` (required, single value; string): Gene symbol exactly as it appears in the source: e.g. Sst, Pvalb, Slc17a6 (mouse convention) or SST, PVALB, SLC17A6 (human convention). Serves as both name_in_source and label — gene symbols are their own canonical identifiers in scientific usage. ncbi_gene_id gives the stable cross-species identifier.
- `modifier` (optional, single value; string): Expression context: HIGH, LOW, ABSENT, ENRICHED
- `ncbi_gene_id` (optional, single value; string): NCBI Gene ID as CURIE, e.g. NCBIGene:20604 (Mus musculus Sst). Species-specific; preferred for multi-species use. Use Translator NodeNormalization for cross-species mapping: https://github.com/NCATSTranslator/NodeNormalization
- `hgnc_id` (optional, single value; string): HGNC ID (human-only). Deprecated in favour of ncbi_gene_id; retained for backward compatibility.
- `category` (optional, single value; MarkerCategory): Functional category of this marker in the unified markers list. Use when populating GeneDescriptor entries in CellTypeNode.markers. Leave absent for entries in the legacy separate fields (defining_markers, neuropeptides, merfish_markers) where the field name itself encodes the category.
  - `DEFINING`: Global defining markers — discriminate this type across the full taxonomy (e.g. cluster_markers_combo in WMBv1).
  - `DEFINING_SCOPED`: Within-subclass or within-supertype scoped markers — most informative within a narrower comparison context (e.g. cluster_markers_combo_within_subclass).
  - `TF`: Transcription factor markers (e.g. cluster_TF_markers_combo in WMBv1).
  - `NEUROPEPTIDE`: Neuropeptide co-transmitter markers. Pair with expression_score where available (e.g. from np_markers precomputed stats: Vip:9.2).
  - `NT_MARKER`: Genes providing evidence for the neurotransmitter type assertion: Gad1/Gad2 (GABA), Slc17a6/Slc17a7 (glutamate), Th (dopamine), Slc6a4 (serotonin), etc. Populate on classical nodes where NT type is inferred from marker expression rather than direct physiology.
  - `MERFISH`: MERFISH spatial transcriptomics panel markers — distinguish this type in the spatial panel (e.g. merfish_markers_combo in WMBv1).
- `expression_score` (optional, single value; float): Expression level score from precomputed atlas stats. Populated for NEUROPEPTIDE markers from np_markers precomputed data (e.g. Vip:9.2 means Vip neuropeptide score = 9.2 in this cluster's stats). Leave absent for markers without quantitative score data.
- `sources` (optional, list; MarkerSource): Evidence sources for this marker assertion. Multiple sources allowed — e.g. protein evidence from one paper and transcript evidence from another. Populate for classical and prior-transcriptomic nodes. Leave empty for atlas node markers (atlas_markers, merfish_markers) — provenance is implicit from the parent node's atlas + cell_set_accession.

### NeurotransmitterType

The neurotransmitter identity of a cell type, recorded as the universal naming triple: name_in_source (verbatim source label) + cl_terms (CL ontology identifiers) + sources (evidence provenance). Used for both classical and atlas nodes — replaces the previous split between nt_type (free string) and atlas_nt_type (verbatim string). For dual/co-transmitter types, list both CL terms in cl_terms. The name_in_source captures the compound label as written in the source (e.g. "Glut-GABA", "GABA-Glut (dual)") — ordering may differ between atlases (WMBv1 lists dominant NT first; HMBA BG lists GABA first by convention). Use name_in_source to preserve this exactly; the cl_terms list is order-independent. CL terms for common neurotransmitter types: CL:0000617 GABAergic neuron CL:0000679 glutamatergic neuron CL:0000108 cholinergic neuron CL:0000084 glycinergic neuron (Note: verify in current CL release) CL:0000700 dopaminergic neuron CL:0000561 serotonergic neuron (Note: verify in current CL release) For types not covered by a single CL term, record the closest available and note the limitation in sources[].scope or a node-level notes field. On ATLAS_TRANSCRIPTOMIC nodes: set name_in_source to the verbatim atlas label; cl_terms recommended but optional (atlas naming is primary). Leave sources empty — provenance is implicit from atlas + cell_set_accession.

- `name_in_source` (required, single value; string): NT label exactly as written in the source paper or atlas, e.g. "GABA", "Glut-GABA", "GABA-Glut (dual)", "GABA/Glycine", "Glut". Preserves source naming convention including ordering, which can differ between atlases for the same biology.
- `cl_terms` (optional, list; OntologyTerm): CL ontology terms for this NT type. One entry per transmitter (e.g. two entries for a dual-transmitter type). Each OntologyTerm carries id, label, and name_in_source (the individual substance name as it appears in the source, e.g. "GABA", "Glut"). Strongly recommended for classical nodes; optional for atlas terminal nodes where atlas naming is primary.
- `sources` (optional, list; PropertySource): Evidence sources establishing this NT type. One or more PropertySource entries with ref, method, scope, snippet. method should describe how NT type was established, e.g. "IHC (GABA antibody)", "scRNA-seq (Gad2/Slc17a6 co-expression)", "electrophysiology (inhibitory PSPs recorded)". scope is important — NT type can differ across species or developmental stage. Leave empty on ATLAS_TRANSCRIPTOMIC nodes (provenance implicit).

### ElectrophysiologyProfile

Electrophysiological characterisation of a cell type: e-type classification and firing properties, with evidence provenance. Replaces the former electrophysiology_class string + ephys_sources list pair.

- `description` (required, single value; string): E-type label and firing properties. Free text. E.g. "fast-spiking", "regular-spiking adapting with pronounced sag (Ih)", "theta spiking resonance, high input resistance".
- `sources` (optional, list; PropertySource): Evidence sources for this electrophysiology characterisation. ref to the recording study; snippet from the e-type description. scope should note age, temperature, and preparation type (e.g. "P21 mouse, acute slice, 32°C").

### MorphologyProfile

Morphological characterisation of a cell type: key structural features with evidence provenance. Replaces the former morphology_notes string + morphology_sources list pair.

- `description` (required, single value; string): Key morphological features. Free text. E.g. "large soma, radially-projecting dendrites into ML", "horizontal dendrites in SO, axon ramifies in SLM".
- `sources` (optional, list; PropertySource): Evidence sources for this morphology characterisation. method e.g. "Golgi stain", "biocytin fill + confocal", "electron microscopy". Snippet from cell description section.

### PropertySource

Evidence source for a single property assertion on a node. Used as the nested sources list on property objects: NeurotransmitterType.sources, ElectrophysiologyProfile.sources, MorphologyProfile.sources, AnatomicalLocation.sources. For marker assertions use MarkerSource (extends PropertySource with the controlled marker_type field). Leave sources lists empty on ATLAS_TRANSCRIPTOMIC nodes — provenance is implicit from atlas + cell_set_accession (see header convention). Property-specific guidance for LLM population: NeurotransmitterType.sources — method should describe how NT type was established: "IHC (GABA/glutamate antibody)", "scRNA-seq (Gad2/Slc17a6 co-expression)", "electrophysiology (inhibitory PSPs recorded)". Scope is important — NT type can differ across species or developmental stage. ElectrophysiologyProfile.sources — ref to the recording study. Scope should note age, temperature, and preparation (acute slice, in vivo, etc.). MorphologyProfile.sources — method e.g. "Golgi stain", "biocytin fill + confocal", "electron microscopy". Snippet from the cell description section. AnatomicalLocation.sources — ref establishing the location claim. Scope is critical where location is context-specific or contested. For sub-regional claims (e.g. "shell region"), cite specifically.

- `ref` (required, single value; string): DOI (https://doi.org/...) or PMID (PMID:xxxxxxxx)
- `method` (optional, single value; string): How this property was detected or established. Free text. Examples: "IHC", "patch-clamp (acute slice)", "Golgi stain", "scRNA-seq", "smFISH", "retrograde tracing + scRNA-seq".
- `scope` (optional, single value; string): Experimental context: species, age, brain region, preparation. E.g. "adult mouse GPi", "human GPi post-mortem tissue", "P21 mouse cerebellum". Populate where context affects generalisability of the claim.
  - **Question:** In what species, age, brain region and preparation did this source make the observation?
- `snippet` (optional, single value; string): Verbatim quote from the cited source supporting this assertion. Strongly recommended — primary material for reviewers at the evidence gate. Must be exact text from the source, no paraphrase. If quote_key is set, snippet may be omitted (dereferenceable from references.json). If both are present, snippet is the verified text.
- `quote_key` (optional, single value; string): Content-hashed key into the region's references.json quote store. Format: {corpus_id}_{hash8} where hash8 is the first 8 hex chars of SHA-256 of the normalised quote text. Allows quote lookup without embedding full text in the KB YAML. Set by asta-report-ingest and cite-traverse workflows. Reports dereference to include snippet text.
- `notes` (optional, single value; string): Curator-derived analysis notes for this source: computed statistics, re-analysis observations, cross-subtype comparisons. Distinct from snippet (which must be a verbatim quote from the cited source). Examples: "Detected in 46/46 cells (100%); mean counts 305273", "Htr3a-OLM 43% vs Sst-OLM 26% — subtype-specific expression".
- `support` (optional, single value; EvidenceSupport): Whether this source supports, refutes, or is ambiguous for the property assertion. Set by cite-traverse and evidence-extraction workflows. Omit when support level is implicit (e.g. all sources on a property are assumed SUPPORT unless stated otherwise).
  - `SUPPORT`
  - `REFUTE`
  - `PARTIAL`: Supports some aspects but not all
  - `WEAK`: Non-zero but weak evidence — e.g. marker match with anatomical mismatch, or a speculative assignment retained as placeholder.
  - `NO_EVIDENCE`: Assessed but no relevant evidence found
- `source` (optional, single value; string): Workflow provenance tag identifying when/how this source was added. E.g. "cite_traverse_2026_04_10", "asta_survey_2026_03". Machine-set; not for human editing.
- `added_by` (optional, single value; string): Identifier of the agent or workflow run that wrote this entry. E.g. "evidence_extraction_olm_cell_ca1_2026-04-22". Machine-set; not for human editing.

### MarkerSource

Evidence source for a marker assertion. Extends PropertySource with a controlled marker_type field (see MarkerType). Use in GeneDescriptor.sources. marker_type is required; use NOT_STATED when neither the quote nor the cited paper's methods name an assay. Examples: - marker_type: PROTEIN method: "IHC (SST antibody)" scope: "adult human GPi" snippet: "SST+/SLC17A6+/SLC32A1+ neurons are located on the borders of the GPi" ref: "https://doi.org/10.1016/j.neuron.2017.03.017" - marker_type: TRANSCRIPT method: "snRNA-seq" scope: "adult mouse, WMBv1" snippet: "Sst neuropeptide marker present in clusters 1996 and 1997" ref: "https://doi.org/10.1038/s41586-023-06812-z" - marker_type: TRANSGENE_REPORTER method: "GAD67-GFP transgenic reporter (knock-in)" scope: "adult mouse dLGN" quote_key: "<corpus_id>_<hash>" ref: "PMID:xxxxxxxx" - marker_type: NOT_STATED method: "review statement; assay not named in quote" scope: "mouse TRN" quote_key: "<corpus_id>_<hash>" ref: "PMID:xxxxxxxx"

- `marker_type` (required, single value; MarkerType): How expression was established, as stated by this source: PROTEIN, TRANSCRIPT, TRANSGENE_REPORTER, or NOT_STATED when the source names no assay. Required so that every source records an explicit choice; NOT_STATED is a valid choice, a guessed PROTEIN/TRANSCRIPT is not. The specific technique goes in PropertySource.method (free text).
  - **Question:** Does this source say how the marker was detected: antibody (protein), RNA (transcript), or a reporter or Cre line? If it does not say, the answer is NOT_STATED.
  - `PROTEIN`: Protein-level detection of the endogenous gene product: IHC, immunofluorescence, western blot, proximity ligation assay, mass spectrometry.
  - `TRANSCRIPT`: Transcript-level detection of the endogenous gene product: bulk RNA-seq, scRNA-seq, snRNA-seq, ISH, smFISH, RNAscope, qPCR, MERFISH, Visium, or other spatial transcriptomics.
  - `TRANSGENE_REPORTER`: Expression inferred from a transgenic reporter or driver line in which the marker gene's regulatory elements drive a reporter or recombinase (e.g. Pvalb-IRES-Cre;Ai14, GAD67-GFP, BAC Drd1-EGFP). Neither the endogenous transcript nor protein is detected directly. Cre-dependent labelling reports cumulative (including developmental) expression; BAC transgenics may label ectopically. Record the line and allele type in method. Attach to the driver gene (Gad1 for GAD67-GFP), not the reporter. Antibody staining against the reporter (anti-GFP) is still TRANSGENE_REPORTER; staining against the endogenous protein is a separate PROTEIN source.
  - `NOT_STATED`: The source does not state how the marker was detected — neither the quoted passage nor (where checked) the cited paper's methods name an assay. Typical of review statements ("TRN neurons are PV+"). Do not infer PROTEIN from a protein-style name (PV, SOM, GAD67) or TRANSCRIPT from a gene symbol. Applies to this source only: when another paper states the assay, add it as a separate MarkerSource; revise this entry only if this same paper's methods are found to state it.
- `ref` (required, single value; string): DOI (https://doi.org/...) or PMID (PMID:xxxxxxxx)
- `method` (optional, single value; string): How this property was detected or established. Free text. Examples: "IHC", "patch-clamp (acute slice)", "Golgi stain", "scRNA-seq", "smFISH", "retrograde tracing + scRNA-seq".
- `scope` (optional, single value; string): Experimental context: species, age, brain region, preparation. E.g. "adult mouse GPi", "human GPi post-mortem tissue", "P21 mouse cerebellum". Populate where context affects generalisability of the claim.
  - **Question:** In what species, age, brain region and preparation did this source make the observation?
- `snippet` (optional, single value; string): Verbatim quote from the cited source supporting this assertion. Strongly recommended — primary material for reviewers at the evidence gate. Must be exact text from the source, no paraphrase. If quote_key is set, snippet may be omitted (dereferenceable from references.json). If both are present, snippet is the verified text.
- `quote_key` (optional, single value; string): Content-hashed key into the region's references.json quote store. Format: {corpus_id}_{hash8} where hash8 is the first 8 hex chars of SHA-256 of the normalised quote text. Allows quote lookup without embedding full text in the KB YAML. Set by asta-report-ingest and cite-traverse workflows. Reports dereference to include snippet text.
- `notes` (optional, single value; string): Curator-derived analysis notes for this source: computed statistics, re-analysis observations, cross-subtype comparisons. Distinct from snippet (which must be a verbatim quote from the cited source). Examples: "Detected in 46/46 cells (100%); mean counts 305273", "Htr3a-OLM 43% vs Sst-OLM 26% — subtype-specific expression".
- `support` (optional, single value; EvidenceSupport): Whether this source supports, refutes, or is ambiguous for the property assertion. Set by cite-traverse and evidence-extraction workflows. Omit when support level is implicit (e.g. all sources on a property are assumed SUPPORT unless stated otherwise).
  - `SUPPORT`
  - `REFUTE`
  - `PARTIAL`: Supports some aspects but not all
  - `WEAK`: Non-zero but weak evidence — e.g. marker match with anatomical mismatch, or a speculative assignment retained as placeholder.
  - `NO_EVIDENCE`: Assessed but no relevant evidence found
- `source` (optional, single value; string): Workflow provenance tag identifying when/how this source was added. E.g. "cite_traverse_2026_04_10", "asta_survey_2026_03". Machine-set; not for human editing.
- `added_by` (optional, single value; string): Identifier of the agent or workflow run that wrote this entry. E.g. "evidence_extraction_olm_cell_ca1_2026-04-22". Machine-set; not for human editing.

### OntologyTerm

An ontology identifier + canonical label + source name triple. All three fields are required. name_in_source is always recorded — even when it matches the canonical label — because source context is important for traceability and review.

- `id` (required, single value; string): Ontology CURIE from a recognised namespace. Pattern enforces a known prefix — add new prefixes here when new ontologies are adopted (e.g. HOMBA when released). Examples: CL:0000540, UBERON:0001950, NCBITaxon:10090, MBA:1031, HBA:12898, DHBA:10344.
- `label` (required, single value; string): Canonical label from the ontology (must match exactly). Required for the validator hook correction loop — the hook verifies id:label pairs against OAK local databases.
- `name_in_source` (required, single value; string): Text as it appears in the source document or atlas. Always record — even when identical to the canonical label — because source context matters for review and traceability. Examples: - source "macaque" → label "Primates" (NCBITaxon:9443) - source "GPi" → label "internal segment of globus pallidus" (UBERON:0002474) - source "GPi shell neuron" → label "internal globus pallidus shell projection neuron" (CL:4310096) - source "internal segment of globus pallidus" → label same (populate identically when no discrepancy)
