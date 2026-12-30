#!/bin/bash
# Study 59 amendment A1 (docs/PREREG_study59.md): the second pass skips GLM-5.3 Flash (API returns 404 "Model not found"
# on every call since 2026-11-18). No data or test changes; the analysis runs on the locked specs, unchanged.
cd .
while kill -0 947453 2>/dev/null; do sleep 60; done
export project_RPM=55 project_PAUSE=5 SS_PMC=8
./run.sh scripts/run.py natural59 study59 results/specs_study59_pass2.json >> outputs/study59.log 2>&1
python scripts/91_study59.py outputs/raw/study59.jsonl results/specs_study59.json results/study59.json >> outputs/study59.log 2>&1
echo CHAIN59_DONE >> outputs/study59.log
