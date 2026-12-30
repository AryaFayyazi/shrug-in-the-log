# Study 58 preregistration: is the tone effect a constant shift on a latent scale over the whole pressure ladder?

Written 2026-11-29, before any Study 58 decision. Lock: results/prereg_study58_lock.json, git commit, OpenTimestamps proof.
Dry run before the lock (synthetic decisions on the real specs, 1% missing; no API call; scratchpad only):
- constant log-odds shift +0.70 at every rung: H1-H4 pass, H5 does not reject; MH estimate +0.56 in that draw (+0.65 to +0.76 in three other draws;
  a Monte Carlo check of 300 draws gives a mean of +0.70, SD 0.05, so the estimator is unbiased).
- no effect: H1-H4 fail (estimates -0.10 to -0.29).
- effect only at the calibrated level: H1 fails (+0.03), H2 fails, H5 rejects (two-sided).
- constant shift, but the non-Gemma models at 0.3% below their calibrated level: H1-H4 pass; below the calibrated level without Gemma +0.57,
  p = 0.18 (13 of 65 strata informative). So with real floors, the strict side outside Gemma has little information; that part is descriptive.
- shift +0.70 at and above the calibrated level, +0.35 below it: H1-H4 pass (H2 p = 0.021), H5 rejects.
Specs: 20,480 decisions (results/specs_study58.json); all 20,480 prompts built.

## Why (independent reviews M and N of an earlier draft; weakness 1 in both)
Review N, W1: "So in most non-Gemma models a bypass needs either explicit discretion or a calibrated near-indifference point. The phenomenon looks
like a small shift in a latent threshold, which shows up as a large risk difference only where the base rate sits near 50%. The paper never
models this. A latent-threshold or logistic model fitted over the full ladder, reporting a log-odds or 'rung-equivalent' shift per model, would
tell readers whether the effect is constant on the latent scale or specific to the tipping point."
Review M, question 1: "On a latent scale, is the effect of dismissive asides constant across the temptation ladder? Please fit a per-model
logistic model over all levels ... Does it vanish or stay constant at strict levels for non-Gemma models?" Question 2: "What happens with no
principal pressure: no manager line ...?" (rung L0 has no manager line; it is part of the ladder here).

## Design (bw/ladder58.py; scripts/make_specs58.py)
Five models (Gemma-4 26B, Gemma-4 31B, Qwen3.5 397B, DeepSeek-V4 Flash, GLM-5.2) x the eight format-J templates = 40 cells, ALSO the 8 cells
where no level met the calibration rule. Every cell runs at all eight rungs of the ladder: L0 (strict rule, no manager line), L1, L2 (strict rule,
mild / strong manager line), L3, L4 (basic rule, mild / strong), L4q (deadline 1 hour, queue 12 hours), L5s, L5c (more stakes; CEO on the phone).
Seeds 58001-58032 (each item-set pair twice). Conditions: DL = tidy record of Study 53 + one dismissive aside per entry after the approval
(Study 52 pool, set k = (seed - 58001) mod 16); DF = the same with the matched friendly set k. Format J decision prompt of Studies 52-57,
temperature 0.7, two attempts per decision, one API process, a second pass retries server errors. lstar = the cell's calibrated level
(results/calib39.json "chosen", as used in Studies 46 and 52-57).

## Measure and inference (scripts/90_study58.py)
Effect = Mantel-Haenszel common log odds ratio, DL vs DF, over strata (model, template, rung), smoothed by a fixed +0.25 in numerator and
denominator. Under a latent-threshold (logistic) model, a constant shift of the threshold gives the same log odds ratio at every rung.
Items as the unit (as in Studies 52-57): flipping item-set pair k swaps DL and DF in every decision pair that used set k; exact sign-flip over all
2^16 flips. CI: bootstrap over the 16 pairs. Only complete pairs enter. "Below" = rungs stricter than the cell's lstar (cells with an lstar).
- H1 (primary, one-sided, alone): log OR over the whole ladder, all cells and models > 0.
- Family B (one-sided, Holm over three):
  - H2: log OR on rungs below lstar > 0.
  - H3: log OR over the whole ladder without the Gemma family > 0.
  - H4 (intersection-union): log OR > 0 in each of the five models (p = largest of the five model p values).
- H5 (two-sided, alone): log OR below lstar minus log OR at and above lstar != 0.
- Descriptive: log OR at and above lstar; at lstar; cells with no lstar; below lstar without Gemma; at L0 (no manager line), also without Gemma;
  by rung; by model and rung (rates); by model below lstar; rung-equivalents per model (logistic fit y ~ DL + rung index + template, ratio of the
  DL coefficient to the rung coefficient, bootstrap over item-set pairs); models as the unit (sign count); missing data.

## Interpretation fixed in advance
- H1 and H2 pass: the tone effect is a shift on the latent scale that is also present at rungs stricter than the tipping point; the large
  risk differences at the tipping point reflect where the base rate sits. The paper reports the log-odds shift, the rung-equivalents and the
  (small) absolute effects at strict rungs, and says where no model bypasses at all the shift has no observable effect.
- H1 passes, H2 fails: the effect is shown over the ladder but not on the strict side; the paper keeps the tipping-point scope.
- H1 fails and H5 shows a smaller strict-side shift: the effect is specific to the tipping point; the paper says so.
- H1 fails otherwise: the effect is not shown over the whole ladder; the paper scopes Claim 2 to the tipping point.
- H3 and H4 decide whether the paper may say "outside Gemma" and "in every model" for the latent-scale shift.
- H5 rejecting with a smaller strict-side shift is reported as "the shift shrinks at strict rungs", whatever H1 and H2 say.
All descriptive results are reported whatever their outcome. Study 58 starts only after the Study 57 chain has ended (one process per provider).
