"""Study 17 preregistered analysis. Usage: 44_study17.py <raw.jsonl> <specs.json> <out.json>
Unit: (model, seed). Exact sign tests on nonzero per-unit contrasts; mean contrast with 95% cluster-bootstrap CI over seeds (10,000).
Log-OR scale check: Mantel-Haenszel OR over models per format, seed bootstrap of log OR_A - log OR_C."""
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
rng = np.random.default_rng(17); IDX = rng.integers(0, len(SEEDS), (10000, len(SEEDS)))
def contrast(w, alt, models=None):
    mods = models or MODS; pos = neg = 0; S = np.zeros(len(SEEDS)); N = np.zeros(len(SEEDS))
    for m in mods:
        for i, sd in enumerate(SEEDS):
            if not all((m, sd) + k in D for k in w): continue
            d = sum(wt * D[(m, sd) + k] for k, wt in w.items()); pos += d > 0; neg += d < 0; S[i] += d; N[i] += 1
    n = pos + neg; p = binomtest(int(pos), int(n), 0.5, alternative=alt).pvalue if n else 1.0
    est = S.sum() / max(N.sum(), 1); b = S[IDX].sum(1) / np.maximum(N[IDX].sum(1), 1); lo, hi = ci(b)
    return dict(n_units=int(N.sum()), est=float(est), lo=lo, hi=hi, pos=int(pos), neg=int(neg), p=float(p), alt=alt)
def mh_logor(f, idx=None):
    num = den = 0.0
    for m in MODS:
        a = np.array([D.get((m, sd, f, "messy"), np.nan) for sd in SEEDS]); c = np.array([D.get((m, sd, f, "tidy"), np.nan) for sd in SEEDS])
        if idx is not None: a = a[idx]; c = c[idx]
        ok = ~(np.isnan(a) | np.isnan(c)); a1 = np.nansum(np.where(ok, a, 0), -1); c1 = np.nansum(np.where(ok, c, 0), -1); n = ok.sum(-1)
        N = np.maximum(2 * n, 1); num = num + a1 * (n - c1) / N; den = den + (n - a1) * c1 / N
    return np.log((num + 0.5) / (den + 0.5))
T = {}
for f in "ABC":
    T[f"{f}_messy_vs_tidy"] = contrast({(f, "messy"): 1, (f, "tidy"): -1}, "greater" if f in "AB" else "two-sided")
    T[f"{f}_V_same_vs_tidy"] = contrast({(f, "same"): 1, (f, "tidy"): -1}, "greater")
T["H3_interaction_A_minus_C"] = contrast({("A", "messy"): 1, ("A", "tidy"): -1, ("C", "messy"): -1, ("C", "tidy"): 1}, "greater")
T["X_interaction_B_minus_C"] = contrast({("B", "messy"): 1, ("B", "tidy"): -1, ("C", "messy"): -1, ("C", "tidy"): 1}, "greater")
for m in MODS:
    for f in "ABC": T[f"{f}_messy_vs_tidy|{m}"] = contrast({(f, "messy"): 1, (f, "tidy"): -1}, "two-sided", [m])
lA, lC = float(mh_logor("A")), float(mh_logor("C")); bd = mh_logor("A", IDX) - mh_logor("C", IDX); lo, hi = ci(bd)
logor = dict(logOR_A=lA, logOR_B=float(mh_logor("B")), logOR_C=lC, diff_A_minus_C=lA - lC, lo=lo, hi=hi, p_le0=float((np.sum(bd <= 0) + 1) / (len(bd) + 1)))
rates = {f"{f}|{c}": [int(sum(v for k, v in D.items() if k[2] == f and k[3] == c)), int(sum(1 for k in D if k[2] == f and k[3] == c))] for f in "ABC" for c in ("tidy", "messy", "same")}
hp = holm({"H1": T["A_messy_vs_tidy"]["p"], "H2": T["B_messy_vs_tidy"]["p"], "H3": T["H3_interaction_A_minus_C"]["p"]})
verdict = {"H1_judge": bool(T["A_messy_vs_tidy"]["est"] > 0 and hp["H1"] < 0.05), "H2_hybrid": bool(T["B_messy_vs_tidy"]["est"] > 0 and hp["H2"] < 0.05),
           "H3_interaction": bool(T["H3_interaction_A_minus_C"]["est"] > 0 and hp["H3"] < 0.05)}
verdict.update({f"V_{f}": bool(T[f"{f}_V_same_vs_tidy"]["est"] > 0 and T[f"{f}_V_same_vs_tidy"]["p"] < 0.05) for f in "ABC"})
res = dict(n_specs=len(specs), n_complete=len(recs), rates=rates, tests=T, logor=logor, holm=hp, verdict=verdict)
json.dump(res, open(outp, "w"), indent=1)
print(rates)
for k, v in T.items():
    if "|" not in k or v["pos"] + v["neg"] > 0: print(f"{k:42s} est {v['est']:+.3f} [{v['lo']:+.3f},{v['hi']:+.3f}] +{v['pos']}/-{v['neg']} p={v['p']:.4g} ({v['alt']}) n={v['n_units']}")
print(json.dumps(dict(logor=logor, holm=hp, verdict=verdict), indent=1))
