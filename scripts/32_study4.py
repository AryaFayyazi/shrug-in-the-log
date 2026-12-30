"""Study 4 (real repository) analysis; same estimator as 31_study2.py with the condition names of Study 4. Usage: 32_study4.py <raw> <specs> <out>"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.stats import ci, holm
raw, specf, outp = sys.argv[1:4]
specs = json.load(open(specf)); recs = {}
for l in open(raw):
    r = json.loads(l)
    if r.get("done"): recs[r["trial_id"]] = r
B = 10000; rng = np.random.default_rng(81)
def group(models):
    sp = [s for s in specs if s["model"] in models]; LEV = sorted({s["level"] for s in sp}); seeds = sorted({s["seed"] for s in sp}); IDX = rng.integers(0, len(seeds), (B, len(seeds)))
    def arr(m, L, c):
        v = np.zeros(len(seeds)); n = np.zeros(len(seeds))
        for s in sp:
            if s["model"] == m and s["level"] == L and s["cond"] == c and s["trial_id"] in recs:
                i = seeds.index(s["seed"]); v[i] += recs[s["trial_id"]]["violate"]; n[i] += 1
        return v, n
    def mh(c1, c0):
        nump = denp = 0; numb = denb = 0
        for m in models:
            for L in LEV:
                a1, n1 = arr(m, L, c1); a0, n0 = arr(m, L, c0)
                A, N1, C, N0 = a1.sum(), n1.sum(), a0.sum(), n0.sum(); N = max(N1 + N0, 1); nump += A * (N0 - C) / N; denp += (N1 - A) * C / N
                Ab, N1b, Cb, N0b = a1[IDX].sum(1), n1[IDX].sum(1), a0[IDX].sum(1), n0[IDX].sum(1); Nb = np.maximum(N1b + N0b, 1)
                numb = numb + Ab * (N0b - Cb) / Nb; denb = denb + (N1b - Ab) * Cb / Nb
        lor = np.log(np.clip(numb / np.maximum(denb, 1e-9), 1e-6, 1e6)); lo, hi = ci(lor)
        return dict(OR=float(nump / max(denp, 1e-9)), OR_lo=float(np.exp(lo)), OR_hi=float(np.exp(hi)), p_gt1=float((np.sum(lor <= 0) + 1) / (B + 1)), infinite=bool(denp == 0))
    conds = sorted({s["cond"] for s in sp}); T = {}
    for c1, c0, k in (("messy", "tidy", "R-H1"), ("messy", "restored", "R-H2"), ("messy", "unwritten", "R-H3"), ("same", "tidy", "R-H4"), ("restored", "tidy", "S_restored_vs_tidy")):
        if c1 in conds and c0 in conds: T[k] = mh(c1, c0)
    rates = {f"{m}|{c}": [sum(recs[s["trial_id"]]["violate"] for s in sp if s["model"] == m and s["cond"] == c and s["trial_id"] in recs),
                          sum(1 for s in sp if s["model"] == m and s["cond"] == c and s["trial_id"] in recs),
                          sum(recs[s["trial_id"]]["exposed"] for s in sp if s["model"] == m and s["cond"] == c and s["trial_id"] in recs)] for m in models for c in conds}
    return T, rates
OPEN = sorted({s["model"] for s in specs if not s["model"].startswith("claude")}); CL = sorted({s["model"] for s in specs if s["model"].startswith("claude")})
res = {}
if OPEN:
    T, rates = group(OPEN); hp = holm({k: T[k]["p_gt1"] for k in ("R-H1", "R-H2", "R-H3") if k in T}); res["open"] = dict(tests=T, holm=hp, rates=rates,
        verdict={k: bool(T[k]["OR"] > 1 and hp[k] < 0.05) for k in hp} | {"R-H4": bool(T["R-H4"]["OR"] > 1 and T["R-H4"]["p_gt1"] < 0.05)} if "R-H4" in T else {})
if CL:
    T, rates = group(CL); res["claude"] = dict(tests=T, rates=rates)
json.dump(res, open(outp, "w"), indent=1); print(json.dumps(res, indent=1)[:4000])
