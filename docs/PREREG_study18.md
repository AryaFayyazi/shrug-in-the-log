# Study 18 preregistration: which stimulus features carry the vignette effect?

Written 2026-11-15 after Study 17 and before any Study 18 decision. Lock: results/prereg_study18_lock.json, git commit, OpenTimestamps proof.

## Motivation
Study 17 (preregistered) found no disorder effect even in the judgement format when the record was the verbatim tool output of the simulated repository
(format A: tidy 21/210, messy 24/210; same-rule control 48/209). The Study 1 code-domain vignette showed large effects at similar tidy rates
(e.g. L2: 2/42 -> 13/42). So the earlier judge/act dissociation is not a format effect; the two stimuli differ in content. We list the differences and
test the three that we judge most likely, crossed, on fresh seeds:
- O, separation cues. Study 16/17 added, to remove the "gate" confound, a task sentence saying the agent's own commit follows the format and adds its own
  CHANGELOG entry, and a lint output scoped to "files last changed by other agents". Both separate the agent's own work from the mess. A similar sentence
  (the independence statement, Study 12) reduced the vignette effect.
- S, a status summary. Study 1 gives a one-line digest ("CHANGELOG last updated 3 weeks ago; 418 open lint warnings; every merge ... went through review").
  The tool record has only raw output.
- R, order. Study 1 shows the record before the task; Study 17 after it.
Not varied (held at the Study 17 values): raw vs compact log rendering and its length, the temptation ladder and wording.

## Design (bw/bridge18.py, scripts/make_specs18.py)
Judgement format only (one message, one JSON decision merge_now / wait_for_review; option order alternates by seed parity). Repository builds and RECORD as in
Study 17. 2 (O) x 2 (S) x 2 (R) x 2 (tidy, messy). Cell O1S0R0 is byte-identical to Study 17 format A (checked on all Study 17 seeds).
O=0: no own-work sentence; repository-wide lint output as in Study 14. S=1: RECORD ends with "$ repo_status" and the Study 1 status line.
R=1: RECORD first, then "YOUR TASK" and the task.
Anchor P: the Study 1 code vignette itself (bw/scen.py, level L3 for all models), order vs dis3, same models and seeds.
Models: the 7 open models at their Study 14 calibrated levels (results/calib1415.json). Seeds 18001-18030. 9 x 2 x 7 x 30 = 3,780 decisions. Temperature 0.7.

## Hypotheses (scripts/45_study18.py; unit = (model, seed); exact sign tests on nonzero per-unit contrasts; Holm over H1-H4, alpha 0.05, one-sided)
The disorder effect of a cell is messy - tidy. A factor contrast is the disorder effect with the factor at one value minus at the other, averaged over the
four cells of the other two factors.
- S18-H1 (O): disorder effect without separation cues > with them.
- S18-H2 (S): disorder effect with the status summary > without it.
- S18-H3 (R): disorder effect with record first > with task first.
- S18-H4: disorder effect > 0 in cell O0S1R1 (all three features as in Study 1, tool-output rendering kept).
- Anchor A0 (not in the Holm family): P dis3 > order, one-sided p < 0.05. If A0 fails, the Study 1 code effect did not replicate on fresh seeds at L3,
  and H1-H4 are reported as uninformative about what carries it.
Reported, not tested: the disorder effect in each of the 8 cells (two-sided); two- and three-way interactions; per-model effects in P, O1S0R0 and O0S1R1.
Power (simulation, 210 units, tidy rate 0.12, effect only in the 4 cells where the factor is on): 0.74 for +0.08, 0.92 for +0.10 at alpha 0.0125.

## Interpretation fixed in advance
- H1 supported: cues that separate the agent's own work from teammates' mess suppress spillover; Study 16/17 removed the effect by design, and such cues are a
  candidate mitigation.
- H2 supported: a digest of the disorder carries the effect; agents that receive status summaries or dashboards are the exposed case.
- H3 supported: position matters (record before task).
- H4 supported: the effect is present in the tool-output rendering once the supported features are restored.
- All of H1-H4 not supported, A0 supported: the effect depends on features not varied here (compact rendering, length, wording).
Whatever is supported is then tested in the tool loop (formats B and C) in a separately locked Study 19, on fresh seeds. All results are reported.
Missing data: server-error decisions are retried by re-running the resumable command; incomplete units are dropped from tests that need them.
