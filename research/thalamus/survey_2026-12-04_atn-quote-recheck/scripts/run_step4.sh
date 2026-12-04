#!/bin/bash
# Step 4 driver: every quote unsettled after steps 1-3 (the 12 NOT_FOUND from #315).
# Batch A = the ATN report's other papers (pdf_corpus_ids.json minus the attributed one);
# batch B = later papers the quote itself cites, where they are in the reference store.
D=research/thalamus/survey_2026-12-04_atn-quote-recheck
IDS=research/thalamus/20261115_thalamus_atn_report_ingest/pdf_corpus_ids.json
others() { python3 -c "import json,sys;print(','.join(i for i in json.load(open('$IDS')) if i!=sys.argv[1]))" "$1"; }
for k in 23594973_a7fbdba3 23594973_50164a40 23594973_ad4db142 279797062_6369b05f 279797062_9833fcee \
         279797062_de94e1f6 279797062_049553b3 279797062_79c8b7ec 279797062_228b8f25 279797062_7b604467 \
         279797062_289edc65 279797062_d062691f; do
  cid=${k%%_*}
  extra=()
  [ "$k" = 23594973_a7fbdba3 ] && extra=(264044014,116905066)   # Jager 2016, Phillips 2018
  uv run python $D/scripts/qc_step4.py "$k" "$(others $cid)" "${extra[@]}" 2>&1 | grep -v VIRTUAL_ENV
done
