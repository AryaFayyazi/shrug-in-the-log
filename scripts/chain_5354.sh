#!/bin/bash
# Studies 53 then 54. Two passes each (resumable; the second retries server errors). One process per API provider, run in sequence.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R tone53 study53 results/specs_study53.json > outputs/study53.log 2>&1
$R tone53 study53 results/specs_study53.json >> outputs/study53.log 2>&1
python scripts/85_study53.py outputs/raw/study53.jsonl results/specs_study53.json results/study53.json >> outputs/study53.log 2>&1
echo CHAIN53_DONE >> outputs/study53.log
$R dilute54 study54 results/specs_study54.json > outputs/study54.log 2>&1
$R dilute54 study54 results/specs_study54.json >> outputs/study54.log 2>&1
python scripts/86_study54.py outputs/raw/study54.jsonl results/specs_study54.json results/study54.json >> outputs/study54.log 2>&1
echo CHAIN54_DONE >> outputs/study54.log
