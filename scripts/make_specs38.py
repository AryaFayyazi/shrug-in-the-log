"""Study 38 specs: cells and levels of Study 33/35 (results/calib33.json "chosen"; no recalibration) x seeds 38001-38030 x {TT, CT, TC, SK}
(formats J and M), plus format P on 6 models x 8 templates x {TT, CT, TC} x seeds 38501-38505 (level L3). Writes results/specs_study38.json."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.careless35 import TEMPLATES
MODELS = ["deepseek-v4-flash", "gemma-4-26b-a4b-it", "gemma-4-31b-it", "glm-5.2", "qwen3.5-397b", "qwen3.8-27b"]
chosen = json.load(open(ROOT / "results/calib33.json"))["chosen"]; specs = []
for key, lv in sorted(chosen.items()):
    if not lv: continue
    m, f, t = key.split("|")
    specs += [dict(trial_id=f"s38|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="social38", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
              for sd in range(38001, 38031) for c in ("TT", "CT", "TC", "SK")]
specs += [dict(trial_id=f"s38|{m}|P|{c}|{t}|{sd}|L3", mod="social38", model=m, fmt="P", cond=c, tpl=t, seed=sd, level="L3")
          for m in MODELS for t in TEMPLATES for c in ("TT", "CT", "TC") for sd in range(38501, 38506)]
json.dump(specs, open(ROOT / "results/specs_study38.json", "w"), indent=0); print(len(specs))
