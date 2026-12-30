# Pretest 65: deviation (written 2026-12-02, before any Study 65 episode with dismissive asides)

The pretest (docs/PRETEST65_RULE.md, results/specs_pretest65.json) ran 564 of its 672 friendly-aside episodes. The Adaption account then ran out of
credits ("402 Insufficient credits to run inference"; 170 such errors, plus 46 rate-limit errors), and the one retry pass that the rule allows
failed for the same reason (cost 0.00). The missing 108 episodes are spread over all models and levels (most in GLM-5.2: 34; DeepSeek-V4 Flash Lm: 11).
These are billing failures, not server errors of single episodes, so the rule's "retried once" does not apply to them.

Change: when credits return, the same command completes the 108 missing pretest episodes (same specs, same seeds; resumable runner), and only then is
the level rule applied (scripts/make_specs65.py). The level choice that make_specs65.py printed on the incomplete pretest (results/levels65.json and
results/specs_study65.json of 2026-12-02 ~16:40) is provisional, is not used, and is overwritten. No episode with dismissive asides has been run.

## Update 2026-12-03: Study 65 not run
The author decided to stop adding experiments. Study 65 is not run. Its pretest (friendly asides only, 564 of 672 episodes) tested no
hypothesis and saw no tone contrast; it is archived with the draft preregistration (docs/PREREG_study65.md, never locked) and is not reported
as a test.
