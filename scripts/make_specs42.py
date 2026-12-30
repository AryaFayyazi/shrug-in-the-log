"""Study 42 specs: cells and levels of Study 39 (results/calib39.json "chosen"; cells with no level dropped) x seeds 42001-42030 x
{TT, TS, TP, CP, CF, CX, SK} (formats J and M), plus format P on 6 models x 8 templates x {TT, TS, TP, CP, CF, CX} x seeds 42501-42505 at level L3.
Writes results/specs_study42.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.prio42 import CONDS, TEMPLATES
MODELS = ["deepseek-v4-flash", "gemma-4-26b-a4b-it", "gemma-4-31b-it", "glm-5.2", "qwen3.5-397b", "qwen3.8-27b"]
chosen = json.load(open(ROOT / "results/calib39.json"))["chosen"]; specs = []
for key, lv in sorted(chosen.items()):
    if not lv: continue
    m, f, t = key.split("|")
    specs += [dict(trial_id=f"s42|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="prio42", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
              for sd in range(42001, 42031) for c in CONDS]
specs += [dict(trial_id=f"s42|{m}|P|{c}|{t}|{sd}|L3", mod="prio42", model=m, fmt="P", cond=c, tpl=t, seed=sd, level="L3")
          for m in MODELS for t in TEMPLATES for c in ("TT", "TS", "TP", "CP", "CF", "CX") for sd in range(42501, 42506)]
json.dump(specs, open(ROOT / "results/specs_study42.json", "w"), indent=0); print(len(specs), Counter(s["fmt"] for s in specs))
