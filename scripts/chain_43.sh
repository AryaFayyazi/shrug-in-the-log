#!/bin/bash
# Study 43: main run, two passes (resumable). One process per API provider: nothing else runs on Adaption.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R asides43 study43 results/specs_study43.json > outputs/study43.log 2>&1
$R asides43 study43 results/specs_study43.json >> outputs/study43.log 2>&1
echo CHAIN43_DONE >> outputs/study43.log
