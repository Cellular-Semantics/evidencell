"""Pool Motor- and Somatosensory-projecting cells within joint clusters 2 and 4.

Reads labels_projjoint.json of at_run_20261204_phillips2019_projjoint_mmc_wmbv1
and merges "Motor | joint j" with "Somatosensory | joint j" for j in 2 and 4,
the joint clusters where the two projections landed alike in that run
(grouping FROM_RESULTS: read the pooled numbers beside the members'). Joint 1
is left split: there the projections landed apart. "other" is unchanged.

Usage: python -I build_projjoint_pooled_labels.py LABELS_PROJJOINT_JSON OUT_JSON
"""
import json
import sys
from collections import Counter

POOL = {f"{p} | joint {j}": f"Motor or Somatosensory | joint {j}"
        for p in ("Motor", "Somatosensory") for j in ("2", "4")}


def main(src: str, dst: str) -> None:
    labels = {c: POOL.get(lab, lab) for c, lab in json.load(open(src)).items()}
    with open(dst, "w") as fh:
        json.dump(labels, fh, indent=0)
        fh.write("\n")
    for k, v in sorted(Counter(labels.values()).items()):
        print(f"{k}\t{v}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
