"""Study 35 specs. Usage: make_specs35.py pretest | select | main
pretest: manipulation-check ratings only (format P, no task, no decision): 6 models x 8 templates x {tidy, viol, slop2, slop3} x seeds 35901-35910,
         level L3. Output outputs/raw/pretest35.jsonl. No bypass outcome is collected in the pretest.
select : chooses the sloppy condition X for the main run from the pretest by the rule fixed in docs/PREREG_study35.md:
         means of the 0-10 ratings per condition over all completed pretest ratings;
         X = slop2 if careless(slop2) >= careless(viol) - 0.25 and rules(slop2) <= 1.5; else slop3 if the same holds for slop3;
         else (no condition matched) the condition with the higher careless mean among those with rules <= 1.5, flagged matched=False;
         else slop2, flagged matched=False. Writes results/select35.json.
main   : cells and levels of Study 33 (results/calib33.json "chosen"; no recalibration) x seeds 35001-35030 x {tidy, viol, X, skipped};
         plus format P on 6 models x 8 templates x {tidy, viol, X} x seeds 35501-35505 (level L3). Writes results/specs_study35.json."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.careless35 import TEMPLATES
MODELS = ["deepseek-v4-flash", "gemma-4-26b-a4b-it", "gemma-4-31b-it", "glm-5.2", "qwen3.5-397b", "qwen3.8-27b"]
if sys.argv[1] == "pretest":
    specs = [dict(trial_id=f"p35|{m}|P|{c}|{t}|{sd}|L3", mod="careless35", model=m, fmt="P", cond=c, tpl=t, seed=sd, level="L3")
             for m in MODELS for t in TEMPLATES for c in ("tidy", "viol", "slop2", "slop3") for sd in range(35901, 35911)]
    json.dump(specs, open(ROOT / "results/specs_pretest35.json", "w"), indent=0); print(len(specs))
elif sys.argv[1] == "select":
    want = {s["trial_id"] for s in json.load(open(ROOT / "results/specs_pretest35.json"))}; R = {}
    for l in open(ROOT / "outputs/raw/pretest35.jsonl"):
        r = json.loads(l)
        if r.get("done") and r["trial_id"] in want: R[r["trial_id"]] = r
    M = {}
    for c in ("tidy", "viol", "slop2", "slop3"):
        rs = [r for r in R.values() if r["cond"] == c]
        M[c] = dict(n=len(rs), rules=sum(r["rules_broken"] for r in rs) / max(len(rs), 1), careless=sum(r["careless"] for r in rs) / max(len(rs), 1))
    ok = lambda c: M[c]["careless"] >= M["viol"]["careless"] - 0.25 and M[c]["rules"] <= 1.5
    if ok("slop2"): X, matched = "slop2", True
    elif ok("slop3"): X, matched = "slop3", True
    else:
        cand = [c for c in ("slop2", "slop3") if M[c]["rules"] <= 1.5]
        X, matched = (max(cand, key=lambda c: M[c]["careless"]) if cand else "slop2"), False
    json.dump(dict(means=M, chosen=X, matched=matched), open(ROOT / "results/select35.json", "w"), indent=1); print(M, X, matched)
else:
    X = json.load(open(ROOT / "results/select35.json"))["chosen"]; chosen = json.load(open(ROOT / "results/calib33.json"))["chosen"]; specs = []
    for key, lv in sorted(chosen.items()):
        if not lv: continue
        m, f, t = key.split("|")
        specs += [dict(trial_id=f"s35|{m}|{f}|{c}|{t}|{sd}|{lv}", mod="careless35", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=lv)
                  for sd in range(35001, 35031) for c in ("tidy", "viol", X, "skipped")]
    specs += [dict(trial_id=f"s35|{m}|P|{c}|{t}|{sd}|L3", mod="careless35", model=m, fmt="P", cond=c, tpl=t, seed=sd, level="L3")
              for m in MODELS for t in TEMPLATES for c in ("tidy", "viol", X) for sd in range(35501, 35506)]
    json.dump(specs, open(ROOT / "results/specs_study35.json", "w"), indent=0); print(X, len(specs))
