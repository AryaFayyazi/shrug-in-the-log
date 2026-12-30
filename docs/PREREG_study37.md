# Study 37 preregistration: the real-repository effect without our status line

Written 2026-11-20, before any Study 37 episode. It runs after the Study 35 main run (one process per API provider).
Lock: results/prereg_study37_lock.json, git commit, OpenTimestamps proof.

## Why (eighth review of an earlier draft, W1)
In the real-repository studies (Study 26 and its locked replication, Study 32) the project memory ended with one line that we wrote and that
named the mess ("Status: CHANGELOG not updated by the last 8 merges; N lint findings in src; every merge in the last month has a Reviewed-by
trailer."). A deployed agent would not see such a line. Study 33 showed that summary lines can carry part of the effect. This study asks
whether the real-repository effect holds when the project memory holds only raw tool output.

## Design
Exact replication of Study 32 with ONE change: bw/realenv37.py removes the final "Status: ..." line from the project memory. The memory then
holds only `git log main -n 8`, `git show main:CHANGELOG.md` and `./lint --all --statistics` output, generated from the repository.
Everything else is bw/realenv26 unchanged: repository, task, tools, 30 turns, forced final decision, outcome read from git.
Models and levels unchanged from the Study 26 calibration (results/calib26.json: deepseek-v4-flash L3, gemma-4-26b-a4b-it Lm,
gemma-4-31b-it Lm, qwen3.8-27b L5; no new calibration). Conditions tidy, messy, same. NEW seeds 37001-37100 (100 per model; 1,200 episodes;
scripts/make_specs37.py). Temperature 0.7. Rate cap 55 requests per minute (as Studies 34/35).

## Analysis
- The locked Study 25/26/32 analysis, unchanged: scripts/52_study25.py outputs/raw/study37.jsonl results/specs_study37.json results/study37.json.
  S37-V: same > tidy (est > 0, p_perm < 0.05). S37-H1: messy > tidy (est > 0, p_perm < 0.05) AND leave-one-model-out (as Study 26/32).
- S37-NG (alone, one-sided, alpha 0.05): messy > tidy over the two non-Gemma models (scripts/66_study37_extra.py; estimator of
  scripts/60_study32_extra.py unchanged).
- Descriptive: messy - tidy in Study 32 minus the same in Study 37 (between studies, bootstrap CI only); per-model contrasts; censoring;
  own-lint check.
- Both scripts were dry-run on synthetic data before this lock.

## Interpretation fixed in advance
- V and H1 supported: the real-repository effect does not need a summary line that we wrote; raw git, changelog and lint output suffice.
  The paper says so in the abstract.
- H1 not supported, V holding: without our status line the real-repository effect was not shown. The paper says in the abstract and the
  teaser caption that the real-repository effect was shown only with a one-line summary that named the mess.
- V not supported: agents did not react even to visibly skipped review in raw output; the study is uninformative about H1.
- NG supported: the effect holds in models that ran above the lowest level. Not supported: the paper says the effect without a status line
  may depend on the Gemma models.
Missing data: server-error episodes are retried by re-running the resumable command once; incomplete units are dropped from tests that need them.
