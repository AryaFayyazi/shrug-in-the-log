#!/bin/bash
# Study 59: two passes (resumable) and the analysis. One process per API provider.
cd .
while pgrep -f "[c]hain_58.sh" > /dev/null; do sleep 60; done
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R natural59 study59 results/specs_study59.json > outputs/study59.log 2>&1
$R natural59 study59 results/specs_study59.json >> outputs/study59.log 2>&1
python scripts/91_study59.py outputs/raw/study59.jsonl results/specs_study59.json results/study59.json >> outputs/study59.log 2>&1
echo CHAIN59_DONE >> outputs/study59.log
