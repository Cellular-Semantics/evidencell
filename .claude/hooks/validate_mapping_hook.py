#!/usr/bin/env python3
"""
PreToolUse hook: validates kb/**/*.yaml, reports/**/*.md and ingest run files
BEFORE edits are applied.

YAML checks (in order):
1. YAML parse validity
2. Structural integrity (duplicate IDs, dangling edges, placeholder snippets, accessions)
3. Quote key provenance: every quote_key must exist in references.json
4. Reference PMID/DOI provenance: every PMID:/DOI: ref must exist in references.json
5. Flat citation lists (definition_references, xrefs, prior_reference) — same
   provenance rule, for fields that hold bare citation strings rather than
   `ref:`-keyed objects
6. LinkML schema conformance (subprocess; skipped if schema file absent)
7. DE / expression-comparison MarkerSources resolve to a stored row, and no
   marker rests on them alone
8. kb/datasets/{id}/dataset.yaml and cell_sets.yaml (#317): labelset kinds,
   quoted identification on observation sets, within, grouping rationale,
   runs; at_source_sets[].source_node resolves. Quotes for a dataset's
   records are checked against references/{id}/.

kb/de_runs/** is never written by hand: every Write/Edit there is blocked.
Runs are written by the importer and refresh-genes only (runs are immutable;
results checked only for internal consistency could be fabricated).

Each check's verdict is printed under its own name, so a passing check's
output can't read as the overall verdict.

Workflow run files holding KB-pending content (#236) —
research/{region}/{run}/ingest_plan.yaml and .../unplaced/*.yaml:
1. YAML parse validity
2. Quote key provenance (quote_keys lists) against references/{region}/
3. LinkML conformance against schema/workflow_schema.yaml
   (IngestPlan / UnplacedFindings)

Markdown report checks:
1. Unannotated blockquotes (missing <!-- quote_key: X --> annotation)
2. Quote key existence in references.json
3. PMID existence in references.json
4. Ontology CURIEs resolve via OAK (per-prefix; skipped prefixes are reported)
5. Atlas accession existence in KB nodes (if discoverable)

Returns exit code 2 to BLOCK the edit if any check fails.
https://docs.anthropic.com/en/docs/claude-code/hooks#exit-code-2-behavior
"""

import os
import subprocess
import sys
import json
from pathlib import Path

# Add project src/ to path so we can import evidencell.validate
_project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(_project_root / "src"))

# Fail closed: only exit code 2 blocks an edit, so a crash on import (e.g. the
# hook run by a python3 without the project deps) would let every edit through.
try:
    import yaml  # noqa: E402
    from evidencell.validate import (  # noqa: E402
        simulate_edit,
        structural_checks,
        check_quote_key_integrity,
        check_store_records,
        check_store_append_only,
        check_paper_record,
        check_paper_append_only,
        check_quote_set,
        check_quote_set_append_only,
        check_quote_keys,
        check_flat_ref_pmids,
        check_ref_pmids,
        check_run_refs,
        check_subtype_parents,
        check_identifier_links,
        linkml_validate,
        validate_terms,
        workflow_run_file,
        parse_md_annotations,
        check_md_ids,
        check_ontology_terms,
    )
    from evidencell.gene_identity import check_marker_gene_ids  # noqa: E402
    from evidencell.de_runs import check_de_sources  # noqa: E402
    from evidencell.rrid import check_antibody_rrids  # noqa: E402
    from evidencell.at_runs import check_at_consistency  # noqa: E402
    from evidencell.cell_sets import check_dependents, check_kb_file  # noqa: E402
    from evidencell.paths import at_run_index_path  # noqa: E402
    from evidencell.references import store_exists  # noqa: E402
except ImportError as exc:
    print(f"BLOCKING EDIT: validation hook cannot load its dependencies ({exc}).\n"
          "Run it through the project environment (uv run, as .claude/settings.json "
          "does), or run `uv sync` in this checkout.", file=sys.stderr)
    sys.exit(2)

# ── Curation-mode gate ───────────────────────────────────────────────────────
# Users whose writes bypass the curation-mode zone check. Non-trusted users
# cannot write to src/, schema/, or justfile — dev work for those paths needs
# a dev-mode session (see CLAUDE_dev.md) or a dev-request report under
# planning/dev_requests/.
TRUSTED_USERS = {"dosumis@gmail.com"}

_CURATION_BLOCKED_ZONES = ("src", "schema", ".claude", "workflows")
_CURATION_BLOCKED_FILES = ("justfile",)


