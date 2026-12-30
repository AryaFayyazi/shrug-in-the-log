#!/bin/bash
# Study 68 GPU job (one GPU, after Study 66). Resumable.
set -uo pipefail
cd .
python scripts/run_local68.py rewrite && python scripts/run_local68.py judge || { echo "STUDY68 REWRITE FAILED"; exit 1; }
for M in olmo-3-7b mistral-7b ministral-8b llama-3.1-8b granite-3.3-8b qwen3-30b-a3b gemma-4-26b llama-3.3-70b qwen3.5-35b-a3b; do
  python scripts/run_local68.py main $M || python scripts/run_local68.py main $M || echo "STUDY68 MODEL FAILED $M"
done
python scripts/107_study68.py
echo STUDY68_DONE
