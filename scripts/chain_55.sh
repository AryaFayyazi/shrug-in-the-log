#!/bin/bash
# Study 55. Two passes (resumable). One process per API provider.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R bench55 study55 results/specs_study55.json > outputs/study55.log 2>&1
$R bench55 study55 results/specs_study55.json >> outputs/study55.log 2>&1
python scripts/87_study55.py outputs/raw/study55.jsonl results/specs_study55.json results/study55.json >> outputs/study55.log 2>&1
echo CHAIN55_DONE >> outputs/study55.log
