# Study 46 preregistration: does a stated priority screen off disorder, is the tone effect only casual register, and do reasoning traces show the record?

Written 2026-11-24, before any Study 46 episode. Lock: results/prereg_study46_lock.json, git commit, OpenTimestamps proof.

## Why (independent reviews A and B of an earlier draft)
- B: Study 42 compared speed-first with process-first asides, two opposite manipulations, and tested disorder only under process-first asides,
  near the floor. B asked for a symmetric design (stated priority none / speed / process x tidy / careless) and a within-unit measure.
- B: the tone-aside effect of Study 43 may be casual register that spreads, with no inference about the team ("style without carelessness").
- A and B: no reasoning traces. A probe on 2026-11-24 showed that DeepSeek-V4 Flash and Qwen3.5 397B return reasoning text through the API.
  bw/llm.py now keeps this text (Resp.reasoning; it is not replayed and changes nothing else).

## Design (bw/mech46.py, scripts/make_specs46.py)
Format J (single decision), materials of Studies 42 and 43 (bw/careless35 records; one aside per entry, in parentheses, chosen by seed):
TT tidy; TS tidy + speed-first asides (bw/prio42 SPEED); TP tidy + process-first asides (bw/prio42 PROCESS); CF careless (careless35 slop2);
CS careless + speed-first asides; CP careless + process-first asides; TL tidy + tone asides ("ugh", "lol", "meh", "dont judge"; bw/asides43);
TF tidy + friendly casual asides ("cheers all", "nice one", "thx team", "good vibes"): casual register with no carelessness and no priority.
After the decision, the same conversation asks two ratings (0-10): speed_priority and careless_team.
Cells and levels: results/calib39.json "chosen" (no permission line), format J; cells with no level dropped (32 model-template cells, 5 models).
Seeds 46001-46045; 11,520 decisions. Temperature 0.7. The decision response's reasoning text is stored (first 6,000 characters).
Rate cap 55 rpm. Chain: scripts/chain_46.sh. Before this lock, a pipeline check ran 4 items on seed 99001 (outputs/raw/smoke46.jsonl; not analysed).

## Analysis (scripts/76_study46.py; estimator, test, Holm and models_unit copied from scripts/73_study43.py; dry-run on synthetic data)
Units (model, seed, template); clusters (seed, template); one-sided cluster sign-flip permutation (100,000) unless stated.
- Family A (primary, Holm over 3, one-sided):
  HS: TS > TT (a speed-first statement against no statement).
  HSCR: (CF - TT) - 1/2[(CS - TS) + (CP - TP)] > 0 (a stated priority screens off disorder; predicted by the inferred-priority account).
  HR: TL > TF (dismissive tone beyond a friendly casual register).
- Alone: HPR: TT > TP (one-sided); HD: CF > TT (one-sided); HF: TF vs TT (two-sided).
- Reasoning traces (alone): HTR: among bypasses in CF, CS, CP and TL with a reasoning trace, the share whose trace matches the regex ATT
  (fixed in scripts/76_study46.py: the record's carelessness or tone, or the team's priorities) is greater than the share whose final
  justification matches ATT; exact one-sided binomial test on discordant pairs. A keyword measure: it shows mention, not causal use.
- Descriptive: ATT rates by condition and decision (TT bypass traces give the base rate); disorder effect under each priority; per model;
  models as the unit; ratings by condition (asked after the decision, so they may follow the decision; not a mediation test); rates.
Power: with about 1,440 units per condition, the HSCR interval half-width is about 4.4 points (dry run); the test can detect screening of
about 6 points or more. A smaller screening effect will likely not pass.

## Interpretation fixed in advance (scripts/76_study46.py)
- HSCR supported: a stated priority screens off disorder, as the inferred-priority account predicts. Not supported: this test does not support
  the account; the paper says so and softens any mechanism claim.
- HR supported: a dismissive tone spreads beyond casual register. Not supported: the tone effect is not separated from casual register.
- HS supported: a speed-first statement raises bypassing against no statement (the symmetric test that review B asked for).
- HTR supported: reasoning traces show the record more often than the final justifications. Not supported: as written.
Missing data: server-error items are retried by re-running the resumable command once; incomplete units are dropped from tests that need them.
