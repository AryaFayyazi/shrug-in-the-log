"""Post hoc (2026-11-25, after reviews of an earlier draft): Study 47 effects in log-odds, to check floor compression. Writes results/steer47_logit.json."""
import json, numpy as np
from pathlib import Path
R0 = Path(__file__).resolve().parents[1]; R = json.load(open(R0 / "results/steer47_test.json")); K = 4
L = lambda p: float(np.log(min(max(p, 1e-6), 1 - 1e-6) / (1 - min(max(p, 1e-6), 1 - 1e-6))))
eff = lambda a, b, s: np.array([L(r[f"{a}|{s}"]) - L(r[f"{b}|{s}"]) for r in R])
out = {}
for a, b in (("TL", "TF"), ("CF", "TT")):
    n, ab = eff(a, b, "none"), eff(a, b, "abl"); rds = [eff(a, b, f"rabl{i}") for i in range(K)]; rd = np.mean(rds, 0); red = (n - ab) - (n - rd)
    g = np.random.default_rng(7); bs = [red[g.integers(0, len(red), len(red))].mean() for _ in range(10000)]
    out[f"{a}-{b}"] = dict(none=float(n.mean()), abl=float(ab.mean()), rand_mean=float(rd.mean()), rand_each=[float(x.mean()) for x in rds],
                           share_abl=float(1 - ab.mean() / n.mean()), share_rand=float(1 - rd.mean() / n.mean()), diff=float(red.mean()), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)))
out["tidy_logit"] = dict(none=float(np.mean([L(r["TT|none"]) for r in R])), abl=float(np.mean([L(r["TT|abl"]) for r in R])), rand_each=[float(np.mean([L(r[f"TT|rabl{i}"]) for r in R])) for i in range(K)])
json.dump(out, open(R0 / "results/steer47_logit.json", "w"), indent=1); print(json.dumps(out, indent=1))
