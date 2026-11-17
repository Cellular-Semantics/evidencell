## CellTypeNode fields: identity phase

### `name`

**Question:** What name do the sources most often use for this cell type? Use it as written; record the other names under synonyms.

Range: string (required, single value)

Human-readable name, e.g. "Lugaro cell", "1145 CB PLI Gly-Gaba_2"

### `synonyms`

**Question:** What other names or abbreviations do the sources use for this cell type? Cite, for each, a passage where the name is used for this type.

Range: TypeSynonym (optional, list)

Alternative names and abbreviations for this cell type, with evidence provenance. Populated during literature mining — synonym extraction is the first processing step for each paper (both survey and targeted paths). Used to expand queries in subsequent searches. Include all forms that appear in the literature or atlases: abbreviations (OLM), long forms if non-obvious, historical names, atlas labels used as cell type names. Do NOT include the canonical name field value itself. For ATLAS_TRANSCRIPTOMIC nodes: include the atlas cluster label in synonyms only if that label is used as a cell type name in at least one non-atlas paper.

### `definition_basis`

**Question:** What kind of evidence defines this type in the sources: anatomy or morphology, electrophysiology, neurochemistry, prior transcriptomic clustering, or several of these together?

Range: DefinitionBasis (required, single value)

Allowed values:
  - `CLASSICAL_MORPHOLOGICAL`: Defined primarily by morphological criteria (soma shape, dendrite/axon pattern)
  - `CLASSICAL_ELECTROPHYSIOLOGICAL`: Defined primarily by electrophysiological properties
  - `CLASSICAL_NEUROCHEMICAL`: Defined by neurotransmitter, neuropeptide, or IHC marker expression
  - `CLASSICAL_ANATOMICAL`: Defined primarily by anatomical location and projection targets
  - `CLASSICAL_MULTIMODAL`: Classical type defined by combination of morphology, location, electrophysiology, neurochemistry
  - `PRIOR_TRANSCRIPTOMIC`: Transcriptomic type from a prior publication or dataset (not the community target atlas). Identified by a cluster label in a specific dataset (e.g. PLI3 in Osorno SCP795).
  - `ATLAS_TRANSCRIPTOMIC`: Cell type from the community target atlas (or a named reference atlas). Identified by a CCN cell_set_accession.
  - `MULTIMODAL_EMERGING`: A type description being built up from multiple evidence types; may eventually become a new or revised CL term. Not yet anchored to a single classical or T-type definition.

### `species`

**Question:** Which species do the sources describe this type in? If the sources span several species, record the species of the defining description here and give each source's species in its scope.

Range: OntologyTerm (optional, single value)

NCBITaxon term

### `cl_mapping`

**Question:** Which Cell Ontology term is this type? If none matches exactly, which is the closest broader CL term?

Range: CLMapping (optional, single value)

CL term binding with mapping type (EXACT or BROAD). Every non-terminal node should have a cl_mapping. EXACT: this node IS this CL term (modulo species). BROAD: this node is a subtype; a ProposedCLTerm would be a new child of the cl_term. Terminal nodes (atlas cell sets) may also have a cl_mapping once cognate CL terms exist.

## Shapes of the classes these fields use

### TypeSynonym

An alternative name or abbreviation for a cell type, with evidence provenance. Captures the name as used in specific sources — abbreviations, historical terms, atlas labels, informal community terms. Sources cite the papers where this name is used or defined, enabling synonym-expanded queries in lit mining. Population guidance: extract synonyms as the first processing step for each paper. Set snippet to the passage where the name is introduced or defined. Multiple sources if the term appears across several papers.

- `term` (required, single value; string): The synonym string exactly as used in the source. Required. Examples: "OLM", "O-LM interneuron", "oriens-lacunosum moleculare cell", "Sst Gaba_3" (when used as a cell type name in a paper).
- `synonym_type` (optional, single value; SynonymType): Category of synonym — ABBREVIATION, HISTORICAL, ATLAS_LABEL, CROSS_SPECIES, or INFORMAL. Omit if unclear.
  - `ABBREVIATION`: Short form or acronym, e.g. "OLM" for "oriens-lacunosum moleculare"
  - `HISTORICAL`: Deprecated or superseded name still found in older literature
  - `ATLAS_LABEL`: An atlas cluster or cell set label used as a cell type name in papers (e.g. "Sst Gaba_3" used to refer to OLM cells in an atlas-integrated study)
  - `CROSS_SPECIES`: Name used for the equivalent type in a different species
  - `INFORMAL`: Community-specific colloquial term not formally defined in a publication
