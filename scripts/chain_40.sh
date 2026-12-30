#!/bin/bash
# Study 40: waits for Study 39 to end (one process per API provider), then the main run, two passes (resumable).
cd .
until grep -q '^CHAIN39_DONE' outputs/study39.log 2>/dev/null; do sleep 300; done
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R order40 study40 results/specs_study40.json > outputs/study40.log 2>&1
$R order40 study40 results/specs_study40.json >> outputs/study40.log 2>&1
echo CHAIN40_DONE >> outputs/study40.log
