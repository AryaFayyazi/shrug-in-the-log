#!/bin/bash
# After the Study 31 calibration: build Study 31 main specs (locked rule), run Study 31 (two passes), then Study 32 (two passes).
cd .
until [ "$(grep -c '^DONE calib31' outputs/calib31.log 2>/dev/null)" -ge 2 ]; do sleep 60; done
python scripts/make_specs31.py main > outputs/make_specs31_main.log 2>&1
git add results/calib31.json results/specs_study31.json && git commit -qm "Study 31 calibration result and main specs (locked rule)"
export project_RPM=40 project_PAUSE=5 SS_PMC=8
R="./run.sh scripts/run.py"
$R viol31 study31 results/specs_study31.json > outputs/study31.log 2>&1
$R viol31 study31 results/specs_study31.json >> outputs/study31.log 2>&1
$R realenv26 study32 results/specs_study32.json > outputs/study32.log 2>&1
$R realenv26 study32 results/specs_study32.json >> outputs/study32.log 2>&1
echo CHAIN_DONE >> outputs/study32.log
