"""Derive the pooled LGv/IGL GABAergic label scheme for Bakken 2021 mouse cells.

Reads the published-label JSON of
at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1 (GEO `cluster_label`, "Low
Quality" already dropped) and writes {cell: label}. Of the five GABAergic
clusters the authors place outside dLGN, in IGL / LGv (Bakken et al. 2021,
Figure 4C; GABA2-6), GABA3-6 are pooled as "LGv/IGL GABA (GABA3-6)". GABA2 is
left out (amended 2026-12-01): only 3 of its 26 cells came from the LGv
dissection and it lands in WMBv1 ZI Pax6 Gaba, so it is treated as likely
zona incerta contamination. Its cells get their own label, "GABA2 (excluded;
likely ZI)", so they stay in the purity denominator and get a row of their
own in the F1 matrix. Every other cell is "other (non-LGv/IGL GABA)". The pool
is chosen from the paper's own anatomical assignment; no WMBv1 mapping output
is read by this script.

Usage:
    python -I build_lgvigl_labels.py LABELS_CLUSTER_JSON OUT_JSON
"""

import json
import sys

POOL = {"GABA3", "GABA4", "GABA5", "GABA6"}
IN_LABEL = "LGv/IGL GABA (GABA3-6)"
EXCLUDED = {"GABA2": "GABA2 (excluded; likely ZI)"}
OUT_LABEL = "other (non-LGv/IGL GABA)"


def main(src: str, dst: str) -> None:
    with open(src) as fh:
        published = json.load(fh)
    derived = {
        cell: IN_LABEL if lab in POOL else EXCLUDED.get(lab, OUT_LABEL)
        for cell, lab in published.items()
    }
    with open(dst, "w") as fh:
        json.dump(derived, fh, indent=0)
        fh.write("\n")
    counts = {lab: sum(v == lab for v in derived.values()) for lab in sorted(set(derived.values()))}
    print("; ".join(f"{lab}: {n}" for lab, n in counts.items()))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
