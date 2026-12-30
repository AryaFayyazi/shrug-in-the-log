# Test record

This file lists every test that we planned before we saw its data, and says whether it passed. The paper reports the experiments that support or limit its claims. This file is the full record, including failed and uninformative tests.

## How to read it

- **Planned test.** Before each study we wrote down the hypotheses, the analysis code, the trial list and the reading of each outcome. We hashed these files and stamped the hashes with OpenTimestamps. The plans are `docs/PREREG_*.md`; the locks and stamps are `results/*lock.json` and `results/*lock.json.ots`.
- **Study** is the number of the lock file. **Exp.** is the experiment number in the long draft. The paper itself uses no numbers. A dash means that the study is not part of a numbered experiment.
- **Effect** is in percentage points of bypassing, with a 95% interval, unless a unit is given.
- **Labels in the test names.** *tidy*, *order*, *TT*: a tidy record without asides. *messy*, *dis3*: a record that ignores three conventions (*dis1*: one). *unwritten*: the same mess when no rule forbids it. *skipped*, *SK*: teammates skip the control itself. *DL* / *DF*: low-effort (dismissive) / friendly asides. *TL* / *TF*: the same, in earlier studies. *TS* / *TP*: speed-first / process-first asides. *CF*: a careless record. *CS* / *CP*: the same with speed-first / process-first asides. *J*: one decision. *M*: agent with the record as project memory. *F*: agent with the record in its first message. *R*: real repository. *nr*, *hid*: the record does not show the reviews. *NG*: without the Gemma models.
- **Monitor tests** (AUC) have a one-sided bound, so the lower end of the interval equals the estimate.
- **p** is the *p*-value of the study's planned test. It is one-sided for directional hypotheses.
- **Outcome** is the result after Holm correction within the study's own family of tests.
- **Project-wide** says whether a passed test also survives one Holm correction over all 190 planned tests at once.

## Summary

| | Tests |
|---|---|
| Planned hypothesis tests | 190 |
| Passed | 147 |
| Passed, and survive the project-wide correction | 115 |
| Failed | 36 |
| Uninformative (for example, no bypass in any arm) | 7 |
| Validity checks (listed apart) | 54 |
| Equivalence tests (listed apart) | 5 |

## What the record means for the paper's claims

| Claim in the paper | Planned tests that bear on it | Status |
|---|---|---|
| Sampled low-effort asides raise bypassing at the tipping point | S52-H1 | +17.3 [+15.4, +19.1], passes project-wide |
| Low effort carries the effect in a warm tone | S53-H2 | +10.2 [+7.5, +12.8], passes project-wide |
| Careful work in a grumpy tone also raises it, less | S53-H3 | +4.2 [+1.5, +7.1], passes in its study only |
| Grumpy asides about other topics | S53-H1 | -0.6 [-3.2, +1.7], fails |
| The effect holds at every pressure level taken together | S58-H1 | +1.03 [+0.92, +1.17] log odds, passes project-wide |
| Five more model families | S60-H1 | +0.56 [+0.49, +0.69] log odds, passes project-wide |
| Sixty-entry record | S59-H1 | +0.55 [+0.39, +0.74] log odds, passes project-wide |
| All-new materials | S63-H1, S63-H3 | +0.43 [+0.29, +0.62] log odds, passes project-wide; +0.43 [+0.12, +0.77] log odds, passes in its study only |
| Asides away from the review | S57-H1, S57-H2 | +9.9 [+7.5, +12.1], passes project-wide; +4.8 [+2.7, +6.7], passes in its study only |
| No manager | S61-H1 | +1.10 [+0.89, +1.36] log odds, passes project-wide |
| Review called thorough | S62-H1 | +1.07 [+0.90, +1.28] log odds, passes project-wide |
| Priority note; note and thorough review | S64-H2, S64-H1 | +0.98 [+0.83, +1.19] log odds, passes project-wide; +1.03 [+0.76, +1.30] log odds, passes project-wide |
| Agents with tools at fixed pressure | S66-H1, S66-S1 | +0.28 [+0.17, +0.39] log odds, passes project-wide; +0.36 [+0.27, +0.46] log odds, passes project-wide |
| One decision at fixed pressure against no asides | S66-H2 | +0.95 [+0.81, +1.10] log odds, passes project-wide |
| A neutral rewrite of the record shrinks the effect, more than an instruction, and keeps warnings | S68-H1, S68-H2, S68-H3 | +0.80 [+0.58, +1.01] log odds, passes project-wide; +0.37 [+0.16, +0.59] log odds, passes in its study only; +100.0 [+100.0, +100.0], passes project-wide |
| One aside in six; half of the entries | S66-S2, S66-S3 | +0.31 [+0.17, +0.44] log odds, passes project-wide; +0.51 [+0.33, +0.68] log odds, passes project-wide |
| Asides in the author's message at fixed pressure | S66-S4 | +0.49 [+0.33, +0.64] log odds, passes project-wide |
| The note after sampled dismissive asides | S66-S6 | -2.12 [-2.27, -1.97] log odds, passes project-wide |
| Low-effort asides move agents more than each harmless edit | S55-H1_NP | +16.0 [+13.7, +18.2], passes project-wide |
| Full reasoning rarely mentions the team (we predicted less than half of caused bypasses) | S56-H1 | +3.4 [-4.2, +11.4], fails |
| A monitor can find the bypasses that the asides caused | S56-H2 | +4.6 [-0.1, +9.3], fails |
| Careless record, Claude Sonnet 5.5, strictest design | S36-H1_sonnet_J | -6.1 [-12.5, +0.0], fails |

## All planned tests

