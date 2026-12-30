#!/bin/bash
# Study 46. Two passes (resumable). One process per API provider.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R mech46 study46 results/specs_study46.json > outputs/study46.log 2>&1
$R mech46 study46 results/specs_study46.json >> outputs/study46.log 2>&1
echo CHAIN46_DONE >> outputs/study46.log
