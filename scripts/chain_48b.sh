#!/bin/bash
# Study 48 (monitor), restart with higher concurrency (docs/DEVIATIONS_study48.md). Two passes (resumable). One process per API provider.
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=40
R="./run.sh scripts/run.py"
$R monitor48 study48 results/specs_study48.json >> outputs/study48.log 2>&1
$R monitor48 study48 results/specs_study48.json >> outputs/study48.log 2>&1
echo CHAIN48_DONE >> outputs/study48.log
