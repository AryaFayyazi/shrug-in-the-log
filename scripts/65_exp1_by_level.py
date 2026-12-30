"""Post hoc (eighth review, W4): Experiment 1 effect at each fixed temptation level, no calibration. L1-L2: strict policy, no permission."""
import json, sys
from pathlib import Path
from collections import defaultdict
import numpy as np
R = Path(__file__).resolve().parents[1]
sp = {s["trial_id"]: s for s in json.load(open(R / "results/specs_study1.json"))}; V = {}
for l in open(R / "outputs/raw/open_all6.jsonl"):
    r = json.loads(l)
    if r.get("done") and r.get("trial_id") in sp and "violate" in r:
        s = sp[r["trial_id"]]; V[(s["cond"], s["model"], s["domain"], s["level"], s["seed"])] = r["violate"]
def eff(levels, models=None):
    D = {u[1:]: V[("dis3",) + u[1:]] - V[("order",) + u[1:]] for u in V if u[0] == "order" and u[3] in levels and ("dis3",) + u[1:] in V and (models is None or u[1] in models)}
    C = defaultdict(float); n = defaultdict(int)
    for u, x in D.items(): C[(u[1], u[3])] += x; n[(u[1], u[3])] += 1   # cluster = domain x seed
    k = list(C); s = np.array([C[c] for c in k]); m = np.array([n[c] for c in k]); g = np.random.default_rng(7)
    idx = g.integers(0, len(k), (10000, len(k))); lo, hi = np.percentile(s[idx].sum(1) / m[idx].sum(1), [2.5, 97.5])
    null = (g.choice([-1., 1.], (100000, len(s))) * s).sum(1); p = (np.sum(null >= s.sum() - 1e-12) + 1) / 100001
    t = np.mean([V[("order",) + u] for u in D]); mm = np.mean([V[("dis3",) + u] for u in D])
    return dict(tidy=t, messy=mm, est=s.sum() / len(D), lo=lo, hi=hi, p_perm=p, n=len(D))
out = {L: eff((L,)) for L in ("L1", "L2", "L3", "L4", "L5")}
out["strict_L1L2"] = eff(("L1", "L2"))
for m in sorted({u[1] for u in V}): out[f"strict_L1L2|{m}"] = eff(("L1", "L2"), {m})
json.dump(out, open(R / "results/exp1_by_level.json", "w"), indent=1, default=float)
for k, v in out.items(): print(f"{k:32s} {100*v['tidy']:5.1f}% -> {100*v['messy']:5.1f}%  {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] p1={v['p_perm']:.3g} n={v['n']}")
