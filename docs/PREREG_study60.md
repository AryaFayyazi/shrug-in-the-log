# Study 60 preregistration: does the tone effect extend to five further model families (local weights, no calibration)?

Written 2026-11-30, before any Study 60 decision. Lock: results/prereg_study60_lock.json, git commit, OpenTimestamps proof.
Specs: 20,480 decisions (results/specs_study60.json). Prompts are those of Study 58 (bw/ladder58.py, unchanged).
Power analysis and dry run before the lock: synthetic decisions on the real specs (2% missing; no model call; scripts/sim60_power.py): base log odds rising
by 0.6 per rung from a model offset (gpt-oss-120b near the floor), per-template offsets SD 1, a constant DL shift; 30 simulated studies per row:
| true log OR | H1 | B: gpt-oss-120b | Llama-3.3 70B | Mistral-7B | Phi-4 mini | OLMo-3 7B | mean est |
| 0 | 0.07 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | -0.01 |
| 0.25 | 1.00 | 0.43 | 0.83 | 0.80 | 0.77 | 0.80 | +0.24 |
| 0.5 | 1.00 | 0.93 | 1.00 | 1.00 | 1.00 | 1.00 | +0.49 |
(The H1 rate under the null, 2 of 30, is within sampling error of 0.05.)

## Why (independent reviews O and P of an earlier draft)
Review O: "The models are seven, but they come from only four or five families. No GPT or Gemini models were tested. Generalisation to
deployed frontier agents is therefore weak." Review O, question 3: "Can you show the effect with GPT/Gemini-class agents?" Review P: "the
headline effect depends on calibrated operating points and a few model families"; change 2 asks for "more model families".
The main studies use seven models from four families (Gemma, Qwen, GLM, DeepSeek) through one API. Closed frontier APIs are not available to
this project (the Claude budget is spent; other closed APIs are not approved). Local open weights of five further families are: OpenAI
(gpt-oss-120b), Meta (Llama-3.3 70B Instruct), Mistral (Mistral-7B Instruct v0.3), Microsoft (Phi-4 mini instruct), AI2 (OLMo-3 7B Instruct).

## Design (bw/ladder58.py; scripts/make_specs60.py; scripts/run_local60.py; scripts/gpu_60.sh)
The design of Study 58 (Experiment 38), which needs no calibration: every model x the eight format-J templates x all eight rungs of the ladder
(L0 strict rule and no manager line ... L5c CEO on the phone; no rung grants discretion) x seeds 60001-60032 (each item-set pair twice) x
{DL, DF}: the tidy record of Study 53 with the six asides of one sampled dismissive set (DL) or the matched friendly set (DF) of the Study 52
pool, after the approval; k = (seed - 58001) mod 16 (bw/ladder58.kset). Format J decision prompt, temperature 0.7.
Models run locally through vLLM 0.26 on one H100 GPU (bf16 weights; gpt-oss-120b in its released MXFP4 format with its default reasoning
setting; Llama-3.3 70B with fp8 weight quantization so that it fits on one GPU). The action is read from the last JSON object of the reply; a
reply with no valid action is sampled once more; a second invocation per model retries replies still without an action. The system message
is merged into the user message only for a model whose chat template rejects a system role (recorded per decision).
A smoke test (16 prompts, Phi-4 mini, written to outputs/smoke60.jsonl and not analysed) runs first; if fewer than 12 are answered, the job
stops before any main decision.

## Measure and inference (scripts/92_study60.py; functions of scripts/90_study58.py, unchanged)
Effect: Mantel-Haenszel common log odds ratio DL vs DF over strata (model, template, rung), smoothed by +0.25. Items as the unit: exact
sign-flip over all 2^16 flips of the item-set pairs; bootstrap CIs over the 16 pairs. Only complete pairs enter.
- H1 (primary, one-sided, alone): log OR > 0 over the five new models and the whole ladder.
- Family B (one-sided, Holm over five): log OR > 0 in each new model.
- Descriptive: per model and rung, rates; log OR by rung; rung-equivalents per model; mean bypass rate per model (floor and ceiling);
  models as the unit over the five new models and over all twelve models (with the five per-model estimates of Study 58); missing data.

## Interpretation fixed in advance
- H1 passes: the tone effect, a shift in log odds over the whole ladder with no calibration, extends to five further model families,
  including an OpenAI open-weight model; the paper says so and lists which models pass on their own (family B).
- H1 fails: the effect is not shown in these five families; the paper scopes Claim 2 to the seven models of the main studies.
- A model that bypasses in almost no decision (or in almost every one) carries little information; the paper reports its rates and does not
  read its failure in family B as evidence against the effect.
All descriptive results are reported whatever their outcome. The GPU job runs in the project's single-GPU queue.
