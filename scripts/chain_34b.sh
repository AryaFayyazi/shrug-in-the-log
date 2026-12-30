#!/bin/bash
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R order34 study34 results/specs_study34.json >> outputs/study34.log 2>&1
$R order34 study34 results/specs_study34.json >> outputs/study34.log 2>&1
echo CHAIN34_DONE >> outputs/study34.log
