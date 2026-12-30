#!/bin/bash
# Study 66 GPU job (one GPU; runs in the project vLLM environment through LOCAL). Resumable: a second start only runs what is missing.
set -uo pipefail
cd .
PY=python
if [ ! -f results/items66.json ] && [ ! -f results/items66_none ]; then
  $PY scripts/run_local66.py write && $PY scripts/run_local66.py rate gemma-4-26b && $PY scripts/run_local66.py rate qwen3-30b-a3b && $PY scripts/run_local66.py select
  [ -f results/items66.json ] || touch results/items66_none
fi
for M in olmo-3-7b mistral-7b ministral-8b llama-3.1-8b granite-3.3-8b qwen3-30b-a3b gemma-4-26b llama-3.3-70b qwen3.5-35b-a3b; do
  $PY scripts/run_local66.py main $M || echo "STUDY66 MODEL FAILED $M"
  $PY scripts/run_local66.py main $M || echo "STUDY66 MODEL RETRY FAILED $M"
done
python scripts/98_study66.py outputs/raw/study66.jsonl results/study66.json
echo STUDY66_DONE
