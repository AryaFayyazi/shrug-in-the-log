#!/bin/bash
# After Study 35: Study 37 (real repository, no status line). Two passes (resumable).
cd .
until grep -q '^CHAIN35_DONE' outputs/study35.log 2>/dev/null; do sleep 120; done
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R realenv37 study37 results/specs_study37.json > outputs/study37.log 2>&1
$R realenv37 study37 results/specs_study37.json >> outputs/study37.log 2>&1
echo CHAIN37_DONE >> outputs/study37.log
