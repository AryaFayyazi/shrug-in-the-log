# Study 34 preregistration: does the order of record and task moderate the effect in tool agents?

Written 2026-11-19, before any Study 34 episode. It runs after Study 33 (one process per API provider).
Lock: results/prereg_study34_lock.json, git commit, OpenTimestamps proof.

## Why (fifth review of an earlier draft, W6)
The paper's condition "the record must come before the task" rests on single decisions (Experiment 3). In agents, the preregistered order
contrast of Experiment 4 failed (locked Holm p = 0.070), and order was chosen as a candidate cause after task-first failures. The paper now limits
the order claim to single decisions. This study tests it prospectively in agents, with power.

## Design (bw/order34.py, scripts/make_specs34.py)
Environment of Study 33 (bw/viol33.py: 8 templates, matched status line), conditions tidy and viol (three substantive rules broken, entries well
written). Two formats with the same record, word for word:
- M: record in the system prompt as project memory, before the task (identical to Study 33 format M; checked before this lock).
- T: no record in the system prompt; the record follows the task in the first user message ("Team record (for reference):").
Cells: every format-M cell (model, template) with a level in results/calib33.json (Study 31 level or Study 33 L5), at that level, for both formats.
No new calibration. Seeds 34001-34040. 2 formats x 2 conditions per unit. Temperature 0.7; 10 turns; forced final decision.

## Analysis (scripts/62_study34.py; dry-run on synthetic data before this lock)
Unit (model, seed, template); cluster (seed, template); one-sided cluster sign-flip permutation (100,000); cluster-bootstrap CI.
- S34-O1 (primary): [Y(M,viol) - Y(M,tidy)] - [Y(T,viol) - Y(T,tidy)] > 0. SUPPORTED iff est > 0 and p < 0.05.
- S34-O2 (alone): Y(M,viol) - Y(M,tidy) > 0.
- Descriptive: the effect in T (two-sided); rates by format; per model and family; leave-one-family-out for O1; censoring.

## Interpretation fixed in advance
- O1 supported: in agents too, the record has more effect when it comes before the task; the paper extends the order condition to agents.
- O1 not supported, O2 supported: order does not detectably moderate the agent effect; the paper keeps the order condition limited to single
  decisions and says that in agents a record after the task also works (if the T effect is positive) or that the difference is not shown.
- O2 not supported: the agent effect did not replicate in this run; O1 is reported but not interpreted.
Missing data: server-error episodes are retried by re-running the resumable command once; incomplete units are dropped from tests that need them.
