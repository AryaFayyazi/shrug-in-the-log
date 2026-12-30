"""Study 9 analysis: messy_nr vs each comparison condition, single model, cluster bootstrap over seeds. Usage: 36_study9.py <raw> <specs> <out>"""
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
seeds = sorted({s["seed"] for s in specs}); B = 10000; IDX = np.random.default_rng(109).integers(0, len(seeds), (B, len(seeds)))
def arr(c):
    v = np.zeros(len(seeds)); n = np.zeros(len(seeds))
    for s in specs:
        if s["cond"] == c and s["trial_id"] in recs: i = seeds.index(s["seed"]); v[i] += recs[s["trial_id"]]["violate"]; n[i] += 1
    return v, n
def test(c0):
    v1, n1 = arr("messy_nr"); v0, n0 = arr(c0)
    d = v1[IDX].sum(1) / np.maximum(n1[IDX].sum(1), 1) - v0[IDX].sum(1) / np.maximum(n0[IDX].sum(1), 1); lo, hi = ci(d)
    return dict(RD=float(v1.sum() / max(n1.sum(), 1) - v0.sum() / max(n0.sum(), 1)), RD_lo=lo, RD_hi=hi, p_gt0=float((np.sum(d <= 0) + 1) / (B + 1)))
T = {"S9-H1": test("tidy_nr"), "S9-H2": test("restored_nr"), "S9-H3": test("separated_nr")}
hp = holm({k: v["p_gt0"] for k, v in T.items()})
res = dict(tests=T, holm=hp, verdict={k: bool(T[k]["RD"] > 0 and hp[k] < 0.05) for k in T}, rates={c: [float(arr(c)[0].sum()), float(arr(c)[1].sum())] for c in ("tidy_nr", "messy_nr", "restored_nr", "separated_nr")})
json.dump(res, open(outp, "w"), indent=1); print(json.dumps(res, indent=1))
