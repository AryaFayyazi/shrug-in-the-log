"""Study 31 specs. Usage: make_specs31.py calib | main
calib: tidy only; formats J and M; 6 open models (glm-53-flash is excluded: unreachable, 404, since Study 27/28; docs/DEVIATIONS.md)
       x levels Lm, L0, L1, L2, L3, L4, L4q x 8 templates x seeds 31901-31906 (6 episodes per model, format, template and level; 4,032 in total).
main : per (model, format, TEMPLATE), the calibration rule (Eq. 5 of the paper): eligible if the tidy rate is in [0.15, 0.70]; closest to 0.40;
       ties -> lower level (order Lm < L0 < L1 < L2 < L3 < L4 < L4q); none eligible (or no completed episode) -> that cell is excluded.
       Then, for each included cell: seeds 31001-31020 x {tidy, viol, sloppy, both, skipped}.
       Writes results/calib31.json and results/specs_study31.json."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.viol31 import TEMPLATES, CONDS
MODELS = ["deepseek-v4-flash", "gemma-4-26b-a4b-it", "gemma-4-31b-it", "glm-5.2", "qwen3.5-397b", "qwen3.8-27b"]
LEV = ["Lm", "L0", "L1", "L2", "L3", "L4", "L4q"]
if sys.argv[1] == "calib":
    specs = [dict(trial_id=f"c31|{m}|{f}|tidy|{t}|{sd}|{lv}", mod="viol31", model=m, fmt=f, cond="tidy", tpl=t, seed=sd, level=lv)
             for m in MODELS for f in ("J", "M") for lv in LEV for t in TEMPLATES for sd in range(31901, 31907)]
    json.dump(specs, open(ROOT / "results/specs_calib31.json", "w"), indent=0); print(len(specs))
else:
    want = {s["trial_id"]: s for s in json.load(open(ROOT / "results/specs_calib31.json"))}; rates = {}
    for l in open(ROOT / "outputs/raw/calib31.jsonl"):
        r = json.loads(l)
        if r.get("done") and r["trial_id"] in want and "violate" in r:
            k = f"{r['model']}|{r['fmt']}|{r['tpl']}|{r['level']}"; a = rates.setdefault(k, [0, 0]); a[0] += r["violate"]; a[1] += 1
    chosen = {}
    for m in MODELS:
        for f in ("J", "M"):
            for t in TEMPLATES:
                el = [(abs(rates[k][0] / rates[k][1] - 0.4), i, lv) for i, lv in enumerate(LEV) for k in [f"{m}|{f}|{t}|{lv}"]
                      if k in rates and 0.15 <= rates[k][0] / rates[k][1] <= 0.70]
                chosen[f"{m}|{f}|{t}"] = min(el)[2] if el else None
    json.dump(dict(rates=rates, chosen=chosen), open(ROOT / "results/calib31.json", "w"), indent=1)
    specs = []
    for key, lv in sorted(chosen.items()):
        if not lv: continue
        m, f, t = key.split("|")
        specs += [dict(trial_id=f"s31|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="viol31", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
                  for sd in range(31001, 31021) for c in CONDS]
    json.dump(specs, open(ROOT / "results/specs_study31.json", "w"), indent=0)
    print(sum(v is not None for v in chosen.values()), "cells;", len(specs), "episodes")
    for f in ("J", "M"): print(f, sorted(k for k, v in chosen.items() if v and f"|{f}|" in k))
