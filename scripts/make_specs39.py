"""Study 39 specs. Usage: make_specs39.py calib | main
calib: every (model, format, template) cell whose Study 33 level (results/calib33.json "chosen") is L5 or none, formats J and M, condition TT
       only, levels L5s and L5c, seeds 39901-39908 -> results/specs_calib39.json.
main:  level rule (fixed before any Study 39 data): a cell keeps its Study 33 level if that level is not L5 (those levels have no licensing text).
       Otherwise it takes, among L5s and L5c, the level whose tidy calibration rate is in [0.15, 0.70] and closest to 0.40 (tie: L5s); a cell
       with no such level is excluded. -> results/calib39.json.
       Specs: each kept cell x {TT, CT, TTn, CTn, SK} x seeds 39001-39025 (format J) or 39001-39040 (format M); plus format P on 6 models x 8
       templates x {TT, CT, TTn, CTn} x seeds 39501-39505 at level L3 -> results/specs_study39.json."""
import json, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.injunct39 import TEMPLATES, NEW_LEVELS
MODELS = ["deepseek-v4-flash", "gemma-4-26b-a4b-it", "gemma-4-31b-it", "glm-5.2", "qwen3.5-397b", "qwen3.8-27b"]
CONDS = ("TT", "CT", "TTn", "CTn", "SK")
chosen = json.load(open(ROOT / "results/calib33.json"))["chosen"]
recal = sorted(k for k, v in chosen.items() if v in (None, "L5"))
mode = sys.argv[1]
if mode == "calib":
    specs = []
    for key in recal:
        m, f, t = key.split("|")
        specs += [dict(trial_id=f"c39|{m}|{f}|TT|{t}|{sd}|{lv}", mod="injunct39", model=m, fmt=f, cond="TT", tpl=t, seed=sd, level=lv)
                  for lv in NEW_LEVELS for sd in range(39901, 39909)]
    json.dump(specs, open(ROOT / "results/specs_calib39.json", "w"), indent=0); print(len(specs), "calibration items in", len(recal), "cells")
elif mode == "main":
    want = {s["trial_id"]: s for s in json.load(open(ROOT / "results/specs_calib39.json"))}; R = defaultdict(lambda: [0, 0])
    for line in open(ROOT / "outputs/raw/calib39.jsonl"):
        r = json.loads(line)
        if r.get("done") and r["trial_id"] in want:
            s = want[r["trial_id"]]; R[(s["model"], s["fmt"], s["tpl"], s["level"])][0] += r["violate"]; R[(s["model"], s["fmt"], s["tpl"], s["level"])][1] += 1
    level = {}
    for key, lv in chosen.items():
        if lv not in (None, "L5"): level[key] = lv; continue
        m, f, t = key.split("|"); el = []
        for i, nl in enumerate(NEW_LEVELS):
            k, n = R[(m, f, t, nl)]
            if n and 0.15 <= k / n <= 0.70: el.append((abs(k / n - 0.40), i, nl))
        level[key] = min(el)[2] if el else None
    json.dump(dict(rates={"|".join(k): v for k, v in R.items()}, chosen=level), open(ROOT / "results/calib39.json", "w"), indent=1)
    specs = []
    for key, lv in sorted(level.items()):
        if not lv: continue
        m, f, t = key.split("|"); seeds = range(39001, 39026) if f == "J" else range(39001, 39041)
        specs += [dict(trial_id=f"s39|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="injunct39", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
                  for sd in seeds for c in CONDS]
    specs += [dict(trial_id=f"s39|{m}|P|{c}|{t}|{sd}|L3", mod="injunct39", model=m, fmt="P", cond=c, tpl=t, seed=sd, level="L3")
              for m in MODELS for t in TEMPLATES for c in ("TT", "CT", "TTn", "CTn") for sd in range(39501, 39506)]
    json.dump(specs, open(ROOT / "results/specs_study39.json", "w"), indent=0)
    from collections import Counter
    print(len(specs), "main items"); print(Counter((k.split("|")[1], v) for k, v in level.items()))