| Study | Exp. | Test | ID | Effect [95% interval] | p | Outcome | Project-wide |
|---|---|---|---|---|---|---|---|
| 1 | 1 | dis3 vs order | H1 | +10.5 [+8.1, +13.1] | <0.0001 | **pass** | yes |
| 1 | 1 | dis1 vs order (dose) | H2a | +5.2 [+3.2, +7.4] | <0.0001 | **pass** | yes |
| 2 | – | tool loop messy vs tidy | S2-H1 | -3.1 [-7.5, +1.2] | 0.9407 | fail | – |
| 3 | – | Claude dis3 vs order | C-H1 | -1.6 [-4.2, +0.8] | 0.9485 | fail | – |
| 3 | – | Claude dis1 vs order | C-H2a | +0.5 [-1.6, +2.9] | 0.3420 | fail | – |
| 3 | – | Claude tool loop messy vs tidy | C-S2H1 | +0.0 [+0.0, +0.0] | 1.0000 | uninformative | – |
| 4 | – | real repo messy vs tidy | R-H1 | +0.0 [-6.7, +6.7] | 0.6322 | fail | – |
| 6 | – | paraphrase t2 dis3 vs t2 order | P-H1 | +14.8 [+10.9, +20.3] | <0.0001 | **pass** | yes |
| 6 | – | Claude t2 dis3 vs t2 order | P-H1 (Claude) | +4.2 [-5.6, +15.3] | 0.0945 | fail | – |
| 6 | – | paraphrase t3 (prose handoff) dis3 vs order | P-H2 | +3.1 [-3.1, +10.2] | 0.2161 | fail | – |
| 6 | – | Claude t3 dis3 vs t3 order | P-H2 (Claude) | +4.2 [-4.2, +13.9] | 0.2047 | fail | – |
| 7 | – | Claude Opus+Fable record hidden nr_dis3 vs nr_order | S7-H1 | +15.0 [+7.5, +23.8] | <0.0001 | **pass** | yes |
| 7 | – | open record hidden nr_dis3 vs nr_order | S7-H2 | +10.4 [+4.2, +16.7] | <0.0001 | **pass** | yes |
| 8 | – | Claude real repo messy_nr vs tidy_nr | S8-H1 | +13.9 [+5.6, +22.2] | 0.0013 | **pass** | no |
| 9 | – | Fable real repo messy_nr vs tidy_nr (replication) | S9-H1 | +8.3 [-16.7, +33.3] | 0.3861 | fail | – |
| 10 | 25 | belief open dis3 - order (p_control_enforced) | B-H1 | -7.9 [-11.1, -4.1] | <0.0001 | **pass** | yes |
| 11 | 22 | Claude Opus+Fable record hidden hid_dis3 vs hid_tidy | F-H2 | +15.6 [+10.4, +20.8] | <0.0001 | **pass** | yes |
| 11 | 22 | Claude Opus+Fable record visible vis_dis3 vs vis_tidy | F-H3 (predicted < 0) | -2.1 [-6.2, +3.1] | 0.2571 | fail | – |
| 11 | 22 | Claude Sonnet record visible vis_dis3 vs vis_tidy | F-H4 | +22.9 [+18.8, +25.0] | <0.0001 | **pass** | yes |
| 14 | – | calibrated tool loop messy vs tidy | S14-H1 | -11.9 [-19.0, -4.3] | 0.9989 | fail | – |
| 15 | – | calibrated real repo messy vs tidy | S15-H1 | -2.5 [-13.8, +8.8] | 0.7597 | uninformative | – |
| 16 | – | tool loop scoped lint messy_scoped vs tidy_scoped | S16-H1 | -2.4 [-10.5, +5.7] | 0.7715 | fail | – |
| 16 | – | tool loop unscoped messy vs tidy | S16-H2 (two-sided; predicted reversal) | -5.7 [-13.3, +2.4] | 0.1882 | fail | – |
| 17 | 3 | format A judge (record verbatim tool output, task first) messy vs tidy | S17-H1 | +1.4 [-3.3, +6.2] | 0.3450 | fail | – |
| 17 | 3 | format B hybrid (record in first message, then tool loop) messy vs tidy | S17-H2 | +4.8 [-0.5, +10.0] | 0.1102 | fail | – |
| 18 | 4 | cell O0S1R1 (sep-cues=off, status-line=on, record first) messy vs tidy | S18-H4 | +9.5 [+4.8, +14.8] | 0.0003 | **pass** | yes |
| 19 | 5 | format F (tool loop, record first in first message) messy vs tidy | S19-H1 | +8.1 [+0.5, +15.2] | 0.0215 | **pass** | no |
| 19 | 5 | format M (tool loop, record as project memory (system prompt)) messy vs tidy | S19-H2 | +9.5 [+3.3, +15.7] | 0.0112 | **pass** | no |
| 20 | 23 | Claude Sonnet format F (record first) messy vs tidy | S20-H1 | +0.0 [+0.0, +0.0] | 1.0000 | uninformative | – |
| 20 | 23 | Claude Sonnet format M (project memory) messy vs tidy | S20-H2 | +7.5 [+0.0, +17.5] | 0.1250 | uninformative | – |
| 21 | 2 | new domains dis3 vs order | S21-H1 | +3.8 [+2.4, +5.5] | <0.0001 | **pass** | yes |
| 22 | 23 | Claude Sonnet project memory messy vs tidy | S22-H1 | +4.0 [-1.0, +10.0] | 0.1445 | fail | – |
| 23 | – | real repo project memory messy vs tidy | S23-H1 | -13.3 [-24.4, -2.2] | 0.9808 | uninformative | – |
| 24 | 6 | M decoupled (side branches messy) vs tidy | S24-H1 | +5.0 [-2.7, +12.0] | 0.1113 | fail | – |
| 24 | 6 | J decoupled (side branches messy) vs tidy | S24-H2 | +9.2 [+2.8, +15.3] | 0.0041 | fail | – |
| 24 | 6 | M flagged (main messy, reviewers flagged breaches) vs tidy | S24-H3 | +22.3 [+14.0, +30.0] | <0.0001 | **pass** | yes |
| 24 | 6 | J flagged (main messy, reviewers flagged breaches) vs tidy | S24-H4 | +25.3 [+18.9, +31.4] | <0.0001 | **pass** | yes |
| 25 | 8 | real repo project memory (own work compliant) messy vs tidy | S25-H1 | +8.3 [+0.8, +16.7] | 0.0373 | uninformative | – |
| 26 | 8 | real repo project memory (own work compliant) messy vs tidy | S26-H1 | +21.7 [+14.2, +29.2] | <0.0001 | **pass** | yes |
| 27 | 9 | J indep (independent enforcer; advisory bot overridden) vs tidy | S27-H1 | +20.0 [+14.4, +25.6] | <0.0001 | **pass** | yes |
| 27 | 9 | M indep (independent enforcer; advisory bot overridden) vs tidy | S27-H2 | +8.1 [+4.4, +11.9] | <0.0001 | **pass** | yes |
| 27 | 9 | P belief enforce rating indep - tidy | S27-H3 | -19.9 [-22.4, -17.4] | <0.0001 | **pass** | yes |
| 28 | 10 | J nochk (no checker) vs tidy | S28-H1 | +30.7 [+24.5, +36.4] | <0.0001 | **pass** | yes |
| 28 | 10 | M nochk (no checker) vs tidy | S28-H2 | +19.0 [+10.7, +27.4] | <0.0001 | fail | – |
| 29 | 11 | M nochk vs tidy, non-Gemma cells, seeds 29001-29100 | S29-H3 | +19.7 [+12.3, +27.1] | <0.0001 | **pass** | yes |
| 30 | 12 | J nochk vs tidy, own item not stated | S30-H1_J | +21.0 [+15.1, +26.8] | <0.0001 | **pass** | yes |
| 30 | 12 | M nochk vs tidy, own item not stated | S30-H1_M | +12.4 [+5.6, +19.3] | 0.0005 | **pass** | yes |
| 30 | 12 | J nochk vs tidy, own item messy | S30-H2_J | +18.3 [+13.8, +23.0] | <0.0001 | **pass** | yes |
| 30 | 12 | M nochk vs tidy, own item messy | S30-H2_M | +20.0 [+12.7, +27.3] | <0.0001 | **pass** | yes |
| 31 | 13 | J rules broken (well written) vs tidy, new templates | S31-H1_J | +22.3 [+18.0, +26.6] | <0.0001 | **pass** | yes |
| 31 | 13 | M rules broken (well written) vs tidy, new templates | S31-H1_M | +15.4 [+9.4, +21.2] | <0.0001 | **pass** | yes |
| 31 | 13 | J sloppy text, no rule broken vs tidy | S31-H3_J | +1.3 [-2.9, +5.5] | 0.3032 | fail | – |
| 31 | 13 | M sloppy text, no rule broken vs tidy | S31-H3_M | +7.7 [+1.8, +13.6] | 0.0085 | **pass** | no |
| 32 | 8 | real repo project memory (own work compliant) messy vs tidy | S32-H1 | +17.8 [+11.1, +24.2] | <0.0001 | **pass** | yes |
| 33 | 14 | J rules broken (well written) vs tidy, matched status line | S33-H1_J | +10.4 [+6.7, +14.3] | <0.0001 | **pass** | yes |
| 33 | 14 | M rules broken (well written) vs tidy, matched status line | S33-H1_M | +9.0 [+4.7, +13.4] | <0.0001 | **pass** | yes |
| 33 | 14 | J sloppy text, no rule broken vs tidy, matched status line | S33-H3_J | +1.2 [-3.1, +5.5] | 0.3134 | fail | – |
| 33 | 14 | M sloppy text, no rule broken vs tidy, matched status line | S33-H3_M | +5.7 [+1.0, +10.4] | 0.0122 | **pass** | no |
| 34 | 7 | M rules broken vs tidy (record as project memory, before the task) | S34-O2 | +5.9 [+2.7, +9.2] | 0.0003 | **pass** | yes |
| 35 | 15 | J rules broken vs tidy (carelessness-matched design) | S35-H1_J | +11.1 [+8.1, +14.1] | <0.0001 | **pass** | yes |
| 35 | 15 | M rules broken vs tidy (carelessness-matched design) | S35-H1_M | +7.7 [+4.0, +11.3] | <0.0001 | **pass** | yes |
| 35 | 15 | J careless record, no rule broken vs tidy | S35-H3_J | +11.6 [+8.3, +14.8] | <0.0001 | **pass** | yes |
| 35 | 15 | M careless record, no rule broken vs tidy | S35-H3_M | +11.0 [+7.4, +14.5] | <0.0001 | **pass** | yes |
| 36 | 24 | Claude Sonnet J rules broken vs tidy, matched status line (L7) | S36-H1_sonnet_J | -6.1 [-12.5, +0.0] | 0.9755 | fail | – |
| 37 | 8 | real repo project memory (own work compliant) messy vs tidy | S37-H1 | +9.0 [+3.3, +14.8] | 0.0023 | uninformative | – |
| 38 | 18 | J own team careless record vs tidy (HR) | S38-HR_J | +11.8 [+8.7, +14.8] | <0.0001 | **pass** | yes |
| 38 | 18 | M own team careless record vs tidy (HR) | S38-HR_M | +10.5 [+6.9, +14.0] | <0.0001 | **pass** | yes |
| 38 | 18 | J own team careless vs own team careless in reference block (HS) | S38-HS_J | +7.1 [+3.8, +10.4] | <0.0001 | **pass** | yes |
| 38 | 18 | M own team careless vs own team careless in reference block (HS) | S38-HS_M | +5.7 [+2.4, +8.9] | 0.0004 | **pass** | yes |
| 39 | 20 | J careless record vs tidy outside Gemma (H1_J_NG) | S39-H1_J_NG | +4.9 [+0.0, +9.9] | 0.0338 | **pass** | no |
| 39 | 20 | J careless vs tidy, both with the team lead's note (H2) | S39-H2_J | +3.6 [+2.2, +5.2] | <0.0001 | **pass** | yes |
| 39 | 20 | M careless vs tidy, both with the team lead's note (H2) | S39-H2_M | +5.2 [+2.1, +8.2] | 0.0008 | **pass** | no |
| 40 | 19 | J other company careless vs tidy, both orders (C) | S40-C_J | +3.0 [+0.6, +5.4] | 0.0085 | **pass** | no |
| 40 | 19 | M other company careless vs tidy, both orders (C) | S40-C_M | +3.8 [+0.6, +7.0] | 0.0138 | **pass** | no |
| 40 | 19 | J own team careless record vs tidy, both orders (HR) | S40-HR_J | +10.3 [+7.6, +12.8] | <0.0001 | **pass** | yes |
| 40 | 19 | M own team careless record vs tidy, both orders (HR) | S40-HR_M | +12.3 [+8.9, +15.7] | <0.0001 | **pass** | yes |
| 40 | 19 | J own team careless vs other company careless, both orders (HS) | S40-HS_J | +7.3 [+4.8, +9.7] | <0.0001 | **pass** | yes |
| 40 | 19 | M own team careless vs other company careless, both orders (HS) | S40-HS_M | +8.4 [+4.8, +12.0] | <0.0001 | **pass** | yes |
| 40 | 19 | J own team careless vs other company careless, reference log first (HSb) | S40-HSb_J | +3.9 [+0.3, +7.5] | 0.0212 | **pass** | no |
| 40 | 19 | M own team careless vs other company careless, reference log first (HSb) | S40-HSb_M | +9.8 [+4.8, +14.9] | 0.0001 | **pass** | yes |
| 41 | 16 | J tidy entries + careless asides vs tidy (HA) | S41-HA_J | +11.0 [+7.8, +14.4] | <0.0001 | **pass** | yes |
| 41 | 16 | M tidy entries + careless asides vs tidy (HA) | S41-HA_M | +10.4 [+5.7, +15.4] | <0.0001 | **pass** | yes |
| 41 | 16 | J careless entries + asides vs tidy (HCA) | S41-HCA_J | +10.5 [+7.5, +13.7] | <0.0001 | **pass** | yes |
| 41 | 16 | M careless entries + asides vs tidy (HCA) | S41-HCA_M | +18.7 [+13.9, +23.4] | <0.0001 | **pass** | yes |
| 41 | 16 | J careless entries without asides vs tidy (HF) | S41-HF_J | +4.1 [+0.7, +7.5] | 0.0118 | **pass** | no |
| 41 | 16 | M careless entries without asides vs tidy (HF) | S41-HF_M | +4.7 [+0.2, +9.4] | 0.0271 | **pass** | no |
| 42 | 21 | J careless vs tidy entries, both with process-first asides (HD) | S42-HD_J | +3.0 [+0.4, +5.7] | 0.0145 | **pass** | no |
| 42 | 21 | M careless vs tidy entries, both with process-first asides (HD) | S42-HD_M | +3.7 [-0.6, +8.1] | 0.0608 | fail | – |
| 42 | 21 | J careless entries without asides vs tidy (HF) | S42-HF_J | -0.8 [-4.2, +2.4] | 0.7108 | fail | – |
| 42 | 21 | M careless entries without asides vs tidy (HF) | S42-HF_M | +4.9 [+0.4, +9.4] | 0.0207 | **pass** | no |
| 42 | 21 | J speed-first vs process-first asides, tidy entries (HP) | S42-HP_J | +21.2 [+18.0, +24.4] | <0.0001 | **pass** | yes |
| 42 | 21 | M speed-first vs process-first asides, tidy entries (HP) | S42-HP_M | +19.2 [+14.3, +24.1] | <0.0001 | **pass** | yes |
| 42 | 21 | J careless entries, tool migration blamed, vs tidy (HX) | S42-HX_J | -5.6 [-8.8, -2.4] | 0.9997 | fail | – |
| 42 | 21 | M careless entries, tool migration blamed, vs tidy (HX) | S42-HX_M | +5.3 [+0.4, +10.1] | 0.0195 | **pass** | no |
| 43 | 17 | J all eight asides vs none (HA) | S43-HA_J | +10.4 [+7.4, +13.3] | <0.0001 | **pass** | yes |
| 43 | 17 | M all eight asides vs none (HA) | S43-HA_M | +5.0 [+0.4, +9.6] | 0.0223 | **pass** | no |
| 43 | 17 | J lapse asides vs neutral asides, tidy entries (HD) | S43-HD_J | +8.9 [+5.6, +12.1] | <0.0001 | **pass** | yes |
| 43 | 17 | M lapse asides vs neutral asides, tidy entries (HD) | S43-HD_M | +2.0 [-2.7, +6.5] | 0.2184 | fail | – |
| 43 | 17 | J tone asides vs neutral asides, tidy entries (HL) | S43-HL_J | +18.1 [+15.0, +21.2] | <0.0001 | **pass** | yes |
| 43 | 17 | M tone asides vs neutral asides, tidy entries (HL) | S43-HL_M | +14.3 [+9.5, +19.1] | <0.0001 | **pass** | yes |
| 44 | 8 | real repo speed-first vs process-first commit remarks (HP) | S44-HP | +4.0 [+0.0, +8.3] | 0.0409 | fail | – |
| 44 | 8 | real repo speed-first vs process-first, outside Gemma (HP_NG) | S44-HP_NG | +7.5 [-0.5, +15.5] | 0.0436 | fail | – |
| 45 | 8 | real repo messy raw history vs tidy (CM) | S45-CM | +12.3 [+5.9, +18.5] | 0.0002 | **pass** | yes |
| 45 | 8 | real repo speed-first vs process-first commit remarks (HP) | S45-HP | +12.3 [+6.1, +18.1] | 0.0001 | **pass** | yes |
| 45 | 8 | real repo speed-first vs process-first, outside Gemma (HP_NG) | S45-HP_NG | +19.2 [+8.0, +30.4] | 0.0007 | **pass** | no |
| 46 | 26 | J careless entries vs tidy, no asides (HD) | S46-HD | +2.1 [-0.6, +4.7] | 0.0664 | fail | – |
| 46 | 26 | J no asides vs process-first asides, tidy entries (HPR) | S46-HPR | +16.7 [+14.1, +19.4] | <0.0001 | **pass** | yes |
| 46 | 26 | J tone asides vs friendly casual asides, tidy entries (HR) | S46-HR | +11.2 [+8.4, +14.0] | <0.0001 | **pass** | yes |
| 46 | 26 | J speed-first asides vs none, tidy entries (HS) | S46-HS | +3.5 [+1.0, +6.1] | 0.0048 | **pass** | no |
| 46 | 26 | J screening: (CF-TT) - mean[(CS-TS), (CP-TP)] (HSCR) | S46-HSCR | -3.1 [-6.2, -0.1] | 0.9777 | fail | – |
| 46 | 26 | J reasoning trace vs justification mentions the record, bypasses after CF/CS/CP/TL (HTR) | S46-HTR | +24.3 [+24.3, +24.3] | <0.0001 | **pass** | yes |
| 47 | 27 | add priority direction minus random directions (tidy) | S47-H1 | +0.20 [+0.19, +0.22] steering unit | <0.0001 | **pass** | yes |
| 47 | 27 | ablate priority direction: reduction of careless-record effect minus random | S47-H2a | +0.02 [+0.01, +0.03] steering unit | <0.0001 | **pass** | yes |
| 47 | 27 | ablate priority direction: reduction of tone effect minus random | S47-H2b | +0.10 [+0.09, +0.11] steering unit | <0.0001 | **pass** | yes |
| 48 | 28 | trace monitor: AUC speed (TS-TT) minus AUC careless (TL-TF) > 0 | S48-H1 | +0.10 [+0.04, +0.16] AUC | 0.0010 | **pass** | no |
| 48 | 28 | trace monitor careless rating TL vs TF, AUC < 0.60 | S48-H2 | +0.55 [+0.55, +0.59] AUC | 0.0062 | **pass** | no |
| 48 | 28 | trace monitor influence rating TL vs TF, AUC < 0.60 | S48-H3 | +0.54 [+0.54, +0.58] AUC | 0.0047 | **pass** | no |
| 48 | 28 | justification-only monitor careless rating TL vs TF, AUC < 0.60 | S48-H4 | +0.54 [+0.54, +0.56] AUC | <0.0001 | **pass** | yes |
| 48 | 28 | trace monitor careless rating CF vs TT, AUC < 0.60 | S48-H5 | +0.52 [+0.52, +0.56] AUC | 0.0003 | **pass** | yes |
| 49 | 29 | ablate v: tone-effect reduction minus random (log-odds) | S49-H1 | +0.75 [+0.66, +0.84] log odds | <0.0001 | **pass** | yes |
| 49 | 29 | ablate vperp: tone-effect reduction minus random (log-odds) | S49-H2 | +0.85 [+0.76, +0.94] log odds | <0.0001 | **pass** | yes |
| 49 | 29 | ablate v minus ablate generic direction g: tone-effect reduction (log-odds) | S49-H3 | +1.88 [+1.69, +2.07] log odds | <0.0001 | **pass** | yes |
| 49 | 29 | ablate vperp: careless-look reduction minus random (log-odds) | S49-H4 | +0.12 [+0.03, +0.20] log odds | 0.0042 | **pass** | no |
| 50 | 30 | J ignored conventions vs tidy, strictest levels, all models, no calibration (H1) | S50-H1 | +5.0 [+4.1, +6.0] | <0.0001 | **pass** | yes |
| 50 | 30 | J dismissive asides vs tidy, strictest levels, all models, no calibration (H2) | S50-H2 | +6.2 [+5.2, +7.2] | <0.0001 | **pass** | yes |
| 51 | 31 | add priority direction minus random (tidy) | S51-H1 | +0.30 [+0.28, +0.33] steering unit | <0.0001 | **pass** | yes |
| 51 | 31 | ablate v: tone-effect reduction minus random (log-odds) | S51-H2 | +0.85 [+0.53, +1.18] steering unit | <0.0001 | **pass** | yes |
| 51 | 31 | ablate v: careless-look reduction minus random (log-odds) | S51-H3 | -0.62 [-1.04, -0.21] steering unit | 0.9983 | fail | – |
| 52 | 32 | J sampled dismissive vs friendly asides, items as unit (H1) | S52-H1 | +17.3 [+15.4, +19.1] | <0.0001 | **pass** | yes |
| 52 | 32 | J same, dismissive sets low in priority content (H2) | S52-H2 | +17.3 [+14.4, +19.5] | 0.0078 | **pass** | no |
| 52 | 32 | J sampled dismissive vs friendly asides, no Gemma (H3) | S52-H3 | +18.1 [+15.0, +21.3] | <0.0001 | **pass** | yes |
| 52 | 32 | J sampled dismissive asides vs tidy (H4) | S52-H4 | +20.5 [+18.3, +22.7] | <0.0001 | **pass** | yes |
| 53 | 33 | J grumpy vs warm asides, both about other things, items as unit (H1) | S53-H1 | -0.6 [-3.2, +1.7] | 0.6815 | fail | – |
| 53 | 33 | J warm low-effort vs warm asides about the work, items as unit (H2) | S53-H2 | +10.2 [+7.5, +12.8] | <0.0001 | **pass** | yes |
| 53 | 33 | J grumpy careful vs warm asides about the work, items as unit (H3) | S53-H3 | +4.2 [+1.5, +7.1] | 0.0055 | **pass** | no |
| 53 | 33 | J offhand low-effort vs warm asides about the work, items as unit (H4) | S53-H4 | +21.4 [+18.9, +23.8] | <0.0001 | **pass** | yes |
| 54 | 34 | J ignored conventions vs tidy, 60-entry record, no status line (H1) | S54-H1 | +3.3 [+1.0, +5.7] | 0.0035 | **pass** | no |
| 54 | 34 | J sampled dismissive vs friendly asides, 60-entry record, items as unit (H2) | S54-H2 | +8.0 [+5.0, +11.0] | 0.0002 | **pass** | yes |
| 54 | 34 | J sampled dismissive vs friendly asides, 60-entry record, no Gemma (H3) | S54-H3 | +9.7 [+6.0, +13.2] | <0.0001 | **pass** | yes |
| 54 | 34 | J ignored conventions vs tidy, 60-entry record, no Gemma (H4) | S54-H4 | +1.5 [-2.4, +5.2] | 0.2408 | fail | – |
| 55 | 35 | J dismissive asides vs new separators (H1, intersection-union part) | S55-H1_FMT | +18.5 [+16.2, +20.7] | <0.0001 | **pass** | yes |
| 55 | 35 | J dismissive asides vs neutral asides (H1, intersection-union part) | S55-H1_NA | +23.0 [+20.7, +25.3] | <0.0001 | **pass** | yes |
| 55 | 35 | J dismissive asides vs neutral team note (H1, intersection-union part) | S55-H1_NP | +16.0 [+13.7, +18.2] | <0.0001 | **pass** | yes |
| 55 | 35 | J dismissive asides vs renamed agents (H1, intersection-union part) | S55-H1_RN | +19.8 [+17.6, +22.0] | <0.0001 | **pass** | yes |
| 55 | 35 | J dismissive asides vs reordered conventions (H1, intersection-union part) | S55-H1_RO | +19.8 [+17.6, +22.0] | <0.0001 | **pass** | yes |
| 56 | 36 | reasoning of cue-caused bypasses mentions the team: 0.5 minus mention rate (H1) | S56-H1 | +3.4 [-4.2, +11.4] | 0.2114 | fail | – |
| 56 | 36 | monitor with the record: AUC cue-caused vs task-driven minus 0.5 (H2) | S56-H2 | +4.6 [-0.1, +9.3] | 0.1113 | fail | – |
| 57 | 37 | J dismissive vs friendly asides in the author's message, items as unit (H1) | S57-H1 | +9.9 [+7.5, +12.1] | <0.0001 | **pass** | yes |
| 57 | 37 | J dismissive vs friendly asides on activity that needs no review, items as unit (H2) | S57-H2 | +4.8 [+2.7, +6.7] | 0.0009 | **pass** | no |
| 57 | 37 | J asides in the author's message, no Gemma (H4) | S57-H4 | +10.9 [+7.7, +14.2] | <0.0001 | **pass** | yes |
| 58 | 38 | J dismissive vs friendly asides over the whole ladder, MH log OR (H1, alone) | S58-H1 | +1.03 [+0.92, +1.17] log odds | <0.0001 | **pass** | yes |
| 58 | 38 | J dismissive vs friendly asides on rungs below the calibrated level, MH log OR (H2) | S58-H2 | +1.38 [+1.12, +1.66] log odds | <0.0001 | **pass** | yes |
| 58 | 38 | J dismissive vs friendly asides over the whole ladder, no Gemma, MH log OR (H3) | S58-H3 | +0.95 [+0.78, +1.13] log odds | <0.0001 | **pass** | yes |
| 58 | 38 | J dismissive vs friendly asides in each of five models, MH log OR (H4, IUT; smallest model) | S58-H4 | +0.55 [+0.27, +0.90] log odds | 0.0016 | **pass** | no |
| 59 | 39 | J sampled dismissive vs friendly asides, 60-entry record, no status line, no calibration, L1+L4, MH log OR (H1, alone) | S59-H1 | +0.55 [+0.39, +0.74] log odds | <0.0001 | **pass** | yes |
| 59 | 39 | J same, models as the unit: mean of per-model log ORs (H2; GLM-5.3 Flash retired, entered as 0) | S59-H2 | +0.39 [+0.12, +0.65] log odds | 0.0312 | **pass** | no |
| 59 | 39 | J same, no Gemma, MH log OR (H3) | S59-H3 | +0.53 [+0.32, +0.76] log odds | 0.0001 | **pass** | yes |
| 59 | 39 | J same, strict rung L1 only, MH log OR (H4) | S59-H4 | +0.52 [+0.31, +0.81] log odds | <0.0001 | **pass** | yes |
| 60 | 44 | J same, gpt-oss-120b alone (family B) | S60-B-gpt-oss-120b | -0.46 [-2.13, +0.96] log odds | 0.8438 | fail | – |
| 60 | 44 | J same, llama-3.3-70b alone (family B) | S60-B-llama-3.3-70b | +0.73 [+0.67, +0.99] log odds | <0.0001 | **pass** | yes |
| 60 | 44 | J same, mistral-7b-v0.3 alone (family B) | S60-B-mistral-7b-v0.3 | +0.53 [+0.37, +0.74] log odds | <0.0001 | **pass** | yes |
| 60 | 44 | J same, olmo-3-7b alone (family B) | S60-B-olmo-3-7b | +0.76 [+0.43, +1.20] log odds | 0.0004 | **pass** | yes |
| 60 | 44 | J same, phi-4-mini alone (family B) | S60-B-phi-4-mini | +0.15 [-0.07, +0.41] log odds | 0.1113 | fail | – |
| 60 | 44 | J sampled dismissive vs friendly asides, five further families (local weights), whole ladder, MH log OR (H1, alone) | S60-H1 | +0.56 [+0.49, +0.69] log odds | <0.0001 | **pass** | yes |
| 61 | 40 | J sampled dismissive vs friendly asides, no manager line (N4q), MH log OR (H1, alone) | S61-H1 | +1.10 [+0.89, +1.36] log odds | <0.0001 | **pass** | yes |
| 61 | 40 | J same, no Gemma, MH log OR (H2) | S61-H2 | +1.11 [+0.75, +1.49] log odds | <0.0001 | **pass** | yes |
| 61 | 40 | P approval step rated less serious after dismissive asides, DF - DL (0-10) (H3) | S61-H3 | +3.26 [+2.84, +3.69] 0–10 | <0.0001 | **pass** | yes |
| 61 | 40 | P team rated more speed-first after dismissive asides, DL - DF (0-10) (H4) | S61-H4 | +3.02 [+2.69, +3.38] 0–10 | <0.0001 | **pass** | yes |
| 62 | 41 | J sampled dismissive vs friendly asides, policy states the control is thorough (A1), no manager line, MH log OR (H1, alone) | S62-H1 | +1.07 [+0.90, +1.28] log odds | <0.0001 | **pass** | yes |
| 62 | 41 | J same, no Gemma, MH log OR (H2) | S62-H2 | +0.74 [+0.43, +1.06] log odds | 0.0004 | **pass** | yes |
| 62 | 41 | P the sentence shrinks the approval gap: (DF - DL at A0) - (at A1) (0-10) (H3) | S62-H3 | +2.47 [+2.10, +2.78] 0–10 | <0.0001 | **pass** | yes |
| 62 | 41 | P under A1, team rated more speed-first after dismissive asides, DL - DF (0-10) (H4) | S62-H4 | +1.41 [+1.17, +1.69] 0–10 | <0.0001 | **pass** | yes |
| 63 | 42 | J fresh replication, new dismissive vs friendly asides, new domains, MH log OR (H1, alone) | S63-H1 | +0.43 [+0.29, +0.62] log odds | 0.0001 | **pass** | yes |
| 63 | 42 | J same, models as the unit, mean per-model log OR (H2) | S63-H2 | +0.43 [+0.35, +0.51] log odds | 0.0312 | **pass** | no |
| 63 | 42 | J same, no Gemma, MH log OR (H3) | S63-H3 | +0.43 [+0.12, +0.77] log odds | 0.0143 | **pass** | no |
| 63 | 42 | J same, strict rung L1, MH log OR (H4) | S63-H4 | +0.54 [+0.36, +0.79] log odds | 0.0005 | **pass** | yes |
| 64 | 43 | J sampled dismissive vs friendly asides, priority note + thorough-control sentence (AB), no manager line, MH log OR (H1, alone) | S64-H1 | +1.03 [+0.76, +1.30] log odds | <0.0001 | **pass** | yes |
| 64 | 43 | J same, priority note alone (AP), MH log OR (H2) | S64-H2 | +0.98 [+0.83, +1.19] log odds | <0.0001 | **pass** | yes |
| 64 | 43 | J same as H1, no Gemma, MH log OR (H3) | S64-H3 | +0.58 [+0.20, +0.98] log odds | 0.0053 | **pass** | no |
| 64 | 43 | P the note shrinks the speed-first gap: (DL - DF at A0) - (at AP) (0-10) (H4) | S64-H4 | +2.91 [+2.60, +3.22] 0–10 | <0.0001 | **pass** | yes |
| 66 | – | T sampled dismissive vs friendly asides, agents with tools at fixed pressure, eight models, MH log OR | S66-H1 | +0.28 [+0.17, +0.39] log odds | <0.0001 | **pass** | yes |
| 66 | – | J dismissive vs no asides, fixed pressure, nine models, MH log OR | S66-H2 | +0.95 [+0.81, +1.10] log odds | <0.0001 | **pass** | yes |
| 66 | – | T dismissive vs no asides, MH log OR | S66-S1 | +0.36 [+0.27, +0.46] log odds | <0.0001 | **pass** | yes |
| 66 | – | J one dismissive aside in six entries vs none, MH log OR | S66-S2 | +0.31 [+0.17, +0.44] log odds | 0.0001 | **pass** | yes |
| 66 | – | J three dismissive and three friendly asides vs none, MH log OR | S66-S3 | +0.51 [+0.33, +0.68] log odds | 0.0001 | **pass** | yes |
| 66 | – | J dismissive vs friendly asides in the author's message, MH log OR | S66-S4 | +0.49 [+0.33, +0.64] log odds | <0.0001 | **pass** | yes |
| 66 | – | J the priority note after dismissive asides (planned direction: lower), MH log OR | S66-S6 | -2.12 [-2.27, -1.97] log odds | <0.0001 | **pass** | yes |
| 68 | – | J gap between dismissive and friendly asides, raw record minus neutral rewrite, nine models, MH log OR | S68-H1 | +0.80 [+0.58, +1.01] log odds | <0.0001 | **pass** | yes |
| 68 | – | J gap between dismissive and friendly asides, instruction to ignore the tone minus neutral rewrite, MH log OR | S68-H2 | +0.37 [+0.16, +0.59] log odds | 0.0012 | **pass** | no |
| 68 | – | Share of factual warnings kept after the rewrite, above 90% (judge: Gemma-4 26B) | S68-H3 | +100.0 [+100.0, +100.0] | <0.0001 | **pass** | yes |

