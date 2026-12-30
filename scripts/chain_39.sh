#!/bin/bash
# Study 39: calibration (tidy only, new levels) -> level rule + specs (make_specs39.py main) -> commit -> main run. Two passes each (resumable).
cd .
export project_RPM=55 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"; PY=python
$R injunct39 calib39 results/specs_calib39.json > outputs/calib39.log 2>&1
$R injunct39 calib39 results/specs_calib39.json >> outputs/calib39.log 2>&1
$PY scripts/make_specs39.py main > outputs/make_specs39_main.log 2>&1
git add results/specs_calib39.json results/calib39.json outputs/make_specs39_main.log && git commit -qm "Study 39 calibration and level choice (locked rule)"
$R injunct39 study39 results/specs_study39.json > outputs/study39.log 2>&1
$R injunct39 study39 results/specs_study39.json >> outputs/study39.log 2>&1
echo CHAIN39_DONE >> outputs/study39.log
