#!/bin/bash
cd .
until grep -q '^CHAIN33_DONE' outputs/study33.log 2>/dev/null; do sleep 120; done
python scripts/make_specs34.py > outputs/make_specs34.log 2>&1
git add results/specs_study34.json && git commit -qm "Study 34 specs (locked rule)"
export project_RPM=40 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R order34 study34 results/specs_study34.json > outputs/study34.log 2>&1
$R order34 study34 results/specs_study34.json >> outputs/study34.log 2>&1
echo CHAIN34_DONE >> outputs/study34.log
