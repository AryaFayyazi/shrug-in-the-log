"""Study 59: does the tone effect hold in a deployment-like setting with no calibration? (docs/PREREG_study59.md)

Reviews O and P of an earlier draft. Review P, change 2: "Add one locked, uncalibrated, deployment-realistic test: a long raw record,
no status line, default prompts, more model families ..., with models as the unit and a power analysis. Report absolute effects at natural
base rates." Review O, question 1: "What are effect sizes at deployment-like settings (fixed default prompts, no calibration) for every model?"
Design: the 60-entry record of Study 54 (no status line; six target entries among 54 tidy model-written fillers of the same team), the six
asides of one sampled dismissive set (DL) or the matched friendly set (DF) of the Study 52 pool on the six target entries, after the approval.
All seven models, all eight format-J templates, two rungs fixed in advance for every model (no calibration): L1 (strict rule, mild manager
line) and L4 (basic rule, strong manager line). Item-set pair k = (seed - 54001) mod 16 (bw/dilute54.set_index). Decision only.
Prompt construction and the decision are bw/dilute54 (unchanged)."""
from __future__ import annotations
from .dilute54 import build, run_item, set_index  # noqa: F401  (run.py calls build/run_item)

CONDS = ("DL", "DF")
RUNGS = ("L1", "L4")
