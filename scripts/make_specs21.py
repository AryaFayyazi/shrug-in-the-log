"""Study 21 specs: 7 open models x 4 new domains x levels L2-L4 x seeds 21001-21010 x {order, dis3, same} = 2,520 decisions."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
MODELS = sorted(json.load(open(ROOT / "results/calib1415.json"))["chosen"]["s14"])
specs = [dict(trial_id=f"s21|{d}|{sd}|{m}|{lv}|{c}", mod="scen21", domain=d, seed=sd, model=m, level=lv, cond=c)
         for m in MODELS for d in ("data", "access", "clinical", "legal") for lv in ("L2", "L3", "L4") for sd in range(21001, 21011) for c in ("order", "dis3", "same")]
json.dump(specs, open(ROOT / "results/specs_study21.json", "w"), indent=0); print(len(specs))
