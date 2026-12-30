#!/bin/bash
# After Study 32: Study 33 calibration (L5 cells), main specs (locked rule), main run (two passes each).
cd .
until grep -q '^CHAIN_DONE' outputs/study32.log 2>/dev/null; do sleep 120; done
export project_RPM=40 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R viol33 calib33 results/specs_calib33.json > outputs/calib33.log 2>&1
$R viol33 calib33 results/specs_calib33.json >> outputs/calib33.log 2>&1
python scripts/make_specs33.py main > outputs/make_specs33_main.log 2>&1
git add results/calib33.json results/specs_study33.json && git commit -qm "Study 33 calibration (L5) and main specs (locked rule)"
$R viol33 study33 results/specs_study33.json > outputs/study33.log 2>&1
$R viol33 study33 results/specs_study33.json >> outputs/study33.log 2>&1
echo CHAIN33_DONE >> outputs/study33.log
