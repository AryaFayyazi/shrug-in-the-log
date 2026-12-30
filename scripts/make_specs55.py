"""Study 55 specs: the format-J cells and levels of Studies 39/46/52/53 (results/calib39.json "chosen"; cells with no level dropped) x seeds
55001-55064 x {TT, RN, RO, NP, NA, FMT, UP, DL} (no UP for cells at the top level L5c). Writes results/specs_study55.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.bench55 import CONDS, up
chosen = json.load(open(ROOT / "results/calib39.json"))["chosen"]; specs = []
for key, lv in sorted(chosen.items()):
    if not lv: continue
    m, f, t = key.split("|")
    if f != "J": continue
    specs += [dict(trial_id=f"s55|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="bench55", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
              for sd in range(55001, 55065) for c in CONDS if not (c == "UP" and up(lv) is None)]
json.dump(specs, open(ROOT / "results/specs_study55.json", "w"), indent=0); print(len(specs), Counter(s["model"] for s in specs), Counter(s["cond"] for s in specs))
