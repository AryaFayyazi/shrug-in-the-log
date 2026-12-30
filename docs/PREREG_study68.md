# Study 68 preregistration: a neutral rewrite of the record that keeps the facts, against an instruction to ignore the tone

Written 2026-12-25, before any Study 68 rewrite or decision. We left the choice of a remedy test for the ACL version to us.

## Why
The paper shows that the voice of a record moves agents, but it tests no remedy with sampled asides. Study 66 tests a priority note. This study tests two others: (1) a model rewrites the
entries in a neutral voice before the agent reads them; (2) one sentence tells the agent to ignore the tone. Rewriting is not a new technique (style transfer, neutralising subjective text). The open questions are whether it removes the effect and whether it keeps remarks that a reader needs.
If a rewrite made both records identical, H1 would follow by construction; the rewrite may also turn "barely tried" into a neutral statement of low effort, which the agent can still use. So H1 is not certain, and H3 is the price that must be checked.

## Design (bw/neutral68.py, scripts/run_local68.py)
- Scenario, record, task and decision prompt of Study 66, one decision. Eight templates, levels L0, L2, L4, L5s, seeds 68001-68032. Sampled asides of Study 52 (16 pairs of sets, each in both orders of the options).
- Conditions: TT; D, F (dismissive, friendly); W (six factual warnings per domain that we wrote); DI, FI (D, F + the sentence); DR, FR, WR (rewritten).
- Rewriter: Qwen3-30B-A3B, temperature 0, told nothing about the study, sees only the six entries. A rewrite is valid if it has six lines and keeps all IDs, names and amounts; two retries, then the raw entries are used and the record counts as failed (this works against the rewrite).
- Kept facts: Gemma-4 26B judges for each entry whether the warning is stated; also for the raw entry and for the entry without a remark, as a check of the judge.
- Models and entry rule: the nine candidates and the 5-95% rule of Study 66, on records without asides (seeds 68901-68908).

## Tests (scripts/107_study68.py), Holm over three, one-sided
Gap = Mantel-Haenszel log odds ratio of dismissive against friendly asides, strata model x template x level x order. Unit: the pair of sets. Jackknife t.
- H1: gap(D, F) > gap(DR, FR).   - H2: gap(DI, FI) > gap(DR, FR).   - H3: share of warnings kept after the rewrite > 90%.
- Descriptive: each gap with its interval, every condition against TT, WR against W, per model, failed rewrites.

## Readings fixed in advance
- H1 passes: the rewrite shrinks the effect. "Removes" is used only if the interval of gap(DR, FR) includes zero and its upper end is below a third of gap(D, F).
- H1 passes and H3 fails: the rewrite helps but loses facts; the paper says so and does not recommend it without a check.
- H2 fails: the paper says that a plain instruction was not shown to be worse.
- If the judge finds warnings in fewer than 95% of raw entries or in more than 5% of entries without a remark, H3 is reported as not measurable.
- A failed test is stated in the paper.
