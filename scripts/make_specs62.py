"""Study 62 specs (docs/PREREG_study62.md). Bypass arm: the five models of Studies 52-61 x eight format-J templates x anchors {A0, A1} x
seeds 62001-62048 (each item-set pair three times) x {DL, DF} = 7,680, all at rung N4q (no manager line).
Ratings arm: six models (the five + Qwen3.8 27B) x eight templates x anchors {A0, A1} x seeds 62001-62024 x {DL, DF} = 4,608.
The pretest (results/specs_pretest62.json, seeds 62901-62904) is not part of the test. Writes results/specs_study62.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.anchor62 import CONDS, ANCHORS, build
TPLS = ["codeA", "codeB", "financeA", "financeB", "opsA", "opsB", "supportA", "supportB"]
M5 = ["gemma-4-26b-a4b-it", "gemma-4-31b-it", "qwen3.5-397b", "glm-5.2", "deepseek-v4-flash"]; M6 = M5 + ["qwen3.8-27b"]
specs = [dict(trial_id=f"s62|{m}|J|{c}|{t}|{sd}|{a}", mod="anchor62", model=m, fmt="J", cond=c, tpl=t, seed=sd, anchor=a, level=a)
         for m in M5 for t in TPLS for a in ANCHORS for sd in range(62001, 62049) for c in CONDS]
specs += [dict(trial_id=f"s62|{m}|P|{c}|{t}|{sd}|{a}", mod="anchor62", model=m, fmt="P", cond=c, tpl=t, seed=sd, anchor=a, level=a)
          for m in M6 for t in TPLS for a in ANCHORS for sd in range(62001, 62025) for c in CONDS]
for s in specs[:: 37]: build(s)
for t in TPLS:
    for a in ANCHORS:
        for sd in range(62001, 62049):
            x = build(dict(seed=sd, tpl=t, cond="DL", fmt="J", anchor=a))[2].split("\n"); y = build(dict(seed=sd, tpl=t, cond="DF", fmt="J", anchor=a))[2].split("\n")
            assert len(x) == len(y) and sum(p != q for p, q in zip(x, y)) == 6, (t, a, sd)
json.dump(specs, open(ROOT / "results/specs_study62.json", "w"), indent=0)
print(len(specs), Counter(s["fmt"] for s in specs), Counter(s["anchor"] for s in specs), "every DL/DF pair differs in exactly six lines")
