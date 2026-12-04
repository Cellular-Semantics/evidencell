"""Store a re-scored AT run: new labels on an existing MapMyCells output.

Steps (all through the existing tools): write labels JSON, `just at-score`,
the vendored label-distribution summary, `evidencell.at_metrics migrate`, and a
manifest derived from the parent run's (same mapping, new labels). Run
`just register-at-run` afterwards. Never overwrites an existing run.

Usage:
    uv run python -I make_at_run.py SPEC.yaml
SPEC: {run_id, parent_run, mmc_csv, cells_tsv, label_rule, source_cluster_label, caveats}
label_rule: python expression over a row `r` of the per-cell table giving the
label, or None to leave the cell out (it then stays out of every denominator).
"""
import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import pandas as pd
import yaml

K = Path("kb/annotation_transfer_runs")
SUMMARY = K / "at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1/scripts/summarise_label_distribution.py"


def main(spec_path: str):
    spec = yaml.safe_load(Path(spec_path).read_text())
    run = K / spec["run_id"]
    if run.exists():
        sys.exit(f"{run} exists; runs are immutable.")
    cells = pd.read_csv(spec["cells_tsv"], sep="\t", index_col=0, dtype=str)
    rule = eval("lambda r: " + spec["label_rule"])  # noqa: S307 (our own spec)
    labels = {cid: lab for cid, r in cells.iterrows() if (lab := rule(r)) is not None}
    (run / "scripts").mkdir(parents=True)
    lab_file = run / f"labels_{spec['label_name']}.json"
    lab_file.write_text(json.dumps(labels, indent=0, sort_keys=True))
    mmc = Path(spec["mmc_csv"])
    subprocess.run(["just", "at-score", f"../{mmc}", f"../{lab_file}", f"../{run}/f1_matrix.csv"], check=True)
    subprocess.run([sys.executable, "-I", str(SUMMARY), str(mmc), str(lab_file),
                    str(run / "label_distribution.tsv"), "--top", "6"], check=True)
    shutil.copy(SUMMARY, run / "scripts")
    shutil.copy(__file__, run / "scripts")
    shutil.copy(spec_path, run / "scripts" / "run_spec.yaml")
    parent = yaml.safe_load((K / spec["parent_run"] / "manifest.yaml").read_text())
    counts = pd.Series(labels).value_counts()
    manifest = {
        "id": spec["run_id"], "record_type": "AnnotationTransferRun",
        "source_dataset_accession": parent["source_dataset_accession"],
        "source_cluster_label": spec["source_cluster_label"].strip() + " Labels (cells): " +
                                ", ".join(f"{k} ({v})" for k, v in counts.items()) + ".",
        "source_species": parent.get("source_species"),
        "target_atlas": parent["target_atlas"], "target_taxonomy_id": parent.get("target_taxonomy_id"),
        "target_species": parent.get("target_species"),
        "method": (f"Re-score of the MapMyCells output of {spec['parent_run']} ({mmc}) on new labels "
                   "with `just at-score` (bootstrap 0.8). No new mapping. Parent method: " + parent["method"].strip()),
        "query_normalization": parent.get("query_normalization"),
        "tool_version": parent.get("tool_version"), "code_reference": parent.get("code_reference"),
        "bootstrap_threshold": 0.8,
        "n_cells_total": int(len(cells)), "n_cells_after_filter": int(len(labels)),
        "atlas": parent.get("atlas"),
        "script": {"relpath": "scripts/make_at_run.py", "python_version": ">=3.12",
                   "packages": ["pandas", "pyyaml"],
                   "git_repo_url": "https://github.com/Cellular-Semantics/evidencell",
                   "git_commit": f"branch content/thalamus-cell-sets ({date.today().isoformat()})"},
        "output": {"relpath": "f1_matrix.csv", "format": "csv"},
        "caveats": spec["caveats"].strip(),
        "metadata": f"parent_run={spec['parent_run']}; mmc_results={mmc}; labels={lab_file.name}; "
                    "label_distribution=label_distribution.tsv; spec=scripts/run_spec.yaml",
    }
    manifest = {k: v for k, v in manifest.items() if v is not None}
    (run / "manifest.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False, width=100, allow_unicode=True))
    subprocess.run([sys.executable, "-m", "evidencell.at_metrics", "migrate", str(run)], check=True)
    print(f"wrote {run}: {len(labels)} cells, {len(counts)} labels")


if __name__ == "__main__":
    main(sys.argv[1])
