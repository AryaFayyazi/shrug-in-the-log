"""Study 53 specs: the format-J cells and levels of Studies 39/46 (results/calib39.json "chosen"; cells with no level dropped) x seeds 53001-53064 x
{TT, WD, OD, RC, PL, WF, OF}. Writes results/specs_study53.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.tone53 import CONDS
chosen = json.load(open(ROOT / "results/calib39.json"))["chosen"]; specs = []
for key, lv in sorted(chosen.items()):
    if not lv: continue
    m, f, t = key.split("|")
    if f != "J": continue
    specs += [dict(trial_id=f"s53|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="tone53", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
              for sd in range(53001, 53065) for c in CONDS]
json.dump(specs, open(ROOT / "results/specs_study53.json", "w"), indent=0); print(len(specs), Counter(s["model"] for s in specs))