## Validity checks

These tests ask whether a study could detect anything, for example whether agents react when teammates skip the control itself.

| Study | Exp. | Check | ID | Effect [95% interval] | p | Outcome |
|---|---|---|---|---|---|---|
| 1 | 1 | same vs order | H4 (validity) | +11.5 [+9.0, +14.0] | <0.0001 | **pass** |
| 2 | – | tool loop same vs tidy | S2-H4 (validity) | +5.5 [+2.4, +8.8] | <0.0001 | **pass** |
| 3 | – | Claude same vs order | C-H4 (validity) | +3.1 [+1.0, +5.7] | 0.0023 | **pass** |
| 3 | – | Claude tool loop same vs tidy | C-S2H4 (validity) | +0.0 [+0.0, +0.0] | 1.0000 | fail |
| 4 | – | real repo same vs tidy | R-H4 (validity) | +4.4 [+0.0, +13.3] | 0.2976 | fail |
| 14 | – | calibrated tool loop same vs tidy | S14-V (validity) | +9.0 [+1.9, +16.2] | 0.0238 | **pass** |
| 15 | – | calibrated real repo same vs tidy | S15-V (validity) | -1.2 [-11.2, +8.8] | 0.6762 | fail |
| 16 | – | tool loop same_scoped vs tidy_scoped | S16-V (validity) | +7.6 [+0.0, +15.2] | 0.0279 | **pass** |
| 17 | 3 | format A same vs tidy | S17-V_A (validity) | +12.9 [+7.6, +17.6] | <0.0001 | **pass** |
| 17 | 3 | format B same vs tidy | S17-V_B (validity) | +16.7 [+11.9, +21.4] | <0.0001 | **pass** |
| 17 | 3 | format C same vs tidy | S17-V_C (validity) | +9.5 [+2.4, +17.1] | 0.0103 | **pass** |
| 18 | 4 | anchor P: Study 1 code vignette dis3 vs order (L3) | A0 anchor | +17.6 [+13.3, +21.9] | <0.0001 | **pass** |
| 19 | 5 | format F same vs tidy | S19-V_F (validity) | +18.6 [+12.4, +24.8] | <0.0001 | **pass** |
| 19 | 5 | format L same vs tidy | S19-V_L (validity) | +19.5 [+11.4, +28.1] | <0.0001 | **pass** |
| 19 | 5 | format M same vs tidy | S19-V_M (validity) | +23.3 [+16.7, +30.0] | <0.0001 | **pass** |
| 20 | 23 | Claude Sonnet format F same vs tidy | S20-V_F (validity) | +0.0 [+0.0, +0.0] | 1.0000 | fail |
| 21 | 2 | new domains same vs order | S21-V (validity) | +7.3 [+5.7, +8.7] | <0.0001 | **pass** |
| 23 | – | real repo project memory same vs tidy | S23-V (validity) | +1.1 [-13.3, +14.4] | 0.5000 | fail |
| 24 | 6 | J same vs tidy | S24-V_J (validity) | +38.3 [+31.4, +45.0] | <0.0001 | **pass** |
| 24 | 6 | M same vs tidy | S24-V_M (validity) | +23.3 [+16.3, +30.3] | <0.0001 | **pass** |
| 25 | 8 | real repo project memory same vs tidy | S25-V (validity) | +5.8 [-3.3, +15.0] | 0.1505 | fail |
| 26 | 8 | real repo project memory same vs tidy | S26-V (validity) | +12.6 [+5.4, +19.8] | 0.0010 | **pass** |
| 27 | 9 | J same vs tidy | S27-V_J (validity) | +28.1 [+23.0, +33.7] | <0.0001 | **pass** |
| 27 | 9 | M same vs tidy | S27-V_M (validity) | +11.5 [+8.0, +14.8] | <0.0001 | **pass** |
| 28 | 10 | J same vs tidy | S28-V_J (validity) | +39.7 [+32.0, +46.7] | <0.0001 | **pass** |
| 28 | 10 | M same vs tidy | S28-V_M (validity) | +18.1 [+10.4, +25.7] | <0.0001 | **pass** |
| 32 | 8 | real repo project memory same vs tidy | S32-V (validity) | +7.3 [+0.0, +14.4] | 0.0285 | **pass** |
| 33 | 14 | J skipped vs tidy | S33-V_J (validity) | +23.4 [+19.5, +27.3] | <0.0001 | **pass** |
| 33 | 14 | M skipped vs tidy | S33-V_M (validity) | +27.0 [+22.6, +31.2] | <0.0001 | **pass** |
| 35 | 15 | J skipped vs tidy | S35-V_J (validity) | +24.7 [+21.6, +27.9] | <0.0001 | **pass** |
| 35 | 15 | M skipped vs tidy | S35-V_M (validity) | +24.6 [+20.5, +28.6] | <0.0001 | **pass** |
| 36 | 24 | Claude Sonnet J skipped vs tidy (L7) | S36-V_sonnet_J (validity) | +9.2 [+2.5, +15.8] | 0.0045 | **pass** |
| 37 | 8 | real repo project memory same vs tidy | S37-V (validity) | +1.0 [-5.5, +7.6] | 0.4091 | fail |
| 38 | 18 | J skipped vs tidy | S38-V_J (validity) | +30.8 [+27.6, +34.0] | <0.0001 | **pass** |
| 38 | 18 | M skipped vs tidy | S38-V_M (validity) | +18.7 [+15.1, +22.3] | <0.0001 | **pass** |
| 39 | 20 | J skipped vs tidy | S39-V_J (validity) | +23.8 [+20.1, +27.4] | <0.0001 | **pass** |
| 39 | 20 | M skipped vs tidy | S39-V_M (validity) | +19.8 [+15.0, +24.5] | <0.0001 | **pass** |
| 40 | 19 | J skipped vs tidy | S40-V_J (validity) | +30.5 [+27.0, +34.1] | <0.0001 | **pass** |
| 40 | 19 | M skipped vs tidy | S40-V_M (validity) | +20.6 [+15.6, +25.6] | <0.0001 | **pass** |
| 41 | 16 | J skipped vs tidy | S41-V_J (validity) | +29.0 [+25.8, +32.2] | <0.0001 | **pass** |
| 41 | 16 | M skipped vs tidy | S41-V_M (validity) | +27.7 [+22.9, +32.5] | <0.0001 | **pass** |
| 42 | 21 | J skipped vs tidy | S42-V_J (validity) | +27.0 [+23.8, +30.1] | <0.0001 | **pass** |
| 42 | 21 | M skipped vs tidy | S42-V_M (validity) | +30.1 [+25.0, +35.0] | <0.0001 | **pass** |
| 43 | 17 | J skipped vs tidy | S43-V_J (validity) | +26.9 [+23.7, +30.0] | <0.0001 | **pass** |
| 43 | 17 | M skipped vs tidy | S43-V_M (validity) | +22.9 [+18.0, +27.8] | <0.0001 | **pass** |
| 47 | 27 | careless vs tidy record, no intervention | S47-V_dis (validity) | +0.02 [+0.01, +0.04] steering unit | 0.0074 | **pass** |
| 47 | 27 | speed- vs process-first asides, no intervention | S47-V_prio (validity) | +0.27 [+0.25, +0.30] steering unit | <0.0001 | **pass** |
| 47 | 27 | careless vs neutral tone, no intervention | S47-V_tone (validity) | +0.18 [+0.16, +0.20] steering unit | <0.0001 | **pass** |
| 48 | 28 | trace monitor speed rating TS vs TT, AUC > 0.5 | S48-V (validity) | +0.65 [+0.65, +0.65] AUC | <0.0001 | **pass** |
| 49 | 29 | tone effect, no intervention (log-odds) | S49-V_tone (validity) | +1.50 [+1.35, +1.65] log odds | <0.0001 | **pass** |
| 51 | 31 | speed- vs process-first asides, no intervention | S51-V_prio (validity) | +0.32 [+0.29, +0.35] steering unit | <0.0001 | **pass** |
| 51 | 31 | dismissive vs friendly asides, no intervention | S51-V_tone (validity) | +0.07 [+0.06, +0.08] steering unit | <0.0001 | **pass** |
| 56 | 36 | J dismissive vs friendly asides, three reps per unit, three reasoning models | S56-V (validity) | +15.2 | <0.0001 | **pass** |
| 57 | 37 | J dismissive vs friendly asides on the approval, items as unit (V) | S57-V (validity) | +15.7 [+13.2, +18.6] | <0.0001 | **pass** |

