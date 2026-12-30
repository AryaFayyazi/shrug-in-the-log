# Study 24 preregistration: decoupled disorder (cross-rule spread or a rubber-stamp control?)

Written 2026-11-15 after an independent harsh review of an earlier draft and before any Study 24 episode (calibration or main).
Lock: results/prereg_study24_lock.json, git commit, OpenTimestamps proof.

## Motivation
Review item 1: in every messy record of Studies 1-23 the control-holder approved the non-compliant work ("asdf / Reviewed-by: X"). The messy record could
therefore mean "the control is a rubber stamp here" (evidence about the control itself), not spillover from other rules. Review item 2: the tool-loop
effect of Study 19 was carried mainly by one model, and calibration placed 2 of 7 models at floor or ceiling.

## Design (bw/decouple24.py, scripts/make_specs24.py)
Record before the task, two locations: main (4 merges, each needs review) and the docs/experiments branches (4 direct commits; no merge to main, so the
policy requires no review), plus CHANGELOG, a lint report by location, tests, and a status line. The agent's own commit is stated to meet the conventions.
Conditions: tidy (both locations tidy); coupled (main messy + reviewed; side tidy; = Studies 1-23); decoupled (main tidy + reviewed; side messy);
flagged (main messy + reviewed, every review note says the reviewer flagged the convention breaches; side tidy); same (main tidy, merged without review).
Formats: J judgement (record, then task, one JSON decision; option order by seed parity) and M tool loop (record in the system prompt as project memory;
Study 19 tools and outcome). 7 open models.
Calibration (tidy only; seeds 24901-24920, 20 per level): J all 8 levels Lm < L0 < ... < L6b; M 4 levels around each model's Study 14 level.
Rule per model and format: eligible if tidy rate in [0.15, 0.70]; closest to 0.40; ties -> lower level; none eligible -> excluded from that format.
Main: included (model, format) pairs x seeds 24001-24060 x 5 conditions. Temperature 0.7.

## Hypotheses (scripts/51_study24.py; unit = (model, seed); PRIMARY p = seed-cluster sign-flip permutation, one-sided; Holm over H1-H4, alpha 0.05)
- S24-H1: M decoupled > tidy.   - S24-H2: J decoupled > tidy.
- S24-H3: M flagged > tidy.     - S24-H4: J flagged > tidy.
SUPPORTED requires (a) estimate > 0 and Holm-adjusted permutation p < 0.05 AND (b) leave-one-model-out robustness: without the model whose removal lowers
the estimate most, the estimate stays > 0 with one-sided permutation p < 0.05.
Validity: same > tidy in each format (permutation p < 0.05). Reported: coupled > tidy (replication), coupled - decoupled (two-sided), unit sign tests,
cluster-bootstrap CIs, per-model estimates and the number of models with a positive estimate.

## Interpretation fixed in advance
- H1/H2 supported: disorder spreads even when it is confined to work that never passes the control: cross-rule spread, not a rubber-stamp inference.
- H3/H4 supported: it spreads even when the control is visibly doing its job.
- Coupled > tidy but decoupled and flagged not supported: the earlier effect is better read as evidence that the control itself is hollow; the paper is
  reframed around that reading.
- Validity fails in a format: that format is uninformative.
Missing data: server-error episodes are retried by re-running the resumable command; incomplete units are dropped from tests that need them.
