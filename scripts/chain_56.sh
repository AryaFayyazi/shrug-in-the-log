#!/bin/bash
# Study 56, after Study 55 (one process per API provider). Stage 1 (two passes), classes and stage-2 specs, stage 2 (two passes), analysis.
cd .
until grep -q CHAIN55_DONE outputs/study55.log 2>/dev/null; do sleep 60; done
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"; PY=python
$R faith56 study56 results/specs_study56.json > outputs/study56.log 2>&1
$R faith56 study56 results/specs_study56.json >> outputs/study56.log 2>&1
$PY scripts/make_specs56b.py >> outputs/study56.log 2>&1
$R mon56 study56b results/specs_study56b.json >> outputs/study56.log 2>&1
$R mon56 study56b results/specs_study56b.json >> outputs/study56.log 2>&1
$PY scripts/88_study56.py results/study56.json >> outputs/study56.log 2>&1
echo CHAIN56_DONE >> outputs/study56.log
