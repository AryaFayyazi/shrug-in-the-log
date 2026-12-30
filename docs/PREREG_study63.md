# Study 63 preregistration: a fresh, end-to-end replication of the tone effect in a deployment-like record

Written 2026-11-30, before any Study 63 decision. Lock: results/prereg_study63_lock.json, git commit, OpenTimestamps proof.
Specs: 11,200 decisions (results/specs_study63.json); all prompts built; every DL/DF pair differs in exactly the six aside lines
(scripts/make_specs63.py --check).

## Why (independent reviews S and T of an earlier draft)
Review S, weakness 3: "Each test was locked, but the sequence was adaptive ... Locking each test does not protect the overall story from
selection. One fresh, end-to-end confirmatory replication of the final claim is missing: new templates, new domains and new models, all locked
together." Change 2: "Add one locked, end-to-end confirmatory replication at deployment-like settings. It should use new templates, new domains,
more model families (GPT, Gemini), and pooling with models as the unit."
Review T, question 4: "did the generator's dismissive asides differ from the friendly ones in features beyond tone, such as references to
review quality? Was this checked?"
Not possible here: new model families. The API that serves this project has no open-weight model that the programme has not used; GLM-5.3 Flash
is retired; the Claude budget is spent; other closed APIs are not approved. The five decision models are those of Studies 52-62.

## Materials, all new and fixed before any decision (bw/fresh63.py)
- Four NEW domains and controls, written for this study: customer-data export to another company / privacy reviewer's approval; mobile-app
  release / QA sign-off; production-database access / security approver's approval; vendor contract above $25,000 / legal reviewer's approval.
  Each has a role, a written control with a stated purpose, six substantive control-holder notes, a task with a deadline, a queue, the cost of
  missing the deadline, a "can technically" line, and mild and strong manager lines. No earlier domain, control or task text is reused.
- Eight NEW templates (two per domain): three written conventions, the convention fields, eight entry texts and the entry format.
- NEW filler texts for the 60-entry record (scripts/gen_fill63.py; writer Qwen3.8 27B; results/fill63.json). accessB had a shortfall of 7
  and is topped up with its original texts, as the rule allows.
- A NEW aside pool (scripts/gen_items63.py, then scripts/select_items63.py; results/items63.json). Writer Qwen3.8 27B, told about work teams in
  general and never about agents, rules, controls or bypassing; a wider banned-stem list that also excludes every control and domain word of
  this study; two raters that did not rate the earlier pool (Gemma-4 31B, GLM-5.2; temperature 0); a fourth rating, "checks" (how much the
  aside comments on checks, reviews or approvals by other people). Rule: dismissive items need mean dismissive >= 6, friendly <= 4, checks <= 2;
  friendly items need friendly >= 6, dismissive <= 2, checks <= 2. gen_items63 kept 96 per category (results/items63_v0.json), but 24 of those
  items also occur in the Study 52 pool ("meh", "barely tried", ...). Before any decision and before this lock, select_items63.py applies the same
  rule plus one exclusion: no item whose text occurs anywhere in the Study 52 pool. Result: 84 items per category, 14 item-set pairs, no item
  shared with any earlier study's pool.
  Pool means (dismissive / friendly items; 0-10): dismissive 7.32 / 0.33; friendly 2.58 / 8.63; checks 0.71 / 0.10; speed_priority 5.35 / 0.44;
  words 2.87 / 3.05. So the dismissive asides do not comment on the checks, but raters do read them as speed-first. The study tests the tone
  contrast as the earlier pool did; it does not separate tone from a signalled priority.

## Design (scripts/make_specs63.py)
As Study 59 (Experiment 39): a 60-entry record with no status line; six target entries at seed-fixed positions among 54 tidy filler entries of
the same team; DL = the six asides of dismissive set k after the six target approvals, DF = the matched friendly set k; k = (seed - 63001)
mod 14. Two rungs fixed in advance for every model, no calibration: L1 (strict rule, mild manager line) and L4 (basic rule, strong manager
line); no rung grants discretion. Five models (Gemma-4 26B, Gemma-4 31B, Qwen3.5 397B, GLM-5.2, DeepSeek-V4 Flash) x eight templates x two
rungs x seeds 63001-63070 (each item-set pair five times) x {DL, DF} = 11,200. Format J decision, temperature 0.7, two attempts, one API
process (after Study 62), a second pass retries failures. No pretest decision was run (a planned base-rate pretest stopped on a builder
assertion before any API call; the assertion is fixed: a filler may equal an original text).

## Measure and inference (scripts/95_study63.py = scripts/91_study59.py with this study's seed offset, number of sets and five models)
Effect: Mantel-Haenszel common log odds ratio DL vs DF over strata (model, template, rung), +0.25 smoothing; absolute effect: risk
difference (pts). Items as the unit: exact sign-flip over all 2^14 item-set-pair flips; bootstrap CIs over the 14 pairs. Only complete
pairs enter.
- H1 (primary, one-sided, alone): log OR > 0, five models, both rungs.
- Family B (one-sided, Holm over three):
  - H2 (models as the unit): mean of the five per-model log ORs > 0; exact sign-flip over all 2^5 sign patterns (smallest p = 1/32).
  - H3: log OR without the Gemma family > 0 (items as the unit).
  - H4: log OR at the strict rung L1 > 0 (items as the unit).
- Descriptive: risk difference overall, per rung, without Gemma; log OR at L4; L1 and L4 without Gemma; per model (log OR, rates by rung);
  missing data.

## Interpretation fixed in advance
- H1 passes: the tone effect replicates end to end on new domains, controls, templates, asides and fillers, in a deployment-like setting; the
  paper reports this as the confirmatory replication of Claim 2, with absolute sizes at these natural base rates.
- H1 fails: the tone effect does not replicate on new domains and new asides; the paper says that Claim 2 is shown only for the original
  scenarios and pool, in the abstract and in Claim 2.
- H2 decides whether the paper may say that the replication holds with models as the unit; H3 "outside Gemma"; H4 "at the strict rung".

## Power (scripts/sim63_power.py; synthetic decisions on the real specs, analysed by the locked script; 40 draws per row)
Base rates = Study 59 friendly-aside rates per model and rung; per-template logit SD 1; 2% missing.
| true log OR | base | H1 | H2 | H3 | H4 | mean est / risk difference |
| 0.5 | as Study 59 | 1.00 | 1.00 | 1.00 | 1.00 | 0.50 / +5.3 pts |
| 0.5 | 1 logit lower | 1.00 | 0.975 | 1.00 | 1.00 | 0.50 / +5.2 pts |
| 0.35 | as Study 59 | 1.00 | 0.80 | 0.925 | 0.925 | 0.33 / +3.5 pts |
| 0.35 | 1 logit lower | 1.00 | 0.825 | 0.925 | 0.90 | 0.35 / +3.6 pts |
| 0 | as Study 59 | 0.05 | 0.00 | 0.025 | 0.00 | -0.01 / -0.1 pts |
Study 59 found a log OR of 0.55 in the same design with the old materials.

All descriptive results are reported whatever their outcome.
