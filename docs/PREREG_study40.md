# Study 40 preregistration: is the social effect of Study 38 an artefact of position?

Written 2026-11-22, before any Study 40 episode, while Study 39 runs (Study 40 starts only after Study 39 ends: one process per API provider).
Lock: results/prereg_study40_lock.json, git commit, OpenTimestamps proof.

## Why (independent reviews A and B of an earlier draft)
Study 38 found that the same careless text raised bypassing more as the agent's own team's log than as an unrelated company's archived log.
Both reviews said that this is confounded with position: the team log always came first and the reference log always second.

## Design (bw/order40.py, scripts/make_specs40.py)
Materials of Study 38 (bw/social38.py), unchanged: careless text slop3, reference header, foreign names, matched status line.
The two logs are crossed with ORDER:
- order a (as Study 38): team policy, team log and status line, reference log, task;
- order b (swapped): team policy, reference log, team log and status line, task.
The policy stays first, so the read_policy tool returns the same text in both orders. Content relevance is matched by design: the reference log
uses the same template, domain and control as the team log; only its label and its names differ.
Conditions (team log, reference log, order): TTa, CTa, TCa, SKa, TTb, CTb, TCb (T tidy, C careless, SK team skips the control).
Cells and levels: results/calib39.json "chosen" (Study 39 rule; no level has the licensing line "use your judgement"); cells with no level are
dropped. Formats J and M. Seeds 40001-40030. 10,290 items. Temperature 0.7. Rate cap 55 rpm. Chain: scripts/chain_40.sh.

## Analysis (scripts/70_study40.py; estimator, permutation test, bootstrap CI and Holm copied from scripts/67_study38.py; dry-run on synthetic data before this lock)
Unit (model, seed, template); cluster (seed, template); one-sided cluster sign-flip permutation (100,000) unless stated. Weights 1/2 average the orders.
- Family A (primary, Holm over 2): HS_J, HS_M: (CTa + CTb)/2 > (TCa + TCb)/2. Social effect with position balanced.
- Family B (Holm over 2): HSb_J, HSb_M: CTb > TCb. Social effect with the reference log in the place the team log had in Study 38.
- Alone (one-sided): HR_f: (CTa + CTb)/2 > (TTa + TTb)/2; V_f: SKa > TTa; C_f: (TCa + TCb)/2 > (TTa + TTb)/2.
- Descriptive: HSa_f = CTa - TCa; O_f = (CTa - TCa) - (CTb - TCb) (two-sided); share C/HR; HS per model, outside Gemma, leave-one-family-out,
  models as the unit (exact sign-flip); HS_M with bypass during the episode only; rates; censoring by condition.

## Interpretation fixed in advance (per format f)
- V_f fails: uninformative. HR_f not supported: the careless-record effect did not replicate; HS is reported but not interpreted.
- HS_f and HSb_f supported: the effect is social and robust to position: the team's own careless log has more effect in both orders.
- HS_f supported, HSb_f not: social on average over orders; not shown with the reference log first.
- HS_f not supported: the social reading of Study 38 is not shown once position is balanced; the paper says so in the abstract.
- C_f is reported in every case as the effect of careless text that is not the team's (share of HR).
Missing data: server-error episodes are retried by re-running the resumable command once; incomplete units are dropped from tests that need them.
