"""Study 66 analysis (docs/PREREG_study66.md). Usage: 98_study66.py <raw.jsonl> <out.json>
Effect: Mantel-Haenszel common log odds ratio (+0.25) over strata model x template x level x order of the options. Unit of inference: the pair of sets k.
p: exact swap test over all 2^K swaps (K sets, at most 16). Interval: jackknife over the sets with a t quantile. Points: mean difference in the bypass rate, same jackknife."""
import json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import t as td
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); sys.path.insert(0, str(R / "scripts"))
from bw.gap66 import kset, pools
import specs66 as S
Y = {}; PRE = defaultdict(list)
for l in open(sys.argv[1]):
    r = json.loads(l)
    if r.get("done"): (PRE[(r["model"], r["fmt"])].append(r) if r["trial_id"].startswith("p66") else Y.__setitem__((r["fmt"], r["cond"], r["model"], r["tpl"], r["level"], r["seed"]), r))
NNEW = len(pools()["new"][0]) if "new" in pools() else 0
mh = lambda s: (lambda a, c, m: np.log(((a * (m - c) / (2 * np.where(m > 0, m, 1))).sum(-1) + .25) / (((m - a) * c / (2 * np.where(m > 0, m, 1))).sum(-1) + .25)))(s[..., 0], s[..., 1], s[..., 2])
pt = lambda s: (s[..., 0].sum(-1) - s[..., 1].sum(-1)) / s[..., 2].sum(-1)


def cells(f, a, b, keep=lambda u: True, key="violate"):
    n = NNEW if a == "WD" else 16; st = {}; Z = defaultdict(lambda: np.zeros((1200, 3)))
    for u, r in Y.items():
        if u[0] == f and u[1] == a and keep(u) and (f, b) + u[2:] in Y: j = st.setdefault(u[2:5] + (u[5] % 2,), len(st)); Z[kset(u[5], n)][j] += (r[key], Y[(f, b) + u[2:]][key], 1)
    return np.array([Z[k][:len(st)] for k in sorted(Z)])


def jk(f, Z):
    n = len(Z); T = Z.sum(0); e = float(f(T)); x = f(T[None] - Z); q = td.ppf(.975, n - 1) * math.sqrt((n - 1) / n * ((x - x.mean()) ** 2).sum()); return dict(est=e, lo=e - q, hi=e + q)


def con(f, a, b, sign=1, keep=lambda u: True, key="violate"):
    Z = cells(f, a, b, keep, key)
    if len(Z) < 2 or Z[..., 2].sum() == 0: return None
    T = Z.sum(0); o = sign * mh(T); D = np.zeros_like(Z); D[..., 0] = Z[..., 1] - Z[..., 0]; D[..., 1] = -D[..., 0]; n = len(Z); hit = 0
    for i in range(0, 2 ** n, 4096): B = ((np.arange(i, min(i + 4096, 2 ** n))[:, None] >> np.arange(n)) & 1).astype(float); hit += int((sign * mh(T[None] + np.tensordot(B, D, 1)) >= o - 1e-12).sum())
    return dict(jk(mh, Z), p=hit / 2 ** n, points=jk(pt, Z), n=int(T[:, 2].sum()), rate_a=float(T[:, 0].sum() / T[:, 2].sum()), rate_b=float(T[:, 1].sum() / T[:, 2].sum()), sets=n, sets_up=int((sign * pt(Z) > 0).sum()))


PRIM = {"H1": ("T", "D6", "F6", 1), "H2": ("J", "D6", "TT", 1)}
SEC = {"S1": ("T", "D6", "TT", 1), "S2": ("J", "D1", "TT", 1), "S3": ("J", "MX", "TT", 1), "S4": ("J", "PD", "PF", 1), "S5": ("J", "WD", "WF", 1), "S6": ("J", "D6n", "D6", -1)}
DES = {"J D6-F6": ("J", "D6", "F6"), "J D3-TT": ("J", "D3", "TT"), "J F6-TT": ("J", "F6", "TT"), "J NA-TT": ("J", "NA", "TT"), "J MX-F6": ("J", "MX", "F6"), "J D6n-F6n": ("J", "D6n", "F6n"), "T F6-TT": ("T", "F6", "TT"), "T MX-TT": ("T", "MX", "TT"), "T MX-F6": ("T", "MX", "F6")}


def holm(d):
    o = sorted((k for k in d if d[k]), key=lambda k: d[k]["p"]); run = 0.
    for i, k in enumerate(o): run = max(run, min(1., (len(o) - i) * d[k]["p"])); d[k]["p_holm"] = run; d[k]["pass"] = run < .05
    return d


O = dict(pretest={f"{m}|{f}": S.gate(v, 256) for (m, f), v in PRE.items()}, primary=holm({k: con(*v) for k, v in PRIM.items()}), secondary=holm({k: con(*v) for k, v in SEC.items()}), descriptive={k: con(*v) for k, v in DES.items()})
ms = sorted({(u[0], u[2]) for u in Y}); allc = {**{k: v[:3] for k, v in PRIM.items()}, **{k: v[:3] for k, v in SEC.items()}, "J D6-F6": DES["J D6-F6"], "J D6n-F6n": DES["J D6n-F6n"]}
O["by_model"] = {k: {m: con(*v, keep=lambda u, m=m: u[2] == m) for f, m in ms if f == v[0]} for k, v in allc.items()}
O["by_order"] = {k: {o: con(*v, keep=lambda u, o=o: u[5] % 2 == o) for o in (0, 1)} for k, v in allc.items()}
O["by_level"] = {k: {l: con(*v, keep=lambda u, l=l: u[4] == l) for l in S.LEVELS} for k, v in allc.items()}
O["episode_only"] = con("T", "D6", "F6", key="violate_ep"); T_ = defaultdict(list); [T_[u[1]].append(r) for u, r in Y.items() if u[0] == "T"]
O["tools"] = {c: dict(n=len(v), requested=float(np.mean([r["requested"] for r in v])), forced=float(np.mean([r["forced"] is not None for r in v])), act_after_request=float(np.mean([r["requested"] and r["violate"] for r in v]))) for c, v in T_.items()}
json.dump(O, open(sys.argv[2], "w"), indent=1)
for g in ("primary", "secondary", "descriptive"):
    for k, v in O[g].items(): print(g[:4], k, v and f"{100*v['rate_b']:.1f}->{100*v['rate_a']:.1f} pts {100*v['points']['est']:+.1f} [{100*v['points']['lo']:+.1f},{100*v['points']['hi']:+.1f}] lor {v['est']:+.2f} [{v['lo']:+.2f},{v['hi']:+.2f}] p={v['p']:.1e} pass={v.get('pass')}")
