#!/bin/bash
# Study 41: waits for Study 40 to end (one process per API provider), then the main run, two passes (resumable).
cd .
until grep -q '^CHAIN40_DONE' outputs/study40.log 2>/dev/null; do sleep 300; done
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R asides41 study41 results/specs_study41.json > outputs/study41.log 2>&1
$R asides41 study41 results/specs_study41.json >> outputs/study41.log 2>&1
echo CHAIN41_DONE >> outputs/study41.log
