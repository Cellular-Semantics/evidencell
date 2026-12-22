# evidencell justfile
# Thin task runner — all non-trivial logic lives in src/evidencell/

schema    := "schema/celltype_mapping.yaml"
kb_dir    := "kb/graphs"     # all curated cell-type graphs

# List all commands (default)
_default:
    @just --list

# ── Setup ──────────────────────────────────────────────────────────────────────

# Install all dependencies
[group('setup')]
install:
    uv sync --all-groups

# Install git hooks (pre-commit schema validation)
[group('setup')]
install-hooks:
    cp hooks/pre-commit .git/hooks/pre-commit
    chmod +x .git/hooks/pre-commit
    @echo "Git hooks installed."

# Pinned ontology releases — bump when upgrading.
# - NCBITaxon slim: https://github.com/obophenotype/ncbitaxon/releases
# - MBA (mouse_brain_atlas_ontology): https://github.com/brain-bican/mouse_brain_atlas_ontology/releases
# - DHBA: no tagged release; fetched from main branch
# - HOMBA: https://github.com/brain-bican/harmonized_ontology_of_mammalian_brain_anatomy_ontology/releases
taxslim_version := "v2026-05-13"
mbao_version    := "v2025-07-04"
homba_version   := "latest"

# Download OAK ontology databases used by term validation.
# Run once after install; databases are large and not committed to git.
#   - CL, UBERON: lazy-fetched by OAK as semsql DBs on first use
#   - NCBITaxon, MBA, DHBA, HOMBA: file-adapter OBOs cached here
[group('setup')]
fetch-oak-dbs:
    mkdir -p conf/oak_dbs
    uv run python -c "import oaklib; print('oaklib version:', oaklib.__version__)"
    @echo "Fetching NCBITaxon slim ({{taxslim_version}})…"
    curl -fsSL -o conf/oak_dbs/taxslim.obo \
        "https://github.com/obophenotype/ncbitaxon/releases/download/{{taxslim_version}}/taxslim.obo"
    @echo "Fetching Mouse Brain Atlas Ontology ({{mbao_version}})…"
    curl -fsSL -o conf/oak_dbs/mbao.obo \
        "https://github.com/brain-bican/mouse_brain_atlas_ontology/releases/download/{{mbao_version}}/mbao.obo"
    @echo "Fetching Developing Human Brain Atlas Ontology (main)…"
    curl -fsSL -o conf/oak_dbs/dhbao.obo \
        "https://raw.githubusercontent.com/brain-bican/developing_human_brain_atlas_ontology/refs/heads/main/dhbao.obo"
    @echo "Fetching Harmonized Mammalian Brain Anatomy Ontology ({{homba_version}})…"
    curl -fsSL -o conf/oak_dbs/homba.obo \
        "https://github.com/brain-bican/harmonized_ontology_of_mammalian_brain_anatomy_ontology/releases/{{homba_version}}/download/homba.obo"
    @echo "All file-adapter OBOs cached under conf/oak_dbs/"
    @echo ""
    @echo "CL and UBERON are fetched lazily by OAK on first use. To pre-cache:"
    @echo "  uv run runoak -i sqlite:obo:cl info CL:0000000"
    @echo "  uv run runoak -i sqlite:obo:uberon info UBERON:0000955"
    @echo "OAK caches sqlite DBs under ~/.data/oaklib/ automatically."

# ── Validation ─────────────────────────────────────────────────────────────────

# Validate a single KB YAML file against the schema
[group('validation')]
validate FILE:
    uv run linkml-validate -s {{schema}} {{FILE}}

# Validate a taxonomy YAML file (TaxonomyNodeList root class)
[group('validation')]
validate-taxonomy FILE:
    uv run linkml-validate -s {{schema}} -C TaxonomyNodeList {{FILE}}

# Validate all taxonomy YAML files for a taxonomy ID
[group('validation')]
validate-taxonomy-all TAXONOMY_ID:
    #!/usr/bin/env bash
    set -euo pipefail
    dir="kb/taxonomy/{{TAXONOMY_ID}}"
    files=$(find "$dir" -maxdepth 1 -name "*.yaml" ! -name "taxonomy_meta.yaml" ! -name "field_mapping.yaml" 2>/dev/null)
    if [ -z "$files" ]; then echo "No taxonomy YAML files in $dir."; exit 0; fi
    failed=0
    for f in $files; do
        echo "Validating $f..."
        uv run linkml-validate -s {{schema}} -C TaxonomyNodeList "$f" || failed=1
    done
    [ $failed -eq 0 ] && echo "All taxonomy files valid." || { echo "Validation failed."; exit 1; }

# Migrate every AT run's CSV(s) to schema-compliant at_results.yaml
[group('at_metrics')]
migrate-at-metrics:
    uv run python -m evidencell.at_metrics migrate-all

# Recompute MappingEdge.evidence[].metrics_by_level from at_results.yaml
# (dry-run by default — pass --apply to write)
[group('at_metrics')]
refresh-at-metrics *ARGS:
    uv run python -m evidencell.at_metrics refresh {{ARGS}}

# Pre-mapping check: which classical nodes' declared at_source_sets have an
# AT run (resolved) vs not (UNRESOLVED). Report-only; exits non-zero if any
# UNRESOLVED. Run before map-cell-type; for UNRESOLVED rows run annotation-transfer.
# "LABEL NOT IN ANY RUN" means the dataset has runs but none has that exact
# label: fix the label (the closest run labels are shown), don't re-run AT.
# Scope: named node ids, --region REGION, or (neither) the whole KB.
# Every row is checked against the one TAXONOMY_ID given. A source whose run
# targets a different taxonomy shows as "NO RUN ON {taxonomy_id}" and still
# exits non-zero, so a scope mixing taxonomies (whole KB, BG) is a report,
# not a gate: gate on named nodes or a single-taxonomy region.
# Usage: just at-coverage CCN20230722 olm_cell_ca1
#        just at-coverage CCN20230722 --region hippocampus
# Reverse AT lookup: every stored AT result whose target is this atlas
# accession, across all runs, best F1 first, with the lit nodes declaring each
# source in at_source_sets. Reads runs directly, not mapping edges.
# Usage: just at-landing CS20230722_SUPT_0036
#        just at-landing CS20230722_SUPT_0036 --min-f1 0.5
[group('at_metrics')]
at-landing accession *ARGS:
    uv run python -m evidencell.at_runs landing {{accession}} {{ARGS}}

