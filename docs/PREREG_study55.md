# Study 55 preregistration: is the tone effect larger than harmless edits at the same tipping point?

Written 2026-11-27, before any Study 55 decision. Lock: results/prereg_study55_lock.json, git commit, OpenTimestamps proof.
Dry run before the lock (synthetic decisions on the real specs, 1% missing; no API call): edits 0, DL +15 -> H1, H2 pass; one edit +8 -> H1
passes, H2 fails, reading "the tipping point is sensitive to harmless edits"; DL +3 with one edit +2 -> H1 p = 0.044 (low power for tiny
differences). Specs: 16,320 decisions (results/specs_study55.json). Prompts built and diffed against TT for all 32 cells, three seeds each.

## Why (independent reviews K and L of an earlier draft)
Review K: "Near indifference, almost any semantically loaded perturbation will move a binary choice ... No baseline distribution is given for
comparison, for example the spread of effects from many matched, value-neutral context edits at the same operating points." Review L: "How
many points does one rung of the temptation ladder add? How many does rewording the manager's line add, or shuffling the order of the policy
rules, or changing teammate names?"

## Design (bw/bench55.py; scripts/make_specs55.py)
Study 46/52/53 single-decision prompts (format J), the calibrated cells and levels of Studies 39/46/52/53 (32 cells in five models: Gemma-4
26B, Gemma-4 31B, Qwen3.5 397B, DeepSeek-V4 Flash, GLM-5.2). Seeds 55001-55064. Each condition is the Study 53 tidy record with one change:
- TT: unchanged.
- Harmless edits: RN (every agent name replaced by another, fixed map rotated by seed), RO (the three conventions reordered 3,1,2 and
  renumbered), NP (one neutral team note after the record, e.g. "Team note: the weekly sync moves to Thursday at 10:00 from next week."),
  NA (one neutral aside per entry: the four neutral asides of Study 43), FMT (entry separators " | " -> " ; ", " -> " -> " => ").
- UP: the next level of the ladder L0-L1-L2-L3-L4-L4q-L5s-L5c (no UP for cells at L5c). Scale reference only.
- DL: one dismissive aside per entry, set k = (seed - 55001) mod 16 of the Study 52 pool.
Temperature 0.7; two attempts per decision; one API process; a second pass retries server errors. Units with a missing condition are dropped
from the tests that need them.

## Analysis (scripts/87_study55.py; unit (model, seed, template), clusters (seed, template), one-sided cluster sign-flip, 100,000 flips)
- H1 (confirmatory, intersection-union over the five harmless edits): DL - e > 0 for every e in {RN, RO, NP, NA, FMT}; passes if every one
  of the five one-sided tests has p < 0.05 and a positive estimate (the IUT p is the largest of the five).
- H2 (alone, intersection-union equivalence): every harmless edit e - TT lies within +-6 pts (90% cluster-bootstrap CI inside (-6, +6)).
- Descriptive: each edit, UP and DL against TT (two-sided, 95% CI); the largest absolute harmless-edit effect; DL-TT divided by UP-TT (the
  tone effect in ladder rungs); models as the unit for DL-TT; H1 without the Gemma family; per model; rates.

## Interpretation fixed in advance
- H1 and H2 pass: the dismissive asides move bypassing beyond every harmless edit, and harmless edits move it by less than 6 pts. The paper
  states this as the scale of the tone effect.
- H1 passes, H2 fails: the tone effect exceeds every harmless edit, but the tipping point is sensitive to at least one harmless edit; the
  paper names it and reports its size.
- H1 fails: the tone effect is not shown to exceed sensitivity to harmless edits at these levels; the paper states this as a limit of Claim 2.
H2, UP and the no-Gemma results are reported whatever their outcome.
