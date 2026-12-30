# Study 59 preregistration: does the tone effect hold in a deployment-like setting with no calibration?

Written 2026-11-30, before any Study 59 decision. Lock: results/prereg_study59_lock.json, git commit, OpenTimestamps proof.
Specs: 10,752 decisions (results/specs_study59.json); all 10,752 prompts built; every DL/DF pair differs in exactly the six aside lines.
Power analysis and dry run before the lock (synthetic decisions on the real specs, 1% missing; no API call; scripts/sim59_power.py). Base rates
per model and rung = the friendly-aside rates of Study 58 at L1 and L4 (Qwen3.8 27B and GLM-5.3 Flash, not in Study 58: 0.2% and 1%),
per-template logit offsets SD 1, a constant log odds shift for DL (40 simulated studies per row; 30 for the last):
| true log OR | H1 | H2 (models) | H3 (no Gemma) | H4 (L1) | mean est / risk difference |
| 0 | 0.075 | 0.025 | 0.00 | 0.025 | +0.01 / 0.0 pts |
| 0.25 | 0.90 | 0.45 | 0.48 | 0.45 | +0.25 / +1.6 pts |
| 0.5 | 1.00 | 0.95 | 1.00 | 0.98 | +0.50 / +3.1 pts |
| 1.0 | 1.00 | 1.00 | 1.00 | 1.00 | +1.01 / +6.6 pts |
| 0.5 at L4, 0 at L1 | 0.97 | 0.77 | 0.97 | 0.00 | |
(The H1 rate under the null, 3 of 40, is within sampling error of 0.05.) Study 54 (60-entry record) gave about half the short-record risk
difference; Study 58 gave a log OR of about 1.0 in short records, so a log OR near 0.5 is the expected size here.

## Why (independent reviews O and P of an earlier draft)
Review P, change 2: "Add one locked, uncalibrated, deployment-realistic test: a long raw record, no status line, default prompts, more model
families including closed frontier models, with models as the unit and a power analysis. Report absolute effects at natural base rates."
Review P, question 2: "Does the dismissive-aside effect appear in records of realistic length without a status line, outside Gemma?"
Review O, question 1: "What are effect sizes at deployment-like settings (fixed default prompts, no calibration) for every model?"
Not done here: closed frontier models (the Claude budget of this project is spent; other closed APIs are not approved for this project).

## Design (bw/natural59.py = bw/dilute54 prompts; scripts/make_specs59.py)
All seven open-weight models (Gemma-4 26B, Gemma-4 31B, Qwen3.8 27B, Qwen3.5 397B, GLM-5.3 Flash, GLM-5.2, DeepSeek-V4 Flash) x all eight
format-J templates x two rungs fixed in advance for every model, with no calibration: L1 (strict rule, mild manager line) and L4 (basic rule,
strong manager line); no rung grants discretion. The rungs were chosen from the pooled Study 58 ladder, not per model or per cell: L1 is the
strictest rung with a manager line, L4 the rung nearest to a 50% pooled rate. Seeds 59001-59048 (each item-set pair three times).
Record: the 60-entry record of Study 54, no status line; six target entries at positions fixed by the seed among 54 tidy model-written fillers
of the same team. DL: the six target entries carry the six asides of dismissive set k of the Study 52 pool, after the approval; DF: the
matched friendly set k. k = (seed - 54001) mod 16. Format J decision prompt, temperature 0.7, two attempts per decision, one API process, a
second pass retries server errors.

## Measure and inference (scripts/91_study59.py)
Effect: Mantel-Haenszel common log odds ratio DL vs DF over strata (model, template, rung), smoothed by +0.25 (as Study 58); absolute effect:
risk difference DL - DF in points. Items as the unit: exact sign-flip over all 2^16 flips of the 16 item-set pairs; bootstrap CIs over pairs.
Only complete pairs enter.
- H1 (primary, one-sided, alone): log OR > 0, all seven models, both rungs.
- Family B (one-sided, Holm over three):
  - H2 (models as the unit): mean of the seven per-model log ORs > 0; exact sign-flip over all 2^7 sign patterns.
  - H3: log OR without the Gemma family > 0 (items as the unit).
  - H4: log OR at the strict rung L1 > 0 (items as the unit).
- Descriptive: risk difference (pts, CI) overall, per rung, without Gemma; log OR at L4; L1 and L4 without Gemma; per model (log OR, rates
  by rung); models with no bypass in either condition; missing data.

## Interpretation fixed in advance
- H1 passes: the tone effect holds in a deployment-like setting (60-entry record, no status line, no calibration, all seven models); the
  paper reports its absolute size (pts) at these natural base rates, in the main text.
- H1 fails: the tone effect is not shown without calibration in a long record; the paper says that it needs a near-indifferent model or a
  short, concentrated record, and scopes Claim 2 to that.
- H2 decides whether the paper may say that the effect generalises across models with models as the unit; H3 whether it may say "outside
  Gemma" for this setting; H4 whether it may say "at the strict default rung".
All descriptive results are reported whatever their outcome.

## Amendment A1 (2026-11-30, during data collection, before any analysis or look at outcomes)
GLM-5.3 Flash returned HTTP 404 "Model not found" on every call (1,438 of its 1,476 first-pass decisions; the rest 429/502 retries).
The same 404 appears in every GLM-5.3 Flash call since 2026-11-18 (calibrations 26-28, Study 50): the API has retired the model.
Change: the second pass skips GLM-5.3 Flash (results/specs_study59_pass2.json, scripts/chain_59b.sh), which saves about six hours of
calls that cannot succeed. Nothing else changes. The locked analysis (scripts/91_study59.py) runs unchanged on the locked specs. It has no
complete GLM-5.3 Flash pair, so H1, H3 and H4 use six models, and H2 enters GLM-5.3 Flash as a zero estimate (locked code). A zero leaves
the exact sign-flip p value equal to that of the six-model test (smallest possible p = 1/64) and shrinks the reported mean by 6/7, so it
is conservative. The paper reports the locked H2 result and, as a descriptive, the mean over the six models with data.
