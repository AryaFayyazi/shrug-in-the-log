#!/bin/bash
# Study 57. Two passes (resumable). One process per API provider.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R place57 study57 results/specs_study57.json > outputs/study57.log 2>&1
$R place57 study57 results/specs_study57.json >> outputs/study57.log 2>&1
python scripts/89_study57.py outputs/raw/study57.jsonl results/specs_study57.json results/study57.json >> outputs/study57.log 2>&1
echo CHAIN57_DONE >> outputs/study57.log
