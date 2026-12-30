#!/bin/bash
# Study 50 (fixed strict levels). Two passes (resumable). One process per API provider.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=10
R="./run.sh scripts/run.py"
$R fixed50 study50 results/specs_study50.json > outputs/study50.log 2>&1
$R fixed50 study50 results/specs_study50.json >> outputs/study50.log 2>&1
echo CHAIN50_DONE >> outputs/study50.log
