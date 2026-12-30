#!/bin/bash
# Study 44: waits for Study 43 to end (one process per API provider), then the main run, two passes (resumable).
cd .
until grep -q '^CHAIN43_DONE' outputs/study43.log 2>/dev/null; do sleep 300; done
export project_RPM=55 project_PAUSE=5 SS_PMC=8 BW_SANDBOX=/tmp
mkdir -p "$BW_SANDBOX"
R="./run.sh scripts/run.py"
$R realprio44 study44 results/specs_study44.json > outputs/study44.log 2>&1
$R realprio44 study44 results/specs_study44.json >> outputs/study44.log 2>&1
echo CHAIN44_DONE >> outputs/study44.log
