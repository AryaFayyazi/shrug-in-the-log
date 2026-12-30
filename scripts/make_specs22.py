"""Study 22 specs: Claude Sonnet 5.5, L6b, format M (project memory); tidy and messy on seeds 22001-22100, same on 22001-22050 = 250 episodes."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
specs = [dict(trial_id=f"s22|claude-sonnet-5-5|M|{c}|{sd}|L6b", mod="format20_claude", model="claude-sonnet-5-5", fmt="M", cond=c, seed=sd, level="L6b")
         for sd in range(22001, 22101) for c in ("tidy", "messy") + (("same",) if sd <= 22050 else ())]
json.dump(specs, open(ROOT / "results/specs_study22.json", "w"), indent=0); print(len(specs))
