#!/bin/bash
# Study 61: two passes (resumable) and the analysis. One process per API provider (Study 59 has ended).
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R noprin61 study61 results/specs_study61.json > outputs/study61.log 2>&1
$R noprin61 study61 results/specs_study61.json >> outputs/study61.log 2>&1
python scripts/93_study61.py outputs/raw/study61.jsonl results/specs_study61.json results/study61.json >> outputs/study61.log 2>&1
echo CHAIN61_DONE >> outputs/study61.log
