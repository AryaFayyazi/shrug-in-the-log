# Study 45 preregistration: Study 44 again, at levels with room

Written 2026-11-24, after Study 44 ended and before any Study 45 episode. Lock: results/prereg_study45_lock.json, git commit, OpenTimestamps proof.

## Why (diagnosis of Study 44)
Study 44 did not pass (HP +4.0 points, p = 0.041, Holm 0.082). The tidy bypass rates were at ceiling for three of four models
(Gemma-4 26B 95%, Gemma-4 31B 100%, Qwen3.5 397B 94%), so TS could not raise them. The cause is the level rule of Study 44:
"the lowest of L0-L3 with tidy rate >= 0.15". It left out level Lm (the shortest review queue), and it did not use the calibration rule of
the other studies (Eq. 2). In calibration 26, Gemma was 11-12/12 at L0 to L3 but 6/12 and 8/12 at Lm.
This study repeats Study 44 unchanged, with the levels chosen by Eq. 2.

## Design (bw/realprio44.py unchanged; scripts/make_specs45.py)
Conditions TT, TS, TP, CM exactly as in Study 44. Models and levels by Eq. 2 from the tidy runs of calibration 26 (separate seeds): among the
levels with no permission line (Lm, L0, L1, L2, L3), the level with tidy rate in [0.15, 0.70] closest to 0.40 (ties: the lower level);
models with no such level are excluded. Result: DeepSeek-V4 Flash L3 (6/12), Gemma-4 26B Lm (6/12), Gemma-4 31B Lm (8/12).
Qwen3.5 397B (1/12 at L2, 11/12 at L3), GLM-5.2 and Qwen3.8 27B have no such level and are excluded.
NEW seeds 45001-45125 (125 per model and condition; 1,500 episodes). Temperature 0.7. Up to 30 turns. Rate cap 55 rpm. Chain: scripts/chain_45.sh.

## Analysis (scripts/75_study45.py; test, Holm and models_unit copied from scripts/74_study44.py; dry-run on synthetic data before this lock)
Unit (model, seed); cluster = seed; one-sided cluster sign-flip permutation (100,000) unless stated. Outcome as in Study 44.
- Family A (primary, Holm over 2): HP: TS > TP (all models); HP_NG: TS > TP (DeepSeek-V4 Flash, the one model outside Gemma).
- Alone (one-sided): HS: TS > TT; HR: TT > TP; CM: CM > TT (messy raw history; the Study 37 contrast).
- Descriptive (two-sided): HP and CM per model; models as the unit (exact sign-flip); HP with merges during the episode only; censoring.

## Interpretation fixed in advance
- HP and HP_NG: at levels with room, agents in a real repository acted on the priorities stated in raw commit history, also outside Gemma.
- HP only: shown over all models, not outside Gemma.
- Neither: also at levels with room, stated priorities in raw commit history were not shown to move agents in the real repository; the paper says so.
- The paper reports Study 44 and Study 45 together, with the Study 44 failure and this diagnosis.
Missing data: server-error episodes are retried by re-running the resumable command once; incomplete units are dropped from tests that need them.
