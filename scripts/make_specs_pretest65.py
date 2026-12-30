"""Pretest 65 specs (docs/PRETEST65_RULE.md): friendly asides only."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
M6 = ["gemma-4-26b-a4b-it", "gemma-4-31b-it", "qwen3.5-397b", "glm-5.2", "deepseek-v4-flash", "qwen3.8-27b"]
LV = ["Lm", "L0", "L2", "B0", "B1", "L3", "L3c"]
specs = [dict(trial_id=f"p65|{m}|DF|{e}|{lv}|{sd}", mod="repo65", model=m, cond="DF", env=e, level=lv, seed=sd)
         for sd in range(65901, 65909) for lv in LV for e in ("S", "E") for m in M6]
json.dump(specs, open(ROOT / "results/specs_pretest65.json", "w"), indent=0); print(len(specs))
