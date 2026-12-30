#!/bin/bash
# Study 45: Study 44 at Eq. 2 levels. Two passes (resumable). One process per API provider.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8 BW_SANDBOX=/tmp
mkdir -p "$BW_SANDBOX"
R="./run.sh scripts/run.py"
$R realprio44 study45 results/specs_study45.json > outputs/study45.log 2>&1
$R realprio44 study45 results/specs_study45.json >> outputs/study45.log 2>&1
echo CHAIN45_DONE >> outputs/study45.log
