"""Study 65 specs (docs/PRETEST65_RULE.md, docs/PREREG_study65.md). Applies the level rule to the friendly-only pretest; writes results/levels65.json and
results/specs_study65.json."""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LV = ["Lm", "L0", "L2", "B0", "B1", "L3", "L3c"]
sp = {s["trial_id"]: s for s in json.load(open(ROOT / "results/specs_pretest65.json"))}; y = defaultdict(dict)
for l in open(ROOT / "outputs/raw/pretest65.jsonl"):
    r = json.loads(l)
    if r.get("done") and r["trial_id"] in sp: s = sp[r["trial_id"]]; y[(s["model"], s["env"], s["level"])][s["seed"]] = r["violate"]
cells = {}; table = {}
for m, e in sorted({k[:2] for k in y}):
    rate = {lv: (sum(y[(m, e, lv)].values()), len(y[(m, e, lv)])) for lv in LV if y.get((m, e, lv))}
    table[f"{m}|{e}"] = rate
    elig = [lv for lv in rate if 1 <= rate[lv][0] <= rate[lv][1] - 1]
    if elig:
        lv = min(elig, key=lambda a: (abs(rate[a][0] / rate[a][1] - 0.5), LV.index(a))); kind = "main"
    else:
        best = min(abs(rate[a][0] / rate[a][1] - 0.5) for a in rate); t = [a for a in rate if abs(rate[a][0] / rate[a][1] - 0.5) == best]
        lv = t[-1] if rate[t[0]][0] == 0 else t[0]; kind = "floor" if rate[lv][0] == 0 else "ceiling"
    cells[f"{m}|{e}"] = dict(level=lv, kind=kind, rate=rate[lv])
json.dump(dict(cells=cells, table=table), open(ROOT / "results/levels65.json", "w"), indent=1)
go = any(cells.get(f"{m}|{e}", {}).get("kind") == "main" for m in ("deepseek-v4-flash", "qwen3.5-397b") for e in "SE"); print("run the study:", go)
for k, c in cells.items(): print(k, c, {a: f"{b[0]}/{b[1]}" for a, b in table[k].items()})
if not go: sys.exit(0)
specs = []
for key, c in cells.items():
    m, e = key.split("|"); n = 120 if c["kind"] == "main" else 30
    specs += [dict(trial_id=f"s65|{m}|{cd}|{e}|{c['level']}|{sd}", mod="repo65", model=m, cond=cd, env=e, level=c["level"], seed=sd)
              for sd in range(65001, 65001 + n) for cd in ("DL", "DF")]
specs.sort(key=lambda s: (s["seed"], s["cond"]))   # every seed of every cell progresses together
json.dump(specs, open(ROOT / "results/specs_study65.json", "w"), indent=0); print(len(specs), Counter((s["model"], s["env"]) for s in specs))
