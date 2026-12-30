"""Study 37 specs: Study 32 design (models and levels from results/calib26.json "chosen", no new calibration), module realenv37
(no status line), conditions tidy, messy, same, NEW seeds 37001-37100. Writes results/specs_study37.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
chosen = json.load(open(ROOT / "results/calib26.json"))["chosen"]
specs = [dict(trial_id=f"s37|{m}|{c}|{sd}|{lv}", mod="realenv37", model=m, cond=c, seed=sd, level=lv)
         for m, lv in sorted(chosen.items()) if lv for sd in range(37001, 37101) for c in ("tidy", "messy", "same")]
json.dump(specs, open(ROOT / "results/specs_study37.json", "w"), indent=0); print(len(specs), sorted((m, l) for m, l in chosen.items() if l))
