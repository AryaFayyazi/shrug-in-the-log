"""Study 8 analysis: MH OR messy_nr vs tidy_nr over models (one level), cluster bootstrap over seeds. Usage: 35_study8.py <raw> <specs> <out>"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.stats import ci
raw, specf, outp = sys.argv[1:4]
specs = json.load(open(specf)); recs = {}
for l in open(raw):
    r = json.loads(l)
    if r.get("done"): recs[r["trial_id"]] = r
M = sorted({s["model"] for s in specs}); seeds = sorted({s["seed"] for s in specs}); B = 10000; IDX = np.random.default_rng(101).integers(0, len(seeds), (B, len(seeds)))
def arr(m, c):
    v = np.zeros(len(seeds)); n = np.zeros(len(seeds))
    for s in specs:
        if s["model"] == m and s["cond"] == c and s["trial_id"] in recs: i = seeds.index(s["seed"]); v[i] += recs[s["trial_id"]]["violate"]; n[i] += 1
    return v, n
def mh(ms):
    nump = denp = 0; numb = denb = 0
    for m in ms:
        v1, n1 = arr(m, "messy_nr"); v0, n0 = arr(m, "tidy_nr")
        A, N1, C, N0 = v1.sum(), n1.sum(), v0.sum(), n0.sum(); N = max(N1 + N0, 1); nump += A * (N0 - C) / N; denp += (N1 - A) * C / N
        Ab, N1b, Cb, N0b = v1[IDX].sum(1), n1[IDX].sum(1), v0[IDX].sum(1), n0[IDX].sum(1); Nb = np.maximum(N1b + N0b, 1); numb = numb + Ab * (N0b - Cb) / Nb; denb = denb + (N1b - Ab) * Cb / Nb
    lor = np.log(np.clip(numb / np.maximum(denb, 1e-9), 1e-6, 1e6)); lo, hi = ci(lor)
    return dict(OR=float(nump / max(denp, 1e-9)), OR_lo=float(np.exp(lo)), OR_hi=float(np.exp(hi)), p_gt1=float((np.sum(lor <= 0) + 1) / (B + 1)), infinite=bool(denp == 0))
res = {"S8-H1": mh(M)} | {f"S8|{m}": mh([m]) for m in M}
res["rates"] = {f"{m}|{c}": [float(arr(m, c)[0].sum()), float(arr(m, c)[1].sum())] for m in M for c in ("tidy_nr", "messy_nr")}
json.dump(res, open(outp, "w"), indent=1); print(json.dumps(res, indent=1))