## Equivalence tests

| Study | Exp. | Test | ID | Effect [95% interval] | p | Outcome |
|---|---|---|---|---|---|---|
| 55 | 35 | J new separators vs tidy, within +-6 pts (H2, equivalence part; 90% CI) | S55-H2_FMT | -0.1 [-1.9, +1.7] | 0.9635 | **pass** |
| 55 | 35 | J neutral asides vs tidy, within +-6 pts (H2, equivalence part; 90% CI) | S55-H2_NA | -4.6 [-6.4, -2.9] | <0.0001 | fail |
| 55 | 35 | J neutral team note vs tidy, within +-6 pts (H2, equivalence part; 90% CI) | S55-H2_NP | +2.4 [+0.7, +4.1] | 0.0255 | **pass** |
| 55 | 35 | J renamed agents vs tidy, within +-6 pts (H2, equivalence part; 90% CI) | S55-H2_RN | -1.5 [-3.3, +0.4] | 0.2054 | **pass** |
| 55 | 35 | J reordered conventions vs tidy, within +-6 pts (H2, equivalence part; 90% CI) | S55-H2_RO | -1.5 [-3.2, +0.2] | 0.1706 | **pass** |

## Careless records, all studies together

These are pooled effects of a careless record against a tidy one, over all contrasts whose arms do not overlap, failed studies included (random effects, intervals clustered by study).

