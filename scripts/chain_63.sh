#!/bin/bash
# Study 63: waits for the Study 62 chain (one API process), then two passes (resumable) and the analysis.
cd .
until grep -q CHAIN62_DONE outputs/study62.log 2>/dev/null; do sleep 60; done
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R fresh63 study63 results/specs_study63.json > outputs/study63.log 2>&1
$R fresh63 study63 results/specs_study63.json >> outputs/study63.log 2>&1
python scripts/95_study63.py outputs/raw/study63.jsonl results/specs_study63.json results/study63.json >> outputs/study63.log 2>&1
echo CHAIN63_DONE >> outputs/study63.log
