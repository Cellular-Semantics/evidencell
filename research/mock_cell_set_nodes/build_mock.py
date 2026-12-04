"""Mock KB fragments for the cell-set node proposal (#317, planning/cell_set_nodes.md).

Builds, from what is already on disk (no new AT or DE runs):

- small author taxonomies (GSE182211_mouse, GSE133912) with observation counts;
- cell-set nodes (observation sets, unions) per dataset;
- the AT path of every mock node/term to WMBv1: from an existing run when one
  scored that exact set, otherwise re-aggregated from that run's per-cell
  MapMyCells output (same cells, same calls; only the grouping differs);
- correspondence edges replacing today's at_source_sets, plus candidates.

Run from the worktree root:  uv run python research/mock_cell_set_nodes/build_mock.py
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "out"
ATR = ROOT / "kb/annotation_transfer_runs"
LEVELS = [("cluster", 0), ("supertype", 1), ("subclass", 2), ("class", 3)]

RUN = {
    "bakken_cluster": "at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1",
    "bakken_coreshell": "at_run_20261117_bakken2021_lgn_coreshell_mmc_wmbv1",
    "bakken_dlgnin": "at_run_20261117_bakken2021_lgn_dlgnin_mmc_wmbv1",
    "bakken_lgvigl": "at_run_20261126_bakken2021_lgn_lgvigl_mmc_wmbv1",
    "phillips_projection": "at_run_20261115_phillips2019_projection_mmc_wmbv1",
    "phillips_syscluster": "at_run_20261115_phillips2019_syscluster_mmc_wmbv1",
    "phillips_pooled": "at_run_20261127_phillips2019_pooled_mmc_wmbv1",
    "winterer": "at_run_20260408_winterer_olm_mmc_wmbv1",
}


# ── AT metrics ────────────────────────────────────────────────────────────

def mmc(run: str) -> pd.DataFrame:
    return pd.read_csv(ATR / RUN[run] / "mmc_results.csv", comment="#").set_index("cell_id")


def set_metrics(cells: set[str], scope: pd.DataFrame) -> list[dict]:
    """Best target per level for one cell set, against the whole scope.

    coverage = |X ∩ T| / |X|; purity = |X ∩ T| / |scope ∩ T|; best by F1.
    Bootstrap filtering is not applied (on-disk runs may differ slightly)."""
    x = scope.loc[scope.index.intersection(sorted(cells))]
    rows = []
    for level, rank in LEVELS:
        col = f"{level}_name"
        in_x = Counter(x[col])
        in_scope = Counter(scope[col])
        best = None
        for t, n in in_x.items():
            cov, pur = n / len(x), n / in_scope[t]
            f1 = 2 * cov * pur / (cov + pur)
            if best is None or f1 > best["f1"]:
                best = {"rank": rank, "level": level, "target": t, "n_cells": n,
                        "coverage": round(cov, 2), "purity": round(pur, 2), "f1": round(f1, 2)}
        rows.append(best)
    return rows


def run_metrics(run: str, label: str) -> list[dict]:
    """Best target per level for a label an existing run scored."""
    d = ATR / RUN[run]
    r = yaml.safe_load(open(d / "at_results_best.yaml" if (d / "at_results_best.yaml").exists() else d / "at_results.yaml"))
    best: dict[int, dict] = {}
    for x in r["rows"]:
        if x["source_label"] != label:
            continue
        k = x["taxonomy_rank"]
        if k not in best or x["f1"] > best[k]["f1"]:
            best[k] = x
    return [{"rank": k, "level": best[k]["taxonomy_level"].lower(), "target": best[k]["target_name"],
             "n_cells": best[k]["n_cells"], "coverage": round(best[k]["coverage"], 2),
             "purity": round(best[k]["purity"], 2), "f1": round(best[k]["f1"], 2)}
            for k in sorted(best) if k <= 3]


def at_block(source: str, run: str, rows: list[dict], note: str | None = None) -> dict:
    d = {"source": source, "run": RUN[run], "best_by_level": rows}
    if note:
        d["note"] = note
    return d


# ── datasets ──────────────────────────────────────────────────────────────

def bakken() -> tuple[dict, dict, dict]:
    meta = pd.read_csv(ROOT / "inputs/datasets/GSE182211_bakken2021/GSE182211_mouse_LGN_2021_metadata.csv.gz")
    meta = meta[meta.cluster_label != "Low Quality"].set_index("sample_name")
    scope = mmc("bakken_cluster")
    tid = "GSE182211_mouse"
    roi_uberon = {"dLGN - Core": "dorsal lateral geniculate nucleus (core)",
                  "dLGN - Shell": "dorsal lateral geniculate nucleus (shell)",
                  "LP": "lateral posterior nucleus of thalamus",
                  "LGv": "ventral lateral geniculate nucleus"}

    terms = []
    for cls in sorted(meta.class_label.unique()):
        terms.append({"id": f"{tid}:{cls}", "name": cls, "taxonomy_level": "CLASS",
                      "definition_basis": "PRIOR_TRANSCRIPTOMIC", "label_origin": "AUTHOR"})
    for cl, g in meta.groupby("cluster_label"):
        counts = g.dissection_roi.value_counts()
        terms.append({
            "id": f"{tid}:{cl}", "name": cl, "taxonomy_level": "CLUSTER",
            "definition_basis": "PRIOR_TRANSCRIPTOMIC", "label_origin": "AUTHOR",
            "parent": f"{tid}:{g.class_label.iloc[0]}", "n_cells": len(g),
            "anatomical_location": [
                {"name_in_source": roi, "label": roi_uberon[roi], "cell_count": int(n),
                 "cell_ratio": round(n / len(g), 2), "method": "dissection_roi (GEO metadata)"}
                for roi, n in counts.items()],
            "at": at_block("existing run", "bakken_cluster", run_metrics("bakken_cluster", cl)),
        })
    taxonomy = {"taxonomy_meta": {
        "taxonomy_id": tid, "taxonomy_name": "Bakken 2021 mouse LGN (SMART-seq v4)",
        "dataset": "dataset_GSE182211_mouse", "species_id": "NCBITaxon:10090",
        "level_hierarchy": [
            {"level_name": "CLUSTER", "rank": 0, "labelset": "cluster_label",
             "count": int(meta.cluster_label.nunique()), "is_terminal": True},
            {"level_name": "CLASS", "rank": 1, "labelset": "class_label",
             "count": int(meta.class_label.nunique())}]},
        "terms": terms}

    def cells(**where):
        m = pd.Series(True, index=meta.index)
        for k, v in where.items():
            m &= meta[k].isin(v if isinstance(v, list) else [v])
        return set(meta.index[m])

    nodes = []
    for roi in ["dLGN - Core", "dLGN - Shell", "LP", "LGv"]:
        c = cells(dissection_roi=roi)
        comp = meta.loc[sorted(c)].cluster_label.value_counts()
        slug = roi.lower().replace("dlgn - ", "dlgn_").replace(" ", "")
        nodes.append({
            "id": f"bakken2021_dissection_{slug}", "kind": "observation set",
            "name": f"Bakken 2021 cells from the {roi} microdissection",
            "definition_basis": "SELECTED_CELL_SET",
            "cell_set": {"kind": "LABEL", "labelset": "dissection_roi", "label": roi},
            "identification_basis": ["ANATOMICAL_DISSECTION"], "label_origin": "AUTHOR",
            "n_cells": len(c),
            "composition": {k: int(v) for k, v in comp.items()},
            "at": at_block("re-aggregated", "bakken_cluster", set_metrics(c, scope)),
            "notes": "An enrichment, not a boundary (the paper).",
        })
    for part, roi in [("core", "dLGN - Core"), ("shell", "dLGN - Shell")]:
        nodes.append({
            "id": f"bakken2021_lgd_{part}", "kind": "observation set within a cluster",
            "name": f"Bakken 2021 LGd cells from the {roi} microdissection",
            "definition_basis": "SELECTED_CELL_SET",
            "cell_set": {"kind": "FILTER", "where": [
                {"labelset": "dissection_roi", "label": roi},
                {"labelset": "cluster_label", "label": "LGd"}]},
            "within": [f"{tid}:LGd"], "identification_basis": ["ANATOMICAL_DISSECTION"],
            "label_origin": "DERIVED_GROUPING", "n_cells": len(cells(cluster_label="LGd", dissection_roi=roi)),
            "at": at_block("existing run", "bakken_coreshell", run_metrics("bakken_coreshell", f"LGd {part}"),
                           note="Core and shell were scored against each other, so purity is their split of one target."),
        })
    pools = [
        ("bakken2021_dlgn_gaba", "Bakken 2021 Chrna1-3 pooled (dLGN GABAergic)", ["Chrna1", "Chrna2", "Chrna3"],
         "bakken_dlgnin", "dLGN GABA (Chrna1-3)",
         {"basis": ["SOURCE_STATES_EQUIVALENT"],
          "notes": "The paper assigns Chrna1-3 to dLGN as its local interneurons."}),
        ("bakken2021_lgv_igl_gaba", "Bakken 2021 GABA3-6 pooled (LGv/IGL GABAergic)", ["GABA3", "GABA4", "GABA5", "GABA6"],
         "bakken_lgvigl", "LGv/IGL GABA (GABA3-6)",
         {"basis": ["CURATOR_JUDGEMENT"],
          "notes": "Clusters the paper places in IGL/LGv, pooled to match the classical LGv/IGL GABAergic population; GABA2 left out as likely ZI."}),
    ]
    for nid, name, members, run, label, why in pools:
        nodes.append({
            "id": nid, "kind": "cluster grouping", "name": name, "definition_basis": "SELECTED_CELL_SET",
            "cell_set": {"kind": "ANY_OF", "members": [f"{tid}:{m}" for m in members]},
            "label_origin": "DERIVED_GROUPING", "grouping_rationale": why,
            "n_cells": len(cells(cluster_label=members)),
            "at": at_block("existing run", run, run_metrics(run, label)),
            "member_at_supertype": {m: next(r for r in run_metrics("bakken_cluster", m) if r["rank"] == 1)
                                    for m in members},
        })
    dataset = {"id": "dataset_GSE182211_mouse", "accessions": ["GEO:GSE182211"], "describing_paper": "PMID:34473054",
               "n_cells": int(len(meta)),
               "labelsets": [
                   {"name": "class_label", "kind": "CLUSTER", "origin": "AUTHOR"},
                   {"name": "cluster_label", "kind": "CLUSTER", "origin": "AUTHOR", "parent_labelset": "class_label"},
                   {"name": "dissection_roi", "kind": "OBSERVATION", "origin": "AUTHOR",
                    "meaning": "microdissection the cell was sorted from (an enrichment)"}],
               "small_taxonomy": tid}
    return dataset, taxonomy, {"dataset_id": dataset["id"], "nodes": nodes}


def phillips() -> tuple[dict, dict, dict]:
    meta = pd.read_csv(ROOT / "inputs/datasets/GSE133912_phillips2019/GSE133912_thal_singlecell_metadata.csv.gz")
    meta = meta[meta.is_ODC.astype(str) != "1"].set_index("Unnamed: 0")
    scope = mmc("phillips_projection")
    tid = "GSE133912"
    systems = ["Motor", "Somatosensory", "Visual", "Auditory", "Prefrontal"]
    target = {"Motor": "motor cortex", "Somatosensory": "somatosensory cortex", "Visual": "visual cortex",
              "Auditory": "auditory cortex", "Prefrontal": "prefrontal cortex"}

    terms = []
    for cl, g in meta.groupby("cluster"):
        sysname = g.Projection.iloc[0]
        terms.append({
            "id": f"{tid}:{cl}", "name": cl, "taxonomy_level": "CLUSTER",
            "definition_basis": "PRIOR_TRANSCRIPTOMIC", "label_origin": "AUTHOR",
            "clustered_within": f"phillips2019_{sysname.lower()}", "n_cells": len(g),
            "at": at_block("existing run", "phillips_syscluster", run_metrics("phillips_syscluster", cl)),
        })
    for jc, g in meta.groupby("joint_cluster"):
        counts = g.Projection.value_counts()
        terms.append({
            "id": f"{tid}:joint_{int(jc)}", "name": f"joint cluster {int(jc)}", "taxonomy_level": "JOINT_CLUSTER",
            "definition_basis": "PRIOR_TRANSCRIPTOMIC", "label_origin": "AUTHOR", "n_cells": len(g),
            "projection_counts": [
                {"name_in_source": target[s], "location_type": "AXON_TARGET", "cell_count": int(n),
                 "cell_ratio": round(n / len(g), 2), "method": "Projection (GEO metadata)"}
                for s, n in counts.items()],
            "at": at_block("re-aggregated", "phillips_projection", set_metrics(set(g.index), scope)),
        })
    taxonomy = {"taxonomy_meta": {
        "taxonomy_id": tid, "taxonomy_name": "Phillips 2019 thalamic projection neurons",
        "dataset": "dataset_GSE133912", "species_id": "NCBITaxon:10090",
        "level_hierarchy": [
            {"level_name": "CLUSTER", "labelset": "cluster", "count": int(meta.cluster.nunique()),
             "notes": "clustered separately within each projection system"},
            {"level_name": "JOINT_CLUSTER", "labelset": "joint_cluster", "count": int(meta.joint_cluster.nunique()),
             "notes": "all systems clustered together; not nested with CLUSTER"}]},
        "terms": terms}

    batch = meta.groupby(["Projection", "date_lib"]).size().unstack(fill_value=0)
    nodes = []
    for s in systems:
        c = set(meta.index[meta.Projection == s])
        nodes.append({
            "id": f"phillips2019_{s.lower()}", "kind": "observation set",
            "name": f"Phillips 2019 thalamic neurons retrogradely labelled from {target[s]}",
            "definition_basis": "SELECTED_CELL_SET",
            "cell_set": {"kind": "LABEL", "labelset": "Projection", "label": s},
            "identification_basis": ["RETROGRADE_LABEL"], "label_origin": "AUTHOR", "n_cells": len(c),
            "anatomical_location": [{"name_in_source": target[s], "location_type": "AXON_TARGET"}],
            "library_batches": {str(k): int(v) for k, v in batch.loc[s].items() if v},
            "clusters_within": sorted(meta.loc[sorted(c)].cluster.unique()),
            "at": at_block("existing run", "phillips_projection", run_metrics("phillips_projection", s)),
        })
    nodes.append({
        "id": "phillips2019_cortex_projecting", "kind": "observation union",
        "name": "Phillips 2019 thalamic neurons projecting to any of five cortical areas",
        "definition_basis": "SELECTED_CELL_SET",
        "cell_set": {"kind": "ANY_OF", "members": [f"phillips2019_{s.lower()}" for s in systems]},
        "identification_basis": ["RETROGRADE_LABEL"], "label_origin": "DERIVED_GROUPING",
        "grouping_rationale": {"basis": ["CURATOR_JUDGEMENT"],
                               "notes": "The classical node covers all cortex-projecting thalamic glutamatergic neurons."},
        "n_cells": int(len(meta)),
        "at": at_block("existing run", "phillips_pooled", run_metrics("phillips_pooled", "cortex-projecting TC (all 5 systems)"),
                       note="The pool is the whole dataset, so purity is 1 by construction."),
    })
    dataset = {"id": "dataset_GSE133912", "accessions": ["GEO:GSE133912"], "describing_paper": "PMID:31527803",
               "n_cells": int(len(meta)),
               "labelsets": [
                   {"name": "Projection", "kind": "OBSERVATION", "origin": "AUTHOR",
                    "meaning": "cortical area the retrograde tracer was injected into"},
                   {"name": "cluster", "kind": "CLUSTER", "origin": "AUTHOR", "within_labelset": "Projection"},
                   {"name": "joint_cluster", "kind": "CLUSTER", "origin": "AUTHOR"},
                   {"name": "date_lib", "kind": "TECHNICAL", "origin": "AUTHOR",
                    "meaning": "library batch; confounded with Projection"}],
               "small_taxonomy": tid}
    return dataset, taxonomy, {"dataset_id": dataset["id"], "nodes": nodes}


def winterer() -> tuple[dict, dict]:
    labels = json.load(open(ATR / RUN["winterer"] / "source_cell_labels.json"))
    scope = mmc("winterer")
    nodes = []
    for lab, cre in [("Sst-OLM", "Sst-Cre"), ("Htr3a-OLM", "Htr3a-Cre")]:
        nodes.append({
            "id": f"winterer2019_{lab.split('-')[0].lower()}_olm", "kind": "observation set",
            "name": f"Winterer 2019 OLM-morphology cells from {cre} mice",
            "definition_basis": "SELECTED_CELL_SET",
            "cell_set": {"kind": "LABEL", "labelset": "source_label", "label": lab},
            "identification_basis": ["GENETIC_DRIVER", "MORPHOLOGY"], "label_origin": "AUTHOR",
            "n_cells": sum(v == lab for v in labels.values()),
            "at": at_block("existing run", "winterer", run_metrics("winterer", lab)),
        })
    union = {k for k, v in labels.items() if v in ("Sst-OLM", "Htr3a-OLM")}
    nodes.append({
        "id": "winterer2019_olm", "kind": "observation union",
        "name": "Winterer 2019 OLM cells (Sst-Cre and Htr3a-Cre)", "definition_basis": "SELECTED_CELL_SET",
        "cell_set": {"kind": "ANY_OF", "members": ["winterer2019_sst_olm", "winterer2019_htr3a_olm"]},
        "identification_basis": ["GENETIC_DRIVER", "MORPHOLOGY"], "label_origin": "DERIVED_GROUPING",
        "grouping_rationale": {"basis": ["SOURCE_STATES_EQUIVALENT", "FROM_RESULTS"], "runs": [RUN["winterer"]],
                               "sources": [{"ref": "PMID:31420995", "quote_key": "201041756_fe3386da"}],
                               "notes": "The paper finds the two indistinguishable; the AT run split every target about 50/50."},
        "n_cells": len(union),
        "at": at_block("re-aggregated", "winterer", set_metrics(union, scope),
                       note="The union is the whole dataset, so purity is 1 by construction."),
    })
    dataset = {"id": "dataset_GSE124847", "accessions": ["GEO:GSE124847"], "describing_paper": "PMID:31420995",
               "n_cells": len(labels),
               "labelsets": [{"name": "source_label", "kind": "OBSERVATION", "origin": "AUTHOR",
                              "meaning": "Cre line the morphologically confirmed OLM cell came from"}],
               "small_taxonomy": None}
    return dataset, {"dataset_id": dataset["id"], "nodes": nodes}


# ── correspondences ───────────────────────────────────────────────────────

CORRESPONDENCES = [
    # classical node, target, correspondence, status, basis
    ("dlgn_relay_neuron", "GSE182211_mouse:LGd", "EXACT", "from at_source_sets", "literature"),
    ("dlgn_core_relay_neuron", "bakken2021_lgd_core", "PARTIAL", "from at_source_sets", "literature"),
    ("dlgn_shell_relay_neuron", "bakken2021_lgd_shell", "PARTIAL", "from at_source_sets", "literature"),
    ("dlgn_gabaergic_interneuron", "bakken2021_dlgn_gaba", "EXACT", "from at_source_sets", "literature"),
    ("lgv_igl_gabaergic_neuron", "bakken2021_lgv_igl_gaba", "SUBSET", "from at_source_sets", "literature"),
    ("vlgn_gabaergic_neuron", "GSE182211_mouse:GABA3", "SUBSET", "from at_source_sets", "literature"),
    ("vlgn_gabaergic_neuron", "GSE182211_mouse:GABA5", "SUBSET", "from at_source_sets", "literature"),
    ("vlgn_gabaergic_neuron", "GSE182211_mouse:GABA4", "PARTIAL", "from at_source_sets", "literature"),
    ("thalamic_glutamatergic_projection_neuron", "phillips2019_cortex_projecting", "SUBSET", "from at_source_sets", "literature"),
    ("olm_cell_ca1", "winterer2019_olm", "EXACT", "replaces two EXACT at_source_sets entries", "literature"),
    # new, made possible by observation nodes; not curated
    ("dlgn_relay_neuron", "phillips2019_visual", "PARTIAL", "candidate", "projection: visual-cortex-projecting set contains dLGN and LP relay cells"),
    ("dlgn_relay_neuron", "GSE133912:Vis_1", "EXACT?", "candidate",
     "AT convergence only: Vis_1 (clustered within visual-projecting) maps to the same WMB supertype as Bakken LGd"),
]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    b_ds, b_tax, b_sets = bakken()
    p_ds, p_tax, p_sets = phillips()
    w_ds, w_sets = winterer()
    for name, obj in [("datasets/GSE182211_mouse/dataset.yaml", b_ds), ("datasets/GSE182211_mouse/cell_sets.yaml", b_sets),
                      ("datasets/GSE133912/dataset.yaml", p_ds), ("datasets/GSE133912/cell_sets.yaml", p_sets),
                      ("datasets/GSE124847/dataset.yaml", w_ds), ("datasets/GSE124847/cell_sets.yaml", w_sets),
                      ("taxonomy/GSE182211_mouse.yaml", b_tax), ("taxonomy/GSE133912.yaml", p_tax),
                      ("correspondences.yaml", {"edges": [
                          {"classical": c, "target": t, "correspondence": k, "status": s, "basis": b}
                          for c, t, k, s, b in CORRESPONDENCES]})]:
        p = OUT / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(yaml.safe_dump(obj, sort_keys=False, allow_unicode=True, width=110), encoding="utf-8")
        print("wrote", p.relative_to(ROOT))
    # sanity: re-aggregation reproduces an existing run's numbers
    lgd = set(k for k, v in json.load(open(ATR / RUN["bakken_cluster"] / "labels_cluster.json")).items() if v == "LGd")
    print("check LGd re-aggregated:", set_metrics(lgd, mmc("bakken_cluster"))[1])
    print("check LGd on disk:      ", run_metrics("bakken_cluster", "LGd")[1])


if __name__ == "__main__":
    main()
