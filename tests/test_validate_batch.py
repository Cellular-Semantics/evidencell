"""
Tests for evidencell.validate_batch.

`test_kb_examples.py::test_linkml_validate` and `just validate-all` rely on
this module instead of spawning `linkml-validate` per file (#322), so it must
reject what the CLI rejects. A validator that reports every file as valid
looks exactly like a passing run.
"""

import gzip
import subprocess
from pathlib import Path

import pytest
import yaml

from evidencell.validate_batch import main, validate_files

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA = REPO_ROOT / "schema" / "celltype_mapping.yaml"
TARGET = "CellTypeMappingGraph"


@pytest.fixture(scope="module")
def valid_doc() -> dict:
    """A real KB graph that passes validation, as a mutable template."""
    path = sorted((REPO_ROOT / "kb" / "graphs").rglob("*.yaml"))[0]
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert validate_files(SCHEMA, [path], target_class=TARGET)[path] == []
    return doc


def _write(tmp_path: Path, name: str, doc: object) -> Path:
    path = tmp_path / name
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    return path


def _with_node_change(doc: dict, key: str, value: object) -> dict:
    bad = yaml.safe_load(yaml.safe_dump(doc))
    bad["nodes"][0][key] = value
    return bad


def test_valid_file_passes(tmp_path: Path, valid_doc: dict):
    path = _write(tmp_path, "ok.yaml", valid_doc)
    assert validate_files(SCHEMA, [path], target_class=TARGET) == {path: []}


def test_undeclared_slot_rejected(tmp_path: Path, valid_doc: dict):
    """closed=True: an unknown slot is an error, as with the CLI."""
    path = _write(
        tmp_path, "bad.yaml", _with_node_change(valid_doc, "not_a_slot", "x")
    )
    messages = validate_files(SCHEMA, [path], target_class=TARGET)[path]
    assert any("not_a_slot" in m for m in messages)


def test_bad_enum_value_rejected(tmp_path: Path, valid_doc: dict):
    path = _write(
        tmp_path,
        "bad.yaml",
        _with_node_change(valid_doc, "definition_basis", "NOT_A_BASIS"),
    )
    messages = validate_files(SCHEMA, [path], target_class=TARGET)[path]
    assert any("NOT_A_BASIS" in m for m in messages)


def test_each_file_reported_separately(tmp_path: Path, valid_doc: dict):
    good = _write(tmp_path, "ok.yaml", valid_doc)
    bad = _write(tmp_path, "bad.yaml", _with_node_change(valid_doc, "zz", 1))
    results = validate_files(SCHEMA, [good, bad], target_class=TARGET)
    assert results[good] == []
    assert results[bad] != []


def test_unparseable_and_empty_files_reported(tmp_path: Path):
    broken = tmp_path / "broken.yaml"
    broken.write_text("nodes: [unclosed\n", encoding="utf-8")
    empty = tmp_path / "empty.yaml"
    empty.write_text("", encoding="utf-8")
    results = validate_files(SCHEMA, [broken, empty], target_class=TARGET)
    assert results[broken] and "could not read/parse" in results[broken][0]
    assert results[empty] == ["file is empty"]


def test_gzip_input(tmp_path: Path, valid_doc: dict):
    path = tmp_path / "ok.yaml.gz"
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        yaml.safe_dump(valid_doc, fh)
    assert validate_files(SCHEMA, [path], target_class=TARGET) == {path: []}


def test_main_exit_codes(tmp_path: Path, valid_doc: dict):
    good = _write(tmp_path, "ok.yaml", valid_doc)
    bad = _write(tmp_path, "bad.yaml", _with_node_change(valid_doc, "zz", 1))
    assert main(["-s", str(SCHEMA), "-C", TARGET, str(good)]) == 0
    assert main(["-s", str(SCHEMA), "-C", TARGET, str(good), str(bad)]) == 1


def test_agrees_with_linkml_validate_cli(tmp_path: Path, valid_doc: dict):
    """Parity with the CLI the batch path replaced: both reject the same doc."""
    bad = _write(tmp_path, "bad.yaml", _with_node_change(valid_doc, "zz", 1))
    cli = subprocess.run(
        [
            "uv", "run", "linkml-validate",
            "--schema", str(SCHEMA), "--target-class", TARGET, str(bad),
        ],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )
    assert cli.returncode != 0
    assert validate_files(SCHEMA, [bad], target_class=TARGET)[bad] != []