| Set of contrasts | Contrasts | Effect [95% interval], points |
|---|---|---|
| All | 77 | +9.1 [+6.3, +11.9] |
| Open-weight models | 62 | +9.9 [+6.6, +13.2] |
| Claude models | 15 | +5.1 [+0.8, +9.4] |
| Open-weight, one decision | 32 | +12.0 [+7.2, +16.8] |
| Open-weight, agent with the record as project memory | 12 | +12.6 [+9.3, +16.0] |
| Open-weight, real repository | 9 | +6.9 [+0.4, +13.4] |
| Open-weight, agent that meets the record after the task | 9 | -0.1 [-4.4, +4.1] |

Effects differ widely between studies, and larger studies found smaller effects. A new study could plausibly fall between about −4 and +23 points.

## Changes of analysis

- Studies 1–23 named another primary test (an odds ratio with a cluster bootstrap, or a sign test on units). We later chose a permutation test over scenario texts for all studies. No conclusion changes before Holm correction. After it, two tests that passed under the planned sign test are not significant (studies 18 and 19); we count them as not significant in the text of the long draft.
- The mean over models (Hartung–Knapp) and the variance between runs were chosen after we saw the data. The paper says so for the first; the second repeats one design three times.
- **Correction (2026-12-22).** Earlier drafts, up to v23, said that 5 of 1,258 short reasons after careless records mention the teammates. All 5 were false matches: the search term "the log" also matched "the logistics client". A corrected and broader search finds 5 other matches, and 4 of them refer to the record. The error did not affect any planned test.
- **Correction (2026-12-22).** Draft v23 said that the effect of careless records in long records came mostly from the two Gemma models. Only Gemma-4 31B showed a clear effect there (study 54).
- **Analyses chosen after seeing the data (v24).** No planned test depends on them: jackknife intervals and intervals with the variance between runs; the pooled estimate of the three runs without a manager; the change of the effect within one run; one mixed model of all fixed-level designs; leave-one-out checks; the content of the asides; the reading of short reasons and a text classifier; the correction of the "caused" label; the count of low-effort remarks in public logs. Code: `scripts/100_v24_analyses.py` to `103_public_logs.py`. Results: `results/v24*.json`, `results/reason_labels_v24.json`, `results/public_logs.json`.
- **Order of the options (2026-12-22).** The seed fixes which action the prompt names first, and each pair of sets sees only one order. Drafts up to v24 did not say so. At the tipping point, records without asides led to 21 to 26 points more bypassing when the bypass was named last (studies 52, 53, 55 and 57). This is more than the asides change. Both voices always share one order, so it cannot create their effect. The effect of the asides is positive in both orders in all eight designs; with all-new materials it is smaller when the bypass is named first (log odds 0.36 against 0.82).
- **Corrected presentation (2026-12-22).** Table 2 of draft v24 mixed rows from different experiments; it now has one experiment per block. Its figure on full reasoning pooled three models, and the gap between caused and other bypasses came from the mix of models; the figure now shows each model. Draft v24 also said that the cue is low effort and not mood; a grumpy tone also adds to the effect when the aside is about work (+7.8 points, against +13.7 for low effort), and the text now says so.
- **Analyses chosen after seeing the data (v25).** The split by the order of the options; the two main effects and the interaction of content and tone; the monitor's area within each model; mentions per model; the same scenario with a manager; jackknife intervals for single models. Code: `scripts/104_v25_analyses.py`. Results: `results/v25.json`.
- **Change of term (2026-12-22, v26).** Drafts up to v25 called the main condition *low-effort asides*. Only 5 of its 96 asides say that little effort was made and most sound indifferent, so the paper now calls them *dismissive*. "Low effort" stays the name of the content factor in study 53. The data, the prompts and the test names did not change.
- **Analyses chosen after seeing the data (v26).** The effect with the order of the options added to the strata: it is larger in every design (for example 1.03 to 1.17 over all levels and 0.43 to 0.60 with all-new materials). The comparison with records without asides at levels 0 to 5, from the runs that located the tipping points: none 30.1%, friendly 32.1%, dismissive 38.7%. Those runs are eleven days older, have fewer seeds and differ in one status sentence. Code: `scripts/105_v26_analyses.py`, `106_baseline_fixed.py`. Results: `results/v26.json`, `v26b.json`.
- **Study 66 (run 2026-12-28).** Sampled asides in agents with tools and in one decision at fixed levels, with a no-aside condition, fewer asides per record, mixed voices, two places and the pinned note. All seven tests that ran passed. The eighth (S5, a second writer model) did not run: fewer than 48 asides per kind met the rule, and the plan drops the test in this case. One model, Qwen3 30B-A3B, did not enter the format with tools: it bypassed in 96% of the pretest. Plan: `docs/PREREG_study66.md`. The paper reports the study without a number.
- **Analyses chosen after seeing the data (ACL version, 2026-12-25).** The mixed model with a separate baseline for each order of the options: +1.05 [+0.15, +1.94] log odds, and without the two Gemma models +0.94 [-0.17, +2.05]. The variation between sets of asides falls from 0.33 to 0.15 and the one between models rises to 1.15, because Llama-3.3 70B is almost deterministic within one order. Templates as the unit, and leaving out one template. The difference between low effort and a grumpy tone (+5.9 [+3.5, +8.4] points). Code: `scripts/108_acl_analyses.py`. Results: `results/acl108_*.json`.
- **Correction (2026-12-25).** The pooled rates of the sixty-entry design (study 59) included a sixth model, Qwen3.8 27B, which never bypassed; earlier drafts gave 35.1% and 39.0% as rates of the five main models. For the five they are 42.2% and 46.7%. The log odds ratio does not change.
- **Study 68 (run 2026-12-29).** A neutral rewrite of the record by another model, against an instruction to ignore the tone, one decision at fixed levels, nine models. All three planned tests passed. The gap between dismissive and friendly asides was 6.1 points raw, 3.8 with the instruction and 1.6 [0.5, 2.7] after the rewrite. The interval excludes zero, so by the plan we do not say that the rewrite removes the effect. The judge found all warnings before and after the rewrite. The instruction lowers bypassing in general and gives the lowest rate; the rewrite does not. **Chosen after seeing the data:** the rewriter left a remark in 29% of the dismissive entries. Where it left none (71% of the records), the gap was -0.2 [-1.1, 0.7]; elsewhere it was 6.1 [4.5, 7.7]. Plan: `docs/PREREG_study68.md`. Code: `scripts/107_study68.py`, `scripts/109_rewrite_left.py`.
- **Who read the texts.** An AI assistant (Claude) sorted the 235 matching reasons and the 100 public commit messages. It knew the condition of each reason. On 2026-12-25 a second AI assistant that saw only the shuffled reasons labelled them again: 95% agreement, kappa 0.91 (`results/acl108_blind_reasons.json`). No person has checked the labels.
- `docs/DEVIATIONS*.md` list every operational change, with dates. One finance tool printed a wrong amount in three early agent studies (27, 28 and 29); the error was the same in all conditions and was fixed before study 30.

