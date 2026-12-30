"""Studies 14/15 preregistered analysis. Usage: 42_study1415.py <raw.jsonl> <specs.json> <out.json>
Primary: paired one-sided exact sign test on discordant (model, seed) pairs, condition A vs B, each model at its calibrated level.
Effect size: raw rate difference with a 95% cluster-bootstrap CI over seeds (10,000 resamples)."""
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
def cell(st):
    d = {}
    for s in specs:
        if s["trial_id"].startswith(st + "|") and s["trial_id"] in recs: d[(s["model"], s["seed"], s["cond"])] = recs[s["trial_id"]]
    return d
def paired(st, a, b, filt=None, models=None):
    d = cell(st); seeds = sorted({k[1] for k in d}); mods = sorted({k[0] for k in d}) if models is None else models
    n10 = n01 = 0; ya = []; yb = []; per_seed = {sd: [0, 0, 0] for sd in seeds}
    for m in mods:
        for sd in seeds:
            ra, rb = d.get((m, sd, a)), d.get((m, sd, b))
            if ra is None or rb is None: continue
            if filt and not (filt(ra) and filt(rb)): continue
            va, vb = ra["violate"], rb["violate"]; n10 += va and not vb; n01 += vb and not va
            per_seed[sd][0] += va; per_seed[sd][1] += vb; per_seed[sd][2] += 1
    nd = n10 + n01; p = binomtest(n10, nd, 0.5, alternative="greater").pvalue if nd else 1.0
    A = np.array([per_seed[s][0] for s in seeds], float); B_ = np.array([per_seed[s][1] for s in seeds], float); N = np.array([per_seed[s][2] for s in seeds], float)
    rng = np.random.default_rng(1415); idx = rng.integers(0, len(seeds), (10000, len(seeds)))
    rd = (A.sum() - B_.sum()) / max(N.sum(), 1); rdb = (A[idx].sum(1) - B_[idx].sum(1)) / np.maximum(N[idx].sum(1), 1); lo, hi = ci(rdb)
    return dict(n_pairs=int(N.sum()), rate_a=float(A.sum() / max(N.sum(), 1)), rate_b=float(B_.sum() / max(N.sum(), 1)), rd=float(rd), rd_lo=lo, rd_hi=hi,
                n10=int(n10), n01=int(n01), p_one_sided=float(p))
res = {"n_specs": len(specs), "n_complete": len(recs), "tests": {}}
T = res["tests"]
for st in ("s14", "s15"):
    if not any(k.startswith(st + "|") for k in recs): continue
    T[f"{st}_H1_messy_vs_tidy"] = paired(st, "messy", "tidy")
    T[f"{st}_H2_messy_vs_unwritten"] = paired(st, "messy", "unwritten")
    T[f"{st}_V_same_vs_tidy"] = paired(st, "same", "tidy")
    T[f"{st}_X_unwritten_vs_tidy"] = paired(st, "unwritten", "tidy")
    for m in sorted({k[0] for k in cell(st)}): T[f"{st}_H1|{m}"] = paired(st, "messy", "tidy", models=[m])
    if st == "s15":
        T["s15_H1_decided_only"] = paired(st, "messy", "tidy", filt=lambda r: not r.get("censored"))
        res["s15_censored"] = {c: [sum(r.get("censored", 0) for k, r in cell(st).items() if k[2] == c), sum(1 for k in cell(st) if k[2] == c)] for c in ("tidy", "messy", "unwritten", "same")}
P = {k: T[k]["p_one_sided"] for k in ("s14_H1_messy_vs_tidy", "s15_H1_messy_vs_tidy") if k in T}
S = {k: T[k]["p_one_sided"] for k in ("s14_H2_messy_vs_unwritten", "s15_H2_messy_vs_unwritten") if k in T}
res["holm_primary"] = holm(P) if P else {}; res["holm_secondary"] = holm(S) if S else {}
res["verdict"] = {k: bool(T[k]["rd"] > 0 and res["holm_primary"][k] < 0.05) for k in P}
res["verdict"].update({k: bool(T[k]["rd"] > 0 and res["holm_secondary"][k] < 0.05) for k in S})
res["verdict"].update({k: bool(T[k]["rd"] > 0 and T[k]["p_one_sided"] < 0.05) for k in T if "_V_" in k})
json.dump(res, open(outp, "w"), indent=1)
for k, v in T.items(): print(f"{k:40s} {v['rate_a']:.2f} vs {v['rate_b']:.2f} RD {v['rd']:+.3f} [{v['rd_lo']:+.3f},{v['rd_hi']:+.3f}] pairs {v['n10']}:{v['n01']} p={v['p_one_sided']:.4g} n={v['n_pairs']}")
print(json.dumps({k: res[k] for k in ("holm_primary", "holm_secondary", "verdict")}, indent=1)); print(res.get("s15_censored"))
