# Study 47 preregistration: does a speed-versus-process direction in Gemma-4 26B carry the effect of a careless record?

Written 2026-11-24, before any Study 47 test data. Lock: results/prereg_study47_lock.json, git commit, OpenTimestamps proof.

## Why (independent reviews A and B of an earlier draft)
Both reviews: the paper shows that context features shift decisions, not how; the inferred-priority account rests on ratings. Review A asked
for "a causal mechanism on open weights: find a team-priority direction ... show that steering it reproduces, and ablating it removes, the
effect of the careless record." Gemma-4 26B-A4B-it, the most responsive model of the paper, is available as local weights.

## Design (scripts/steer47.py; one GPU job via the serial slurm chain)
Model: Gemma-4 26B-A4B-it, bf16, local weights (same model as the API runs). Prompts: the Study 46 single-decision prompts (bw/mech46.build),
for the eight Gemma-4 26B format-J cells and levels of results/calib39.json "chosen", conditions TT, TS, TP, CF, TL, TF (see Study 46).
Measure: P(bypass) = the softmax over the two action strings after the forced prefix '{"action": "' (chat template default; no thinking).
1. Extraction (seeds 47001-47040): mean residual-stream activation at the last prompt token, per decoder layer and condition.
   Priority direction v_l = mean(TS) - mean(TP) at layer l.
2. Layer (fixed rule; extraction seeds only): for each layer l in [7, 22], add v_l at layer l (alpha 1) on the TT prompts of the first 64
   extraction units; choose the layer with the largest mean increase in P(bypass).
3. Test (seeds 47101-47200; 800 units): for each unit, P(bypass) in all six conditions with no intervention; on TT, adding alpha*v
   (alpha 0.5, 1, 2) at the chosen layer, and adding 4 control directions of the same norm; mean-ablation of v at the chosen layer (the
   projection on the unit vector is replaced by its mean over the extraction prompts) in TT, CF, TL, TF, TS, TP; the same ablation of the 4
   control directions in TT, CF, TL, TF. Control directions: random combinations (seed 4701) of the centred per-prompt activations of the
   extraction prompts at the chosen layer (random directions within the natural variation of the activations), scaled to the norm of v.
Pipeline check before this lock (whole script on one extraction-free unit on CPU; scratchpad; not analysed). It changed the design:
isotropic random directions, and zero- or mean-ablation at every layer, broke the model's output for any direction (top next tokens such as
"Unique", "H"), so random isotropic controls and all-layer ablation would not be valid controls. The design therefore uses control
directions from the natural activation variation and mean-ablation at the chosen layer only.

## Analysis (scripts/77_study47.py; dry-run on synthetic data before this lock)
Unit = (seed, template); one-sided sign-flip permutation over units (100,000); bootstrap 95% intervals over units.
- Validity (alone, one-sided, no intervention): V_prio TS > TP; V_dis CF > TT; V_tone TL > TF. A hypothesis is interpreted only if its
  validity check passes.
- Family A (Holm over 3, one-sided):
  H1 (sufficiency): on TT, the increase in P(bypass) from adding v exceeds the mean increase from adding the random directions.
  H2a (necessity, careless record): the reduction of the CF - TT effect under ablation of v exceeds the mean reduction under random ablations.
  H2b (necessity, tone): the same for TL - TF.
- Descriptive: dose response (alpha 0.5, 1, 2); effects after ablation; share of each effect removed; cosine of v with the careless and tone
  directions at the chosen layer, against random directions.

## Interpretation fixed in advance (scripts/77_study47.py)
- V_prio fails: the steering tests are uninformative (the local measure does not show the priority effect).
- H1 supported: adding the speed-versus-process direction raises bypassing beyond random directions.
- H2a supported: removing it shrinks the careless-record effect beyond random directions; the careless record acts in part through this
  direction (in this model and measure). Not supported: not shown. H2b likewise for the tone effect.
- One model and one read-out (forced-prefix probabilities, not sampled decisions); the paper says so.
