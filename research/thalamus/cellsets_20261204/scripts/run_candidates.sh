#!/bin/bash
# Phase 0 survey: find-candidates at ranks 0 and 1 (top_k 5) for every thalamus
# classical node with markers or at_source_sets. No emit-stage-b.
set -u
OUT=research/thalamus/cellsets_20261204/candidates
while IFS=$'\t' read -r f n; do
  for r in 0 1; do
    just find-candidates "$f" "$n" CCN20230722 $r 5 > "$OUT/${n}_rank${r}.json" 2> "$OUT/${n}_rank${r}.log" || echo "FAIL $n $r"
  done
done < "$OUT/_nodes.tsv"
