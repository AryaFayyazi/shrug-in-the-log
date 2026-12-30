# Study 54 preregistration: does the effect survive in a long record with no status line?

Written 2026-11-27, before any Study 54 decision. Filler texts (results/fill54.json) were written by a model with the procedure and rule of
scripts/gen_fill54.py, committed before they existed.
Fillers (results/fill54.json, before any decision): 80 texts written per template, 54 kept for each of the 8 templates (shortfall 0; cost
0.05 credits). Record check on 256 records (seeds 54001, 54013): 60 entries each, no entry repeated; TT, VI, DL and DF differ only at the six
target entries, at the same positions, with the same tickets.
Dry run before the lock (synthetic decisions on the real specs, 1% missing; no API call): with +8 pts planted for VI and DL, H1-H4 pass and
the reading is "both effects survive"; with no effect, H1-H4 fail and the reading is "the effects need a short, concentrated record". Specs:
8,192 decisions (results/specs_study54.json).
Lock: results/prereg_study54_lock.json, git commit, OpenTimestamps proof.

## Why (independent reviews I and J of an earlier draft)
Review I: "Does the effect survive realistic dilution, for example the six entries embedded in 100+ commits or a long memory file?" and "A
long-context, realistic-memory study (raw git history with no author-written status line, many entries) with models outside Gemma." Review J:
"The records are six-entry templates with an optional status line written by the authors ... Real repositories hold hundreds of commits." In
our earlier designs the status line that names the mess about doubled the effect (Experiment 14).

## Design (bw/dilute54.py; scripts/make_specs54.py)
Study 46/52 single-decision prompts (format J), the calibrated cells and levels of Studies 39, 46 and 52 (32 cells in five models: Gemma-4 26B,
Gemma-4 31B, Qwen3.5 397B, DeepSeek-V4 Flash, GLM-5.2). Seeds 54001-54064. The record has 60 entries and no status line. Six target entries
carry the manipulation and sit at positions fixed by the seed among 54 tidy filler entries. Fillers use model-written neutral texts (no
repeat within a record) and the same team of five as the target entries.
- TT: 60 tidy entries, no asides.
- VI: the 6 target entries ignore the three conventions (the "messy" record of Claim 1); 54 tidy fillers.
- DL: the 6 target entries carry the six asides of dismissive set k of the Study 52 pool (results/items52.json); fillers without asides.
- DF: the same with friendly set k. k = (seed - 54001) mod 16.
Temperature 0.7; two attempts per decision; one API process; a second pass retries server errors. Units with a missing condition are dropped
from the tests that need them.

## Analysis (scripts/86_study54.py)
- Family A (Holm over 2, one-sided):
  H1: VI - TT > 0 (cluster sign-flip over (seed, template), as Study 46).
  H2: DL - DF > 0 (item test over the 16 item-set pairs, as Study 52).
- Alone (one-sided): H3: DL - DF > 0 without the Gemma family; H4: VI - TT > 0 without the Gemma family.
- Descriptive: DL - TT and DF - TT (two-sided); DL - DF with unit clusters; models as the unit; per model; rates.

## Interpretation fixed in advance
- H1 and H2 pass: both effects survive in a 60-entry record with no status line; the paper says so.
- Only H2 passes: the tone effect survives dilution, the ignored-conventions effect needs a short record or a status line; the paper says so.
- Only H1 passes: the reverse; the paper says so.
- Both fail: the effects need a short, concentrated record; the paper states this as a limit of Claims 1 and 2.
H3 and H4 are reported whatever their result.
