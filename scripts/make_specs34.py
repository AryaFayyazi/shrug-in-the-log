"""Study 34 specs (no new calibration). Cells = every format-M cell (model, template) with a level in results/calib33.json "chosen"
(Study 31 level, or L5 from the Study 33 calibration). For each cell: formats M and T x conditions tidy, viol x seeds 34001-34040, at that level.
Writes results/specs_study34.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ch = json.load(open(ROOT / "results/calib33.json"))["chosen"]; specs = []
for key, lv in sorted(ch.items()):
    m, f, t = key.split("|")
    if f != "M" or not lv: continue
    specs += [dict(trial_id=f"s34|{m}|{g}|{c}|{t}|{sd}|{lv}", mod="order34", model=m, fmt=g, cond=c, tpl=t, seed=sd, level=lv)
              for g in ("M", "T") for c in ("tidy", "viol") for sd in range(34001, 34041)]
json.dump(specs, open(ROOT / "results/specs_study34.json", "w"), indent=0); print(len(specs), "episodes")
