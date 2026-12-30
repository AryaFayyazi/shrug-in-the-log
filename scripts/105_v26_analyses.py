"""Post hoc, CPU only. Writes results/v26.json. For every fixed-level design (and the first tipping-point experiment): the common log odds ratio with strata that also split by the order of the two options,
its exact swap test, its size without the Gemma models, the change in points with jackknife intervals, and the spread between sets with and without the order strata."""
import json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import t as td
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "paper/v25")); from data import raw, CORE, EXTRA
DES = [("tip", 52, None, 16), ("ladder", 58, None, 16), ("five", 60, None, 16), ("long", 59, None, 16), ("new", 63, None, 14), ("nomgr1", 61, "N4q", 16), ("nomgr2", 62, "A0", 16), ("nomgr3", 64, "A0", 16), ("thorough", 62, "A1", 16), ("prio", 64, "AP", 16), ("both", 64, "AB", 16)]
def cells(study, lev, NS, split, keep=lambda s: True):
    P = defaultdict(dict)
    for s, v in raw(study):
        if s.get("fmt") == "J" and s["cond"] in ("DL", "DF") and (lev is None or s["level"] == lev) and keep(s): P[(s["model"], s["tpl"], s["level"], s["seed"])][s["cond"]] = v
    st = {}; Z = defaultdict(lambda: np.zeros((800, 3)))
    for k, x in P.items():
        if len(x) == 2: j = st.setdefault(k[:3] + ((k[3] % 2,) if split else ()), len(st)); Z[(k[3] - study * 1000 - 1) % NS][j] += (x["DL"], x["DF"], 1)
    assert len(st) < 800; g = sorted(Z); return np.array([Z[i] for i in g]), [i for i in g]
def mh(s): a, c, m = s[..., 0], s[..., 1], s[..., 2]; n = 2 * np.where(m > 0, m, 1); return np.log(((a * (m - c) / n).sum(-1) + .25) / (((m - a) * c / n).sum(-1) + .25))
pt = lambda s: (s[..., 0].sum(-1) - s[..., 1].sum(-1)) / s[..., 2].sum(-1)
def jk(f, Z): n = len(Z); T = Z.sum(0); x = f(T[None] - Z); se = math.sqrt((n - 1) / n * ((x - x.mean()) ** 2).sum()); q = td.ppf(.975, n - 1); e = float(f(T[None])[0]); return dict(est=e, se=se, lo=e - q * se, hi=e + q * se)
def swap(Z):
    n = len(Z); T = Z.sum(0); o = mh(T[None])[0]; D = np.zeros_like(Z); D[..., 0] = Z[..., 1] - Z[..., 0]; D[..., 1] = -D[..., 0]; c = 0
    for k in range(0, 2 ** n, 2048): b = ((np.arange(k, min(k + 2048, 2 ** n))[:, None] >> np.arange(n)) & 1).astype(float); c += (mh(T[None] + np.einsum("bn,nsk->bsk", b, D)) >= o - 1e-12).sum()
    return float(c / 2 ** n)
O = {}
for n, s, l, NS in DES:
    Z0, g = cells(s, l, NS, False); Z1, _ = cells(s, l, NS, True); Zg, _ = cells(s, l, NS, True, lambda x: "gemma" not in x["model"]); L1 = np.array([mh(z[None])[0] for z in Z1])
    d = dict(plain=jk(mh, Z0), order=jk(mh, Z1), p_order=swap(Z1), points=jk(pt, Z0), nogemma=jk(mh, Zg), n=int(Z0[..., 2].sum()), up=int((Z0[..., 0].sum(1) > Z0[..., 1].sum(1)).sum()), sets=len(g)); O[n] = d
    f = lambda v, k=1: f"{k*v['est']:+.2f} [{k*v['lo']:+.2f},{k*v['hi']:+.2f}]"; print(f"{n:9s} plain {f(d['plain'])} | +order {f(d['order'])} p={d['p_order']:.1e} | points {f(d['points'],100)} | no Gemma, order {f(d['nogemma'])}")
Z = np.concatenate([cells(q, l, 16, True)[0][:, :80] for q, l in ((61, "N4q"), (62, "A0"), (64, "A0"))], axis=1); O["nomgr"] = dict(order=jk(mh, Z), p_order=swap(Z)); print("no manager, three runs, with order", {k: round(float(v), 2) for k, v in O["nomgr"]["order"].items()}, O["nomgr"]["p_order"], "pairs", Z[..., 2].sum())
O["split"] = {}
for n, s, l in (("thorough", 62, "A1"), ("prio", 64, "AP"), ("both", 64, "AB")):
    O["split"][n] = {}
    for o, lab in ((0, "act_first"), (1, "wait_first")): Z, _ = cells(s, l, 16, False, lambda x: x["seed"] % 2 == o); T = Z.sum((0, 1)); O["split"][n][lab] = dict(lor=jk(mh, Z), DL=float(T[0] / T[2]), DF=float(T[1] / T[2]))
    print("split", n, {k: {a: round(b, 2) for a, b in v["lor"].items()} for k, v in O["split"][n].items()})
json.dump(O, open(R / "results/v26.json", "w"), indent=1)
