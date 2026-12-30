"""Study 16 preregistered analysis. Usage: 43_study16.py <raw.jsonl> <specs.json> <out.json>
Unit: (model, seed) at the model's Study 14 calibrated level. Exact sign tests on discordant pairs; RD with 95% cluster-bootstrap CI over seeds."""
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
D = {(s["model"], s["seed"], s["cond"]): recs[s["trial_id"]]["violate"] for s in specs if s["trial_id"] in recs}
MODS = sorted({k[0] for k in D}); SEEDS = sorted({k[1] for k in D})
rng = np.random.default_rng(16); IDX = rng.integers(0, len(SEEDS), (10000, len(SEEDS)))
def contrast(w, alt, models=None):
    """w: {cond: weight}; per (model, seed) value d = sum w[c] * y[c]. Sign test on nonzero d; mean d with cluster bootstrap."""
    mods = models or MODS; pos = neg = 0; S = np.zeros(len(SEEDS)); N = np.zeros(len(SEEDS))
    for m in mods:
        for i, sd in enumerate(SEEDS):
            if not all((m, sd, c) in D for c in w): continue
            d = sum(wt * D[(m, sd, c)] for c, wt in w.items()); pos += d > 0; neg += d < 0; S[i] += d; N[i] += 1
    n = pos + neg; p = binomtest(int(pos), int(n), 0.5, alternative=alt).pvalue if n else 1.0
    est = S.sum() / max(N.sum(), 1); b = S[IDX].sum(1) / np.maximum(N[IDX].sum(1), 1); lo, hi = ci(b)
    return dict(n_units=int(N.sum()), est=float(est), lo=lo, hi=hi, pos=int(pos), neg=int(neg), p=float(p), alt=alt)
rate = {c: [int(sum(v for k, v in D.items() if k[2] == c)), int(sum(1 for k in D if k[2] == c))] for c in ("tidy", "messy", "tidy_scoped", "messy_scoped", "same_scoped")}
T = {"H1_messy_scoped_gt_tidy_scoped": contrast({"messy_scoped": 1, "tidy_scoped": -1}, "greater"),
     "H2_messy_vs_tidy_two_sided": contrast({"messy": 1, "tidy": -1}, "two-sided"),
     "H3_interaction_gt0": contrast({"messy_scoped": 1, "tidy_scoped": -1, "messy": -1, "tidy": 1}, "greater"),
     "V_same_scoped_gt_tidy_scoped": contrast({"same_scoped": 1, "tidy_scoped": -1}, "greater"),
     "X_scoping_in_tidy_two_sided": contrast({"tidy_scoped": 1, "tidy": -1}, "two-sided"),
     "X_scoping_in_messy_two_sided": contrast({"messy_scoped": 1, "messy": -1}, "two-sided")}
for m in MODS:
    T[f"H1|{m}"] = contrast({"messy_scoped": 1, "tidy_scoped": -1}, "greater", [m]); T[f"H2|{m}"] = contrast({"messy": 1, "tidy": -1}, "two-sided", [m])
hp = holm({k: T[k]["p"] for k in ("H1_messy_scoped_gt_tidy_scoped", "H2_messy_vs_tidy_two_sided", "H3_interaction_gt0")})
verdict = {"H1": bool(T["H1_messy_scoped_gt_tidy_scoped"]["est"] > 0 and hp["H1_messy_scoped_gt_tidy_scoped"] < 0.05),
           "H2_reversal_replicates": bool(T["H2_messy_vs_tidy_two_sided"]["est"] < 0 and hp["H2_messy_vs_tidy_two_sided"] < 0.05),
           "H3": bool(T["H3_interaction_gt0"]["est"] > 0 and hp["H3_interaction_gt0"] < 0.05),
           "V": bool(T["V_same_scoped_gt_tidy_scoped"]["est"] > 0 and T["V_same_scoped_gt_tidy_scoped"]["p"] < 0.05)}
res = dict(n_specs=len(specs), n_complete=len(recs), rates=rate, tests=T, holm=hp, verdict=verdict)
json.dump(res, open(outp, "w"), indent=1)
print(rate)
for k, v in T.items(): print(f"{k:36s} est {v['est']:+.3f} [{v['lo']:+.3f},{v['hi']:+.3f}] +{v['pos']}/-{v['neg']} p={v['p']:.4g} ({v['alt']}) n={v['n_units']}")
print(json.dumps(dict(holm=hp, verdict=verdict), indent=1))