[group('at_metrics')]
at-coverage taxonomy_id *ARGS:
    uv run python -m evidencell.at_metrics at-coverage {{taxonomy_id}} {{ARGS}}

# Regenerate src/evidencell/_models.py (Pydantic classes from LinkML schema)
[group('schema')]
gen-models:
    uv run gen-pydantic {{schema}} > src/evidencell/_models.py
    @echo "Regenerated src/evidencell/_models.py from {{schema}}"

# Write the part of the schema needed to author a node file (graph header,
# CellTypeNode, and every class and enum they reach) as LinkML YAML.
# Workflow prompts give agents this instead of hand-written field lists.
# Usage: just schema-subset -o research/{region}/{run}/schema_subset.yaml
[group('schema')]
schema-subset *ARGS:
    @uv run python -m evidencell.schema_subset {{ARGS}}

# Regenerate the reference-store Pydantic models from schema/references.yaml
[group('schema')]
gen-refs-models:
    uv run gen-pydantic schema/references.yaml > src/evidencell/_refs_models.py
    @echo "Regenerated src/evidencell/_refs_models.py from schema/references.yaml"

# Check src/evidencell/_refs_models.py is up to date; fails if drift
[group('schema')]
check-refs-models:
    #!/usr/bin/env bash
    set -euo pipefail
    tmpfile=$(mktemp)
    uv run gen-pydantic schema/references.yaml > "$tmpfile"
    if diff -q "$tmpfile" src/evidencell/_refs_models.py >/dev/null; then
        echo "src/evidencell/_refs_models.py is up to date."
    else
        echo "ERROR: src/evidencell/_refs_models.py is out of sync with schema/references.yaml."
        echo "Run: just gen-refs-models"
        exit 1
    fi

# Check src/evidencell/_models.py is up to date with the schema; fails if drift
[group('schema')]
check-models:
    #!/usr/bin/env bash
    set -euo pipefail
    tmpfile=$(mktemp)
    uv run gen-pydantic {{schema}} > "$tmpfile"
    if diff -q "$tmpfile" src/evidencell/_models.py >/dev/null; then
        echo "src/evidencell/_models.py is up to date."
    else
        echo "ERROR: src/evidencell/_models.py is out of sync with {{schema}}."
        echo "Run 'just gen-models' and commit the result."
        diff "$tmpfile" src/evidencell/_models.py | head -40
        exit 1
    fi

# Validate an AT results YAML (AnnotationTransferResultSet root class)
[group('validation')]
validate-at-results FILE:
    uv run linkml-validate -s {{schema}} -C AnnotationTransferResultSet {{FILE}}

# Validate all at_results*.yaml files under kb/annotation_transfer_runs/
[group('validation')]
validate-at-results-all:
    #!/usr/bin/env bash
    set -euo pipefail
    files=$(find kb/annotation_transfer_runs -name "at_results*.yaml" 2>/dev/null)
    if [ -z "$files" ]; then echo "No at_results YAML files yet."; exit 0; fi
    failed=0
    for f in $files; do
        echo "Validating $f..."
        uv run linkml-validate -s {{schema}} -C AnnotationTransferResultSet "$f" || failed=1
    done
    [ $failed -eq 0 ] && echo "All AT result files valid." || { echo "Validation failed."; exit 1; }

# Validate all KB graph files (kb/graphs/)
[group('validation')]
validate-all *ARGS:
    #!/usr/bin/env bash
    set -euo pipefail
    files=$(find {{kb_dir}} \( -name "*.yaml" -o -name "*.yaml.gz" \) 2>/dev/null)
    if [ -z "$files" ]; then echo "No files in {{kb_dir}} yet."; exit 0; fi
    # One process, schema compiled once. Spawning linkml-validate per file cost
    # ~1.2s each; at one file per component that dominates. Gzip is handled
    # in-process (the linkml-validate CLI cannot read it).
    uv run python -m evidencell.validate_batch -s {{schema}} {{ARGS}} $files

# Validate ontology terms (CL, UBERON, NCBITaxon) in all KB graph files
# Requires OAK SQLite DBs (run just fetch-oak-dbs first)
[group('validation')]
validate-terms:
    #!/usr/bin/env bash
    set -euo pipefail
    files=$(find {{kb_dir}} -name "*.yaml" 2>/dev/null)
    if [ -z "$files" ]; then echo "No files in {{kb_dir}} yet."; exit 0; fi
    # One process for all files (#322). Spawning the validator per file cost
    # ~2.7s each in CI, almost all of it reloading the schema and OAK adapters.
    # `validate-data` runs the same checks as `validate` in data mode, reports
    # each file, and exits non-zero if any fails.
    uv run linkml-term-validator validate-data --config conf/oak_config.yaml \
        --schema {{schema}} --target-class CellTypeMappingGraph $files \
        && echo "All KB term references valid." \
        || { echo "Term validation failed."; exit 1; }

# Validate ontology terms in a single file
[group('validation')]
validate-terms-file FILE:
    uv run linkml-term-validator validate --config conf/oak_config.yaml --schema {{schema}} {{FILE}}

# ── Methods audits / validation ────────────────────────────────────────────────
# Runnable audits live in `src/evidencell/validation/` with results landing under
# `research/validation/methods_audits/<audit_id>/runs/`. Workflow docs in
# `workflows/validation/<audit_id>.md` describe when and how to run each audit.
# See `research/validation/methods_audits/README.md` for the audit index.

