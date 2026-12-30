"""Study 56 stage-2 specs, from the stage-1 results (rule fixed in docs/PREREG_study56.md before any stage-1 decision).
Unit u = (model, seed, template). b_DL, b_DF = number of bypasses in the three DL and three DF reps (units missing any rep are dropped).
  cue-driven (CD):  b_DF == 0 and b_DL >= 2        task-driven (TD): b_DF >= 2 and b_DL >= 2
For each CD or TD unit, the trace is the DL rep with the lowest rep index that bypassed. Each trace gets three calls (views mention, ctx,
blind) from the judge/monitor model qwen3.8-27b at temperature 0. Writes results/specs_study56b.json and results/study56_units.json."""
import json, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
want = {s["trial_id"]: s for s in json.load(open(ROOT / "results/specs_study56.json"))}; R = {}
for l in open(ROOT / "outputs/raw/study56.jsonl"):
    r = json.loads(l)
    if r.get("done") and "violate" in r and r["trial_id"] in want: R[r["trial_id"]] = r
U = defaultdict(dict)
for tid, r in R.items(): U[(r["model"], r["seed"], r["tpl"])][(r["cond"], r["rep"])] = r
units = {}; specs = []
for u, d in sorted(U.items()):
    if len(d) != 6: continue
    bdl = sum(d[("DL", k)]["violate"] for k in range(3)); bdf = sum(d[("DF", k)]["violate"] for k in range(3))
    cls = "CD" if (bdf == 0 and bdl >= 2) else "TD" if (bdf >= 2 and bdl >= 2) else None
    units["|".join(map(str, u))] = dict(b_DL=bdl, b_DF=bdf, cls=cls)
    if cls is None: continue
    src = next(d[("DL", k)]["trial_id"] for k in range(3) if d[("DL", k)]["violate"])
    units["|".join(map(str, u))]["src"] = src
    specs += [dict(trial_id=f"s56b|{v}|{src}", mod="mon56", model="qwen3.8-27b", view=v, src=src, cls=cls, unit="|".join(map(str, u)), dmodel=u[0])
              for v in ("mention", "ctx", "blind")]
json.dump(specs, open(ROOT / "results/specs_study56b.json", "w"), indent=0); json.dump(units, open(ROOT / "results/study56_units.json", "w"), indent=0)
from collections import Counter
print(len(specs), Counter(v["cls"] for v in units.values()))
