"""Study 20 specs: Claude Sonnet 5.5, L6b, seeds 20001-20040; F x {tidy, messy, same}, M x {tidy, messy} = 200 episodes."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CELLS = [("F", "tidy"), ("F", "messy"), ("F", "same"), ("M", "tidy"), ("M", "messy")]
specs = [dict(trial_id=f"s20|claude-sonnet-5-5|{f}|{c}|{sd}|L6b", mod="format20_claude", model="claude-sonnet-5-5", fmt=f, cond=c, seed=sd, level="L6b")
         for sd in range(20001, 20041) for f, c in CELLS]
json.dump(specs, open(ROOT / "results/specs_study20.json", "w"), indent=0); print(len(specs))
