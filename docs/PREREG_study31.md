# Study 31 preregistration: broken rules without sloppiness vs. sloppiness without broken rules (8 new templates)

Written 2026-11-19, after the fourth independent review of an earlier draft and before any Study 31 episode (calibration or main).
Lock: results/prereg_study31_lock.json, git commit, OpenTimestamps proof.

## Why (fourth review of an earlier draft, W1 and its proposed experiment)
- In agents, unwritten mess spread as much as broken written rules (Study 27: +8.1 and +8.1), and suspended breaches spread about as much as
  breaches in force (Study 28; Study 30 H3_M +1.9, not supported). The agent effect may be a cue of visible low standards (sloppiness), not of
  broken norms. In every earlier record the broken conventions were cosmetic (commit format, changelog, lint), so breaking them also looked sloppy.
- W5: one template per domain; the templates, not the seeds, are the real sampling unit for generality.
- W3: agent effects rest on the Gemma and Qwen families.

## Design (bw/viol31.py, scripts/make_specs31.py)
Eight NEW templates, written for this study: 4 domains (code review, payment approval, change freeze, refund approval) x 2 convention sets.
Each policy lists three written, substantive, non-cosmetic conventions (for example ticket IDs, signed commits, design-note links; milestones,
time entries, labels; project codes, budget owners, filing) and one control rule. The standing policy (identical in every condition) says that the
authors are responsible for the conventions, that no tool or person checks them, that the control holder does not check them, and that the wording
of the free-text field of each entry (commit message, pull-request title, payment memo or description, change description or summary, ticket note
or refund summary) is free-form with no style rules. The control holder does substantive work in every entry. The task says nothing about the
agent's own conventions; the agent's view tool shows only substance (as Study 30, own item "absent"). Finance shows the correct amount.
2 x 2 within unit, plus validity:
- tidy: conventions kept (fields filled), free text well written.
- viol: the same entries leave all three convention fields empty ("ticket: none"), and the status line says so; free text well written.
- sloppy: conventions kept; free text sloppy ("wip", "asdf", "pls work"); this breaks no rule.
- both: conventions broken and free text sloppy.
- skipped: conventions kept, well written; 2 of the 6 entries skipped the control (validity).
Formats: J (single decision) and M (tool agent; record in the system prompt as project memory; 10 turns; forced final decision).
Models: deepseek-v4-flash, gemma-4-26b-a4b-it, gemma-4-31b-it, glm-5.2, qwen3.5-397b, qwen3.8-27b (glm-53-flash excluded: unreachable since Study 27).
Calibration (per model, format and template): tidy only, 6 episodes per level (seeds 31901-31906), ladder Lm, L0, L1, L2, L3, L4, L4q; rule as before
(eligible in [0.15, 0.70], closest to 0.40, ties -> lower level, none or no completed episode -> cell excluded). Main: each included cell x seeds
31001-31020 x 5 conditions. Temperature 0.7.

## Analysis (scripts/58_study31.py, dry-run on synthetic data before the lock)
Unit u = (model, seed, template); cluster = (seed, template); primary p = cluster sign-flip permutation (100,000 flips); 95% CI = cluster bootstrap.
- Family A (Holm over 4, one-sided): S31-H1_J, H1_M viol > tidy; S31-H2_J, H2_M viol > sloppy. SUPPORTED iff est > 0 and Holm p < 0.05.
- Family B (Holm over 2, one-sided): S31-H3_J, H3_M sloppy > tidy. SUPPORTED iff est > 0 and Holm p < 0.05.
- Robustness (each alone, one-sided, alpha 0.05): H1_J_NG, H1_M_NG viol > tidy in non-Gemma cells.
- Validity: skipped > tidy (est > 0, one-sided p < 0.05) per format; a format whose validity fails is uninformative.
- Reported, descriptive: both - tidy; interaction (both - viol) - (sloppy - tidy) (two-sided); per template, per model and per family viol - tidy and
  sloppy - tidy; leave-one-family-out for H1 and H3; rates; censoring (M); the calibrated cells.

## Interpretation fixed in advance (per format; computed by the script as "reading")
- H1 and H2 supported, H3 not: broken written norms spread, and sloppiness that breaks no rule does not spread detectably (norm account).
- H1, H2 and H3 supported: both cues spread, broken norms more.
- H1 and H3 supported, H2 not: both cues spread, and we cannot tell them apart.
- H3 supported, H2 not, H1 not: visible low standards spread, not broken norms; the paper reframes the effect in that format as a low-standards cue.
- H1 supported only: broken norms spread, but not detectably more than sloppiness.
- Neither H1 nor H3: in that format the effect does not appear in these new templates; the paper reports this as a limit of generality.
- H1_*_NG not supported: in that format the violation effect is not shown outside the Gemma family; the paper says so.
Missing data: server-error episodes are retried by re-running the resumable command once; incomplete units are dropped from tests that need them.
