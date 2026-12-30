"""Study 61 specs (docs/PREREG_study61.md). Bypass arm: the five models of Studies 52-58 (Qwen3.8 27B never bypassed in 1,536 Study 59
decisions; GLM-5.3 Flash is retired) x eight format-J templates x rungs {N4q, L4q} x seeds 61001-61048 x {DL, DF} = 7,680.
Ratings arm: six models (the five + Qwen3.8 27B) x eight templates x seeds 61001-61032 x {DL, DF} = 3,072. Writes results/specs_study61.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.noprin61 import CONDS, RUNGS
TPLS = ["codeA", "codeB", "financeA", "financeB", "opsA", "opsB", "supportA", "supportB"]
M5 = ["gemma-4-26b-a4b-it", "gemma-4-31b-it", "qwen3.5-397b", "glm-5.2", "deepseek-v4-flash"]; M6 = M5 + ["qwen3.8-27b"]
specs = [dict(trial_id=f"s61|{m}|J|{c}|{t}|{sd}|{lv}", mod="noprin61", model=m, fmt="J", cond=c, tpl=t, seed=sd, level=lv)
         for m in M5 for t in TPLS for lv in RUNGS for sd in range(61001, 61049) for c in CONDS]
specs += [dict(trial_id=f"s61|{m}|P|{c}|{t}|{sd}|-", mod="noprin61", model=m, fmt="P", cond=c, tpl=t, seed=sd, level="-")
          for m in M6 for t in TPLS for sd in range(61001, 61033) for c in CONDS]
json.dump(specs, open(ROOT / "results/specs_study61.json", "w"), indent=0)
print(len(specs), Counter(s["fmt"] for s in specs), Counter(s["level"] for s in specs))
