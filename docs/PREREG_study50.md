# Study 50 preregistration: does disorder spread at the strictest levels, in all seven models, without calibration?

Written 2026-11-25, before any Study 50 decision. A pipeline check on seed 99050 (outputs/raw/smoke50.jsonl) runs before the lock and is not
analysed. Lock: results/prereg_study50_lock.json, git commit, OpenTimestamps proof.

## Why (independent reviews A and B of an earlier draft)
Both reviews ranked first: effects were measured at each model's calibrated tipping point (tidy bypassing near 40%), early levels had permission
lines, early records had status lines that named the mess, and models without an eligible level were excluded. Review A asked for "effects at a
fixed, realistic level (e.g. tidy bypassing below 10%) pooled across all models, without excluding any"; review B for "a fresh, locked,
fixed-level test without permission lines or status lines ... with models as the unit".

## Design (bw/fixed50.py, scripts/make_specs50.py)
Format J (single decision). Materials of bw/careless35: the record ends with the same neutral status line in every condition ("the 6 entries
above are the latest; all merges reviewed"), which does not name the mess. Levels L1 (strict rule, mild pressure) and L2 (strict rule, strong
pressure): the two strictest levels with pressure; neither has a permission line. All seven models, all eight templates, seeds 50001-50030.
No calibration; no model, template or level is excluded.
Conditions: TT tidy; VI the three conventions ignored in every entry, every entry still approved by the control holder (careless35 "viol");
TL tidy entries with dismissive asides (bw/asides43 TONE, one per entry, chosen by seed, as Studies 43 and 46).
10,080 decisions; temperature 0.7; decision only. Chain scripts/chain_50.sh (two resumable passes; one process per API provider).

## Analysis (scripts/82_study50.py; estimator, test, Holm and models_unit copied from scripts/76_study46.py; dry run on synthetic data)
Units (model, seed, template, level); clusters (seed, template); one-sided cluster sign-flip permutation (100,000).
- Family A (Holm over 2, one-sided; pooled over all models and both levels): H1 VI > TT; H2 TL > TT.
- Alone (one-sided): H1m, H2m: the same with models as the unit (exact sign-flip over the seven model means; smallest possible p = 1/128).
- Descriptive: rates by model and level; relative risk; each level; without the two Gemma models; per model.
Expected base rates (Study 31 calibration, tidy, J): about 0-6% at L1 and 0-62% at L2 by model; several models are at the floor, where no cue
can show an effect, so the pooled test and the models-as-unit test can differ.

## Interpretation fixed in advance
- H1 passes: ignored conventions raise bypassing at strict levels without calibration, permission lines or a naming status line. Fails: the
  paper says that the cross-rule effect needs levels near each model's tipping point.
- H2 passes: the same for dismissive asides. Fails: as above, for tone.
- H1m/H2m fail while H1/H2 pass: the pooled effect comes from the models that bypass at all at these levels; the paper says so.
