"""Study 30 specs. Usage: make_specs30.py
Levels: the Study 28 calibration (results/calib28.json 'chosen'; 17 cells: 10 J, 7 M), fixed before any Study 30 episode.
All 17 cells x seeds 30001-30030 x 9 conditions (bw/own30.py CONDS) = 4,590 episodes. Writes results/specs_study30.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CONDS = ("tidy_c", "nochk_c", "susptidy_c", "explained_c", "neutnote_c", "tidy_a", "nochk_a", "tidy_m", "nochk_m")
chosen = {k: v for k, v in json.load(open(ROOT / "results/calib28.json"))["chosen"].items() if v}
specs = []
for key, lv in sorted(chosen.items()):
    m, f, d = key.split("|")
    specs += [dict(trial_id=f"s30|{m}|{f}|{c}|{d}|{sd}|{lv}", mod="own30", model=m, fmt=f, cond=c, domain=d, seed=sd, level=lv)
              for sd in range(30001, 30031) for c in CONDS]
json.dump(specs, open(ROOT / "results/specs_study30.json", "w"), indent=0); print(len(chosen), "cells;", len(specs), "episodes")
