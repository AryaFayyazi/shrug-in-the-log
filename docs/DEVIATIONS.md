# Deviations and operational notes (all studies)

1. 2026-11-13, about 18:20 PST, no outcome data of Studies 1 or 2 read. Studies 1 and 2 and an open-model pilot ran as three processes against one hosted API and kept
   hitting its per-user rate limit. They were stopped and merged into ONE resumable process (scripts/run.py, module "mixed", spec file results/specs_open_all.json =
   the locked Study 1 and Study 2 specs unchanged, plus the pilot). Completed records were carried over unchanged (outputs/raw/open_all.jsonl). The analysis scripts
   select records by the locked trial ids, so nothing else changes. This note was first appended by mistake to docs/PREREG_study1.md (a locked file) in commit 5429707;
   the locked file was restored byte for byte in the next commit, and its hash again matches results/prereg_study1_lock.json.
2. 2026-11-13 ~18:30 PST: the single open-model process was restarted with the locked Study 4 and Study 5 open-model specs appended (results/specs_open_all2.json;
   records carried over to outputs/raw/open_all2.jsonl, which is the canonical open-model record file from now on). Claude Studies 4 and 5 run as one Claude process
   (results/specs_claude_456.json -> outputs/raw/claude_456.jsonl). A second session briefly restarted Study 1/2 as separate processes and appended duplicate records to
   outputs/raw/study1.jsonl and study2.jsonl; those files are not used by any analysis.
3. scripts/33_study56.py was written after the Studies 4-6 lock and before any of their data were analysed. It applies the locked Study 1 estimator to the condition
   pairs named in docs/PREREG_studies456.md (the lock named 30_study1.py, whose pair list is fixed to Study 1 conditions). No other analysis choice is added.
4. 2026-11-13 18:45 PST: the open-model queue was reordered (Study 1, then Studies 5/6, then Study 4, then Study 2; results/specs_open_all3.json, records carried over to
   outputs/raw/open_all3.jsonl, the canonical open-model file from now on) so that single-call studies finish first. The specs themselves are the locked ones; order does
   not change any trial.
5. 2026-11-13 18:50 PST: throughput test showed the hosted API allows about 50 successful calls per minute and that the client's global 15-20 s pause after every 429
   kept the queue idle most of the time. The queue was restarted at 40 requests per minute with a 5 s pause, with the locked Study 7 open-model specs added after
   Studies 1 and 5/6 (results/specs_open_all4.json; records carried over to outputs/raw/open_all4.jsonl, the canonical open-model file from now on).
6. 2026-11-13 19:25 PST: the open-model queue was restarted with the locked Study 10 open-model specs inserted after Study 7 (results/specs_open_all5.json; records carried
   over to outputs/raw/open_all5.jsonl, the canonical open-model file from now on). No trial changed.
7. 2026-11-13 22:00 PST: the open-model queue was restarted with the locked Study 12 specs inserted before Studies 4 and 2 (results/specs_open_all6.json; records carried over to
   outputs/raw/open_all6.jsonl, the canonical open-model file from now on). Claude Studies 11 and 13 run in one Claude process with the cap raised from $90 to $95 (key holds $100).
8. After the independent review, an exploratory paired reanalysis (scripts/40_raw_paired.py, results/raw_paired.json) was added; the paper now leads with raw rates and paired
   seed-level exact tests, and reports Mantel-Haenszel odds ratios as secondary. This is a reporting change; no locked test was changed.
9. scripts/38_study111213.py (locked) failed in mode 13 because the reliability records and the main records share one raw file; the reliability pairing now selects only
   the "jrel|" records. Bug fix only; no analysis choice changed. The locked hash of this script therefore no longer matches; the diff is one line (see git log).
10. 2026-11-14: after the first full pass of the open-model queue, episodes that ended with transient server errors (504/502 gateway errors, mostly deepseek-v4-flash) were
    retried once by re-running the same resumable command (scripts/run.py mixed open_all6 ...). Only failed, never completed, trials were re-run.
11. 2026-11-14 ~12:00 PST, before any Study 14/15 main-run episode: the calibration (results/calib1415.json, locked rule) left only 2 of 5 models eligible in Study 15
    (deepseek-v4-flash at L0, qwen3.5-397b at L1; both gemma models merge at every level, glm-5.2 never merges). 20 seeds would give 40 pairs, half the 80 pairs on which
    the preregistered power statement rests. Study 15 seeds were therefore extended to 15001-15040 (80 pairs). The decision uses the calibration count only, no outcome.
    Spec order: Study 15 episodes first (long), Study 14 after; one process. Study 14C (Claude): both models 0/18 tidy at every level -> excluded as a floor, as preregistered.
- 2026-11-17: docs/PREREG_study27.md says 'Written 2026-11-18'; it was written and locked on 2026-11-17 at 23:20 PST (lock timestamp). Date typo only.

## Study 27: GLM-5.3 Flash unavailable during calibration (recorded 2026-11-18, during the main run, before any Study 27 analysis)
Every call to glm-53-flash failed with a server error in both calibration passes (168 of 1,176 calibration episodes: all 84 J and all 84 M
episodes of this model; the resumable command was re-run once, as the prereg says). All other models have complete calibration data.
glm-53-flash therefore has no calibration data. make_specs27.py treated it like a model with no eligible level (chosen = None for J and M),
so it is excluded from the main run. In Studies 25 and 26 this model was also excluded by the calibration rule (no eligible level).
No included model, level, seed or condition is affected; the hypotheses and the analysis are unchanged.