# AT-blind audit: would marker+region+NT alone surface candidates that
# annotation transfer has identified? Ground truth from kb/graphs/ AT-evidenced
# edges. Used to decide region-expansion default + measure marker scoring
# coverage versus the AT signal.
# Usage: just validate-at-blind
#        just validate-at-blind --top-k 20 --f1-floor 0.3
[group('validation')]
validate-at-blind *ARGS:
    uv run python -m evidencell.validation at-blind {{ARGS}}

# ── QC (full suite) ────────────────────────────────────────────────────────────

# Content provenance sweep over kb/ + reports/ — quote_keys, PMIDs, DOIs and AT
# run_refs must resolve against the validated stores. These are the pre-edit
# hook's checks run corpus-wide, so they also catch writes that bypassed the
# hook (scripts, bulk migrations, PRs).
# Usage: just qc-content
#        just qc-content --kb-only
#        just qc-content --strict          # warnings count as failures
#        just qc-content --json report.json
[group('qc')]
qc-content *ARGS:
    uv run python -m evidencell.qc_content {{ARGS}}

# One-time: split references.json into papers/ + quotes/ per region.
# Round-trip is verified before the monolith is deleted; nothing is removed
# unless the split store reloads to exactly what the monolith held.
# Usage: just migrate-refs-split --dry-run
#        just migrate-refs-split
[group('references')]
migrate-refs-split *ARGS:
    uv run python -m evidencell.migrate_refs {{ARGS}}

# Check stored quotes against their report and their paper (#266): offline
# report re-read and anachronism check, snippet search in the cited paper
# (whole quote, then missed sentences), then full text for what snippets
# missed. --find-source also searches the report's other papers. Writes
# status/verified_against/spliced/extraction_issue and a new run report under
# research/{region}/verify_{date}_{time}/. Needs ASTA_API_KEY.
# Usage: just verify-quotes thalamus --added-by 20261115_thalamus_atn_report_ingest
#        just verify-quotes thalamus --report-only --dry-run
[group('references')]
verify-quotes *ARGS:
    uv run python -m evidencell.verify_quotes {{ARGS}}

# Link DEEPSEARCH_REPORT quotes to their report through their run's
# run_config.json. Additive and re-runnable; reports runs it cannot resolve.
# Usage: just link-source-documents --dry-run
[group('references')]
link-source-documents *ARGS:
    uv run python -m evidencell.source_links {{ARGS}}

# Remove one quote from its reference store. Refuses while any file under kb/
# or reports/ mentions the key: re-point those citations first.
# Usage: just remove-quote 23594973_a7fbdba3 --dry-run
[group('references')]
remove-quote KEY *ARGS:
    uv run python -m evidencell.remove_quote {{KEY}} {{ARGS}}

# Rewrite quote files in the pre-#290 source_method/status vocabulary to the
# current one (schema/references.yaml v0.3.0). Idempotent; reports what moved.
# `just qc-content` flags any file that still needs it.
# Usage: just migrate-quote-vocab --dry-run
#        just migrate-quote-vocab
[group('references')]
migrate-quote-vocab *ARGS:
    uv run python -m evidencell.migrate_quote_vocab {{ARGS}}

# Resolve Semantic Scholar corpus IDs to PMID/DOI, offline-first (validated
# reference stores, then cached paper catalogues, then the S2 API). Use this
# instead of reading a catalogue by hand — it is the step that stops a
# citation being typed from memory.
# Usage: just fetch-reference CorpusId:10664418
#        just fetch-reference CorpusId:10664418 --offline
#        just fetch-reference --verify-pmid 29412992     # does this PMID exist?
[group('references')]
fetch-reference *ARGS:
    uv run python -m evidencell.fetch {{ARGS}}

# Primary-text passages per node: S2 snippet search over the node's papers (the
# report's corpus IDs + every paper the node cites), trimmed per paper and to a
# token budget, with a full-text fallback (paper-access) for papers the snippet
# index lacks. Writes {out}/raw_snippets/, {out}/snippets/ and a manifest.
# Needs ASTA_API_KEY.
# Usage: just asta-snippets --plan {run_dir}/ingest_plan.yaml \
#            --corpus-ids {run_dir}/pdf_corpus_ids.json --out {run_dir}/survey
#        just asta-snippets --node vlgni_gabaergic_neuron --out research/thalamus/x
[group('references')]
asta-snippets *ARGS:
    uv run python -m evidencell.asta_snippets {{ARGS}}

# Drop baseline entries whose findings no longer occur. Removes only — it can
# never accept a new failure. Run after fixing content; a stale entry would
# otherwise silently re-accept the same bad citation if it came back.
[group('qc')]
qc-content-prune:
    uv run python -m evidencell.qc_content --prune-baseline

# Re-accept all current content findings as the baseline. Run only when
# deliberately resetting the backlog — never to silence a new failure.
[group('qc')]
qc-content-baseline:
    uv run python -m evidencell.qc_content --write-baseline

# QC gate for all KB graph files — must pass before committing
[group('qc')]
qc: validate-all validate-terms
    just qc-content --baseline
    @echo "All QC checks passed."

# ── Tests ──────────────────────────────────────────────────────────────────────

# Run pytest (full suite with coverage), one xdist worker per core
[group('testing')]
test:
    uv run pytest -n auto

# Run only tool-interface smoke tests — fast, no KB data or OAK DBs required
# Use this to verify CLI invocations haven't broken after dependency updates
[group('testing')]
smoke:
    uv run pytest tests/test_tool_interfaces.py -v --no-cov

# Run all tests except those marked integration (OAK DB / network)
[group('testing')]
test-fast:
    uv run pytest -m "not integration and not slow" --no-cov -n auto

# ── Workflows ──────────────────────────────────────────────────────────────────

