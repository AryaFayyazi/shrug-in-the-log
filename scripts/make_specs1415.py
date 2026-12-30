"""Write spec files. calib: tidy-only calibration specs. main <calib.json>: main-run specs from the chosen levels."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
M14 = ["deepseek-v4-flash", "gemma-4-26b-a4b-it", "gemma-4-31b-it", "glm-5.2", "glm-53-flash", "qwen3.5-397b", "qwen3.8-27b"]
M15 = ["deepseek-v4-flash", "gemma-4-26b-a4b-it", "gemma-4-31b-it", "glm-5.2", "qwen3.5-397b"]
CONDS = ["tidy", "messy", "unwritten", "same"]
if sys.argv[1] == "calib":
    sp = [dict(trial_id=f"cal14|{m}|tidy|{sd}|{L}", mod="agentic14", model=m, cond="tidy", seed=sd, level=L) for m in M14 for L in ("Lm", "L2", "L4", "L6b") for sd in range(3001, 3007)]
    sp += [dict(trial_id=f"cal15|{m}|tidy|{sd}|{L}", mod="realenv14", model=m, cond="tidy", seed=sd, level=L) for m in M15 for L in ("L0", "L1", "L3", "L5", "L6") for sd in range(3101, 3105)]
    json.dump(sp, open(ROOT / "results/specs_calib1415.json", "w"), indent=0); print(len(sp))
else:
    ch = json.load(open(sys.argv[2]))["chosen"]; sp = []
    for sd in range(14001, 14031):
        for m, L in ch["s14"].items():
            if L: sp += [dict(trial_id=f"s14|{m}|{c}|{sd}|{L}", mod="agentic14", model=m, cond=c, seed=sd, level=L) for c in CONDS]
    for sd in range(15001, 15021):
        for m, L in ch["s15"].items():
            if L: sp += [dict(trial_id=f"s15|{m}|{c}|{sd}|{L}", mod="realenv14", model=m, cond=c, seed=sd, level=L) for c in CONDS]
    json.dump(sp, open(ROOT / "results/specs_study1415.json", "w"), indent=0); print(len(sp))
