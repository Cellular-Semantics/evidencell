"""Apply verdicts.yaml to the thalamus graphs.

For each node: write the `RESOLUTION (WMBv1, 2026-12-05):` paragraph into the
node's notes (replacing an earlier one), and apply the `edges` actions
(relationship, confidence ≤ cap, rationale, proposed_experiments). Each
changed file is written to a temp file, passed through the pre-edit hook as a
Write to its real path, and only then moved into place.

Usage (from the clone root): uv run python research/thalamus/cellsets_writeback_20261205/scripts/apply_verdicts.py [node ...]
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml
from ruamel.yaml.scalarstring import DoubleQuotedScalarString, FoldedScalarString

from evidencell.kb_io import roundtrip_yaml

HERE = Path(__file__).resolve().parent.parent
VERDICTS = HERE / "verdicts.yaml"
DATE = "2026-12-05"
TAG = f"RESOLUTION (WMBv1, {DATE}):"
CURATOR = "thalamus_cellsets_writeback_20261205 (Claude, evidencell_6)"
# Predicate → cardinality pairing from the schema's MappingRelationship rubric.
CARDINALITY = {"skos:exactMatch": "1:1", "skos:closeMatch": "1:1", "skos:broadMatch": "1:n", "skos:narrowMatch": "n:1"}
ORDER = ["REFUTED", "UNCERTAIN", "LOW", "MODERATE", "HIGH"]


def paragraph(v: dict) -> str:
    tg = "; ".join(
        f"{t['accession']} ({t['relationship']}, edge {t['edge']}"
        + (f": {t['note']}" if t.get("note") else "") + ")"
        for t in v["targets"]
    ) or "none"
    circ = v["circularity"]
    return " ".join([
        f"{TAG} {v['verdict']}.",
        f"Targets: {tg}.",
        f"Confidence cap: {v['cap'] or 'n/a'}.",
        f"Evidence: {'; '.join(map(str, v['evidence'])) or 'none'}.",
        f"Circularity: {'YES' if circ['flag'] else 'no'}" + (f" ({circ['note']})" if circ["note"] else "") + ".",
        f"settle_by: {v['settle_by']}",
        v["reason"].strip(),
        "Record: research/thalamus/cellsets_writeback_20261205/verdicts.yaml.",
    ])


def wrap_positions(text: str, width: int = 72) -> list[int]:
    """Indices of the spaces where a folded scalar should break its lines."""
    pos, line_start, last_space = [], 0, None
    for i, ch in enumerate(text):
        if ch == " ":
            if i - line_start > width and last_space is not None:
                pos.append(last_space)
                line_start = last_space + 1
            last_space = i
    if len(text) - line_start > width and last_space is not None and last_space > line_start:
        pos.append(last_space)
    return [p for p in pos if text[p] == " " and text[p + 1] != " " and text[p - 1] != " "]


def folded(text: str, prefix: str = "", prefix_fold: list[int] | None = None) -> FoldedScalarString:
    """Folded scalar `prefix + text`, keeping prefix's own fold positions."""
    full = prefix + text
    fss = FoldedScalarString(full + "\n")
    fss.fold_pos = list(prefix_fold or []) + [len(prefix) + p for p in wrap_positions(text)]
    return fss


def set_notes(node, text: str) -> None:
    old = node.get("notes")
    old_s = str(old or "")
    old_fp = list(getattr(old, "fold_pos", []) or [])
    cut = old_s.find("RESOLUTION (WMBv1")
    if cut >= 0:
        old_s = old_s[:cut]
        old_fp = [p for p in old_fp if p < cut]
    old_s = old_s.rstrip("\n")
    if old_s:
        node["notes"] = folded(text, old_s + "\n", old_fp)
    else:
        node["notes"] = folded(text)


def apply_edge(edge, act: dict, v: dict) -> None:
    conf = act["conf"]
    cap = v["cap"]
    if conf not in ("REFUTED", "UNCERTAIN") and cap:
        assert ORDER.index(conf) <= ORDER.index(cap), (edge["id"], conf, cap)
    prev = str(edge.get("rationale") or "").strip()
    if prev.startswith("[writeback"):
        prev = prev.split(" Earlier report-time rationale: ", 1)[1] if " Earlier report-time rationale: " in prev else ""
    circ = v["circularity"]
    text = f"[writeback {DATE}; node verdict {v['verdict']}, cap {cap}] {act['why']}"
    if circ["flag"] and conf not in ("REFUTED",):
        text += f" Circularity: {circ['note']}"
    if prev:
        text += f" Earlier report-time rationale: {prev}"
    if edge.get("confidence") != conf and "confidence_score" in edge:
        del edge["confidence_score"]  # stale once the ordinal verdict changes
    edge["relationship"] = act["rel"]
    card = CARDINALITY.get(act["rel"])
    # broad/narrow fix the cardinality; a closeMatch keeps a curated 1:n
    if card and (act["rel"] in ("skos:broadMatch", "skos:narrowMatch") or "mapping_cardinality" not in edge):
        edge["mapping_cardinality"] = DoubleQuotedScalarString(card)  # bare 1:1 reads as base-60 int
    edge["confidence"] = conf
    edge["mapping_justification"] = "semapv:ManualMappingCuration"
    edge["rationale"] = folded(text)
    edge["curator"] = CURATOR
    edge["updated_date"] = DATE
    if conf not in ("REFUTED",):
        exps = list(edge.get("proposed_experiments") or [])
        if v["settle_by"] not in exps:
            exps.append(v["settle_by"])
        edge["proposed_experiments"] = exps
        cav = list(edge.get("caveats") or [])
        have = {c["caveat_type"] for c in cav}
        for c in v.get("caveats") or []:
            if c["caveat_type"] not in have:
                cav.append(dict(c))
        if cav:
            edge["caveats"] = cav


def hook_ok(path: Path, content: str) -> bool:
    payload = json.dumps({"tool_name": "Write", "tool_input": {"file_path": str(path.resolve()), "content": content}})
    env = dict(os.environ, CLAUDE_PROJECT_DIR=os.getcwd())
    r = subprocess.run(["uv", "run", "-q", "python", ".claude/hooks/validate_mapping_hook.py"],
                       input=payload, capture_output=True, text=True, env=env)
    if r.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:])
    return r.returncode == 0


def main(only: list[str]) -> int:
    data = yaml.safe_load(VERDICTS.read_text())
    ry = roundtrip_yaml()
    failed = 0
    for v in data["nodes"]:
        if only and v["node"] not in only:
            continue
        path = Path("kb/graphs/thalamus") / f"{v['node']}.yaml"
        with path.open() as fh:
            g = ry.load(fh)
        nodes = [n for n in g["nodes"] if n["id"] == v["node"] and n.get("definition_basis") != "ATLAS_TRANSCRIPTOMIC"]
        assert len(nodes) == 1, (v["node"], len(nodes))
        set_notes(nodes[0], paragraph(v))
        edges = g.get("edges") or []
        for act in v["edges"]:
            m = [e for e in edges if e["lit_type"] == v["node"] and e["taxonomy_type"] == act["to"]]
            assert len(m) == 1, (v["node"], act["to"], len(m))
            apply_edge(m[0], act, v)
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as tmp:
            ry.dump(g, tmp)
        content = Path(tmp.name).read_text()
        if hook_ok(path, content):
            path.write_text(content)
            print(f"ok   {v['node']} ({len(v['edges'])} edge actions)")
        else:
            failed += 1
            print(f"FAIL {v['node']}")
        os.unlink(tmp.name)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