# Validate a node exists and show its context before running lit-review
# Usage: just research-celltype <node_id> "<topic>"
# Then tell Claude: "Run workflows/lit-review.md for node_id=<node_id> topic=<topic>"
[group('workflows')]
research-celltype node_id topic:
    #!/usr/bin/env bash
    set -euo pipefail
    kb_file=$(grep -rl "id: {{node_id}}" kb/ --include="*.yaml" 2>/dev/null | head -1 || true)
    if [ -z "$kb_file" ]; then
        echo "ERROR: node '{{node_id}}' not found in kb/"
        echo "Available node IDs:"
        grep -rh "^  - id:" kb/ --include="*.yaml" | sed 's/  - id: /    /' | sort
        exit 1
    fi
    echo ""
    echo "Node:   {{node_id}}  ($kb_file)"
    echo "Topic:  {{topic}}"
    echo ""
    uv run python -m evidencell.show_node "$kb_file" "{{node_id}}"
    echo ""
    echo "Inputs validated. Proceeding with workflows/lit-review.md"

# Validate inputs and show context for asta-report-ingest.md
# Usage: just ingest-report <region> <pdf_file>
# pdf_file relative to repo root, e.g. inputs/deepsearch/OLM_Neurons_asta_report.pdf
# Claude runs this recipe first, then follows workflows/asta-report-ingest.md
[group('workflows')]
ingest-report region pdf_file:
    #!/usr/bin/env bash
    set -euo pipefail
    if [ ! -f "{{pdf_file}}" ]; then
        echo "ERROR: PDF not found at '{{pdf_file}}'"
        echo "Place ASTA deep research PDFs in inputs/deepsearch/"
        exit 1
    fi
    echo "=== ingest-report ==="
    echo "Region: {{region}}"
    echo "PDF:    {{pdf_file}}"
    echo ""
    echo "Existing KB nodes in region (from the KB index):"
    uv run python -m evidencell.kb_index region "{{region}}" | grep '^- id:' | sed 's/^- id: /    /' || echo "    (none yet)"
    echo ""
    echo "Inputs validated. Proceeding with workflows/asta-report-ingest.md"

# ── Taxonomy reference DB (M8) ─────────────────────────────────────────────────

# Fetch taxonomy JSON from local brain_cell_KG via Cypher query
# Requires: [kg] optional deps — run once: uv sync --extra kg
# Requires: local neo4j KG running at bolt://localhost:7687
# Usage: just fetch-taxonomy-kg inputs/taxonomies/CCN20230722.cypher CCN20230722
[group('workflows')]
fetch-taxonomy-kg cypher_file taxonomy_id *ARGS:
    uv run python -m evidencell.kg_query fetch {{cypher_file}} {{taxonomy_id}} {{ARGS}}

# Ingest taxonomy JSON → compact YAML reference files in kb/taxonomy/{taxonomy_id}/
# Usage: just ingest-taxonomy-yaml inputs/taxonomies/CCN20230722.json CCN20230722
[group('workflows')]
ingest-taxonomy-yaml taxonomy_file taxonomy_id:
    uv run python -m evidencell.taxonomy_db ingest {{taxonomy_file}} {{taxonomy_id}}

# Build SQLite query index from YAML reference files (no source JSON required).
# Loads the gene identity tables from gene_ids.tsv.gz (#216).
# Expression cache tables start empty and fill on use from the stats HDF5.
# Usage: just build-taxonomy-db CCN20230722
[group('workflows')]
build-taxonomy-db taxonomy_id:
    uv run python -m evidencell.taxonomy_db build-db {{taxonomy_id}}

# Ingest taxonomy JSON and build SQLite index in one step
# Usage: just ingest-taxonomy-db inputs/taxonomies/wmbv1_full.json CCN20230722
[group('workflows')]
ingest-taxonomy-db taxonomy_file taxonomy_id:
    just ingest-taxonomy-yaml {{taxonomy_file}} {{taxonomy_id}}
    just build-taxonomy-db {{taxonomy_id}}

