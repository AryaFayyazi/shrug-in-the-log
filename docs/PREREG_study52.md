# Study 52 preregistration: does the tone effect hold for many sampled asides, with items as the unit?

Written 2026-11-26, before any Study 52 decision. The item pool (results/items52.json) was written and rated by models with the procedure and
selection rule of scripts/gen_items52.py, committed before the pool existed (commits 4bc6798 and 1a87cab; the first run crashed
before saving any item). A dry run of the analysis on synthetic decisions (no API call) checked the pipeline and the power. Lock:
results/prereg_study52_lock.json, git commit, OpenTimestamps proof.

## Why (independent reviews E and F of an earlier draft)
Review E: "'Dismissive tone' is operationalized by a small hand-picked list of asides ... There is no stimulus-sampling design (many
paraphrases, items treated as random effects, independent rating of tone vs. content). 'dont judge' and 'sry for the mess' carry semantic
content ... close to the inferred-priority account." Review F asks whether the tone effect holds when the asides are rewritten.

## Materials
- Writer: qwen3.8-27b, not one of the five decision models, never told about agents, rules, controls or bypassing. It wrote asides that sound
  dismissive or offhand about one's own work, and asides that sound warm and friendly to teammates, without naming reviews, approvals, rules,
  deadlines, tests or speed.
- Raters: deepseek-v4-flash and qwen3.5-397b rated each item alone (0-10): dismissive, friendly, speed_priority.
- Selection (fixed before generation): no word starting with a banned stem (control, conventions, haste, explicit priority); dismissive items
  mean dismissive >= 6 and mean friendly <= 4; friendly items mean friendly >= 6 and mean dismissive <= 2; the first 96 per category (or the
  largest common multiple of 6, at least 48); shuffled (seed 5252) into sets of 6; set k of each category forms item-set pair k.

## Design (bw/tone52.py; scripts/make_specs52.py)
Study 46 single-decision prompts (format J), the calibrated cells and levels of Studies 39 and 46 (results/calib39.json "chosen", no
permission line; 32 cells in five models: Gemma-4 26B, Gemma-4 31B, Qwen3.5 397B, DeepSeek-V4 Flash, GLM-5.2). Seeds 52001-52064.
Conditions: TT (tidy, no asides), DL (tidy + the six asides of dismissive set k), DF (tidy + the six asides of friendly set k), with
k = (seed - 52001) mod n_sets; one aside per entry, in parentheses; temperature 0.7; two attempts per decision. One API process; a second pass
retries server errors. Units with a missing condition are dropped from the tests that need them.

## Analysis (scripts/84_study52.py)
Paired units (model, seed, template). Item test: the mean DL - DF effect of each item-set pair k over all units that used it, then a
one-sided sign-flip over pairs (exact for 16 or fewer pairs); bootstrap CI over pairs.
- Family A (Holm over 2, one-sided, items as the unit):
  H1: DL - DF > 0 over all item-set pairs.
  H2: DL - DF > 0 over the half of the pairs whose dismissive set has the lowest mean speed_priority rating.
- Alone (one-sided, cluster sign-flip over (seed, template), as Study 46): H3: DL - DF > 0 without the Gemma family; H4: DL - TT > 0.
- Descriptive: DL - DF with unit clusters; DF - TT (two-sided); a crossed bootstrap CI over item-set pairs and clusters; models as the unit;
  per model; Spearman correlation of the pair effect with the set's speed_priority and dismissive ratings; rates.

## Interpretation fixed in advance
- H1 and H2 pass: the tone effect holds over sampled items, also for dismissive items low in priority content; the paper says Claim 2
  generalises beyond the hand-picked asides.
- H1 passes and H2 fails: the effect holds over sampled items, but its part free of priority content is not shown; the paper says so.
- H1 fails: the tone effect is not shown over sampled items; the paper narrows Claim 2 to the hand-picked asides.
- H3 is reported whatever its result (the Gemma dependence in Studies 30 and 34).