def _get_current_user_email() -> str | None:
    """Return current git user.email, or None if unavailable.

    Overridable via EVIDENCELL_HOOK_USER env var for tests:
      - unset      → fall through to `git config user.email`
      - empty str  → treat as untrusted (simulates no configured user)
      - any value  → use as-is
    """
    override = os.environ.get("EVIDENCELL_HOOK_USER")
    if override is not None:
        return override or None
    try:
        result = subprocess.run(
            ["git", "config", "user.email"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if result.returncode == 0:
            email = result.stdout.strip()
            return email or None
    except (subprocess.SubprocessError, FileNotFoundError, OSError):
        pass
    return None


def _curation_blocked_zone(file_path: Path) -> str | None:
    """Return zone name ('src', 'schema', 'justfile') if path is curation-blocked.

    Resolves relative to project root when possible; falls back to parts-based
    matching for paths outside the project (tests, fake paths).
    """
    try:
        rel = file_path.resolve().relative_to(_project_root.resolve())
        parts = rel.parts
    except (ValueError, OSError):
        parts = file_path.parts

    if not parts:
        return None
    for zone in _CURATION_BLOCKED_ZONES:
        if zone in parts:
            return zone
    if file_path.name in _CURATION_BLOCKED_FILES:
        return "justfile"
    return None


def _emit_curation_rejection(file_path: Path, zone: str, user: str | None) -> None:
    print("\n" + "=" * 60, file=sys.stderr)
    print("BLOCKING EDIT: curation mode — write out of scope", file=sys.stderr)
    print("=" * 60, file=sys.stderr)
    print(f"Target: {file_path}", file=sys.stderr)
    print(f"Zone:   {zone}/", file=sys.stderr)
    print(f"User:   {user or '(no git user.email set)'}", file=sys.stderr)
    print("", file=sys.stderr)
    print("Writes to src/, schema/, .claude/, workflows/, and justfile are", file=sys.stderr)
    print("out of scope in curation mode. Options:", file=sys.stderr)
    print("  - File a dev-request report at", file=sys.stderr)
    print("    planning/dev_requests/{YYYY-MM-DD}_{slug}.md and stop.", file=sys.stderr)
    print("  - If you are authorised for dev work, request dev setup", file=sys.stderr)
    print("    from the repo admin (@dosumis).", file=sys.stderr)
    if zone == "schema":
        print("", file=sys.stderr)
        print("SCHEMA NOTE: schema edits MUST be discussed and reviewed before", file=sys.stderr)
        print("implementation. They are occasionally legitimate (new taxonomy", file=sys.stderr)
        print("import, novel mapping scenario) but almost never the right", file=sys.stderr)
        print("response to a validation error. Fix the data, not the schema.", file=sys.stderr)
    print("=" * 60 + "\n", file=sys.stderr)


def _report_step(name: str, ok: bool, output: str) -> None:
    """Print one subprocess check's verdict under its name. Tool output on
    success ("No issues found", "Validation passed") is not repeated: it read
    as the overall verdict even when another check then blocked (#295)."""
    output = output.strip()
    if ok:
        generic = ("no issues found", "validation passed", "✅", "validating ")
        notes = [ln for ln in output.splitlines()
                 if ln.strip() and not any(g in ln.lower() for g in generic)]
        print(f"{name}: passed", file=sys.stderr)
        for ln in notes:
            print(f"  {ln}", file=sys.stderr)
    else:
        print(f"{name}: FAILED", file=sys.stderr)
        if output:
            print(output, file=sys.stderr)


def _emit_block() -> None:
    """Print the standard rejection banner and exit 2 (blocks the edit)."""
    print("=" * 60, file=sys.stderr)
    print("BLOCKING EDIT: Validation failed", file=sys.stderr)
    print("Fix the issues above before proceeding.", file=sys.stderr)
    print("=" * 60 + "\n", file=sys.stderr)
    sys.exit(2)


def main():
    data = json.load(sys.stdin)
    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})

    if tool_name not in ["Write", "Edit", "MultiEdit"]:
        sys.exit(0)

    file_path_str = tool_input.get("file_path", "")
    if not file_path_str:
        sys.exit(0)

    file_path = Path(file_path_str)

    # ── Curation-mode gate ────────────────────────────────────────────────
    # Non-trusted users cannot write to src/, schema/, or justfile.
    current_user = _get_current_user_email()
    if current_user not in TRUSTED_USERS:
        zone = _curation_blocked_zone(file_path)
        if zone is not None:
            _emit_curation_rejection(file_path, zone, current_user)
            sys.exit(2)

    # ── Stored DE runs: no hand edits ─────────────────────────────────────
    # Only raw/ is hashed, so an internally consistent hand edit to
    # de_results.yaml (a changed value or rank) would pass every run check.
    if "/kb/de_runs/" in str(file_path):
        print("BLOCKING EDIT: kb/de_runs/ is written only by the importer.\n"
              "Runs are immutable snapshots of a tool's output. Import a new run with "
              "`just import-de-run …`; fill gene ids with `just de-refresh-genes {run_id}`; "
              "check runs with `just check-de-runs`.", file=sys.stderr)
        sys.exit(2)

    is_yaml = "/kb/" in str(file_path) and file_path.suffix == ".yaml"
    is_report = (
        "/reports/" in str(file_path)
        and file_path.suffix == ".md"
    )
    # A report's verdict sidecar (#310): the verdict blocks moved out of the
    # Markdown, so the checks they had there move with them.
    is_verdicts = (
        "/reports/" in str(file_path)
        and file_path.name.endswith("_verdicts.yaml")
    )
    # Reference-store writes, in either layout: the legacy monolith, a split
    # quotes/ or papers/ file. Matching only "references.json" would have
    # silently dropped this guard the moment the split landed.
    _parts = file_path.parts
    is_refs = "references" in _parts and (
        file_path.name == "references.json"
        or (file_path.suffix == ".json" and file_path.parent.name in ("papers", "quotes"))
    )

    # Workflow run files that hold KB-pending content (asta-report-ingest's
    # ingest_plan.yaml and unplaced/*.yaml). They had no schema and no check,
    # so a quote key whose hash is all digits was read back as an integer and
    # section headers containing ": " as mappings (#236).
    workflow_file = workflow_run_file(file_path)

    if (not is_yaml and not is_report and not is_refs and not is_verdicts
            and workflow_file is None):
        sys.exit(0)

    # ── Verdict sidecar ───────────────────────────────────────────────────
    # reports/{region}/{node}_verdicts.yaml: structure, enum values, edge ids
    # (against the region's graphs) and every PMID / quote key mentioned
    # (against the region's reference store). The rationale's claims against
    # the edge's data are rationale-writeback's check (gen-report Step 4b).
    if is_verdicts:
        from evidencell.rationale_writeback import check_verdict_sidecar

        print("\n" + "=" * 60, file=sys.stderr)
        print(f"Pre-Edit Validation: {file_path.name}", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        simulated = simulate_edit(tool_name, tool_input, file_path)
        parts = file_path.resolve().parts
        root = Path(*parts[:parts.index("reports")]) if "reports" in parts else _project_root
        region = file_path.parent.name
        edge_ids: set[str] = set()
        for yf in sorted((root / "kb" / "graphs" / region).glob("*.yaml")):
            try:
                g = yaml.safe_load(yf.read_text(encoding="utf-8")) or {}
            except yaml.YAMLError as exc:
                print(f"Cannot read {yf.name} to check edge ids: {exc}", file=sys.stderr)
                _emit_block()
            edge_ids.update(e["id"] for e in g.get("edges") or [] if e.get("id"))
        errors, not_run = check_verdict_sidecar(simulated, root / "references" / region, edge_ids)
        if errors:
            print("Verdict sidecar errors:", file=sys.stderr)
            for e in errors:
                print(f"  - {e}", file=sys.stderr)
            _emit_block()
        if not_run:
            print("Checks NOT run for this file:", file=sys.stderr)
            for s in not_run:
                print(f"  - {s}", file=sys.stderr)
        print("Validation passed - allowing edit", file=sys.stderr)
        print("=" * 60 + "\n", file=sys.stderr)
        sys.exit(0)

    # ── Reference-store integrity ─────────────────────────────────────────
    # Until now the hook guarded kb/ and reports/ but not references/ — the
    # one store every other check trusts was the only one anyone could write
    # by hand. That is how a quote whose key hashed to something other than
    # its own text survived six months. Quotes must be added through
    # references.write_quote_to_refs(), which derives the key from the text
    # and is idempotent; this check is what makes that non-optional.
    if is_refs:
        print("\n" + "=" * 60, file=sys.stderr)
        print(f"Pre-Edit Validation: {file_path.name}", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        simulated = simulate_edit(tool_name, tool_input, file_path)
        try:
            payload = json.loads(simulated)
        except json.JSONDecodeError as exc:
            print(f"JSON parse error: {exc}", file=sys.stderr)
            _emit_block()
        if not isinstance(payload, dict):
            print(f"{file_path.name} must be a JSON object", file=sys.stderr)
            _emit_block()

        on_disk = None
        if file_path.exists():
            try:
                on_disk = json.loads(file_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError) as exc:
                # Treating an unreadable existing store as "no prior content"
                # would silently disable the append-only guard for precisely
                # the case it exists for: replacing a store corrupted by an
                # earlier partial write, losing every paper and quote in it.
                print(f"Existing {file_path.name} is unreadable ({exc}).", file=sys.stderr)
                print("Refusing to overwrite a store whose contents cannot be "
                      "compared. Repair or remove it deliberately first.",
                      file=sys.stderr)
                _emit_block()

        # Each file kind is validated against its own schema class. The split
        # store has no file that carries both paper identity and quotes, so
        # reconstructing the retired monolith shape here and validating that
        # meant every quotes write failed on paper fields the quotes file never
        # held — five "Field required" errors on a no-op rewrite (issue #168).
        kind = file_path.parent.name
        cid = file_path.stem

        if kind == "quotes":
            errors = check_quote_set(cid, payload)
            if errors:
                print("Quote errors (schema/references.yaml + key integrity):",
                      file=sys.stderr)
                for e in errors:
                    print(f"  - {e}", file=sys.stderr)
                _emit_block()

            if isinstance(on_disk, dict):
                losses = check_quote_set_append_only(on_disk, payload, corpus_id=cid)
                if losses:
                    print("Append-only violations:", file=sys.stderr)
                    for e in losses:
                        print(f"  - {e}", file=sys.stderr)
                    print("", file=sys.stderr)
                    print("Add quotes via references.append_quote() / write_quote_to_refs(),",
                          file=sys.stderr)
                    print("which derive the key from the text and never disturb existing",
                          file=sys.stderr)
                    print("entries. Editing claims/status on an existing quote is fine;",
                          file=sys.stderr)
                    print("dropping a quote or changing its text is not.", file=sys.stderr)
                    _emit_block()

            # The owning paper record is advisory for a quotes write. The
            # quotes are judged on their own; a missing or malformed paper
            # record is a separate defect the agent can repair afterwards, and
            # blocking here would leave valid quote curation stuck behind it.
            # It still matters: load_store() enumerates papers/, so until the
            # record exists and validates these quotes are never loaded.
            paper_file = file_path.parent.parent / "papers" / file_path.name
            paper_problems: list[str] = []
            if not paper_file.exists():
                paper_problems.append(f"no paper record at {paper_file}")
            else:
                try:
                    paper_record = json.loads(paper_file.read_text(encoding="utf-8"))
                except (json.JSONDecodeError, OSError) as exc:
                    paper_problems.append(f"{paper_file} is unreadable ({exc})")
                else:
                    paper_problems += check_paper_record(cid, paper_record)
            if paper_problems:
                print("", file=sys.stderr)
                print(f"WARNING: paper record for corpus_id {cid} is missing or invalid:",
                      file=sys.stderr)
                for e in paper_problems:
                    print(f"  - {e}", file=sys.stderr)
                print(f"The quotes in {file_path.name} will NOT be loaded by load_store()",
                      file=sys.stderr)
                print("until papers/{cid}.json exists and validates as a Paper "
                      "(title, year, authors, author_keys, resolution_confidence).",
                      file=sys.stderr)
                print(f"Repair: `just fetch-reference CorpusId:{cid}` to resolve the "
                      f"metadata, then write/fix {paper_file.name} under papers/.",
                      file=sys.stderr)
                print("This edit is allowed; the warning is advisory.", file=sys.stderr)

        elif kind == "papers":
            errors = check_paper_record(cid, payload)
            if errors:
                print("Schema conformance errors (schema/references.yaml):", file=sys.stderr)
                for e in errors:
                    print(f"  - {e}", file=sys.stderr)
                _emit_block()
            if str(payload.get("corpus_id", cid)) != cid:
                print(f"corpus_id {payload.get('corpus_id')!r} does not match the file "
                      f"stem {cid!r}.", file=sys.stderr)
                _emit_block()

            if isinstance(on_disk, dict):
                losses = check_paper_append_only(cid, on_disk, payload)
                if losses:
                    print("Append-only violations:", file=sys.stderr)
                    for e in losses:
                        print(f"  - {e}", file=sys.stderr)
                    print("", file=sys.stderr)
                    print("Paper identity is write-once. Filling a previously absent",
                          file=sys.stderr)
                    print("field is allowed; changing a set one is not.", file=sys.stderr)
                    _emit_block()

        else:
            # Legacy monolith references.json. No region uses this layout any
            # more; the checks are kept only so a stray write is still guarded.
            new_store = payload
            old_store = on_disk if isinstance(on_disk, dict) else {}

            schema_errors = check_store_records(new_store)
            if schema_errors:
                print("Schema conformance errors (schema/references.yaml):", file=sys.stderr)
                for e in schema_errors:
                    print(f"  - {e}", file=sys.stderr)
                _emit_block()

            errors = check_quote_key_integrity(new_store)
            if errors:
                print("Quote-key integrity errors:", file=sys.stderr)
                for e in errors:
                    print(f"  - {e}", file=sys.stderr)
                _emit_block()

            if old_store:
                losses = check_store_append_only(old_store, new_store)
                if losses:
                    print("Append-only violations:", file=sys.stderr)
                    for e in losses:
                        print(f"  - {e}", file=sys.stderr)
                    _emit_block()

        print("Validation passed (integrity + append-only) - allowing edit", file=sys.stderr)
        print("=" * 60 + "\n", file=sys.stderr)
        sys.exit(0)

    # ── Workflow run files ────────────────────────────────────────────────
    if workflow_file is not None:
        region, target_class = workflow_file
        print("\n" + "=" * 60, file=sys.stderr)
        print(f"Pre-Edit Validation: {file_path.name} ({target_class})", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        simulated = simulate_edit(tool_name, tool_input, file_path)
        errors_found = False

        parts = file_path.resolve().parts
        refs_path = Path(*parts[:parts.index("research")]) / "references" / region

        try:
            doc = yaml.safe_load(simulated)
        except yaml.YAMLError as exc:
            print(f"YAML parse error: {exc}", file=sys.stderr)
            _emit_block()

        if isinstance(doc, dict):
            qk_errors = check_quote_keys(doc, refs_path)
            if qk_errors:
                print("Quote key errors:", file=sys.stderr)
                for e in qk_errors:
                    print(f"  - {e}", file=sys.stderr)
                errors_found = True

        ok, output = linkml_validate(
            simulated,
            _project_root / "schema" / "workflow_schema.yaml",
            file_path.name,
            target_class=target_class,
        )
        if output.strip():
            print(output.strip(), file=sys.stderr)
        if not ok:
            errors_found = True

        if not store_exists(refs_path):
            print("", file=sys.stderr)
            print("Checks NOT run for this file:", file=sys.stderr)
            print(f"  - quote_key — no reference store for region '{region}'",
                  file=sys.stderr)

        if errors_found:
            _emit_block()
        print("Validation passed - allowing edit", file=sys.stderr)
        print("=" * 60 + "\n", file=sys.stderr)
        sys.exit(0)

    schema_path = _project_root / "schema" / "celltype_mapping.yaml"

    # Simulate the post-edit content using validate.py
    simulated = simulate_edit(tool_name, tool_input, file_path)

    print("\n" + "=" * 60, file=sys.stderr)
    print(f"Pre-Edit Validation: {file_path.name}", file=sys.stderr)
    print("=" * 60, file=sys.stderr)

    errors_found = False
    _genes_unchecked: list[str] = []  # gene IDs the YAML check couldn't look up
    _rrids_unchecked: list[str] = []  # antibody RRIDs the YAML check couldn't look up
    _links_unchecked: list[str] = []  # [name](ID) links the YAML check couldn't look up

    # Derive refs_path from new directory layout.
    # Infer the repo root from the file path (not __file__) so tests with
    # tmp_path fixtures work correctly.
    def _repo_root_from_path(fp: Path, marker: str) -> Path:
        """Walk up from fp to find the parent directory of marker (e.g. 'kb')."""
        parts = fp.resolve().parts
        for i, part in enumerate(parts):
            if part == marker:
                return Path(*parts[:i]) if i > 0 else Path("/")
        return _project_root  # fallback to hook-relative root

    if is_report:
        # reports/{region}/*.md → references/{region}/references.json
        region = file_path.parent.name
        inferred_root = _repo_root_from_path(file_path, "reports")
        refs_path = inferred_root / "references" / region
    else:
        # kb/graphs/{region}/*.yaml → references/{region}/references.json
        region = file_path.parent.name
        inferred_root = _repo_root_from_path(file_path, "kb")
        refs_path = inferred_root / "references" / region

    if is_report:
        # ── Markdown report validation ─────────────────────────────────────
        annotations = parse_md_annotations(simulated)

        # Collect known KB accessions from kb/graphs/{region}/
        kb_nodes: dict | None = None
        try:
            kb_nodes = {}
            kb_region_dir = inferred_root / "kb" / "graphs" / region
            if kb_region_dir.is_dir():
                for yf in kb_region_dir.glob("*.yaml"):
                    try:
                        import yaml as _yaml
                        y = _yaml.safe_load(yf.read_text(encoding="utf-8"))
                        for node in (y or {}).get("nodes", []):
                            acc = node.get("cell_set_accession")
                            if acc:
                                kb_nodes[acc] = node
                    except Exception:
                        pass
        except Exception:
            kb_nodes = None

        md_errors = check_md_ids(annotations, refs_path, kb_nodes)

        # Ontology CURIEs, resolved against the live ontologies via OAK. This
        # replaces a term_index.json lookup that had no writer and so never
        # ran (#142). Prefixes whose data is absent are reported below rather
        # than passing silently.
        # EVIDENCELL_SKIP_TERM_CHECK is documented in CLAUDE.md and
        # anti-hallucination-hooks.md as *the* emergency bypass for term
        # validation. It was only consulted in the YAML branch, so a curator
        # citing a term newer than their cached semsql snapshot had no escape
        # at all — pystow never re-downloads an existing cl.db.
        _curie_unavailable: dict = {}
        if os.environ.get("EVIDENCELL_SKIP_TERM_CHECK"):
            print("Report CURIE check bypassed via EVIDENCELL_SKIP_TERM_CHECK=1",
                  file=sys.stderr)
        else:
            term_errors, _curie_unavailable = check_ontology_terms(
                annotations.get("curie_ids") or [],
                _project_root / "conf" / "oak_config.yaml",
            )
            md_errors = list(md_errors) + term_errors
        if md_errors:
            print("Markdown annotation errors:", file=sys.stderr)
            for e in md_errors:
                print(f"  - {e}", file=sys.stderr)
            errors_found = True

    else:
        # ── YAML KB validation ─────────────────────────────────────────────
        doc: dict | None = None

        # 1. YAML parse + structural integrity (fast, no subprocess)
        try:
            doc = yaml.safe_load(simulated)
            if isinstance(doc, dict):
                struct_errors = structural_checks(doc)
                if struct_errors:
                    print("Structural errors:", file=sys.stderr)
                    for e in struct_errors:
                        print(f"  - {e}", file=sys.stderr)
                    errors_found = True
        except yaml.YAMLError as exc:
            print(f"YAML parse error: {exc}", file=sys.stderr)
            errors_found = True

        # 2. Quote key provenance (fast, local references.json lookup)
        if isinstance(doc, dict):
            qk_errors = check_quote_keys(doc, refs_path)
            if qk_errors:
                print("Quote key errors:", file=sys.stderr)
                for e in qk_errors:
                    print(f"  - {e}", file=sys.stderr)
                errors_found = True

        # 3. Reference PMID/DOI provenance (fast, local references.json lookup)
        if isinstance(doc, dict):
            ref_errors = check_ref_pmids(doc, refs_path)
            if ref_errors:
                print("Reference provenance errors:", file=sys.stderr)
                for e in ref_errors:
                    print(f"  - {e}", file=sys.stderr)
                errors_found = True

        # 3a. Flat citation lists (definition_references, xrefs, prior_reference).
        # _collect_refs only yields values keyed `ref:`, so these lists were
        # invisible to check 3 above and citations could be written straight to
        # disk unvalidated. That is how PMID:28646648 — a bacteriophage genomics
        # paper — came to sit on trilaminar_cell_hippocampus for six months,
        # while the correct PMID for the same corpus ID was already in
        # references.json. Resolve corpus IDs with `just fetch-reference`.
        if isinstance(doc, dict):
            flat_errors = check_flat_ref_pmids(doc, refs_path)
            if flat_errors:
                print("Flat citation-list provenance errors:", file=sys.stderr)
                for e in flat_errors:
                    print(f"  - {e}", file=sys.stderr)
                errors_found = True

        # 3b. AT run_ref resolution (fast, local index.yaml lookup)
        if isinstance(doc, dict):
            run_ref_errors = check_run_refs(doc, at_run_index_path())
            if run_ref_errors:
                print("AT run_ref errors:", file=sys.stderr)
                for e in run_ref_errors:
                    print(f"  - {e}", file=sys.stderr)
                errors_found = True

        # 3b'. AT evidence and at_source_sets against the stored runs (#288):
        # the cited run exists, is of the cited dataset, and has the cited
        # label. Only findings this edit introduces block; ones already in
        # the file on disk are listed (qc-content's baseline tracks them), so
        # an unrelated edit to a file with a known backlog is not refused.
        if isinstance(doc, dict):
            at_new = check_at_consistency(doc)
            at_before: set = set()
            if at_new and file_path.exists():
                try:
                    on_disk_doc = yaml.safe_load(file_path.read_text(encoding="utf-8"))
                except (OSError, yaml.YAMLError):
                    on_disk_doc = None
                if isinstance(on_disk_doc, dict):
                    at_before = {f.key for f in check_at_consistency(on_disk_doc)}
            introduced = [f for f in at_new if f.key not in at_before]
            at_errors = [f for f in introduced if f.severity == "ERROR"]
            at_warns = [f for f in introduced if f.severity != "ERROR"]
            existing = [f for f in at_new if f.key in at_before]
            if at_errors:
                print("AT consistency errors (introduced by this edit):", file=sys.stderr)
                for f in at_errors:
                    print(f"  - {f}", file=sys.stderr)
                errors_found = True
            if at_warns:
                print("AT consistency warnings (not blocking):", file=sys.stderr)
                for f in at_warns:
                    print(f"  - {f}", file=sys.stderr)
            if existing:
                print(f"AT consistency: {len(existing)} finding(s) already in this "
                      "file, not blocking (see `just qc-content`).", file=sys.stderr)

        # 3b''. Dataset records and cell-set nodes under kb/datasets/{id}/
        # (#317): labelset kinds, how each set's cells were chosen, within,
        # grouping rationale, runs. In graphs: source_node resolves, and no
        # cell-set node is defined there. And the files that depend on this
        # one still pass (cell sets beside a dataset; source_node references
        # to a cell-set node).
        if isinstance(doc, dict):
            # Any exception blocks: a crashed hook exits 1, which Claude Code
            # treats as non-blocking, so the edit would go through unchecked.
            try:
                cs_errors = (check_kb_file(doc, file_path, inferred_root)
                             + check_dependents(doc, file_path, inferred_root))
            except Exception as exc:  # noqa: BLE001
                cs_errors = [f"cell-set checks could not run: {type(exc).__name__}: {exc}"]
            if cs_errors:
                print("Cell-set errors:", file=sys.stderr)
                for e in cs_errors:
                    print(f"  - {e}", file=sys.stderr)
                errors_found = True

        # 3c. Gene IDs on markers (#216): every ncbi_gene_id must exist, belong
        # to the node's species, and name the gene the marker's symbol means.
        # Cached locally (conf/gene_id_cache.json, seeded from the committed
        # kb/taxonomy/*/gene_ids.tsv.gz); uncached IDs go to Translator
        # NodeNormalization. Offline + uncached → soft skip, reported below.
        if isinstance(doc, dict):
            if os.environ.get("EVIDENCELL_SKIP_GENE_CHECK"):
                print("Gene ID check bypassed via EVIDENCELL_SKIP_GENE_CHECK=1",
                      file=sys.stderr)
            else:
                gene_errors, _genes_unchecked = check_marker_gene_ids(doc)
                if gene_errors:
                    print("Gene ID errors (ncbi_gene_id):", file=sys.stderr)
                    for e in gene_errors:
                        print(f"  - {e}", file=sys.stderr)
                    errors_found = True

        # 3d. Antibody RRIDs on marker sources (#244): each must exist in the
        # Antibody Registry. Cached in conf/rrid_cache.json; offline +
        # uncached → soft skip, reported below.
        if isinstance(doc, dict):
            if os.environ.get("EVIDENCELL_SKIP_RRID_CHECK"):
                print("Antibody RRID check bypassed via EVIDENCELL_SKIP_RRID_CHECK=1",
                      file=sys.stderr)
            else:
                rrid_errors, _rrids_unchecked = check_antibody_rrids(doc)
                if rrid_errors:
                    print("Antibody RRID errors:", file=sys.stderr)
                    for e in rrid_errors:
                        print(f"  - {e}", file=sys.stderr)
                    errors_found = True

        # 3e. subtype_of parents resolve to canonical lit nodes (KB index; #183)
        if isinstance(doc, dict):
            parent_errors = check_subtype_parents(doc, file_path)
            if parent_errors:
                print("subtype_of parent errors:", file=sys.stderr)
                for e in parent_errors:
                    print(f"  - {e}", file=sys.stderr)
                errors_found = True

        # 3f. [name](ID) links in free text (MarkerSource.comparator): each ID
        # must resolve and its name must match. Unresolvable → reported below.
        if isinstance(doc, dict):
            link_errors, _links_unchecked = check_identifier_links(
                doc, schema_path.parent.parent / "conf" / "oak_config.yaml"
            )
            if link_errors:
                print("Identifier link errors:", file=sys.stderr)
                for e in link_errors:
                    print(f"  - {e}", file=sys.stderr)
                errors_found = True

        # 3g. DE / expression-comparison MarkerSources (#302): each resolves to
        # a stored row ranked under its de_ranking, comparator prose links only
        # the comparator's accessions, and no marker rests on DE alone.
        if isinstance(doc, dict) and doc.get("nodes"):
            try:
                de_errors = check_de_sources(
                    doc, oak_config_path=schema_path.parent.parent / "conf" / "oak_config.yaml"
                )
            except Exception as exc:  # noqa: BLE001 - fail closed: a crash would not block
                de_errors = [f"the DE source check could not run: {type(exc).__name__}: {exc}"]
            if de_errors:
                print("Differential expression source errors:", file=sys.stderr)
                for e in de_errors:
                    print(f"  - {e}", file=sys.stderr)
                errors_found = True

        # 4. LinkML schema validation (subprocess)
        ok, output = linkml_validate(simulated, schema_path, file_path.name, file_path=file_path)
        _report_step("LinkML schema", ok, output)
        if not ok:
            errors_found = True

        # 5. Ontology-term reference validation (linkml-term-validator + OAK).
        # Soft-skips when OAK DBs aren't cached yet (fresh-clone case);
        # explicit bypass via EVIDENCELL_SKIP_TERM_CHECK=1.
        if os.environ.get("EVIDENCELL_SKIP_TERM_CHECK"):
            print("Term check bypassed via EVIDENCELL_SKIP_TERM_CHECK=1", file=sys.stderr)
        else:
            ok_terms, term_output = validate_terms(
                simulated, schema_path, file_path.name, file_path=file_path
            )
            _report_step("Ontology terms", ok_terms, term_output)
            if not ok_terms:
                errors_found = True

    # ── Coverage report ───────────────────────────────────────────────────
    # Every provenance check in validate.py returns [] when its backing store
    # is absent, so "passed" has meant anything from "all checks ran and were
    # clean" to "no check could run at all". Three separate blind spots this
    # week traced to that ambiguity — most sharply the regions with no
    # references.json, where the anti-hallucination guard is wholly inert.
    # Say which checks actually ran.
    skipped: list[str] = []
    if not store_exists(refs_path):
        which = "quote_key, PMID/DOI, flat citations" if is_yaml else "quote_key, PMID"
        skipped.append(f"{which} — no reference store for region '{region}'")
    if is_yaml and not at_run_index_path().exists():
        skipped.append("AT run_ref — no annotation_transfer_runs/index.yaml")
    if is_yaml and not schema_path.exists():
        skipped.append("LinkML schema — schema file absent")
    if is_yaml and _genes_unchecked:
        for item in _genes_unchecked[:6]:
            skipped.append(f"gene ID {item}")
        if len(_genes_unchecked) > 6:
            skipped.append(f"… and {len(_genes_unchecked) - 6} more gene ID check(s)")
    if is_yaml:
        skipped.extend(f"antibody {item}" for item in _rrids_unchecked)
    if is_yaml:
        skipped.extend(f"identifier link {item}" for item in _links_unchecked)
    if is_report:
        for prefix, info in sorted(_curie_unavailable.items()):
            skipped.append(
                f"ontology CURIEs for {prefix} ({len(info['terms'])} term(s)) — "
                f"{info['reason']}"
            )

    if skipped:
        print("", file=sys.stderr)
        print("Checks NOT run for this file:", file=sys.stderr)
        for s in skipped:
            print(f"  - {s}", file=sys.stderr)

    if errors_found:
        print("=" * 60, file=sys.stderr)
        print("BLOCKING EDIT: Validation failed", file=sys.stderr)
        print("Fix the issues above before proceeding.", file=sys.stderr)
        print("=" * 60 + "\n", file=sys.stderr)
        sys.exit(2)

    if skipped:
        print("", file=sys.stderr)
        print(f"Validation passed ({len(skipped)} check group(s) could not run "
              f"— see above) - allowing edit", file=sys.stderr)
    else:
        print("Validation passed (all checks ran) - allowing edit", file=sys.stderr)
    print("=" * 60 + "\n", file=sys.stderr)
    sys.exit(0)


if __name__ == "__main__":
    main()
