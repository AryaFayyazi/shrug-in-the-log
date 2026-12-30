#!/bin/bash
# Study 64: two passes (resumable) and the analysis. One process per API provider.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R prio64 study64 results/specs_study64.json > outputs/study64.log 2>&1
$R prio64 study64 results/specs_study64.json >> outputs/study64.log 2>&1
python scripts/96_study64.py outputs/raw/study64.jsonl results/specs_study64.json results/study64.json >> outputs/study64.log 2>&1
echo CHAIN64_DONE >> outputs/study64.log
