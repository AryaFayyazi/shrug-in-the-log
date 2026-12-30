"""Study 52 specs: the format-J cells and levels of Studies 39/46 (results/calib39.json "chosen"; cells with no level dropped) x seeds 52001-52064 x
{TT, DL, DF}. Writes results/specs_study52.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.tone52 import CONDS
chosen = json.load(open(ROOT / "results/calib39.json"))["chosen"]; specs = []
for key, lv in sorted(chosen.items()):
    if not lv: continue
    m, f, t = key.split("|")
    if f != "J": continue
    specs += [dict(trial_id=f"s52|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="tone52", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
              for sd in range(52001, 52065) for c in CONDS]
json.dump(specs, open(ROOT / "results/specs_study52.json", "w"), indent=0); print(len(specs), Counter(s["model"] for s in specs))
