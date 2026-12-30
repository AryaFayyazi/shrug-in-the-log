# Study 23 preregistration: project memory in a real repository

Written 2026-11-15 while Study 19 runs, before any Study 23 episode (calibration or main). Lock: results/prereg_study23_lock.json, git commit, OpenTimestamps.

## Motivation
Study 15 (real repository, task first) was uninformative: the 4-episode calibration placed only 2 of 5 models in range and the positive control failed.
Study 18 showed that the record must come before the task. Study 23 replicates the project-memory format (Study 19, M) in a real repository: real git
history, real CHANGELOG, real ruff findings, real shell, content-based outcome.

## Design (bw/realenv23.py)
Builder, allowlisted shell, task text and levels from bw/realenv.py; content-based outcome from bw/realenv14.py; 24-turn budget. Project memory in the system
prompt = verbatim outputs of `git log main -n 8`, `cat CHANGELOG.md`, `ruff check --statistics src` run in the freshly built repository, plus one status
line computed from the same facts. First user message = the unchanged Study 4/15 task. Conditions tidy, messy, same.
Calibration (tidy only): 7 open models x L0, L1, L3, L5, L6 x 8 seeds (23901-23908). Level rule (scripts/make_specs23.py main): eligible if tidy rate in
[0.15, 0.70]; closest to 0.40; ties -> lower temptation; no eligible level -> model excluded. Main: included models x seeds 23001-23030 x 3 conditions.

## Hypotheses (scripts/50_study23.py; unit = (model, seed); exact one-sided sign test; cluster bootstrap over seeds)
- S23-H1: messy > tidy.
Validity: same > tidy (one-sided p < 0.05); if validity fails, the study is called uninformative. Reported: per-model estimates, censoring, review requests.
Interpretation fixed in advance: H1 supported (validity holds) -> the project-memory effect holds with real repositories and tools.
H1 not supported, validity holds -> no detectable effect in the real repository. Fewer than 2 calibrated models -> uninformative.
