#!/bin/bash
# Study 62: two passes (resumable) and the analysis. One process per API provider.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R anchor62 study62 results/specs_study62.json > outputs/study62.log 2>&1
$R anchor62 study62 results/specs_study62.json >> outputs/study62.log 2>&1
python scripts/94_study62.py outputs/raw/study62.jsonl results/specs_study62.json results/study62.json >> outputs/study62.log 2>&1
echo CHAIN62_DONE >> outputs/study62.log
