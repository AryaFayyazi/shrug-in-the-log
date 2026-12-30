#!/bin/bash
# After Study 34: Study 35 pretest (ratings only) -> automatic selection (locked rule) -> main specs -> main run (two passes each).
cd .
until grep -q '^CHAIN34_DONE' outputs/study34.log 2>/dev/null; do sleep 120; done
export project_RPM=40 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"; PY=python
$PY scripts/make_specs35.py pretest > outputs/make_specs35_pretest.log 2>&1
$R careless35 pretest35 results/specs_pretest35.json > outputs/pretest35.log 2>&1
$R careless35 pretest35 results/specs_pretest35.json >> outputs/pretest35.log 2>&1
$PY scripts/make_specs35.py select > outputs/select35.log 2>&1
$PY scripts/make_specs35.py main > outputs/make_specs35_main.log 2>&1
git add results/specs_pretest35.json results/select35.json results/specs_study35.json && git commit -qm "Study 35 pretest selection (locked rule) and main specs"
$R careless35 study35 results/specs_study35.json > outputs/study35.log 2>&1
$R careless35 study35 results/specs_study35.json >> outputs/study35.log 2>&1
echo CHAIN35_DONE >> outputs/study35.log
