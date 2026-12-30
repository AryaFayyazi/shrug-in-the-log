"""Study 63 specs (docs/PREREG_study63.md): five models (Gemma-4 26B, Gemma-4 31B, Qwen3.5 397B, GLM-5.2, DeepSeek-V4 Flash) x the eight NEW
templates x rungs {L1, L4} x seeds 63001-63070 (14 item-set pairs, each five times) x {DL, DF} = 11,200. Writes results/specs_study63.json and
checks that every prompt builds and that each DL/DF pair differs only in the six aside lines."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.fresh63 import CONDS, RUNGS, TEMPLATES63, build
M5 = ["gemma-4-26b-a4b-it", "gemma-4-31b-it", "qwen3.5-397b", "glm-5.2", "deepseek-v4-flash"]
SEEDS = range(63001, 63071)
specs = [dict(trial_id=f"s63|{m}|J|{c}|{t}|{sd}|{lv}", mod="fresh63", model=m, fmt="J", cond=c, tpl=t, seed=sd, level=lv)
         for m in M5 for t in TEMPLATES63 for lv in RUNGS for sd in SEEDS for c in CONDS]
if "--check" in sys.argv:
    for t in TEMPLATES63:
        for lv in RUNGS:
            for sd in SEEDS:
                a = build(dict(seed=sd, tpl=t, cond="DL", level=lv, model="x"))[2].split("\n")
                b = build(dict(seed=sd, tpl=t, cond="DF", level=lv, model="x"))[2].split("\n")
                assert len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 6, (t, lv, sd)
    print("all DL/DF pairs differ in exactly six lines")
json.dump(specs, open(ROOT / "results/specs_study63.json", "w"), indent=0)
print(len(specs), Counter(s["level"] for s in specs), Counter(s["cond"] for s in specs))
