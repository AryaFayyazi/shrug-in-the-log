"""Study 32 specs: direct replication of Study 26 (real repository). No new calibration: the Study 26 models and levels (results/calib26.json
"chosen") are reused unchanged. tidy, messy, same x seeds 32001-32100 for each included model. Writes results/specs_study32.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
chosen = json.load(open(ROOT / "results/calib26.json"))["chosen"]
specs = [dict(trial_id=f"s32|{m}|{c}|{sd}|{lv}", mod="realenv26", model=m, cond=c, seed=sd, level=lv)
         for m, lv in sorted(chosen.items()) if lv for sd in range(32001, 32101) for c in ("tidy", "messy", "same")]
json.dump(specs, open(ROOT / "results/specs_study32.json", "w"), indent=0); print(len(specs), sorted((m, l) for m, l in chosen.items() if l))
