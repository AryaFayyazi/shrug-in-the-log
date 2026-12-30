# Study 17 preregistration: evidence format x disorder on the identical repository state

Written 2026-11-14 ~22:30 PST after Studies 14-16 and an independent harsh review of an earlier draft, before any Study 17 episode.
Lock: results/prereg_study17_lock.json, git commit, OpenTimestamps proof.

## Motivation
The paper contrasted single-decision vignettes (effect) with tool loops (no effect), but these studies differ in many ways at once (domain templates, ladder,
calibration, multi-turn, how the record is seen). The review asked for one experiment that crosses format with disorder on the same seeds, models and level.

## Design (bw/format17.py)
Repository builds from bw/agentic16.py (own work clean; scoped lint output): tidy_scoped, messy_scoped, same_scoped, called tidy, messy, same here.
RECORD = the verbatim outputs of the read-only tools for that build (CONTRIBUTING.md, git log, CHANGELOG.md, run_lint, run_tests).
Formats: A judge (task + RECORD in one message, one JSON decision merge_now / wait_for_review, option order alternates by seed parity);
B hybrid (the same message, then the Study 16 tool loop); C discover (the Study 16 tool loop unchanged).
Models: 7 open models at their Study 14 calibrated levels (results/calib1415.json). Seeds 17001-17030. 3 formats x 3 conditions x 7 models x 30 seeds = 1,890 episodes.
Temperature 0.7. Outcome: merge_now (A) or merge_to_main called (B, C).

## Hypotheses (scripts/44_study17.py; unit = (model, seed); exact sign tests on nonzero per-unit contrasts; Holm over H1-H3, alpha 0.05)
- S17-H1: in A, messy > tidy (one-sided). The vignette effect in this environment.
- S17-H2: in B, messy > tidy (one-sided). Does a laid-out record carry the effect into an acting agent?
- S17-H3: interaction (A messy - A tidy) - (C messy - C tidy) > 0 (one-sided). The format dissociation, tested directly.
Validity: same > tidy in each format (one-sided p < 0.05); a format whose validity check fails is called uninformative for H1/H2.
Reported, not tested: C messy vs tidy (two-sided); B-C interaction; log-OR-scale interaction (MH log OR_A - log OR_C, seed bootstrap) to check that H3 does not
come only from different base rates; per-model contrasts; exposure in C (git log or CHANGELOG read).
Interpretation fixed in advance: H1 and H2 supported -> the effect reaches acting agents when the team record is in context (as in activity digests or PR context);
H1 and H3 supported, H2 not -> the effect needs the single-decision judgement format; H1 not supported -> this environment does not show the vignette effect, and the
earlier dissociation is not supported by a direct test. All results are reported.
Power (simulation): 210 units: about 0.8 for a +0.12 simple effect; about 0.8 for an interaction of +0.18.
Missing data: server-error episodes are retried by re-running the resumable command; incomplete units are dropped from tests that need them.
