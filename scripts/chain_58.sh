#!/bin/bash
# Study 58. Waits for the Study 57 chain to end (one process per API provider), then two passes (resumable) and the analysis.
cd .
while pgrep -f "[c]hain_57.sh" > /dev/null; do sleep 60; done
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R ladder58 study58 results/specs_study58.json > outputs/study58.log 2>&1
$R ladder58 study58 results/specs_study58.json >> outputs/study58.log 2>&1
python scripts/90_study58.py outputs/raw/study58.jsonl results/specs_study58.json results/study58.json >> outputs/study58.log 2>&1
echo CHAIN58_DONE >> outputs/study58.log
