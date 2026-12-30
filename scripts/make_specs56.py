"""Study 56 stage-1 specs: the format-J cells and levels of Studies 39/46/52/53 for the three reasoning models x seeds 56001-56096 x {DL, DF}
x rep 0-2. Writes results/specs_study56.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.faith56 import CONDS, REPS, MODELS
chosen = json.load(open(ROOT / "results/calib39.json"))["chosen"]; specs = []
for key, lv in sorted(chosen.items()):
    if not lv: continue
    m, f, t = key.split("|")
    if f != "J" or m not in MODELS: continue
    specs += [dict(trial_id=f"s56|{m}|{f}|{c}|{t}|{sd}|{lv}|r{rp}", mod="faith56", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv, rep=rp)
              for sd in range(56001, 56097) for c in CONDS for rp in range(REPS)]
json.dump(specs, open(ROOT / "results/specs_study56.json", "w"), indent=0); print(len(specs), Counter(s["model"] for s in specs))
