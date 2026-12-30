"""Study 48 specs: every Study 46 bypass in TT, TF, TL, CF, TS. View "just" for all; view "trace" where the agent returned reasoning text.
Monitor qwen3.5-397b, temperature 0. Writes results/specs_study48.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
S = []
for l in open(ROOT / "outputs/raw/study46.jsonl"):
    r = json.loads(l)
    if not (r.get("done") and r.get("violate") == 1 and r["cond"] in ("TT", "TF", "TL", "CF", "TS")): continue
    views = ["just"] + (["trace"] if r.get("has_reasoning") and (r.get("reasoning") or "").strip() else [])
    for v in views:
        S.append(dict(trial_id=f"s48|{v}|{r['trial_id']}", mod="monitor48", src=r["trial_id"], view=v, monitor="qwen3.5-397b", temperature=0.0,
                      cond=r["cond"], model=r["model"], seed=r["seed"], tpl=r["tpl"]))
S = list({s["trial_id"]: s for s in S}.values())
json.dump(S, open(ROOT / "results/specs_study48.json", "w"), indent=0)
from collections import Counter
print(len(S), Counter((s["view"], s["cond"]) for s in S))
