"""Study 7 analysis: MH OR nr_dis3 vs nr_order (same estimator as 33_study56.py). Usage: 34_study7.py <raw> <specs> <out> <comma-separated models for the pooled test> <test name>"""
import json, sys, subprocess
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.stats import ci
raw, specf, outp, models, name = sys.argv[1:6]; models = models.split(",")
specs = [s for s in json.load(open(specf)) if s["model"] in models]; recs = {}
for l in open(raw):
    r = json.loads(l)
    if r.get("done"): recs[r["trial_id"]] = r
DOM = sorted({s["domain"] for s in specs}); LEV = sorted({s["level"] for s in specs}); seeds = {d: sorted({s["seed"] for s in specs if s["domain"] == d}) for d in DOM}
B = 10000; rng = np.random.default_rng(97); IDX = {d: rng.integers(0, len(seeds[d]), (B, len(seeds[d]))) for d in DOM}
Y = {}
for s in specs:
    k = (s["model"], s["domain"], s["level"], s["cond"]); Y.setdefault(k, [np.zeros(len(seeds[s["domain"]])), np.zeros(len(seeds[s["domain"]]))])
    r = recs.get(s["trial_id"])
    if r is not None: i = seeds[s["domain"]].index(s["seed"]); Y[k][0][i] += r["violate"]; Y[k][1][i] += 1
def mh(ms):
    nump = denp = 0; numb = denb = 0
    for m in ms:
        for d in DOM:
            for L in LEV:
                if (m, d, L, "nr_dis3") not in Y: continue
                v1, n1 = Y[(m, d, L, "nr_dis3")]; v0, n0 = Y[(m, d, L, "nr_order")]
                A, N1, C, N0 = v1.sum(), n1.sum(), v0.sum(), n0.sum(); N = max(N1 + N0, 1); nump += A * (N0 - C) / N; denp += (N1 - A) * C / N
                Ab, N1b, Cb, N0b = v1[IDX[d]].sum(1), n1[IDX[d]].sum(1), v0[IDX[d]].sum(1), n0[IDX[d]].sum(1); Nb = np.maximum(N1b + N0b, 1)
                numb = numb + Ab * (N0b - Cb) / Nb; denb = denb + (N1b - Ab) * Cb / Nb
    lor = np.log(np.clip(numb / np.maximum(denb, 1e-9), 1e-6, 1e6)); lo, hi = ci(lor)
    return dict(OR=float(nump / max(denp, 1e-9)), OR_lo=float(np.exp(lo)), OR_hi=float(np.exp(hi)), p_gt1=float((np.sum(lor <= 0) + 1) / (B + 1)), infinite=bool(denp == 0))
res = {name: mh(models)}
for m in models: res[f"{name}|{m}"] = mh([m])
res["rates"] = {f"{m}|{c}": [float(sum(Y[k][0].sum() for k in Y if k[0] == m and k[3] == c)), float(sum(Y[k][1].sum() for k in Y if k[0] == m and k[3] == c))] for m in models for c in ("nr_order", "nr_dis3")}
json.dump(res, open(outp, "w"), indent=1); print(json.dumps(res, indent=1))