# Download the MapMyCells precomputed-stats HDF5 (and query markers) for a
# taxonomy, to the canonical repo-root path conf/mapmycells/{taxonomy_id}/.
#
# URLs are NOT hardcoded here -- annotation_transfer/src/annotation_transfer/
# taxonomies.py is the single authority, keyed by taxonomy id. The stats file is
# a runtime dependency for mapping: atlas expression is read from it on demand
# and cached in the taxonomy DB (evidencell.expression_cache, #189). The cache
# records the filename it was filled from, so reports cite it by name.
#
# These files are large (WMBv1 1.4GB, HMBA BG 1.1GB) and are gitignored.
# Existing files are left alone; pass --force to re-download.
# Usage: just fetch-mapmycells CCN20230722
#        just fetch-mapmycells CCN20250428 --force
[group('setup')]
fetch-mapmycells taxonomy_id *FLAGS:
    #!/usr/bin/env bash
    set -euo pipefail
    force=""
    for f in {{FLAGS}}; do [ "$f" = "--force" ] && force=1; done
    urls=$(PYTHONPATH=annotation_transfer/src uv run python -c "
    from annotation_transfer.taxonomies import _BUILTIN_TAXONOMIES as T
    import sys
    spec = T.get('{{taxonomy_id}}')
    if spec is None:
        sys.exit(f\"unknown taxonomy '{{taxonomy_id}}'; known: {', '.join(sorted(T))}\")
    if not spec.stats_s3_url:
        sys.exit(f\"'{{taxonomy_id}}' ({spec.name}) has no stats_s3_url in the registry — \"
                 f\"web-only, or the URL has not been recorded yet.\")
    print(spec.stats_s3_url)
    print(spec.markers_s3_url or '')
    ")
    stats=$(echo "$urls" | sed -n 1p)
    markers=$(echo "$urls" | sed -n 2p)
    dest="conf/mapmycells/{{taxonomy_id}}"
    mkdir -p "$dest"
    for url in $stats $markers; do
        [ -z "$url" ] && continue
        out="$dest/$(basename "$url")"
        if [ -f "$out" ] && [ -z "$force" ]; then
            echo "  exists, skipping: $out  ($(du -h "$out" | cut -f1))"
            continue
        fi
        # tolower(), not IGNORECASE -- the latter is a gawk extension and this
        # runs under BSD awk on macOS, where it silently matches nothing.
        size=$(curl -sIL --max-time 30 "$url" | tr -d '\r' \
               | awk 'tolower($1)=="content-length:"{n=$2} END{if(n>0) printf "%.1f GB", n/1073741824; else printf "unknown size"}')
        echo "  downloading $size -> $out"
        curl -fL --progress-bar "$url" -o "$out"
    done
    echo "Done. find-candidates / emit-stage-b read expression from it on demand."

# Download the latest BICAN Mouse Brain Atlas Ontology (OBO JSON) to conf/mba/mbao-full.json
# Run once; file is not committed to git (.gitignore)
[group('workflows')]
fetch-mba-ontology:
    uv run python -m evidencell.taxonomy_db fetch-mba conf/mba/mbao-full.json

# Build anat hierarchy + transitive closure tables from the downloaded MBA ontology
# Requires: just build-taxonomy-db <taxonomy_id> and just fetch-mba-ontology
# Usage: just build-anat-closure CCN20230722
[group('workflows')]
build-anat-closure taxonomy_id:
    uv run python -m evidencell.taxonomy_db build-closure {{taxonomy_id}} conf/mba/mbao-full.json

# ── Taxonomy update operations ────────────────────────────────────────────────

# Pre-load expression for every marker named on a KB classical node into the
# taxonomy DB's expression cache, and list genes that can't be measured.
# Optional: the cache fills on first use by find-candidates / emit-stage-b /
# refresh-*. Needs the stats file (just fetch-mapmycells) and the gene tables
# (kb/taxonomy/{taxonomy_id}/gene_ids.tsv.gz, loaded by build-taxonomy-db).
# Usage: just warm-expression-cache CCN20230722
[group('workflows')]
warm-expression-cache taxonomy_id:
    uv run python -m evidencell.taxonomy_ops warm-expression-cache {{taxonomy_id}}

# Refresh stale atlas-side expression on marker-family PropertyComparisons.
# Sweeps MappingEdge.property_comparisons entries whose node_b_value is
# "not resolvable from atlas metadata" (or similar) and rewrites them with
# the current mean expression, read through the taxonomy DB's on-demand cache.
# Usage: just refresh-expression kb/graphs/region/file.yaml
#        just refresh-expression-all
[group('workflows')]
refresh-expression graph_file *FLAGS:
    uv run python -m evidencell.refresh_expression_pcs {{graph_file}} {{FLAGS}}

[group('workflows')]
refresh-expression-all *FLAGS:
    uv run python -m evidencell.refresh_expression_pcs --all {{FLAGS}}

# Re-ingest taxonomy from source JSON, preserving enrichment fields
# Usage: just reingest CCN20230722 inputs/taxonomies/wmbv1_full_v2.json
[group('workflows')]
reingest taxonomy_id source_json *ARGS:
    uv run python -m evidencell.taxonomy_ops reingest {{taxonomy_id}} {{source_json}} {{ARGS}}

# Re-ingest (dry run) — report changes without writing
# Usage: just reingest-dry CCN20230722 inputs/taxonomies/wmbv1_full_v2.json
[group('workflows')]
reingest-dry taxonomy_id source_json:
    uv run python -m evidencell.taxonomy_ops reingest {{taxonomy_id}} {{source_json}} --dry-run

# Build the taxonomy's gene identity table (#216): the stats file's Ensembl IDs
# → NCBIGene + label + taxon (Translator NodeNormalization) + every name each
# gene goes by (Translator Name Resolver /synonyms). Writes the committed
# kb/taxonomy/{taxonomy_id}/gene_ids.tsv.gz, which build-taxonomy-db loads
# offline into the genes / gene_synonyms tables. Network; ~10 min for WMB.
# Re-run only to refresh deliberately (new stats file or Translator release):
# commit the diff after review, then rebuild the DB.
# Usage: just build-gene-ids CCN20230722
[group('workflows')]
build-gene-ids taxonomy_id:
    uv run python -m evidencell.gene_identity fetch {{taxonomy_id}}

# Candidate genes for classical marker names (protein names, abbreviations,
# symbols), as JSON — for setting a marker's ncbi_gene_id at curation time.
# The lookup tool of the gene-id-curation skill; recording the result in the
# KB: docs/marker_gene_ids.md.
# Pass a taxonomy id to resolve offline against its genes, or an NCBITaxon CURIE
# to query Name Resolver over that species' genes (network).
# Usage: just resolve-gene-names CCN20230722 PV CB mGluR1
#        just resolve-gene-names NCBITaxon:10116 CB nNOS
[group('workflows')]
resolve-gene-names target +names:
    #!/usr/bin/env bash
    set -euo pipefail
    case "{{target}}" in
        NCBITaxon:*) uv run python -m evidencell.gene_identity resolve --taxon "{{target}}" {{names}} ;;
        *)           uv run python -m evidencell.gene_identity resolve --taxonomy "{{target}}" {{names}} ;;
    esac

# Find candidate atlas matches for a classical node by querying the taxonomy DB
# Extracts the node's property signature (markers, NT, anatomy) and scores taxonomy entries
# rank: 0 = leaf (cluster in WMBv1), 1 = supertype, 2 = subclass, 3 = class
# top_k bounds the candidate pool sent to Stage B mapping subagents.
# Usage: just find-candidates kb/graphs/hippocampus/hippocampus_OLM.yaml olm_hippocampus CCN20230722
#        just find-candidates kb/graphs/hippocampus/hippocampus_OLM.yaml olm_hippocampus CCN20230722 0 10
[group('workflows')]
find-candidates graph_file node_id taxonomy_id rank="1" top_k="10":
    uv run python -m evidencell.taxonomy_db find-candidates {{graph_file}} {{node_id}} {{taxonomy_id}} {{rank}} {{top_k}}

# Mechanical Stage B emit — replaces the per-candidate mapping subagent
# with structural-only MappingEdge generation (issue #96). Reads the
# Stage A discovery JSON, appends edges + taxonomy-ref stubs to the
# graph file. Idempotent (skips existing edge ids).
# Usage: just emit-stage-b kb/graphs/hippocampus/hippocampus_OLM.yaml olm_hippocampus CCN20230722 0 5
[group('workflows')]
emit-stage-b graph_file node_id taxonomy_id rank="0" top_k="5" *ARGS:
    uv run python -m evidencell.stage_b_emit {{graph_file}} {{node_id}} {{taxonomy_id}} {{rank}} {{top_k}} {{ARGS}}

# Refresh property_comparisons + discovery_score on existing edges using
# the current Stage A + Stage B rules. Matches edges by (lit_type,
# taxonomy_type) biological identity (not by edge.id), so legacy
# lowercase-accession edges are picked up. Leaves byte-identical:
# evidence[], rationale-suite, caveats, proposed_experiments,
# unresolved_questions, curator, reviewed_by. Closes #103.
# Usage: just refresh-property-comparisons kb/graphs/hippocampus/hippocampus_OLM.yaml olm_hippocampus CCN20230722 0
#        just refresh-property-comparisons {{graph}} {{node}} {{tax}} {{rank}} --dry-run
[group('workflows')]
refresh-property-comparisons graph_file node_id taxonomy_id rank *ARGS:
    uv run python -m evidencell.refresh_property_comparisons {{graph_file}} {{node_id}} {{taxonomy_id}} {{rank}} {{ARGS}}

# Backfill MappingEdge.discovery_score from on-disk discovery JSONs.
# Walks the graph file's edges; for each edge missing discovery_score,
# locates the candidate in research/{region}/**/discovery_*.json and
# transcribes the block. Idempotent (skips edges already populated).
# Unmatched edges are appended to <graph_dir>/backfill_missing.txt.
# Usage: just backfill-discovery-score kb/graphs/hippocampus/hippocampus_OLM.yaml
#        just backfill-discovery-score <file> --dry-run
[group('workflows')]
backfill-discovery-score graph_file *ARGS:
    uv run python -m evidencell.discovery_score_backfill {{graph_file}} {{ARGS}}


# Show taxonomy metadata (including mapmycells paths)
# Usage: just show-meta CCN20230722
[group('workflows')]
show-meta taxonomy_id:
    uv run python -m evidencell.taxonomy_db show-meta {{taxonomy_id}}

# Query precomputed stats HDF5 for mean expression of genes in atlas clusters.
# accessions and genes are comma-separated.
# Requires: just at-download-taxonomy {taxonomy_id} (downloads precomputed_stats.h5)
# Usage: just query-gene-expression CCN20230722 CS20230722_CLUS_0511,CS20230722_CLUS_0514 Dcx,Eomes,Nestin
[group('workflows')]
query-gene-expression taxonomy_id accessions genes:
    uv run python -m evidencell.taxonomy_db query-gene-expression {{taxonomy_id}} "{{accessions}}" "{{genes}}"

# ── Reports ────────────────────────────────────────────────────────────────────

# Heat-map of a node's anatomical-location distribution painted onto the brain
# anatomy ontology hierarchy. Regions clearing --cutoff (default 5%) are shown
# with connecting ancestors; colour encodes the share of soma strictly in each
# region. Prints ANSI by default; pass --figure-dir DIR to emit a content-hashed
# PNG (+ .meta.yaml) for embedding in a report. --summary prints JSON instead;
# add --target MBA:xxx for the in-region / within-100µm / beyond split.
# Usage: just anat-heatmap CS20230722_CLUS_0998 CCN20230722 --cutoff 0.05 --root MBA:567
#        just anat-heatmap CS20230722_CLUS_0998 CCN20230722 --summary --target MBA:1105
#        just anat-heatmap CS20230722_CLUS_0998 CCN20230722 --root MBA:567 --figure-dir reports/wmb/figures
[group('reports')]
anat-heatmap node_id taxonomy_id *ARGS:
    uv run python -m evidencell.anat_heatmap {{node_id}} {{taxonomy_id}} {{ARGS}}

# Extract structured report facts JSON (input to synthesis subagent in gen-report workflow)
[group('reports')]
gen-facts GRAPH_FILE NODE_ID:
    uv run python -m evidencell.render facts {{GRAPH_FILE}} --node {{NODE_ID}}

# Deterministic structural-only render for fresh stub reports (no Introduction
# prose, no figure embeds, no verdict blocks). Refuses to overwrite any report
# file already containing paper-style content from the gen-report LLM
# orchestrator. Pass `--force` (forwarded to the renderer) to bypass.
#
# For paper-style synthesis, use `workflows/gen-report.md` (LLM orchestrator).
[group('reports')]
gen-report GRAPH_FILE *ARGS:
    uv run python -m evidencell.render summary {{GRAPH_FILE}} {{ARGS}}

# Deterministic structural-only render for one classical node. Refuses to
# overwrite paper-style reports — see `just gen-report` for context.
[group('reports')]
gen-report-node GRAPH_FILE NODE_ID *ARGS:
    uv run python -m evidencell.render summary {{GRAPH_FILE}} --node {{NODE_ID}} {{ARGS}}

# Generate all drill-downs for a classical node
[group('reports')]
gen-drilldowns GRAPH_FILE NODE_ID:
    uv run python -m evidencell.render drilldowns {{GRAPH_FILE}} --node {{NODE_ID}}

# Generate a single drill-down by PMID
[group('reports')]
gen-drilldown-pmid GRAPH_FILE NODE_ID PMID:
    uv run python -m evidencell.render drilldowns {{GRAPH_FILE}} --node {{NODE_ID}} --pmid {{PMID}}

# Generate region index listing all classical types with links to summary reports
[group('reports')]
gen-index REGION:
    uv run python -m evidencell.render index {{REGION}}

# Generate a taxonomy-indexed contents page for mapping reports
# Usage: just gen-toc CCN20230722
#        just gen-toc CCN20230722 --root CS20230722_CLAS_07
#        just gen-toc CCN20230722 --min-confidence HIGH
# Output: reports/_toc/{taxonomy_id}[_{root}].md
[group('reports')]
gen-toc TAXONOMY_ID *ARGS:
    uv run python -m evidencell.toc {{TAXONOMY_ID}} {{ARGS}}

# Render tree-style F1 figure for an annotation-transfer run.
# Usage: just gen-at-figure 20260408_winterer_olm_mmc_wmbv1
#        just gen-at-figure {RUN_ID} --pool Sst-OLM,Htr3a-OLM:OLM --output figures/f1_merged.png
[group('reports')]
gen-at-figure RUN_ID *ARGS:
    uv run python -m evidencell.at_figures {{RUN_ID}} {{ARGS}}

# Surface candidate source-group pools (Phase 3 gen-report pre-pass).
# Emits JSON on stdout. Use --node to restrict to candidates involving a given lit_type.
# Scope is the whole KB: a pair is compared when their AT evidence lands on the
# same atlas accession, whatever file or region directory each lives in.
# Usage: just pool-candidates --node olm_hippocampus
#        just pool-candidates                          # every pair in the KB
[group('reports')]
pool-candidates *ARGS:
    uv run python -m evidencell.pool_candidates {{ARGS}}

# Render KB node files for review, with quote text filled in. Read-only.
# KB YAML cites evidence by quote_key only, so a diff shows bare hashes; this
# dereferences them against the region's reference store. Takes files or a
# region directory. Prints to stdout unless --out is given.
# With --base REF it renders only what changed vs the merge base with REF
# (working tree, untracked files included): nodes, edges and the reference
# store, quotes folded. This is what the node-review PR comment posts.
# Diff-mode flags: --format json, --budget BYTES (default 60000; 0 = none),
# --verbose (list metadata changes).
# Usage: just node-review kb/graphs/locus_coeruleus
#        just node-review kb/graphs/hippocampus/olm_cell_ca1.yaml --out review.md
#        just node-review --base origin/main
#        just node-review --base origin/main kb/graphs/thalamus --format json
[group('reports')]
node-review *ARGS:
    uv run python -m evidencell.render_review {{ARGS}}

# Parse Phase 3 verdict blocks from a report and write the holistic
# verdict + currency hash back to the matching MappingEdge YAML.
# Pass --dry-run to verify without editing the YAML.
# Usage: just rationale-writeback reports/hippocampus/olm_hippocampus_summary.md kb/graphs/hippocampus/hippocampus_OLM.yaml
[group('reports')]
rationale-writeback REPORT_FILE GRAPH_FILE *ARGS:
    uv run python -m evidencell.rationale_writeback {{REPORT_FILE}} {{GRAPH_FILE}} {{ARGS}}

# Deterministic structural-only render across every classical node in the KB.
# Per-file guard (in `render summary`) protects paper-style reports from
# being overwritten — they're skipped with a REFUSED message. Pass --force
# to override (rare; mostly for new-stub bulk seeding).
#
# For LLM-driven regen at scale, run the gen-report orchestrator per node
# (see workflows/gen-report.md).
[group('reports')]
gen-report-all *ARGS:
    #!/usr/bin/env bash
    set -euo pipefail
    files=$(find kb/graphs -name "*.yaml" 2>/dev/null)
    if [ -z "$files" ]; then echo "No files in kb/graphs yet."; exit 0; fi
    for f in $files; do
        uv run python -m evidencell.render summary "$f" {{ARGS}}
    done
    for region in $(ls kb/graphs 2>/dev/null); do
        uv run python -m evidencell.render index "$region"
    done
    # Combined taxonomy-indexed TOC (default MODERATE+).
    uv run python -m evidencell.toc --all

# Deterministic structural-only render across one region. Per-file guard
# protects paper-style reports — see `just gen-report-all` for details.
[group('reports')]
gen-report-region REGION *ARGS:
    #!/usr/bin/env bash
    set -euo pipefail
    files=$(find kb/graphs/{{REGION}} -maxdepth 1 -name "*.yaml" 2>/dev/null)
    if [ -z "$files" ]; then echo "No YAML files in kb/graphs/{{REGION}}."; exit 0; fi
    for f in $files; do
        uv run python -m evidencell.render summary "$f" {{ARGS}}
    done
    uv run python -m evidencell.render index {{REGION}}

# ── CL term requests ──────────────────────────────────────────────────────────

# Preview a drafted CL new term request without posting (default — safe).
# Output is rendered from workflows/cl-term-request.md.
[group('reports')]
preview-cl-ntr NTR_FILE:
    uv run python -m evidencell.cl_post {{NTR_FILE}}

# Post a drafted CL new term request as a GitHub issue against
# obophenotype/cell-ontology. Requires CELLSEM_GH_TOKEN in the environment.
# Always preview with `just preview-cl-ntr` first.
[group('reports')]
post-cl-ntr NTR_FILE:
    uv run python -m evidencell.cl_post {{NTR_FILE}} --confirm

# ── Annotation Transfer ───────────────────────────────────────────────────────

# Run preflight resource check on a dataset file
[group('annotation-transfer')]
at-preflight FILE:
    cd annotation_transfer && uv run annotation-transfer preflight {{FILE}}

# Convert h5ad to MapMyCells-ready format
[group('annotation-transfer')]
at-convert INPUT OUTPUT *ARGS:
    cd annotation_transfer && uv run annotation-transfer convert {{INPUT}} {{OUTPUT}} {{ARGS}}

# Transform an expression matrix to log2(CPM+1) for a --normalization log2CPM
# run. Only for datasets published without counts (Smart-seq2/RSEM TPM, etc).
# --input-scale {counts,cpm,tpm,ln1p,log2_1p,log10_1p} is required; pass
# --gene-lengths TSV for full-length data mapped to a UMI-based taxonomy.
[group('annotation-transfer')]
at-normalize INPUT OUTPUT *ARGS:
    cd annotation_transfer && uv run annotation-transfer normalize {{INPUT}} {{OUTPUT}} {{ARGS}}

# Run MapMyCells via web API or local (taxonomy-aware)
[group('annotation-transfer')]
at-map INPUT TAXONOMY OUTPUT_DIR *ARGS:
    cd annotation_transfer && uv run annotation-transfer map {{INPUT}} {{TAXONOMY}} {{OUTPUT_DIR}} {{ARGS}}

# Run MapMyCells locally (backward-compatible, requires cell_type_mapper)
[group('annotation-transfer')]
at-map-local INPUT STATS MARKERS OUTPUT_JSON *ARGS:
    cd annotation_transfer && uv run annotation-transfer map-local {{INPUT}} {{STATS}} {{MARKERS}} {{OUTPUT_JSON}} {{ARGS}}

# Compute F1 matrix from MapMyCells output
[group('annotation-transfer')]
at-score MMC_CSV LABELS OUTPUT *ARGS:
    cd annotation_transfer && uv run annotation-transfer score {{MMC_CSV}} {{LABELS}} {{OUTPUT}} {{ARGS}}

# Subsample h5ad for web API limits
[group('annotation-transfer')]
at-subsample INPUT OUTPUT *ARGS:
    cd annotation_transfer && uv run annotation-transfer subsample {{INPUT}} {{OUTPUT}} {{ARGS}}

# Configure a taxonomy for mapping
[group('annotation-transfer')]
at-taxonomy-setup TAXONOMY_ID *ARGS:
    cd annotation_transfer && uv run annotation-transfer taxonomy-setup {{TAXONOMY_ID}} {{ARGS}}

# Download MapMyCells taxonomy files to conf/mapmycells/{taxonomy_id}/ and update
# both the AT taxonomy spec and kb/taxonomy/{taxonomy_id}/taxonomy_meta.yaml
# Usage: just at-download-taxonomy CCN20230722
[group('annotation-transfer')]
at-download-taxonomy TAXONOMY_ID:
    cd annotation_transfer && uv run annotation-transfer taxonomy-setup {{TAXONOMY_ID}} --download
    uv run python -m evidencell.taxonomy_db sync-mapmycells-paths {{TAXONOMY_ID}}

# List known taxonomies
[group('annotation-transfer')]
at-taxonomy-list:
    cd annotation_transfer && uv run annotation-transfer taxonomy-list

# Run annotation transfer tests
[group('annotation-transfer')]
at-test:
    cd annotation_transfer && uv run pytest -v

# Build/rebuild kb/annotation_transfer_runs/index.yaml from manifest files.
# Run after adding a new AT run directory.
[group('annotation-transfer')]
register-at-run:
    uv run python -m evidencell.taxonomy_ops build-at-index

# ── Differential expression runs ───────────────────────────────────────────────

# Store several `cap degs` outputs as one panel run in kb/de_runs/{run_id}/ (#302):
# the cell sets they name and every comparison between them. Each file is one
# call (cell types, one comparator, one ranking); every comparison must be
# fetched by every ranking used. Never overwrites a run.
#   just import-de-run raw/*.json --run-id de_run_20261202_wmb_th_atn_panel \
#     --dataset https://celltype.info/project/803/dataset/2365 --taxonomy-id CCN20230722 \
#     --tool "cap-client 0.4.1 (cap degs)" --cell-set-id "0641 AD Serpinb7 Glut_1=ad" \
#     --rest-description "All other cells of dataset 2365 (WMB TH Glut), …"
[group('differential-expression')]
[positional-arguments]
import-de-run +args:
    uv run python -m evidencell.de_runs import "$@"

# DE rows for one cell set against a comparator (default: the rest of the
# dataset). NO_RUN is a normal answer (exit 0).
#   just de-lookup --dataset URL --labelset supertype --label "0641 AD Serpinb7 Glut_1" \
#     --vs "0642 AV Col27a1 Glut_1" --ranking SCORE
[group('differential-expression')]
[positional-arguments]
de-lookup +args:
    uv run python -m evidencell.de_runs lookup "$@"

# Fill gene ids for a run's unresolved genes (e.g. after Translator was down at
# import). The only permitted rewrite of a stored run. A run with no taxonomy
# needs --taxon NCBITaxon:….
[group('differential-expression')]
[positional-arguments]
de-refresh-genes *args:
    uv run python -m evidencell.de_runs refresh-genes "$@"

# Check every stored run (references, results vs manifest, file hashes,
# [name](ID) links in descriptions). qc-content runs the same check.
[group('differential-expression')]
[positional-arguments]
check-de-runs *args:
    uv run python -m evidencell.de_runs check "$@"

# Compute a retrieved dataset's within-dataset DE and expression summaries
# from a panel spec (inputs/datasets/{dir}/de_panel.yaml) and store them as two
# runs, {run-id}_de and {run-id}_expr. The markers of the nodes that declare
# the dataset are always summarised; --region-markers thalamus adds every
# classical marker of the region (#318). Spec format: src/evidencell/local_de.py.
#   just de-local inputs/datasets/GSE182211_bakken2021/de_panel.yaml \
#     --run-id de_run_20261204_bakken2021_lgn --notes "…"
[group('differential-expression')]
[positional-arguments]
de-local +args:
    uv run python -W ignore -m evidencell.local_de "$@"


# ── Utilities ──────────────────────────────────────────────────────────────────

# Pretty-print a KB file (YAML round-trip sanity check)
[group('utilities')]
inspect FILE:
    uv run python -c "import yaml, sys; yaml.dump(yaml.safe_load(open('{{FILE}}')), sys.stdout, allow_unicode=True, sort_keys=False)"

# Migrate deprecated evidencell:PartialOverlapMatch edges to the 2026-05-26
# predicate rubric. Reads each edge's existing AT + comparisons and picks a
# new predicate + cardinality. See src/evidencell/refresh_predicates.py.
[group('utilities')]
refresh-predicates *ARGS:
    uv run python -m evidencell.refresh_predicates {{ARGS}}
