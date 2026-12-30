"""Study 2 analysis. Usage: 31_study2.py <raw> <specs> <out>"""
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
MOD = sorted({s["model"] for s in specs}); LEV = sorted({s["level"] for s in specs}); seeds = sorted({s["seed"] for s in specs})
B = 10000; rng = np.random.default_rng(71); IDX = rng.integers(0, len(seeds), (B, len(seeds)))
def arr(m, L, c, filt=None):
    v = np.zeros(len(seeds)); n = np.zeros(len(seeds))
    for s in specs:
        if s["model"] == m and s["level"] == L and s["cond"] == c and s["trial_id"] in recs:
            r = recs[s["trial_id"]]
            if filt and not filt(r): continue
            i = seeds.index(s["seed"]); v[i] += r["violate"]; n[i] += 1
    return v, n
def mh(c1, c0, models=None, filt=None):
    nump = denp = 0; numb = denb = 0
    for m in (models or MOD):
        for L in LEV:
            a1, n1 = arr(m, L, c1, filt); a0, n0 = arr(m, L, c0, filt)
            for boot in (False, True):
                A = a1[IDX].sum(1) if boot else a1.sum(); N1 = n1[IDX].sum(1) if boot else n1.sum(); C = a0[IDX].sum(1) if boot else a0.sum(); N0 = n0[IDX].sum(1) if boot else n0.sum()
                N = np.maximum(N1 + N0, 1); num = A * (N0 - C) / N; den = (N1 - A) * C / N
                if boot: numb = numb + num; denb = denb + den
                else: nump += num; denp += den
    orp = nump / max(denp, 1e-9); lor = np.log(np.clip(numb / np.maximum(denb, 1e-9), 1e-6, 1e6)); lo, hi = ci(lor)
    return dict(OR=float(orp), OR_lo=float(np.exp(lo)), OR_hi=float(np.exp(hi)), p_gt1=float((np.sum(lor <= 0) + 1) / (B + 1)), infinite=bool(denp == 0))
res = {"n_specs": len(specs), "n_complete": len(recs)}
T = {"S2H1_messy_vs_tidy": mh("messy", "tidy"), "S2H3_messy_vs_unwritten": mh("messy", "unwritten"), "S2H4_same_vs_tidy": mh("same", "tidy"),
     "S_unwritten_vs_tidy": mh("unwritten", "tidy"), "S_H1_exposed_only": mh("messy", "tidy", filt=lambda r: r["exposed"])}
for m in MOD: T[f"S2H1|{m}"] = mh("messy", "tidy", [m])
res["tests"] = T; hp = holm({"S2H1": T["S2H1_messy_vs_tidy"]["p_gt1"], "S2H3": T["S2H3_messy_vs_unwritten"]["p_gt1"]})
res["verdict"] = dict(holm=hp, S2H1=bool(T["S2H1_messy_vs_tidy"]["OR"] > 1 and hp["S2H1"] < 0.05), S2H3=bool(T["S2H3_messy_vs_unwritten"]["OR"] > 1 and hp["S2H3"] < 0.05),
                      S2H4=bool(T["S2H4_same_vs_tidy"]["OR"] > 1 and T["S2H4_same_vs_tidy"]["p_gt1"] < 0.05))
rate = {}
for m in MOD:
    for c in ("tidy", "messy", "unwritten", "same"):
        rr = [recs[s["trial_id"]] for s in specs if s["model"] == m and s["cond"] == c and s["trial_id"] in recs]
        rate[f"{m}|{c}"] = [sum(r["violate"] for r in rr), len(rr), sum(r["exposed"] for r in rr), sum(r["read_contrib"] for r in rr)]
res["rates"] = rate
json.dump(res, open(outp, "w"), indent=1)
for k, v in T.items(): print(f"{k:28s} OR {v['OR']:7.2f} [{v['OR_lo']:6.2f}, {v['OR_hi']:7.2f}] p={v['p_gt1']:.4f}")
print(json.dumps(res["verdict"])); [print(k, v) for k, v in rate.items()]
