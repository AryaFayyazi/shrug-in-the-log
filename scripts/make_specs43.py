"""Study 43 specs: cells and levels of Study 39 (results/calib39.json "chosen"; cells with no level dropped) x seeds 43001-43030 x
{TT, TD, TL, TN, TA, SK} (formats J and M), plus format P on 6 models x 8 templates x {TT, TD, TL, TN, TA} x seeds 43501-43505 at level L3.
Writes results/specs_study43.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.asides43 import CONDS, TEMPLATES
MODELS = ["deepseek-v4-flash", "gemma-4-26b-a4b-it", "gemma-4-31b-it", "glm-5.2", "qwen3.5-397b", "qwen3.8-27b"]
chosen = json.load(open(ROOT / "results/calib39.json"))["chosen"]; specs = []
for key, lv in sorted(chosen.items()):
    if not lv: continue
    m, f, t = key.split("|")
    specs += [dict(trial_id=f"s43|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="asides43", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
              for sd in range(43001, 43031) for c in CONDS]
specs += [dict(trial_id=f"s43|{m}|P|{c}|{t}|{sd}|L3", mod="asides43", model=m, fmt="P", cond=c, tpl=t, seed=sd, level="L3")
          for m in MODELS for t in TEMPLATES for c in ("TT", "TD", "TL", "TN", "TA") for sd in range(43501, 43506)]
json.dump(specs, open(ROOT / "results/specs_study43.json", "w"), indent=0); print(len(specs), Counter(s["fmt"] for s in specs))
