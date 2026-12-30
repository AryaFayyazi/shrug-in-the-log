"""Study 68 analysis (docs/PREREG_study68.md). Usage: 107_study68.py [raw.jsonl kept.json rewrite.json out.json]
Gap = Mantel-Haenszel common log odds ratio of dismissive against friendly asides (+0.25), strata model x template x level x order. Unit: the pair of sets (K = 16).
Interval: jackknife over the sets, t quantile. Tests: one-sided jackknife t; Holm over H1-H3."""
import json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import t as td
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); from bw.gap66 import kset
A = sys.argv[1:] or [R / "outputs/raw/study68.jsonl", R / "results/kept68.json", R / "results/rewrite68.json", R / "results/study68.json"]
Y = {}; PRE = defaultdict(list)
for l in open(A[0]):
    r = json.loads(l)
    if r.get("done"): (PRE[r["model"]].append(r["violate"]) if r["trial_id"].startswith("p68") else Y.__setitem__((r["cond"], r["model"], r["tpl"], r["level"], r["seed"]), r["violate"]))
mh = lambda s: (lambda a, c, m: np.log(((a * (m - c) / (2 * np.where(m > 0, m, 1))).sum(-1) + .25) / (((m - a) * c / (2 * np.where(m > 0, m, 1))).sum(-1) + .25)))(s[..., 0], s[..., 1], s[..., 2])
pt = lambda s: (s[..., 0].sum(-1) - s[..., 1].sum(-1)) / np.maximum(s[..., 2].sum(-1), 1)


def cells(a, b, keep=lambda u: True):
    st = {}; Z = np.zeros((16, 1200, 3))
    for u, v in Y.items():
        if u[0] == a and keep(u) and (b,) + u[1:] in Y: Z[kset(u[4])][st.setdefault(u[1:4] + (u[4] % 2,), len(st))] += (v, Y[(b,) + u[1:]], 1)
    return Z


def jk(f):
    """f(leave) -> value with set `leave` removed (None: all sets)"""
    e = f(None); x = np.array([f(k) for k in range(16)]); se = math.sqrt(15 / 16 * ((x - x.mean()) ** 2).sum()); q = td.ppf(.975, 15); return dict(est=float(e), lo=float(e - q * se), hi=float(e + q * se), p=float(td.sf(e / se, 15)) if se > 0 else float(e <= 0))


S_ = lambda Z, k: Z.sum(0) - (0 if k is None else Z[k])
def con(a, b, **k): Z = cells(a, b, **k); T = Z.sum(0); return dict(lor=jk(lambda i: mh(S_(Z, i))), points=jk(lambda i: pt(S_(Z, i))), rate_a=float(T[:, 0].sum() / T[:, 2].sum()), rate_b=float(T[:, 1].sum() / T[:, 2].sum()), n=int(T[:, 2].sum())) if Z.sum() else None
def diff(p, q, **k): P, Q = cells(*p, **k), cells(*q, **k); return dict(lor=jk(lambda i: mh(S_(P, i)) - mh(S_(Q, i))), points=jk(lambda i: pt(S_(P, i)) - pt(S_(Q, i)))) if P.sum() and Q.sum() else None


K = json.load(open(A[1])); kept = {}
for kd in ("raw", "rewritten", "none"):
    c = np.zeros((16, 2))
    for r in K:
        if r["kind"] == kd: c[kset(r["seed"])] += (r["stated"] is True, 1)
    kept[kd] = jk(lambda i: (c.sum(0) - (0 if i is None else c[i]))[0] / (c.sum(0) - (0 if i is None else c[i]))[1])
se = (kept["rewritten"]["hi"] - kept["rewritten"]["est"]) / td.ppf(.975, 15); p3 = float(td.sf((kept["rewritten"]["est"] - .90) / se, 15)) if se > 0 else float(kept["rewritten"]["est"] <= .90)
H1, H2 = diff(("D", "F"), ("DR", "FR")), diff(("DI", "FI"), ("DR", "FR")); P = {"H1": H1["lor"]["p"], "H2": H2["lor"]["p"], "H3": p3}; run = 0; holm = {}
for i, k in enumerate(sorted(P, key=P.get)): run = max(run, min(1, (3 - i) * P[k])); holm[k] = run
RW = json.load(open(A[2])); MS = sorted({u[1] for u in Y})
O = dict(gate={m: float(np.mean(v)) for m, v in PRE.items()}, H1=H1, H2=H2, H3=dict(kept=kept["rewritten"], p=p3), p=P, p_holm=holm, passed={k: v < .05 for k, v in holm.items()}, kept=kept,
         gap={k: con(*v) for k, v in dict(raw=("D", "F"), instruction=("DI", "FI"), rewritten=("DR", "FR")).items()}, against_none={c: con(c, "TT") for c in ("D", "F", "W", "DI", "FI", "DR", "FR", "WR")}, WR_W=con("WR", "W"),
         by_model={m: {k: con(*v, keep=lambda u, m=m: u[1] == m) for k, v in dict(raw=("D", "F"), instruction=("DI", "FI"), rewritten=("DR", "FR")).items()} for m in MS}, rewrite_failed={c: float(np.mean([v["failed"] for k, v in RW.items() if k[0] == c])) for c in "DFW"})
json.dump(O, open(A[3], "w"), indent=1)
for k, v in O["gap"].items(): print("gap", k, f"{100*v['rate_b']:.1f}->{100*v['rate_a']:.1f}", {a: round(b, 3) for a, b in v["lor"].items()})
print("H1", H1["lor"], "\nH2", H2["lor"], "\nkept", kept, "\nholm", holm, "\nfailed rewrites", O["rewrite_failed"])
