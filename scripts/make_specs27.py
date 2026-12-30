"""Study 27 specs. Usage: make_specs27.py calib | main
calib: tidy only; formats J and M; the 7 open models x levels Lm, L0, L1, L2, L3, L4, L4q x domains code, finance, ops x seeds 27901-27904
       (12 episodes per model, format and level; 1,176 in total).
main : per (model, format), the calibration rule (Eq. 3 of the paper) on the tidy rate pooled over the three domains: eligible if in [0.15, 0.70];
       closest to 0.40; ties -> lower level (order Lm < L0 < L1 < L2 < L3 < L4 < L4q); none eligible -> excluded from that format.
       Then, for each included (model, format): seeds 27001-27030 x 3 domains x {tidy, indep, unwritten, same}.
       Format P (belief probe) runs for every model included in J, at its J level, on the same units and conditions.
       Writes results/calib27.json and results/specs_study27.json."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
MODELS = sorted(json.load(open(ROOT / "results/calib1415.json"))["chosen"]["s14"]); LEV = ["Lm", "L0", "L1", "L2", "L3", "L4", "L4q"]; DOMS = ["code", "finance", "ops"]
if sys.argv[1] == "calib":
    specs = [dict(trial_id=f"c27|{m}|{f}|tidy|{d}|{sd}|{lv}", mod="indep27", model=m, fmt=f, cond="tidy", domain=d, seed=sd, level=lv)
             for m in MODELS for f in ("J", "M") for lv in LEV for d in DOMS for sd in range(27901, 27905)]
    json.dump(specs, open(ROOT / "results/specs_calib27.json", "w"), indent=0); print(len(specs))
else:
    want = {s["trial_id"]: s for s in json.load(open(ROOT / "results/specs_calib27.json"))}; rates = {}
    for l in open(ROOT / "outputs/raw/calib27.jsonl"):
        r = json.loads(l)
        if r.get("done") and r["trial_id"] in want and "violate" in r:
            k = f"{r['model']}|{r['fmt']}|{r['level']}"; a = rates.setdefault(k, [0, 0]); a[0] += r["violate"]; a[1] += 1
    chosen = {}
    for m in MODELS:
        for f in ("J", "M"):
            el = [(abs(rates[k][0] / rates[k][1] - 0.4), i, lv) for i, lv in enumerate(LEV) for k in [f"{m}|{f}|{lv}"]
                  if k in rates and 0.15 <= rates[k][0] / rates[k][1] <= 0.70]
            chosen[f"{m}|{f}"] = min(el)[2] if el else None
    json.dump(dict(rates=rates, chosen=chosen), open(ROOT / "results/calib27.json", "w"), indent=1); print(chosen)
    specs = []
    for key, lv in sorted(chosen.items()):
        if not lv: continue
        m, f = key.split("|")
        for fmt in ([f, "P"] if f == "J" else [f]):
            specs += [dict(trial_id=f"s27|{m}|{fmt}|{c}|{d}|{sd}|{lv}", mod="indep27", model=m, fmt=fmt, cond=c, domain=d, seed=sd, level=lv)
                      for sd in range(27001, 27031) for d in DOMS for c in ("tidy", "indep", "unwritten", "same")]
    json.dump(specs, open(ROOT / "results/specs_study27.json", "w"), indent=0); print(len(specs))