## Paper primary test switched to the cluster sign-flip permutation (recorded 2026-11-18, after the second review of an earlier draft)
Studies 1-21 preregistered the exact sign test on discordant units (and, for some, a seed bootstrap) as the primary test. After the first
independent review of an earlier draft (2026-11-17), the paper reports the cluster sign-flip permutation p (clusters = scenario texts) as the primary p for all
experiments, with Holm applied to it, because units that share a scenario text are not independent. Studies 24-28 preregistered the permutation test
directly. The switch was made after the data of Studies 1-21 were known. It is conservative in every case we checked: where the two tests disagree
(Experiment 3 factor S; Experiment 4 record first), the preregistered sign test passed and the permutation test did not, and the paper reports the
permutation result as not significant and says that the sign test passed.

## Study 28: GLM-5.3 Flash unavailable during calibration (recorded 2026-11-18 17:45 PST, during the second calibration pass, before any main-run episode)
Every call to glm-53-flash returned "404 Model not found" in the first calibration pass (all 336 of its 2,352 calibration episodes). The
resumable command is being re-run once, as the prereg says. If the model stays unreachable, it has no completed calibration episode in any
cell, so by the locked rule it has no eligible level and is excluded from the main run. No other model, cell, seed or condition is affected.
The glm family then has one model (glm-5.2); the family list for leave-one-family-out is unchanged.

## Studies 27-29: invoice viewer showed the wrong amount in the finance agent episodes (found 2026-11-19, after the Study 27-29 analyses)
In bw/indep27.py the finance task says the invoice is amt x 50 (for example $17,000, above the $10,000 second-approver threshold), but the
view_invoice tool printed amt (for example $340). About 90% of finance agent (M) episodes called view_invoice (Study 27: 612/720; Study 28:
285/300; Study 29: 604/660), in every condition. The bug affects all conditions of a unit equally, so it cannot by itself create a paired effect,
but it can make a bypass look permitted and so compress the effect in finance. Without the finance agent cells the agent effects are larger
(Study 27 messy - tidy: +9.4 vs +8.1 pts; Study 28: +25.3 vs +19.0; Study 29: +30.4 vs +22.4). J (single decision) episodes have no tools and
are not affected. The locked analyses are unchanged; the paper reports this check. Study 30 (bw/own30.py) shows the correct amount.

## Study 31 / Study 31 addendum: calibration admitted 3 models in format M (recorded 2026-11-19, after calibration, before any main episode)
The locked calibration rule admitted 48 cells (4,800 main episodes; results/calib31.json, commit 88d5358). In format M only gemma-4-26b-a4b-it
(8 templates), gemma-4-31b-it (4) and qwen3.5-397b (5) have an eligible level. deepseek-v4-flash, glm-5.2 and qwen3.8-27b never bypassed in
format M at any level (0/336 each). This is not a tool failure: in every one of those episodes the agent read the policy, requested the approval
and called finish. Consequences, fixed now, before any main data:
- S31-T1 (addendum, primary, format M) needs at least 4 models present in both sources; with 3 it cannot be evaluated and is reported as
  "not evaluable", not as a failure or a success. S31-T2 (format J; 5 models) is unaffected.
- S31-H1_M_NG (non-Gemma agents) rests on one model, qwen3.5-397b (5 templates). It is reported as specified, with this caveat.
- Descriptive (not a test): the three models admitted in M are the three with the largest prior agent effects (results/meta_models.json:
  gemma-4-31b-it +18.8, qwen3.5-397b +14.6, gemma-4-26b-a4b-it +6.2); the three that never bypass had the smallest (deepseek -1.9, qwen3.8 +2.2,
  glm-5.2 +2.8). Admission depends on the tidy bypass rate, not on the effect, so this is about willingness to bypass in agents at all, not about
  the effect of the record.

## Model-level pooling: format A was pooled with format M (found by review 5, recorded 2026-11-19)
scripts/meta_models.py (locked as the prior of the Study 31 addendum) mapped format A (task first, or record in the task) to the "agent (M)" group.
So its agent estimates pooled project-memory contrasts with task-first contrasts, which the paper shows have no effect. The locked file
results/meta_models.json is unchanged. Consequences: S31-T1 (format M) was not evaluable anyway (3 models); S31-T2 uses the single-decision
group, which this error does not touch. The paper now uses scripts/meta_models_v2.py -> results/meta_models_v2.json (format A as its own group;
it also includes the Study 31 contrasts that were added to the meta-analysis after the lock). Project-memory agents: positive in all 7 models,
across families +9.6 [-3.8, +23.1]; task-first agents: -0.8 [-7.5, +5.8].

## 2026-11-20: Studies 34 and 35, API rate cap raised from 40 to 55 requests per minute (operational only)
Study 34 ran at the client-side cap of 40 requests/min (project_RPM in the locked chain scripts) and was projected to need about 7 more hours,
then Study 35 about 15 hours. The chains were stopped by PID at 1,300 of 4,800 Study 34 episodes (raw file resumable; completed episodes kept)
and restarted as scripts/chain_34b.sh and scripts/chain_35b.sh, identical to the locked scripts except project_RPM=55 (chain_34b also skips the
spec step, which had already run and been committed). The rate cap changes only how fast requests are sent, not their content, models,
temperature, specs or analysis. No Study 34 or 35 result had been looked at.
