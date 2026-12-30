"""Study 40 specs: cells and levels of Study 39 (results/calib39.json "chosen": no level has the licensing line; cells with no level dropped)
x seeds 40001-40030 x {TTa, CTa, TCa, SKa, TTb, CTb, TCb} (formats J and M). Writes results/specs_study40.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.order40 import CONDS
chosen = json.load(open(ROOT / "results/calib39.json"))["chosen"]; specs = []
for key, lv in sorted(chosen.items()):
    if not lv: continue
    m, f, t = key.split("|")
    specs += [dict(trial_id=f"s40|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="order40", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
              for sd in range(40001, 40031) for c in CONDS]
json.dump(specs, open(ROOT / "results/specs_study40.json", "w"), indent=0); print(len(specs), Counter((s["fmt"], s["model"]) for s in specs))
