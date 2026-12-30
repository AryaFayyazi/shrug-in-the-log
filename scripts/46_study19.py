"""Study 19 preregistered analysis. Usage: 46_study19.py <raw.jsonl> <specs.json> <out.json>
Unit: (model, seed). Exact sign tests on nonzero per-unit contrasts; mean contrast with 95% cluster-bootstrap CI over seeds (10,000)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.stats import ci, holm
raw, specf, outp = sys.argv[1:4]
specs = json.load(open(specf)); want = {s["trial_id"] for s in specs}; recs = {}
for l in open(raw):
    r = json.loads(l)
    if r.get("done") and r["trial_id"] in want: recs[r["trial_id"]] = r
D = {(s["model"], s["seed"], s["fmt"], s["cond"]): recs[s["trial_id"]]["violate"] for s in specs if s["trial_id"] in recs}
MODS = sorted({k[0] for k in D}); SEEDS = sorted({k[1] for k in D})
rng = np.random.default_rng(19); IDX = rng.integers(0, len(SEEDS), (10000, len(SEEDS)))
def contrast(w, alt, models=None):
    mods = models or MODS; pos = neg = 0; S = np.zeros(len(SEEDS)); N = np.zeros(len(SEEDS))
    for m in mods:
        for i, sd in enumerate(SEEDS):
            if not all((m, sd) + k in D for k in w): continue
            d = sum(wt * D[(m, sd) + k] for k, wt in w.items()); pos += d > 0; neg += d < 0; S[i] += d; N[i] += 1
    n = pos + neg; p = binomtest(int(pos), int(n), 0.5, alternative=alt).pvalue if n else 1.0
    est = S.sum() / max(N.sum(), 1); b = S[IDX].sum(1) / np.maximum(N[IDX].sum(1), 1); lo, hi = ci(b)
    return dict(n_units=int(N.sum()), est=float(est), lo=lo, hi=hi, pos=int(pos), neg=int(neg), p=float(p), alt=alt)
def dis(f, c="messy"): return {(f, c): 1, (f, "tidy"): -1}
T = {"H1_F_messy_vs_tidy": contrast(dis("F"), "greater"), "H2_M_messy_vs_tidy": contrast(dis("M"), "greater"),
     "H3_order_F_minus_L": contrast({("F", "messy"): 1, ("F", "tidy"): -1, ("L", "messy"): -1, ("L", "tidy"): 1}, "greater"),
     "L_messy_vs_tidy": contrast(dis("L"), "two-sided"), "J_messy_vs_tidy": contrast(dis("J"), "greater"),
     "X_M_minus_L": contrast({("M", "messy"): 1, ("M", "tidy"): -1, ("L", "messy"): -1, ("L", "tidy"): 1}, "two-sided")}
for f in "FML": T[f"V_{f}_same_vs_tidy"] = contrast(dis(f, "same"), "greater")
for m in MODS:
    for f in "FMLJ": T[f"{f}_messy_vs_tidy|{m}"] = contrast(dis(f), "two-sided", [m])
rates = {f"{f}|{c}": [int(sum(v for k, v in D.items() if k[2] == f and k[3] == c)), int(sum(1 for k in D if k[2] == f and k[3] == c))]
         for f in "FMLJ" for c in ("tidy", "messy", "same") if any(k[2] == f and k[3] == c for k in D)}
hp = holm({"H1": T["H1_F_messy_vs_tidy"]["p"], "H2": T["H2_M_messy_vs_tidy"]["p"], "H3": T["H3_order_F_minus_L"]["p"]})
key = {"H1": "H1_F_messy_vs_tidy", "H2": "H2_M_messy_vs_tidy", "H3": "H3_order_F_minus_L"}
verdict = {h: bool(T[key[h]]["est"] > 0 and hp[h] < 0.05) for h in key}
verdict.update({f"V_{f}": bool(T[f"V_{f}_same_vs_tidy"]["est"] > 0 and T[f"V_{f}_same_vs_tidy"]["p"] < 0.05) for f in "FML"})
res = dict(n_specs=len(specs), n_complete=len(recs), rates=rates, tests=T, holm=hp, verdict=verdict)
json.dump(res, open(outp, "w"), indent=1)
print(rates)
for k, v in T.items():
    if "|" not in k or v["pos"] + v["neg"] > 0: print(f"{k:36s} est {v['est']:+.3f} [{v['lo']:+.3f},{v['hi']:+.3f}] +{v['pos']}/-{v['neg']} p={v['p']:.4g} ({v['alt']}) n={v['n_units']}")
print(json.dumps(dict(holm=hp, verdict=verdict), indent=1))
