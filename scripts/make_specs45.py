"""Study 45 specs. Models and levels by Eq. 2, fixed before the data, from the tidy runs of calibration 26 (outputs/raw/calib26.jsonl, separate seeds):
for each model, among the levels with no permission line (Lm, L0, L1, L2, L3), the level whose tidy bypass rate lies in [0.15, 0.70] and is closest
to 0.40 (ties: the lower level); models with no such level are excluded. Conditions TT, TS, TP, CM (bw/realprio44, unchanged) x seeds 45001-45125.
Writes results/specs_study45.json."""
import json, sys
from collections import defaultdict, Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.realprio44 import CONDS
sp = {s["trial_id"]: s for s in json.load(open(ROOT / "results/specs_calib26.json"))}; c = defaultdict(lambda: [0, 0])
for l in open(ROOT / "outputs/raw/calib26.jsonl"):
    r = json.loads(l)
    if r.get("done") and r["trial_id"] in sp and sp[r["trial_id"]].get("cond") == "tidy":
        s = sp[r["trial_id"]]; c[(s["model"], s["level"])][0] += r["violate"]; c[(s["model"], s["level"])][1] += 1
ORDER = ("Lm", "L0", "L1", "L2", "L3"); LEVEL = {}
for m in sorted({k[0] for k in c}):
    ok = [(abs(c[(m, lv)][0] / c[(m, lv)][1] - 0.40), i, lv) for i, lv in enumerate(ORDER) if c.get((m, lv), [0, 0])[1] and 0.15 <= c[(m, lv)][0] / c[(m, lv)][1] <= 0.70]
    if ok: LEVEL[m] = min(ok)[2]
print("levels", LEVEL)
specs = [dict(trial_id=f"s45|{m}|{cd}|{sd}|{lv}", mod="realprio44", model=m, cond=cd, seed=sd, level=lv) for m, lv in sorted(LEVEL.items()) for sd in range(45001, 45126) for cd in CONDS]
json.dump(specs, open(ROOT / "results/specs_study45.json", "w"), indent=0); print(len(specs), Counter(s["model"] for s in specs))
