#!/bin/bash
# Study 42: main run, two passes (resumable). One process per API provider: nothing else runs on Adaption.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R prio42 study42 results/specs_study42.json > outputs/study42.log 2>&1
$R prio42 study42 results/specs_study42.json >> outputs/study42.log 2>&1
echo CHAIN42_DONE >> outputs/study42.log
