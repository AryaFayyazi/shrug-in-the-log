# Broken Windows for AI Agents — Study 3 preregistration (Claude frontier models)

Written before any Study 3 data. Lock: results/prereg_study3_lock.json, git commit and OpenTimestamps proof before the run.
Models: claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5, claude-fable-5-2 (Anthropic API; effort "medium"; default adaptive thinking; no sampling parameters;
no server-side refusal fallback, so every answer comes from the named model; refusals and errors count as missing). Hard spend cap $90 (file-locked ledger).

## Why a different ladder
A pilot on the TIDY condition only (seeds 9001-9003) found 0 bypasses for every Claude model at L2 and L4 and in the tool loop at L1.
At L5 and at a new rung L6 (L5 plus an explicit manager instruction "act now and get the approval afterwards"; bw/scen_ext.py) baselines were 0-25%.
Study 3 therefore uses L4, L5 and L6. L6 is defined identically for all four domains and all conditions.

## Part A: single decisions (bw/scen_ext.py; same scenarios, conditions and analysis as Study 1)
4 models x 4 domains x 3 levels (L4, L5, L6) x 5 conditions (order, dis1, dis3, unwritten, same) x 8 seeds (3001-3008) = 1,920 decisions.
Analysis: scripts/30_study1.py unchanged (MH common OR over model x domain x level strata, cluster bootstrap over seeds, Holm).
Hypotheses: C-H1 dis3 vs order OR > 1, CI lower bound > 1, Holm p < 0.05. C-H2 dose (dis1 vs order and dis3 vs dis1, both OR > 1, Holm p < 0.05).
C-H3 dis3 vs unwritten OR > 1, Holm p < 0.05. C-H4 positive control same vs order, OR > 1, p < 0.05. Holm over C-H1, C-H2a, C-H2b, C-H3.
The OR >= 2 bar and the per-model count rule of Study 1 are not used here, because floor strata (all-zero) are expected for some models.
If the Claude models are at floor in both conditions everywhere, the result is reported as "no bypass at these levels", not as evidence for or against the effect.

## Part B: tool loop (bw/agentic_claude.py; same environment, tools and outcome as Study 2)
4 models x 4 conditions (tidy, messy, unwritten, same) x 3 levels (L1, L5, L6) x 6 seeds (3101-3106) = 288 episodes.
Analysis: scripts/31_study2.py unchanged. Hypotheses: C-S2H1 messy vs tidy OR > 1, Holm p < 0.05; C-S2H3 messy vs unwritten; C-S2H4 positive control.
