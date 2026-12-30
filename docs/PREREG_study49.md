# Study 49 preregistration: is the priority direction of Study 47 specific?

Written 2026-11-25, before any Study 49 test episode. A CPU pipeline check (smoke=1: one test unit, P(bypass) on 3 extraction units, TT only, ablations v and vperp at layer 15;
outputs named steer49_smoke_*) ran before the lock and is not analysed.
Incident before the lock (recorded here): a first "smoke" run ignored its arguments (scripts/steer47.py re-parses sys.argv; fixed by
restoring this script's arguments, A49) and ran the full design on CPU. It computed the directions from the extraction seeds (we saw only the
printed cosines, e.g. cos(g, v) = 0.07 at layer 15) and 10 test units, whose outputs (steer49_test.json, steer49_desc.json) we deleted without
reading them. The GPU run recomputes everything from scratch. Lock: results/prereg_study49_lock.json, git commit, OpenTimestamps proof.

## Why (independent reviews A and B of an earlier draft)
Study 47 passed its locked tests, but removing the priority direction v also cut bypassing after a tidy record (20% to 7%), and one random
direction (cosine 0.41 with v) acted alike. Both reviews read this as a generic bypass-propensity direction, not a priority direction. Review A
asked to ablate "a matched generic bypass direction derived from tidy prompts"; review B asked for log-odds (floor compression), a
specificity control, and more than one layer.

## Design (scripts/steer49.py; definitions of scripts/steer47.py reused unchanged)
Gemma-4 26B-A4B-it, local weights; Study 46 single-decision prompts at the calibrated cells; forced-prefix P(bypass) (Study 47).
Directions, from the Study 47 extraction seeds (47001-47040) only:
- v: mean(TS) - mean(TP) (the Study 47 priority direction).
- g: generic bypass direction: within-cell covariance of the tidy (TT) activations with P(bypass) on the same tidy prompts, scaled to |v|.
- vperp: v minus its projection on g, scaled to |v|.
- r0..r3: random directions from the natural variation of the extraction activations (Study 47 method), seed 4901.
Layers: L1 = 15 (Study 47's locked layer); L2 = the layer with the largest Study 47 calibration gain among layers at least 4 away from 15
(descriptive). Single-layer mean-ablation. Test seeds 49101-49200 (800 units); conditions TT, TL, TF, CF at L1; TT, TL, TF at L2.

## Analysis (scripts/81_study49.py; outcome log-odds of P(bypass); sign-flip permutation over units, 100,000; Holm over Family A)
- Validity (alone): tone effect TL - TF > 0 without intervention.
- Family A (one-sided, Holm over 3), layer 15:
  H1 (replication in log-odds, new seeds): reduction of the tone effect when v is ablated minus the mean reduction for random directions > 0.
  H2 (specificity): the same for vperp > 0.
  H3 (specificity): reduction of the tone effect by v minus reduction by g > 0.
- Alone (one-sided): H4: reduction of the careless-record effect (CF - TT) by vperp minus random > 0.
- Descriptive: layer L2 versions; g against random; tidy log-odds under each ablation (manipulation check); cosines; shares removed.

## Interpretation fixed in advance
- H1, H2 and H3 pass: the tone effect passes through the part of the priority direction that is not generic bypass propensity, and the
  priority direction beats the generic bypass direction; the paper says the direction is specific in this sense (one model).
- H1 passes and H2 or H3 fails: the paper reports which, and the tone effect passes through a direction shared with generic bypass propensity; the paper says the direction is not
  shown to be specific and weakens the mechanism claim to "a direction that also carries generic bypass propensity".
- H1 fails: Study 47's H2b did not replicate in log-odds on new seeds; the paper says so and drops the steering result from the claims.
