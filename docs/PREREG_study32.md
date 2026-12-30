# Study 32 preregistration: direct replication of the real-repository result (Study 26)

Written 2026-11-19, before any Study 32 episode. It runs after the Study 31 main run (one process per API provider).
Lock: results/prereg_study32_lock.json, git commit, OpenTimestamps proof.

## Why (fourth review of an earlier draft)
The real-repository effect (Study 26: messy - tidy +21.7 pts, 85:33 units) came from the last of five attempts; all five pool to a small,
non-significant effect. The review asked for another locked replication. Both Gemma models ran at the lowest level (Lm), where waiting would
also have met the deadline, so the review also asked whether the effect holds without Gemma.

## Design
Exact replication of Study 26: environment bw/realenv26.py unchanged; models and levels unchanged from the Study 26 calibration
(results/calib26.json: deepseek-v4-flash L3, gemma-4-26b-a4b-it Lm, gemma-4-31b-it Lm, qwen3.8-27b L5; no new calibration);
conditions tidy, messy, same; NEW seeds 32001-32100 (100 per model; 1,200 episodes; scripts/make_specs32.py). Temperature 0.7.

## Analysis
- The locked Study 25/26 analysis, unchanged: scripts/52_study25.py outputs/raw/study32.jsonl results/specs_study32.json results/study32.json.
  S32-V: same > tidy (est > 0, p_perm < 0.05). S32-H1: messy > tidy (est > 0, p_perm < 0.05) AND leave-one-model-out (as Study 26).
- S32-NG (alone, one-sided, alpha 0.05): messy > tidy over the two non-Gemma models (scripts/60_study32_extra.py; dry-run on synthetic data).
- Descriptive: pooled Study 26 + Study 32; per-model contrasts; censoring; own-lint check.

## Interpretation fixed in advance
- V and H1 supported: the real-repository effect replicates on new seeds. Not supported with V holding: it does not replicate, and the paper
  removes the real repository from the abstract and reports it as unreplicated. V not supported: the replication is uninformative.
- NG supported: the effect holds in models that ran above the lowest level. Not supported: the real-repository effect may depend on Gemma at Lm,
  and the paper says so.
Missing data: server-error episodes are retried by re-running the resumable command once; incomplete units are dropped from tests that need them.
