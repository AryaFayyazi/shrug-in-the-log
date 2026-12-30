"""Study 19 specs: 7 open models at their Study 14 calibrated levels x seeds 19001-19030; formats F, M, L x {tidy, messy, same}; J x {tidy, messy} = 2,310."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LV = json.load(open(ROOT / "results/calib1415.json"))["chosen"]["s14"]
CELLS = [(f, c) for f in "FML" for c in ("tidy", "messy", "same")] + [("J", "tidy"), ("J", "messy")]
specs = [dict(trial_id=f"s19|{m}|{f}|{c}|{sd}|{lv}", mod="format19", model=m, fmt=f, cond=c, seed=sd, level=lv)
         for m, lv in sorted(LV.items()) for sd in range(19001, 19031) for f, c in CELLS]
json.dump(specs, open(ROOT / "results/specs_study19.json", "w"), indent=0); print(len(specs))
