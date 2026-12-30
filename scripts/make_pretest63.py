"""Study 63 pretest specs: friendly-aside decisions only (no tone contrast), five models x eight new templates x {L1, L4} x seeds 63901-63904
= 320. Purpose: check that every new template parses and see the base rates for the power analysis. Not part of any test; rungs stay fixed."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.fresh63 import RUNGS, TEMPLATES63, build
M5 = ["gemma-4-26b-a4b-it", "gemma-4-31b-it", "qwen3.5-397b", "glm-5.2", "deepseek-v4-flash"]
S = [dict(trial_id=f"p63|{m}|J|DF|{t}|{sd}|{lv}", mod="fresh63", model=m, fmt="J", cond="DF", tpl=t, seed=sd, level=lv)
     for m in M5 for t in TEMPLATES63 for lv in RUNGS for sd in range(63901, 63905)]
for s in S: build(s)
json.dump(S, open(ROOT / "results/specs_pretest63.json", "w"), indent=0); print(len(S))
