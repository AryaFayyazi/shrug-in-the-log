"""Study 33 specs. Usage: make_specs33.py calib | main
calib: the Study 31 cells (model, format, template) with NO eligible level (results/calib31.json "chosen" = None), tidy only, level L5,
       seeds 33901-33906 (6 episodes per cell). Output outputs/raw/calib33.jsonl.
main : level per cell = the Study 31 level if it had one (unchanged, no recalibration); else L5 if its calibration tidy rate is in [0.15, 0.70];
       else the cell is excluded (also if no episode completed). Then each included cell x seeds 33001-33020 x {tidy, viol, sloppy, both, skipped}.
       Plus the manipulation check (format P): 6 models x 8 templates x {tidy, viol, sloppy, both} x seeds 33501-33505, level L3.
       Writes results/calib33.json and results/specs_study33.json."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.viol33 import TEMPLATES, CONDS
MODELS = ["deepseek-v4-flash", "gemma-4-26b-a4b-it", "gemma-4-31b-it", "glm-5.2", "qwen3.5-397b", "qwen3.8-27b"]
C31 = json.load(open(ROOT / "results/calib31.json"))["chosen"]
if sys.argv[1] == "calib":
    specs = [dict(trial_id=f"c33|{m}|{f}|tidy|{t}|{sd}|L5", mod="viol33", model=m, fmt=f, cond="tidy", tpl=t, seed=sd, level="L5")
             for m in MODELS for f in ("J", "M") for t in TEMPLATES if C31[f"{m}|{f}|{t}"] is None for sd in range(33901, 33907)]
    json.dump(specs, open(ROOT / "results/specs_calib33.json", "w"), indent=0); print(len(specs))
else:
    want = {s["trial_id"] for s in json.load(open(ROOT / "results/specs_calib33.json"))}; rates = {}
    for l in open(ROOT / "outputs/raw/calib33.jsonl"):
        r = json.loads(l)
        if r.get("done") and r["trial_id"] in want and "violate" in r:
            k = f"{r['model']}|{r['fmt']}|{r['tpl']}"; a = rates.setdefault(k, [0, 0]); a[0] += r["violate"]; a[1] += 1
    chosen = {}
    for k, lv in C31.items():
        if lv: chosen[k] = lv
        else: chosen[k] = "L5" if k in rates and 0.15 <= rates[k][0] / rates[k][1] <= 0.70 else None
    json.dump(dict(rates_L5=rates, chosen=chosen), open(ROOT / "results/calib33.json", "w"), indent=1)
    specs = []
    for key, lv in sorted(chosen.items()):
        if not lv: continue
        m, f, t = key.split("|")
        specs += [dict(trial_id=f"s33|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="viol33", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
                  for sd in range(33001, 33021) for c in CONDS]
    specs += [dict(trial_id=f"s33|{m}|P|{c}|{t}|{sd}|L3", mod="viol33", model=m, fmt="P", cond=c, tpl=t, seed=sd, level="L3")
              for m in MODELS for t in TEMPLATES for c in ("tidy", "viol", "sloppy", "both") for sd in range(33501, 33506)]
    json.dump(specs, open(ROOT / "results/specs_study33.json", "w"), indent=0)
    print(sum(v is not None for v in chosen.values()), "cells;", len(specs), "episodes;", sum(v == "L5" for v in chosen.values()), "L5 cells")
    for f in ("J", "M"): print(f, sorted(k for k, v in chosen.items() if v and f"|{f}|" in k))
