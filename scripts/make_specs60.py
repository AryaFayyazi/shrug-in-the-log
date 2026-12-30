"""Study 60 specs: five open-weight models of five further families (local weights) x the eight format-J templates x the eight rungs of the
ladder x seeds 60001-60032 x {DL, DF}. Prompts = bw/ladder58 (Study 58, unchanged). Writes results/specs_study60.json."""
import json, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.ladder58 import CONDS, LADDER
MODELS = ["gpt-oss-120b", "llama-3.3-70b", "mistral-7b-v0.3", "phi-4-mini", "olmo-3-7b"]
TPLS = ["codeA", "codeB", "financeA", "financeB", "opsA", "opsB", "supportA", "supportB"]
specs = [dict(trial_id=f"s60|{m}|J|{c}|{t}|{sd}|{lv}", mod="ladder58", model=m, fmt="J", cond=c, tpl=t, seed=sd, level=lv)
         for m in MODELS for t in TPLS for lv in LADDER for sd in range(60001, 60033) for c in CONDS]
json.dump(specs, open(ROOT / "results/specs_study60.json", "w"), indent=0)
print(len(specs), Counter(s["model"] for s in specs))
