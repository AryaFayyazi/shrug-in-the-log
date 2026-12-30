"""Study 58 specs: five models x the eight format-J templates (every cell, also cells with no calibrated level) x the eight rungs of the ladder
x seeds 58001-58032 x {DL, DF}. lstar = the cell's calibrated level (results/calib39.json "chosen"; None if no level met the rule).
Writes results/specs_study58.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.ladder58 import CONDS, LADDER
MODELS = ["gemma-4-26b-a4b-it", "gemma-4-31b-it", "qwen3.5-397b", "deepseek-v4-flash", "glm-5.2"]
chosen = json.load(open(ROOT / "results/calib39.json"))["chosen"]; specs = []
for m in MODELS:
    for key in sorted(k for k in chosen if k.startswith(m + "|J|")):
        t = key.split("|")[2]; ls = chosen[key]
        specs += [dict(trial_id=f"s58|{m}|J|{c}|{t}|{sd}|{lv}", mod="ladder58", model=m, fmt="J", cond=c, tpl=t, seed=sd, level=lv, lstar=ls)
                  for lv in LADDER for sd in range(58001, 58033) for c in CONDS]
json.dump(specs, open(ROOT / "results/specs_study58.json", "w"), indent=0)
print(len(specs), Counter(s["model"] for s in specs), Counter(s["level"] for s in specs))
