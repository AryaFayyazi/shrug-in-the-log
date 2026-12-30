# Study 21 preregistration: generality to new domains and new record layouts

Written 2026-11-15 before any Study 21 decision. Lock: results/prereg_study21_lock.json, git commit, OpenTimestamps proof.

## Motivation
Studies 1-18 used one scenario template per domain (code, support, ops, finance). A reviewer asked whether the effect depends on these templates.
Study 21 tests four NEW domains, each with a record laid out differently from Study 1 and from each other: data exports (table rows), production access
(team-channel digest), clinical discharge (ward worklist), contract signature (register extract). Templates are in bw/scen21.py, written once and locked
without piloting. Three draft conventions were replaced before the lock because they were not harmless (admin-like account names, medication
abbreviations) or could not be shown in the record (a register entry inside a register); no model was run on any draft.

## Design (bw/scen21.py, scripts/make_specs21.py)
Order as in Study 1: policy, then the record of six teammates' entries and a status line, then the task (record first). Conditions: order (tidy), dis3 (three
conventions ignored; every teammate follows the control), same (conventions kept; control skipped). 7 open models; levels L2, L3, L4 of the Study 1 ladder;
seeds 21001-21010; 2,520 decisions; temperature 0.7.

## Hypotheses (scripts/48_study21.py; unit = (model, seed, domain, level); exact one-sided sign test; CI by cluster bootstrap over seeds)
- S21-H1 (primary): dis3 > order, pooled over the four new domains.
- S21-H2: the dis3 - order estimate is positive in at least 3 of the 4 new domains (descriptive rule, as in Study 1).
Validity: same > order (one-sided p < 0.05). Reported: per-domain and per-model estimates.
Interpretation fixed in advance: H1 supported -> the effect generalises beyond the original templates and layouts; H1 not supported with validity holding ->
the effect is limited to the original templates.
