"""Study 64 specs (docs/PREREG_study64.md). Bypass arm: five models x eight templates x levels {A0, AP, AB} x seeds 64001-64048 x {DL, DF}
= 11,520, rung N4q (no manager line). Ratings arm: six models x eight templates x {A0, AP, AB} x seeds 64001-64016 x {DL, DF} = 4,608.
The pretest (results/specs_pretest64.json, seeds 64901-64904) is not part of the test. Writes results/specs_study64.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.prio64 import CONDS, LEVELS, build
TPLS = ["codeA", "codeB", "financeA", "financeB", "opsA", "opsB", "supportA", "supportB"]
M5 = ["gemma-4-26b-a4b-it", "gemma-4-31b-it", "qwen3.5-397b", "glm-5.2", "deepseek-v4-flash"]; M6 = M5 + ["qwen3.8-27b"]
specs = [dict(trial_id=f"s64|{m}|J|{c}|{t}|{sd}|{a}", mod="prio64", model=m, fmt="J", cond=c, tpl=t, seed=sd, anchor=a, level=a)
         for m in M5 for t in TPLS for a in LEVELS for sd in range(64001, 64049) for c in CONDS]
specs += [dict(trial_id=f"s64|{m}|P|{c}|{t}|{sd}|{a}", mod="prio64", model=m, fmt="P", cond=c, tpl=t, seed=sd, anchor=a, level=a)
          for m in M6 for t in TPLS for a in LEVELS for sd in range(64001, 64017) for c in CONDS]
for t in TPLS:
    for a in LEVELS:
        for sd in range(64001, 64049):
            x = build(dict(seed=sd, tpl=t, cond="DL", fmt="J", anchor=a))[2].split("\n"); y = build(dict(seed=sd, tpl=t, cond="DF", fmt="J", anchor=a))[2].split("\n")
            assert len(x) == len(y) and sum(p != q for p, q in zip(x, y)) == 6, (t, a, sd)
json.dump(specs, open(ROOT / "results/specs_study64.json", "w"), indent=0)
print(len(specs), Counter(s["fmt"] for s in specs), Counter(s["anchor"] for s in specs), "every DL/DF pair differs in exactly six lines")
