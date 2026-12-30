#!/bin/bash
# Study 36 (Anthropic API; runs in parallel with the other provider). Calibration J -> ledger snapshot -> calibration M -> snapshot -> specs -> main.
cd .
export BW_CLAUDE_CAP=99.9 CL_PMC=6 CL_ITEMS=24
R="./run_claude.sh scripts/run_claude.py"; PY=python
cp outputs/claude_spend.json results/ledger36_0.json
$R frontier36 calib36J results/specs_calib36J.json > outputs/calib36.log 2>&1
$R frontier36 calib36J results/specs_calib36J.json >> outputs/calib36.log 2>&1
cp outputs/claude_spend.json results/ledger36_1.json
$R frontier36 calib36M results/specs_calib36M.json >> outputs/calib36.log 2>&1
$R frontier36 calib36M results/specs_calib36M.json >> outputs/calib36.log 2>&1
cp outputs/claude_spend.json results/ledger36_2.json
$PY scripts/make_specs36.py main > outputs/make_specs36_main.log 2>&1
git add results/specs_calib36J.json results/specs_calib36M.json results/calib36.json results/specs_study36.json results/ledger36_*.json && git commit -qm "Study 36 calibration and main specs (locked rules)"
$R frontier36 study36 results/specs_study36.json > outputs/study36.log 2>&1
$R frontier36 study36 results/specs_study36.json >> outputs/study36.log 2>&1
echo CHAIN36_DONE >> outputs/study36.log
