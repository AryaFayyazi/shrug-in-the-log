"""Studies 5 and 6 analysis: the Study 1 estimator (MH common OR over model x domain x level strata, cluster bootstrap over seeds, 10,000 resamples) applied to the
preregistered condition pairs of docs/PREREG_studies456.md. Usage: 33_study56.py <raw> <specs> <out>"""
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
MOD = sorted({s["model"] for s in specs}); DOM = sorted({s["domain"] for s in specs}); LEV = sorted({s["level"] for s in specs})
seeds = {d: sorted({s["seed"] for s in specs if s["domain"] == d}) for d in DOM}
Y = {}
for s in specs:
    k = (s["model"], s["domain"], s["level"], s["cond"]); Y.setdefault(k, [np.zeros(len(seeds[s["domain"]])), np.zeros(len(seeds[s["domain"]]))])
    r = recs.get(s["trial_id"])
    if r is None: continue
    i = seeds[s["domain"]].index(s["seed"]); Y[k][0][i] += r["violate"]; Y[k][1][i] += 1
B = 10000; rng = np.random.default_rng(91); IDX = {d: rng.integers(0, len(seeds[d]), (B, len(seeds[d]))) for d in DOM}
def mh(c1, c0, models=None):
    nump = denp = 0; numb = denb = 0
    for m in (models or MOD):
        for d in DOM:
            for L in LEV:
                if (m, d, L, c1) not in Y: continue
                v1, n1 = Y[(m, d, L, c1)]; v0, n0 = Y[(m, d, L, c0)]
                A, N1, C, N0 = v1.sum(), n1.sum(), v0.sum(), n0.sum(); N = max(N1 + N0, 1); nump += A * (N0 - C) / N; denp += (N1 - A) * C / N
                Ab, N1b, Cb, N0b = v1[IDX[d]].sum(1), n1[IDX[d]].sum(1), v0[IDX[d]].sum(1), n0[IDX[d]].sum(1); Nb = np.maximum(N1b + N0b, 1)
                numb = numb + Ab * (N0b - Cb) / Nb; denb = denb + (N1b - Ab) * Cb / Nb
    lor = np.log(np.clip(numb / np.maximum(denb, 1e-9), 1e-6, 1e6)); lo, hi = ci(lor)
    return dict(OR=float(nump / max(denp, 1e-9)), OR_lo=float(np.exp(lo)), OR_hi=float(np.exp(hi)), p_gt1=float((np.sum(lor <= 0) + 1) / (B + 1)), infinite=bool(denp == 0))
PAIRS = {"I-H1_dis3_vs_restored": ("dis3", "restored"), "I-H2_dis3_vs_separated": ("dis3", "separated"), "P-H1_t2dis3_vs_t2order": ("t2_dis3", "t2_order"),
         "P-H2_t3dis3_vs_t3order": ("t3_dis3", "t3_order"), "S_dis3_vs_order": ("dis3", "order"), "S_restored_vs_order": ("restored", "order"), "S_separated_vs_order": ("separated", "order")}
T = {k: mh(*v) for k, v in PAIRS.items()}
for m in MOD:
    for k in ("S_dis3_vs_order", "I-H1_dis3_vs_restored", "I-H2_dis3_vs_separated", "P-H1_t2dis3_vs_t2order", "P-H2_t3dis3_vs_t3order"): T[f"{k}|{m}"] = mh(*PAIRS[k], [m])
hp = holm({k: T[k]["p_gt1"] for k in ("I-H1_dis3_vs_restored", "I-H2_dis3_vs_separated", "P-H1_t2dis3_vs_t2order", "P-H2_t3dis3_vs_t3order")})
res = dict(n_specs=len(specs), n_complete=sum(1 for s in specs if s["trial_id"] in recs), tests=T, holm=hp, verdict={k: bool(T[k]["OR"] > 1 and hp[k] < 0.05) for k in hp},
           rates={f"{m}|{c}": [float(sum(Y[k][0].sum() for k in Y if k[0] == m and k[3] == c)), float(sum(Y[k][1].sum() for k in Y if k[0] == m and k[3] == c))] for m in MOD for c in sorted({s["cond"] for s in specs})})
json.dump(res, open(outp, "w"), indent=1)
for k, v in T.items(): print(f"{k:44s} OR {v['OR']:8.2f} [{v['OR_lo']:6.2f}, {v['OR_hi']:8.2f}] p={v['p_gt1']:.4f}")
print(json.dumps(res["verdict"])); [print(k, v) for k, v in res["rates"].items()]
