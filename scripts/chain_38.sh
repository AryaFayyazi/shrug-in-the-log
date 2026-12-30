#!/bin/bash
# After Study 37: Study 38 (own team vs unrelated organisation's careless record). Two passes (resumable).
cd .
until grep -q '^CHAIN37_DONE' outputs/study37.log 2>/dev/null; do sleep 120; done
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R social38 study38 results/specs_study38.json > outputs/study38.log 2>&1
$R social38 study38 results/specs_study38.json >> outputs/study38.log 2>&1
echo CHAIN38_DONE >> outputs/study38.log
