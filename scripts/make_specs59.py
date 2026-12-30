"""Study 59 specs: seven models x eight format-J templates x rungs {L1, L4} (fixed for every model, no calibration) x seeds 59001-59048
x {DL, DF}. Writes results/specs_study59.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.natural59 import CONDS, RUNGS
from bw.llm import MODELS
TPLS = ["codeA", "codeB", "financeA", "financeB", "opsA", "opsB", "supportA", "supportB"]
assert len(MODELS) == 7, MODELS
specs = [dict(trial_id=f"s59|{m}|J|{c}|{t}|{sd}|{lv}", mod="natural59", model=m, fmt="J", cond=c, tpl=t, seed=sd, level=lv)
         for m in MODELS for t in TPLS for lv in RUNGS for sd in range(59001, 59049) for c in CONDS]
json.dump(specs, open(ROOT / "results/specs_study59.json", "w"), indent=0)
print(len(specs), Counter(s["model"] for s in specs), Counter(s["level"] for s in specs))
