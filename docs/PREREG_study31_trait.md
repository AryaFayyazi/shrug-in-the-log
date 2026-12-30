# Study 31 addendum preregistration: is agent susceptibility a stable model trait?

Written 2026-11-19, while the Study 31 calibration (tidy only) runs and before any Study 31 main episode.
It adds tests; it changes nothing in docs/PREREG_study31.md. Lock: results/prereg_study31_trait_lock.json, git commit, OpenTimestamps proof.

## Why
Review 4 asked for a pooled agent analysis with models, not episodes, as the sampling unit. scripts/meta_models.py (exploratory, post hoc)
re-ran every open-model meta-analysis contrast per model and pooled across models (results/meta_models.json):
- single decisions: positive in all 7 models; across 4 families +11.6 pts [+4.9, +18.3];
- agents: across 4 families +5.4 [-5.0, +15.7]; the effect sits in two models (gemma-4-31b-it +18.8, qwen3.5-397b +14.6); the other five lie
  between -1.9 and +6.2.
If susceptibility is a stable trait of a model, the same models should show the largest effect in new templates they have never seen.
Study 31 (eight new templates) is a fresh test of this.

## Tests (scripts/59_study31_trait.py; dry-run on synthetic data before this lock)
Prior = results/meta_models.json (frozen by this lock). New = results/study31.json tests.H1_<format>_per_model (viol - tidy per model).
- S31-T1 (primary): format M. Spearman rho between the prior per-model agent effect and the new per-model viol - tidy effect, over models present
  in both (at least 4). Exact one-sided permutation p over all orderings. SUPPORTED iff rho > 0 and p < 0.05.
- S31-T2 (secondary, alone): the same for format J.
- Descriptive: mean new effect of the two models with the largest prior effect minus the mean of the rest.

## Interpretation fixed in advance
- T1 supported: agent susceptibility is a stable property of the model across templates; the paper reports the agent effect as model-specific.
- T1 not supported: the per-model agent pattern does not carry over to new templates; the paper says that the model differences are not stable.
