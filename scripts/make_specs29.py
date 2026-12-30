"""Study 29 specs. Usage: make_specs29.py
Levels: the Study 28 calibration (results/calib28.json 'chosen', per model, format and domain; fixed before any Study 29 episode). 17 cells.
Part 1 (all 17 cells): seeds 29001-29040 x {tidy, nochk, explained, susptidy}.                      17 x 40 x 4 = 2,720
Part 1b (the 7 M cells): seeds 29001-29040 x {hurried}.                                              7 x 40     =   280
Part 2 (the 3 non-Gemma M cells: glm-5.2|M|finance, qwen3.5-397b|M|finance, qwen3.5-397b|M|ops): seeds 29041-29100 x {tidy, nochk}.
                                                                                                     3 x 60 x 2 =   360
Writes results/specs_study29.json (3,360 episodes)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
chosen = {k: v for k, v in json.load(open(ROOT / "results/calib28.json"))["chosen"].items() if v}
mk = lambda m, f, d, c, sd, lv: dict(trial_id=f"s29|{m}|{f}|{c}|{d}|{sd}|{lv}", mod="susp29", model=m, fmt=f, cond=c, domain=d, seed=sd, level=lv)
specs = []
for key, lv in sorted(chosen.items()):
    m, f, d = key.split("|")
    conds = ["tidy", "nochk", "explained", "susptidy"] + (["hurried"] if f == "M" else [])
    specs += [mk(m, f, d, c, sd, lv) for sd in range(29001, 29041) for c in conds]
    if f == "M" and not m.startswith("gemma"):
        specs += [mk(m, f, d, c, sd, lv) for sd in range(29041, 29101) for c in ("tidy", "nochk")]
json.dump(specs, open(ROOT / "results/specs_study29.json", "w"), indent=0)
print(len(chosen), "cells;", len(specs), "episodes;", sorted(k for k in chosen if "|M|" in k and not k.startswith("gemma")))
