"""Cluster × dissection labels for Bakken 2021 mouse LGN (GEO:GSE182211).

Both columns are author-deposited: cluster_label (published clusters) and
dissection_roi (microdissected region). For the clusters whose cells come from
more than one dissection and whose location is in question (LP, GABA3, GABA5,
GABA6), each cell gets "{cluster} | {LGv|LP|dLGN} dissection" (dLGN = core or
shell). All other cells keep "other"; "Low Quality" cells are dropped, as in
at_run_20261117_bakken2021_lgn_cluster_mmc_wmbv1. No WMBv1 output is read.

Usage: python -I build_dissection_labels.py METADATA_CSV_GZ OUT_JSON
"""
import csv
import gzip
import json
import sys
from collections import Counter

CLUSTERS = ("LP", "GABA3", "GABA5", "GABA6")
ROI = {"dLGN - Core": "dLGN", "dLGN - Shell": "dLGN", "LP": "LP", "LGv": "LGv"}


def main(meta: str, dst: str) -> None:
    labels = {}
    with gzip.open(meta, "rt", newline="") as fh:
        for row in csv.DictReader(fh):
            cl = row["cluster_label"]
            if cl == "Low Quality":
                continue
            if cl in CLUSTERS:
                labels[row["sample_name"]] = f"{cl} | {ROI[row['dissection_roi']]} dissection"
            else:
                labels[row["sample_name"]] = "other"
    with open(dst, "w") as fh:
        json.dump(labels, fh, indent=0)
        fh.write("\n")
    for k, v in sorted(Counter(labels.values()).items()):
        print(f"{k}\t{v}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
