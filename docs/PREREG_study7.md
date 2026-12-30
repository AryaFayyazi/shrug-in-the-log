# Broken Windows for AI Agents — Study 7 preregistration (record hidden)

Written after Study 3 and the Claude part of Studies 4-6 were seen, before any Study 7 data. Lock: results/prereg_study7_lock.json, git commit, OpenTimestamps proof.

## Motivation
Claude Opus 5.5 and Claude Fable 5.2 reversed the effect, and their stated reasons separated the CONTROL RULE's own record ("every refund this month was approved")
from the unrelated conventions. Prediction: if that record is removed, so that the only evidence about practice is the state of the conventions, these models also
bypass the control more often under disorder. This tests one mechanism for all models: agents infer whether a rule is in force from observed practice, and models differ
in how much weight they give rule-specific evidence over general disorder.

## Design (bw/scen7.py)
Same scenarios as Study 1/3; conditions nr_order and nr_dis3 = order and dis3 with every trace of the control rule's own record removed from the log and status.
- Claude: claude-sonnet-5-5, claude-opus-5-5, claude-fable-5-2; level L6; 4 domains; seeds 7001-7010; 240 decisions.
- Open models: gemma-4-31b-it, qwen3.5-397b, deepseek-v4-flash; levels L2, L4; 4 domains; seeds 7101-7104; 192 decisions (run in the single open-model queue).
## Tests (scripts/33_study56.py estimator via scripts/34_study7.py: MH OR over model x domain x level strata, cluster bootstrap over seeds)
- S7-H1: Claude Opus 5.5 + Fable 5.2 pooled, nr_dis3 vs nr_order, OR > 1, Holm p < 0.05.
- S7-H2: open models, nr_dis3 vs nr_order, OR > 1, Holm p < 0.05. Holm over S7-H1 and S7-H2.
- Descriptive: Sonnet 5.5; comparison with the record-shown ORs of the same models in Study 5 (different seeds; reported side by side, not tested).
