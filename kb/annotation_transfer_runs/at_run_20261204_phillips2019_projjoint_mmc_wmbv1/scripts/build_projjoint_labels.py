"""Projection × joint-cluster labels for Phillips 2019 (GEO:GSE133912) cells.

Both columns are author-deposited (Projection = retrograde-label target;
joint_cluster = the authors' clustering of all five systems together, Fig 5a).
Motor- and Somatosensory-projecting cells in joint clusters 1, 2 and 4 (the
joint clusters both systems populate) get "{Projection} | joint {j}"; every
other non-ODC cell gets "other", so purity is computed against the whole
dataset. The 20 is_ODC cells are dropped as in the paper. No WMBv1 output is
read.

Usage: python -I build_projjoint_labels.py METADATA_CSV_GZ OUT_JSON
"""
import csv
import gzip
import json
import sys
from collections import Counter

SYSTEMS = ("Motor", "Somatosensory")
JOINT = ("1", "2", "4")


def main(meta: str, dst: str) -> None:
    labels = {}
    with gzip.open(meta, "rt", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["is_ODC"] != "0":
                continue
            cell = row[""]
            if row["Projection"] in SYSTEMS and row["joint_cluster"] in JOINT:
                labels[cell] = f"{row['Projection']} | joint {row['joint_cluster']}"
            else:
                labels[cell] = "other"
    with open(dst, "w") as fh:
        json.dump(labels, fh, indent=0)
        fh.write("\n")
    for k, v in sorted(Counter(labels.values()).items()):
        print(f"{k}\t{v}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
