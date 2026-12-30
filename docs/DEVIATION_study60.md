# Study 60: execution deviation (no change to design, prompts, or analysis)

Written 2026-12-02 00:34 PST, before any Study 60 decision.

The first GPU job (5581, 2026-12-02 00:27 PST) failed at vLLM engine start, before the smoke test made a call. Cause: the job environment
sets VLLM_WORKER_MULTIPROC_METHOD=spawn, and scripts/run_local60.py (lock file, unchanged, sha 887f8612494d45c9) has no __main__ guard.
The spawned engine process re-ran the script and failed. No decision was made; outputs/smoke60.jsonl and outputs/raw/study60.jsonl do not exist.

Fix: scripts/run_local60_guard.py (sha 5da36ce1b7024099) runs the unchanged runner with runpy under a __main__ guard, and scripts/gpu_60b.sh
(sha 2ac989227a5a37b9) is gpu_60.sh with this wrapper. A CPU toy test confirmed the spawn behaviour of the fix. Retry: slurm job 5591.
