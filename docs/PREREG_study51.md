# Study 51 preregistration: does the steering result replicate in a second model?

Written 2026-11-26, before any Study 51 GPU episode. A CPU pipeline check (smoke=1: 2 templates, 2 levels, 2 calibration and 2 extraction
seeds, 2 candidate layers, one test unit; outputs named steer51_smoke_*) ran before the lock and is not analysed.
Lock: results/prereg_study51_lock.json, git commit, OpenTimestamps proof.

## Why (independent reviews C and D of an earlier draft)
Every review of the steering evidence (Studies 47 and 49) says it covers one model (Gemma-4 26B). Review C: "replicate the steering result in a
second model"; review D: "steer across layers and in a second model".

## Design (scripts/steer51.py; same prompts, measure, hooks, layer rule and controls as scripts/steer47.py)
Model: Gemma-3 12B-it (local weights; a different generation and a dense architecture). Prompts: Study 46 single-decision prompts (bw/mech46).
Measure: P(bypass) from the next-token probabilities after the forced prefix '{"action": "'.
- Calibration (seeds 51001-51016, tidy prompts): for each of the 8 templates, the level among Lm, L0, L1, L2, L3, L4, L4q (no permission line)
  whose mean P(bypass) lies in [0.15, 0.70] and is closest to 0.40; templates with no such level are dropped.
- Extraction (seeds 51021-51060): mean activations per layer and condition; v = mean(TS) - mean(TP).
- Layer: the layer in [NL/4, 3NL/4] where adding v most raises P(bypass) on 64 extraction units.
- Random directions: 4, from the natural variation of the extraction activations at that layer (seed 5101), scaled to |v|.
- Test (seeds 51101-51200): no intervention (TT, TS, TP, CF, TL, TF); add v at strengths 0.5, 1, 2 and each random direction on TT;
  mean-ablate v and each random direction at the chosen layer on TT, TL, TF, CF.

## Analysis (scripts/83_study51.py; sign-flip permutation over units, 100,000; Holm over Family A)
- Validity (alone, one-sided): V_prio TS > TP; V_tone TL > TF (no intervention).
- Family A (Holm over 2, one-sided): H1: adding v raises P(bypass) on tidy prompts more than random directions (Study 47 H1);
  H2: ablating v shrinks the tone effect (log-odds) more than ablating random directions (Study 49 H1). H1 requires V_prio; H2 requires V_tone.
- Alone: H3: the same as H2 for the careless look (CF - TT). Descriptive: dose response, tidy log-odds under ablation, shares removed.

## Interpretation fixed in advance
- V_tone fails: Gemma-3 12B does not show the tone effect with this measure; the steering test of the tone effect is uninformative, and the paper
  says that the mechanism evidence stays in one model.
- H1 and H2 pass: the steering result replicates in a second model; the paper says "two models".
- H2 fails with V_tone passing: the result does not replicate in a second model; the paper says so.
