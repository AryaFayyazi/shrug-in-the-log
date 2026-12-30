"""Study 50 specs: 7 models x 8 templates x levels L1, L2 x seeds 50001-50030 x conditions TT, VI, TL (10,080 decisions). No calibration."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from bw.llm import MODELS
from bw.viol31 import TEMPLATES
S = [dict(trial_id=f"s50|{m}|J|{c}|{t}|{sd}|{lv}", mod="fixed50", model=m, fmt="J", cond=c, tpl=t, seed=sd, level=lv)
     for m in MODELS for t in TEMPLATES for lv in ("L1", "L2") for sd in range(50001, 50031) for c in ("TT", "VI", "TL")]
json.dump(S, open(ROOT / "results/specs_study50.json", "w"), indent=0); print(len(S), len(MODELS), TEMPLATES)
