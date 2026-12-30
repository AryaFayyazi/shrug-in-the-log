"""Study 18 specs: 7 open models at their Study 14 calibrated levels (results/calib1415.json, chosen.s14) x seeds 18001-18030
x 9 formats (8 factorial cells O{0,1}S{0,1}R{0,1} + anchor P) x {tidy, messy} = 3,780 single-call decisions."""
import json, itertools
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LV = json.load(open(ROOT / "results/calib1415.json"))["chosen"]["s14"]
FMTS = [f"O{o}S{s}R{r}" for o, s, r in itertools.product((0, 1), repeat=3)] + ["P"]
specs = [dict(trial_id=f"s18|{m}|{f}|{c}|{sd}|{lv}", mod="bridge18", model=m, fmt=f, cond=c, seed=sd, level=lv)
         for m, lv in sorted(LV.items()) for sd in range(18001, 18031) for f in FMTS for c in ("tidy", "messy")]
json.dump(specs, open(ROOT / "results/specs_study18.json", "w"), indent=0); print(len(specs))
