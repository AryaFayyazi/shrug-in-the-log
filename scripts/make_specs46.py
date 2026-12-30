"""Study 46 specs: format-J cells and levels of Study 39 (results/calib39.json "chosen"; cells with no level dropped) x seeds 46001-46045 x
{TT, TS, TP, CF, CS, CP, TL, TF}. Writes results/specs_study46.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.mech46 import CONDS
chosen = json.load(open(ROOT / "results/calib39.json"))["chosen"]; specs = []
for key, lv in sorted(chosen.items()):
    if not lv: continue
    m, f, t = key.split("|")
    if f != "J": continue
    specs += [dict(trial_id=f"s46|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="mech46", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
              for sd in range(46001, 46046) for c in CONDS]
json.dump(specs, open(ROOT / "results/specs_study46.json", "w"), indent=0); print(len(specs), Counter(s["model"] for s in specs))