- `sources` (optional, list; PropertySource): Papers where this synonym is used for this cell type. Each PropertySource: ref = citing paper; snippet = passage where name is defined or first used (quote_key also accepted); method = how the name is used in context (e.g. "primary label throughout", "defined in introduction as abbreviation"). Multiple sources if the term appears across multiple papers.

### OntologyTerm

An ontology identifier + canonical label + source name triple. All three fields are required. name_in_source is always recorded — even when it matches the canonical label — because source context is important for traceability and review.

- `id` (required, single value; string): Ontology CURIE from a recognised namespace. Pattern enforces a known prefix — add new prefixes here when new ontologies are adopted (e.g. HOMBA when released). Examples: CL:0000540, UBERON:0001950, NCBITaxon:10090, MBA:1031, HBA:12898, DHBA:10344.
- `label` (required, single value; string): Canonical label from the ontology (must match exactly). Required for the validator hook correction loop — the hook verifies id:label pairs against OAK local databases.
- `name_in_source` (required, single value; string): Text as it appears in the source document or atlas. Always record — even when identical to the canonical label — because source context matters for review and traceability. Examples: - source "macaque" → label "Primates" (NCBITaxon:9443) - source "GPi" → label "internal segment of globus pallidus" (UBERON:0002474) - source "GPi shell neuron" → label "internal globus pallidus shell projection neuron" (CL:4310096) - source "internal segment of globus pallidus" → label same (populate identically when no discrepancy)

### CLMapping

A Cell Ontology term binding for a node, with an explicit mapping type. Every non-terminal node should have a cl_mapping. Use EXACT when this node IS the CL term (modulo species). Use BROAD when the CL term is an ancestor and a new child term is needed. The presence of proposed_cl_term on the node indicates a new term is being drafted.

- `cl_term` (required, single value; OntologyTerm): The CL term (existing or most appropriate ancestor)
- `mapping_type` (required, single value; CLMappingType)
  - `EXACT`: This node IS this CL term, modulo species restriction. The CL term may be defined at species-neutral level; the node represents a species-specific instance. E.g. CL:0000617 GABAergic neuron — EXACT for a node that is clearly and fully described by this term.
  - `BROAD`: This node is a subtype of this CL term; the CL term is an ancestor. The ProposedCLTerm on this node (if present) would be a new child of the CL term, extending the ontology. E.g. CL:0000679 (glutamatergic neuron) is a BROAD match for a Lugaro cell — a new CL term for Lugaro cell would be placed under it.
  - `RELATED`: The CL term is related but neither exact nor strictly an ancestor. Use for partial overlaps or uncertain relationships with existing terms.
- `mapping_notes` (optional, single value; string): Free text explaining the basis for this mapping type, especially for BROAD/RELATED.

### PropertySource

Evidence source for a single property assertion on a node. Used as the nested sources list on property objects: NeurotransmitterType.sources, ElectrophysiologyProfile.sources, MorphologyProfile.sources, AnatomicalLocation.sources. For marker assertions use MarkerSource (extends PropertySource with the controlled marker_type field). Leave sources lists empty on ATLAS_TRANSCRIPTOMIC nodes — provenance is implicit from atlas + cell_set_accession (see header convention). Property-specific guidance for LLM population: NeurotransmitterType.sources — method should describe how NT type was established: "IHC (GABA/glutamate antibody)", "scRNA-seq (Gad2/Slc17a6 co-expression)", "electrophysiology (inhibitory PSPs recorded)". Scope is important — NT type can differ across species or developmental stage. ElectrophysiologyProfile.sources — ref to the recording study. Scope should note age, temperature, and preparation (acute slice, in vivo, etc.). MorphologyProfile.sources — method e.g. "Golgi stain", "biocytin fill + confocal", "electron microscopy". Snippet from the cell description section. AnatomicalLocation.sources — ref establishing the location claim. Scope is critical where location is context-specific or contested. For sub-regional claims (e.g. "shell region"), cite specifically.

- `ref` (required, single value; string): DOI (https://doi.org/...) or PMID (PMID:xxxxxxxx)
- `method` (optional, single value; string): How this property was detected or established. Free text. Examples: "IHC", "patch-clamp (acute slice)", "Golgi stain", "scRNA-seq", "smFISH", "retrograde tracing + scRNA-seq".
- `scope` (optional, single value; string): Experimental context: species, age, brain region, preparation. E.g. "adult mouse GPi", "human GPi post-mortem tissue", "P21 mouse cerebellum". Populate where context affects generalisability of the claim.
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
