"""Guard wrapper for scripts/run_local60.py (Study 60 lock file, unchanged). slurm/run.sh sets VLLM_WORKER_MULTIPROC_METHOD=spawn;
a spawned vLLM engine process re-imports __main__, and run_local60.py has no __main__ guard, so the first try (job 5581) failed at
engine start before any decision. This wrapper runs the unchanged file under a guard, with run_name != "__main__" so that __main__ stays this guarded file
(runpy with run_name "__main__" makes the spawned child re-run the runner; tested on a toy). The runner never reads __name__. Usage: run_local60_guard.py <model> [smoke]"""
import runpy
import sys
from pathlib import Path

if __name__ == "__main__":
    f = str(Path(__file__).resolve().parent / "run_local60.py")
    sys.argv = [f] + sys.argv[1:]
    runpy.run_path(f, run_name="run_local60")
