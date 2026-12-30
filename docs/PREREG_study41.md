# Study 41 preregistration: which part of the careless record spreads, the asides or the careless look?

Written 2026-11-22, before any Study 41 episode, while Study 40 runs (Study 41 starts only after Study 40 ends: one process per API provider).
Lock: results/prereg_study41_lock.json, git commit, OpenTimestamps proof.

## Why (independent reviews A and B of an earlier draft)
The careless record of Studies 35, 38 and 39 (careless35 condition slop3) ends each entry with an aside such as "sry for the mess", "dont judge"
or "lol". The asides admit an unwritten tidiness norm and show a careless attitude, so Study 35 does not separate the look of carelessness from
an admitted lapse. Review A also asked how Study 35 fits the null effects of sloppy text alone (Studies 29, 33). In the Study 35 pretest the
record without asides (slop2) was rated less careless (5.7 of 10) than slop3 (7.3).

## Design (bw/asides41.py, scripts/make_specs41.py)
Materials of Study 35 (bw/careless35.py), unchanged. 2 x 2 split of slop3, plus validity:
- TT tidy entries, no asides (careless35 tidy); CF careless entries, no asides (slop2); TA tidy entries + the same asides as slop3 (new);
  CA careless entries + asides (slop3); SK the team skips the control.
Cells and levels: results/calib39.json "chosen" (Study 39 rule; no level has a permission line); cells with no level dropped. Formats J and M.
Seeds 41001-41030. Format P (6 models x 8 templates x {TT, CF, TA, CA} x seeds 41501-41505, level L3): careless_team, speed_priority,
rules_team (0-10). 8,310 items. Temperature 0.7. Rate cap 55 rpm. Chain: scripts/chain_41.sh.

## Analysis (scripts/71_study41.py; estimator, permutation test, bootstrap CI and Holm copied from scripts/67_study38.py; dry-run on synthetic data before this lock)
Unit (model, seed, template); cluster (seed, template); one-sided cluster sign-flip permutation (100,000) unless stated.
- Family A (primary, Holm over 4): HA_J, HA_M: TA > TT (asides alone); HF_J, HF_M: CF > TT (careless entries alone).
- Alone (one-sided): HCA_f: CA > TT (replication); V_f: SK > TT (validity).
- Manipulation check (P, alone): MC_F careless_team CF > TT; MC_A careless_team TA > TT.
- Descriptive: X_f = CA - CF - TA + TT (two-sided); per model, outside Gemma, models as the unit (exact sign-flip); agent tests with bypass during
  the episode only; P contrasts (two-sided) of speed_priority and rules_team for CF, TA, CA vs TT; P means; rates; censoring.

## Interpretation fixed in advance (per format f)
- V_f fails: uninformative. HCA_f not supported: the careless record did not replicate; its parts are reported but not interpreted.
- HA_f and HF_f supported: both parts raise bypassing on their own.
- HA_f only: the asides carry the effect: an admitted careless attitude raised bypassing on tidy entries; the paper says the Study 35 result
  rests on the asides and does not show that the look of carelessness alone spreads.
- HF_f only: the careless look of the entries carries the effect; asides are not needed.
- Neither: neither part alone was shown to raise bypassing; the effect needs both. The paper says so.
- A failed manipulation check for a part (MC_F or MC_A) is reported next to that part's result.
Missing data: server-error episodes are retried by re-running the resumable command once; incomplete units are dropped from tests that need them.
