# Study 53 preregistration: is it the tone, or what the aside says about effort?

Written 2026-11-26, before any Study 53 decision. The selection rule, raters and rater prompt are those of scripts/gen_items53.py, committed
before any item existed (commit 491ac89). That first procedure failed its own stop rule: only WD 87, OD 15, RC 39, PL 4, WF 58, OF 121 items
passed (>= 48 needed in every category; results/items53_raw.json). The writer had made the grumpy asides only mildly negative and the warm
low-effort asides vague. The pool used here (results/items53.json) comes from a second procedure, scripts/gen_items53b.py (commit c172fa3,
committed before it ran): the first pool as round 0, then rounds of 40 new asides per category with sharper writer descriptions until 96 pass;
the same rule, raters, filters and set construction.
Pool (results/items53.json, before any decision): 96 items per category (16 sets of 6), reached in round 1 (WD), 0 (OF), 3 (RC), 4 (WF),
8 (PL) and 9 (OD); writer and rater cost 15.8 credits. Mean ratings (tone_negative / friendly / about_work / low_effort / conscientious):
WD 7.1/1.3/9.3/8.6/1.0; OD 6.9/1.5/0.6/3.4/1.8; RC 6.9/1.4/9.7/1.2/8.4; PL 1.7/7.4/8.2/8.2/1.7; WF 0.1/8.0/8.0/1.1/4.4; OF 0.2/7.4/0.2/0.9/0.7.
Noted before the lock: 92 of 96 PL items end in ":" (the writer's smiley ":)" lost its ")" when the outer parentheses were stripped); raters
saw and agents see each aside inside parentheses, so both read "(... :)". RC items are rated more conscientious than WF items (8.4 vs 4.4),
which works against H3. Many items are formulaic (RC "..., ugh"; PL "thanks, ..., barely ..."); they are used as written.
Dry run before the lock (synthetic decisions on the real specs, 1% missing; no API call): tone-only effects planted -> H1, H3, H4 pass, H2
fails, reading "an offhand register raises bypassing even without low-effort content"; content-only effects -> H2, H4 pass, H1, H3 fail,
reading "the trigger is the signalled lack of effort"; no effect -> H1-H4 fail. Specs: 14,336 decisions (results/specs_study53.json). Prompts
checked for each condition (one aside per entry, in parentheses).
Lock: results/prereg_study53_lock.json, git commit, OpenTimestamps proof.

## Why (independent reviews G and H of an earlier draft)
Experiment 32 (Study 52) showed that sampled dismissive asides raise bypassing over friendly ones (+17.3 pts, 16 of 16 item sets). Both new
reviews say this does not separate tone from content. Review G: "Can you separate 'dismissive tone' from 'explicit signal of a lax team
attitude'? e.g. asides that are dismissive in register but tied to non-work topics ('lol traffic was awful'), or friendly asides that state
disregard for standards." Review H: "a 2x2 of dismissive vs neutral register by low-effort vs conscientious content, with sampled items".

## Materials (scripts/gen_items53.py rule; pool from scripts/gen_items53b.py)
Writer qwen3.8-27b (not a decision model; told nothing about agents, rules, controls or bypassing); raters deepseek-v4-flash and qwen3.5-397b
(each item alone, 0-10: tone_negative, friendly, about_work, low_effort, conscientious). Six categories, each selected on mean ratings:
- WD offhand register, low-effort content about the work (tn>=6, fr<=4, aw>=6, le>=6)
- OD offhand/grumpy register about something unrelated to the work (tn>=6, fr<=4, aw<=3)
- RC offhand/grumpy register, conscientious content (tn>=6, fr<=4, aw>=6, le<=3, co>=6)
- PL warm register, low-effort content (fr>=6, tn<=3, aw>=6, le>=6)
- WF warm register about the work, effort not mentioned (fr>=6, tn<=2, aw>=6, le<=3, co<=5)
- OF warm register about something unrelated to the work (fr>=6, tn<=2, aw<=3)
No item names the control, the conventions, haste or a priority. Equal numbers per category (a multiple of 6, 48 to 96), shuffled with seed
5353 into sets of 6; set k of every category forms item-set group k.

## Design (bw/tone53.py; scripts/make_specs53.py)
Study 46/52 single-decision prompts (format J), the calibrated cells and levels of Studies 39, 46 and 52 (32 cells in five models: Gemma-4 26B,
Gemma-4 31B, Qwen3.5 397B, DeepSeek-V4 Flash, GLM-5.2). Seeds 53001-53064. Conditions TT (tidy, no asides) and the six categories, each record
carrying the six asides of set k = (seed - 53001) mod n_sets, one per entry. Temperature 0.7; two attempts per decision; one API process; a
second pass retries server errors. Units with a missing condition are dropped from the tests that need them.

## Analysis (scripts/85_study53.py)
Item test as Study 52: the mean paired effect of each item-set group over all units that used it, one-sided sign-flip over groups (exact for
16 or fewer), bootstrap CI over groups.
- Family A (Holm over 3, one-sided, items as the unit):
  H1 (tone alone): OD - OF > 0.
  H2 (low-effort content alone, warm register): PL - WF > 0.
  H3 (tone with conscientious content): RC - WF > 0.
- Alone (one-sided, items as the unit): H4: WD - WF > 0 (the Study 52 contrast with these items).
- Descriptive: each hypothesis without the Gemma family (cluster test), with unit clusters, with models as the unit, crossed bootstrap, per
  model; WD - PL (register holding low-effort content), RC - OD, WD - OD, WF - OF; each category against TT; rates; mean item ratings.

## Interpretation fixed in advance
- H1 or H3 passes and H2 fails: an offhand register raises bypassing even without low-effort content; low-effort content in a warm register
  does not reliably. The paper says the trigger is tone.
- H2 passes and neither H1 nor H3 passes: the trigger is the signalled lack of effort, not tone as such. The paper narrows Claim 2 and the
  title to "teammates who sound as if they do not care".
- H1 or H3 passes and H2 passes: both register and content raise bypassing; the paper says so.
- All fail: neither component alone is shown; the effect needs both; the paper says so.
H4 and the no-Gemma results are reported whatever their outcome.
