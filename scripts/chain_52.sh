#!/bin/bash
# Study 52. Two passes (resumable). One process per API provider.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R tone52 study52 results/specs_study52.json > outputs/study52.log 2>&1
$R tone52 study52 results/specs_study52.json >> outputs/study52.log 2>&1
echo CHAIN52_DONE >> outputs/study52.log