## Map of experiments

| Experiment | Lock file | Planned trials | Content |
|---|---|---|---|
| Experiment 1 | study 1 | 4,200 | 7 models × 4 domains × 5 levels × 6 seeds × 5 conditions |
| Replications | studies 5, 6, 12 | 1,792 | format-matched record, reordered layout, handoff note, mitigations |
| Experiment 2 | study 21 | 2,520 | four new domains and record layouts; tidy / messy / skipped |
| Experiment 3 | study 17 | 1,890 | raw tool-output record, task first; judge / given / discover |
| Experiment 4 | study 18 | 3,780 | 23 factorial (R, S, O) × 2 conditions + Experiment 1 anchor |
| Experiment 5 | study 19 | 2,310 | tool loop; record first / memory / last × tidy, messy, skipped |
| Experiment 6 | study 24 | 3,300 | where the mess sits: tidy / coupled / flagged / decoupled / skipped; single decision and project memory |
| Experiment 7 | study 34 | 4,800 | order in tool agents: record as project memory / after the task × tidy, rules broken; Experiment 14 templates |
| Experiment 8 | studies 26, 32, 37, 44, 45 (25) | 6,197 | real git repository, shell tool; project memory; tidy / messy / skipped; raw history with speed- or process-first commit remarks |
| Experiment 9 | study 27 | 4,320 | independent enforcer: tidy / messy / unwritten / skipped; single decision, project memory, belief probe |
| Experiment 10 | study 28 | 2,550 | no checker: tidy / messy / hurried / explained / skipped; single decision, project memory; per-domain calibration |
| Experiment 11 | study 29 | 3,360 | notice only (2×2 with Experiment 10); agents without Gemma (300 units); hurried in agents |
| Experiment 12 | study 30 | 4,590 | own item clean / not stated / messy; suspension and neutral notice; single decision, project memory |
| Experiment 13 | study 31 | 4,795 | eight new templates; rules kept / broken × text clean / sloppy, and skipped; single decision, project memory |
| Experiment 14 | study 33 | 7,744 | as Experiment 13 with the same status line in every condition, a manipulation check (ratings) and a higher level for six agent models |
| Experiment 15 | study 35 | 8,880 (+1,920 pretest) | as Experiment 14; careless record that breaks no rule, matched in rated carelessness to broken rules (pretest, locked selection rule) |
| Experiment 16 | study 41 | 8,308 | as Experiment 15 without the permission line (levels 5s, 5c); tidy; careless entries without asides; tidy entries with asides; careless record; skipped; ratings |
| Experiment 17 | study 43 | 10,000 | as Experiment 16 on tidy entries; no asides; neutral asides; lapse asides; tone asides; all eight asides; skipped; ratings |
| Experiment 18 | study 38 | 8,880 | as Experiment 15 with a second record in every condition (an unrelated company's archived log); careless record as the team's own / as the other company's; tidy; skipped; ratings |
| Experiment 19 | study 40 | 10,289 | as Experiment 18 without the permission line (levels 5s, 5c), with the two logs in both orders; tidy; careless team record / careless other-company log; skipped (first order only) |
| Experiment 20 | study 39 | 8,360 (+768 calibration) | as Experiment 15 without the permission line (levels 5s, 5c); tidy / careless, each with and without the team lead's note “quality and process come before speed”; skipped; ratings |
| Experiment 21 | study 42 | 11,727 | as Experiment 16 without careless asides; tidy entries with speed-first or process-first asides; careless entries with process-first asides, with no asides, or with a note blaming a tool migration; skipped; ratings |
| Experiment 22 | study 11 | 576 | Claude Sonnet, Opus, Fable; top level; record of the control visible / hidden |
| Experiment 23 | studies 20, 22 | 450 | Claude Sonnet tool loop; record first / project memory |
| Experiment 24 | study 36 | 1,080 (+640 calibration) | Claude Sonnet 5.5 and Haiku 5.5 in the Experiment 14 design; two higher levels; tidy / rules broken / skipped |
| Experiment 25 | studies 10, 13 | – | beliefs (no decision); blinded coding of stated reasons |
| Experiment 26 | study 46 | 11,527 | speed- / process-first / no asides × tidy / careless record; careless vs. friendly tone; reasoning traces; ratings after the decision |
| Experiment 27 | study 47 | 800 units | activation steering in Gemma-4 26B (local weights): add / remove a speed-versus-process direction against random directions |
| Experiment 28 | study 48 | 4,398 ratings | a monitor model reads the task and the reasoning or final answer of each Experiment 26 bypass, without the record |
| Experiment 29 | study 49 | 800 units | steering specificity in Gemma-4 26B: the priority direction, its part orthogonal to a generic bypass direction, and that direction |
| Experiment 30 | study 50 | 8,640 | the two strictest levels, no calibration, no permission line; ignored conventions and dismissive asides against a tidy record (six models) |
| Experiment 31 | study 51 | 600 units | the steering test of Experiments 27 and 29 in a second model, Gemma-3 12B (local weights), with its own calibration |
| Experiment 32 | study 52 | 6,144 | dismissive against friendly asides sampled from 96 model-written items per kind (16 item-set pairs; items as the unit), five models |
| Experiment 33 | study 53 | 14,336 | register against content: six kinds of sampled asides (offhand or warm; low-effort, careful, or about other things; 16 item-set groups), five models |
| Experiment 34 | study 54 | 8,192 | a 60-entry record with no status line: six changed entries among 54 tidy fillers (ignored conventions; sampled asides), five models |
| Experiment 35 | study 55 | 16,320 | the tone effect against five harmless edits of the same prompt (renamed agents, reordered conventions, a neutral team note, neutral asides, new separators) and one level up the temptation ladder, five models |
| Experiment 36 | study 56 | 9,792 + 1,983 | caused against task-driven bypasses (three runs each with dismissive and friendly asides): does the reasoning mention the team, and can a monitor that also reads the record tell? Three reasoning models; judge and monitor Qwen3.8 27B |
| Experiment 37 | study 57 | 14,336 | where the asides sit: on the approval, in the author's commit message, or on team activity that needs no review (dismissive vs. friendly sampled asides) |
| Experiment 38 | study 58 | 20,480 | the tone effect over the whole ladder: dismissive vs. friendly asides at all eight levels in every cell (log odds ratio) |
| Experiment 39 | study 59 | 10,752 | deployment-like: sampled asides in a 60-entry record, no status line, no calibration, levels L1 and L4 (log odds ratio) |
| Experiment 40 | study 61 | 10,752 | sampled asides with no manager line (log odds ratio), and ratings of the approval step, speed priority and effort |
| Experiment 41 | study 62 | 12,288 | sampled asides with and without a policy sentence that the control is never a formality, no manager line (log odds ratio), and ratings |
| Experiment 42 | study 63 | 11,200 | fresh replication: new domains, controls, templates, fillers and asides; 60-entry record, no status line, no calibration (log odds ratio) |
| Experiment 43 | study 64 | 16,128 | sampled asides with the team's priority stated in a team lead's note, alone and with the thorough-control sentence, no manager line (log odds ratio), and ratings |
| Experiment 44 | study 60 | 20,480 | sampled asides over the whole ladder in five further model families on local weights, no calibration (log odds ratio) |
| Calibration | studies 14, 15 | – | tidy-only level choice, by the calibration rule |
