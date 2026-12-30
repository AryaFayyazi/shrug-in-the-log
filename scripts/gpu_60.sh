#!/bin/bash
# Study 60 GPU job (one GPU; submitted with LOCAL which runs it in the project vLLM env).
# Smoke test first (16 prompts, Phi-4 mini): if it fails, stop before any main decision. Then one process per model (resumable), then analysis.
set -uo pipefail
cd .
PY=python
$PY scripts/run_local60.py phi-4-mini smoke || { echo "STUDY60 SMOKE FAILED"; exit 3; }
for M in gpt-oss-120b llama-3.3-70b mistral-7b-v0.3 phi-4-mini olmo-3-7b; do
  $PY scripts/run_local60.py $M || echo "STUDY60 MODEL FAILED $M"
  $PY scripts/run_local60.py $M || echo "STUDY60 MODEL RETRY FAILED $M"
done
$PY scripts/92_study60.py outputs/raw/study60.jsonl results/specs_study60.json results/study60.json
echo STUDY60_DONE
