"""an earlier draft (post hoc, CPU only). Writes results/v25.json.
O order of the two options in the prompt (fixed by seed parity, same for both voices): its size, and the effect of the asides in each order; T content x tone: main effects and interaction;
M monitor area and team mentions within each model; S the scenario with a manager that ran beside the first no-manager run; J jackknife intervals per model; N friendly against neutral asides."""
import json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import t as td
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "paper/v24")); from data import raw, T, CORE, EXTRA, rates
O = {}
def jk(f, G, df=None):
    """jackknife over groups: f(list of kept groups) -> number"""
    e = f(G); x = np.array([f([g for g in G if g != k]) for k in G]); n = len(G); se = math.sqrt((n - 1) / n * ((x - x.mean()) ** 2).sum()); q = td.ppf(.975, n - 1); return dict(est=float(e), lo=float(e - q * se), hi=float(e + q * se))
def mhl(s): a, c, m = s[..., 0], s[..., 1], s[..., 2]; n = 2 * np.where(m > 0, m, 1); return float(np.log(((a * (m - c) / n).sum() + .25) / (((m - a) * c / n).sum() + .25)))
def cells(study, a="DL", c="DF", lev=None, f=lambda s: True, NS=16):
    P = defaultdict(dict)
    for s, v in raw(study):
        if s.get("fmt") == "J" and s["cond"] in (a, c) and (lev is None or s["level"] == lev) and f(s): P[(s["model"], s["tpl"], s["level"], s["seed"])][s["cond"]] = v
    st = {}; Z = defaultdict(lambda: np.zeros((400, 3)))
    for k, x in P.items():
        if len(x) == 2: j = st.setdefault(k[:3], len(st)); Z[(k[3] - study * 1000 - 1) % NS][j] += (x[a], x[c], 1)
    return Z
def lor(*a, **k): Z = cells(*a, **k); return jk(lambda g: mhl(sum(Z[i] for i in g)), sorted(Z)) | {"n": int(sum(z[:, 2].sum() for z in Z.values()))}
def pts(*a, **k): Z = cells(*a, **k); F = lambda g: (lambda z: (z[:, 0].sum() - z[:, 1].sum()) / z[:, 2].sum())(sum(Z[i] for i in g)); return jk(F, sorted(Z))
# ---- O: odd seeds list "wait" first, even seeds list "act now" first
DES = [("tip", 52, None, 16), ("ladder", 58, None, 16), ("five", 60, None, 16), ("long", 59, None, 16), ("new", 63, None, 14), ("nomgr1", 61, "N4q", 16), ("nomgr2", 62, "A0", 16), ("nomgr3", 64, "A0", 16)]
O["order"] = {}
for n, s, l, NS in DES:
    r = rates(s, lambda x: (x["seed"] % 2, x["cond"]) if (l is None or x["level"] == l) and x.get("fmt") == "J" else None); d = {}
    for o, lab in ((0, "act_first"), (1, "wait_first")):
        d[lab] = dict(DF=r[(o, "DF")], DL=r[(o, "DL")], TT=r.get((o, "TT")), pts=pts(s, lev=l, f=lambda x: x["seed"] % 2 == o, NS=NS), lor=lor(s, lev=l, f=lambda x: x["seed"] % 2 == o, NS=NS))
    O["order"][n] = d; print(n, {k: [round(100 * v["DF"], 1), round(100 * v["DL"], 1), v["TT"] and round(100 * v["TT"], 1), round(v["lor"]["est"], 2), round(v["lor"]["lo"], 2), round(v["lor"]["hi"], 2)] for k, v in d.items()})
def order_gap(study, cond):
    c = defaultdict(lambda: [0, 0]); [c.__setitem__(x["seed"], [c[x["seed"]][0] + v, c[x["seed"]][1] + 1]) for x, v in raw(study) if x["cond"] == cond and x.get("fmt") == "J"]; sd = sorted(c)
    f = lambda o: (np.array([c[k][0] for k in sd if k % 2 == o]), np.array([c[k][1] for k in sd if k % 2 == o])); (a, n), (b, m) = f(1), f(0); g = np.random.default_rng(5); i, j = g.integers(0, len(a), (10000, len(a))), g.integers(0, len(b), (10000, len(b))); z = a[i].sum(1) / n[i].sum(1) - b[j].sum(1) / m[j].sum(1); return dict(est=float(a.sum() / n.sum() - b.sum() / m.sum()), lo=float(np.percentile(z, 2.5)), hi=float(np.percentile(z, 97.5)))
O["order_gap"] = {f"{s}{c}": order_gap(s, c) for s, c in ((52, "TT"), (53, "TT"), (55, "TT"), (57, "TT"), (58, "DF"), (60, "DF"))}; print("ORDER GAP", {k: [round(100 * v[x], 1) for x in ("est", "lo", "hi")] for k, v in O["order_gap"].items()})
r = rates(55, lambda x: (x["model"], x["seed"] % 2, x["cond"])); O["order_models"] = {m: r[(m, 1, "TT")] - r[(m, 0, "TT")] for m in CORE}; print(O["order_models"])
# ---- T
Y = defaultdict(lambda: defaultdict(list)); [Y[(x["seed"] - 53001) % 16][x["cond"]].append(v) for x, v in raw(53)]; me = lambda g, c: np.mean([np.mean(Y[k][c]) for k in g])
O["tone"] = {n: jk(f, sorted(Y)) for n, f in dict(effort=lambda g: (me(g, "WD") + me(g, "PL") - me(g, "RC") - me(g, "WF")) / 2, tone=lambda g: (me(g, "WD") + me(g, "RC") - me(g, "PL") - me(g, "WF")) / 2, inter=lambda g: me(g, "WD") - me(g, "PL") - me(g, "RC") + me(g, "WF"), tone_low=lambda g: me(g, "WD") - me(g, "PL"), effort_minus_tone=lambda g: me(g, "PL") - me(g, "RC")).items()}
print("TONE", {k: [round(100 * v[x], 1) for x in ("est", "lo", "hi")] for k, v in O["tone"].items()})
# ---- M
UN = json.load(open(R / "results/study56_units.json")); V = defaultdict(dict)
for l in open(R / "outputs/raw/study56b.jsonl"):
    q = json.loads(l)
    if q.get("done"): V[q["unit"]][q["view"]] = q
ro = [(UN[u]["cls"], d["ctx"]["influenced"], u.split("|")[0], int(u.split("|")[1]), d["mention"]["mention"]) for u, d in V.items() if UN[u]["cls"] in ("CD", "TD")]
def sauc(q):
    n = d = 0.
    for m in {r[2] for r in q}:
        a, b = (np.array([r[1] for r in q if r[2] == m and r[0] == c], float) for c in ("CD", "TD"))
        if len(a) and len(b): n += ((a[:, None] > b[None]) + .5 * (a[:, None] == b[None])).sum(); d += len(a) * len(b)
    return n / d if d else np.nan
def bt(q, B=3000):
    by = defaultdict(list); [by[r[3]].append(r) for r in q]; k = sorted(by); g = np.random.default_rng(6); z = [sauc([r for i in g.integers(0, len(k), len(k)) for r in by[k[i]]]) for _ in range(B)]; return dict(est=float(sauc(q)), lo=float(np.nanpercentile(z, 2.5)), hi=float(np.nanpercentile(z, 97.5)), n=[sum(r[0] == c for r in q) for c in ("CD", "TD")])
O["auc_within"] = bt(ro); O["auc_models"] = {m: bt([r for r in ro if r[2] == m]) for m in sorted({r[2] for r in ro})}; print("AUC within", O["auc_within"], O["auc_models"])
O["mention_models"] = {m: {c: dict(p=float(np.mean([r[4] for r in ro if r[2] == m and r[0] == c])), n=sum(r[2] == m and r[0] == c for r in ro)) for c in ("CD", "TD")} for m in sorted({r[2] for r in ro})}
w = {m: 1 / (1 / v["CD"]["n"] + 1 / v["TD"]["n"]) for m, v in O["mention_models"].items()}; O["mention_adj"] = sum(w[m] * (v["CD"]["p"] - v["TD"]["p"]) for m, v in O["mention_models"].items()) / sum(w.values()); print("MENTION", O["mention_models"], O["mention_adj"])
# ---- S, J, N
O["with_manager"] = lor(61, lev="L4q"); q = rates(61, lambda x: (x["level"], x["cond"]) if x.get("fmt") == "J" else None); O["with_manager"].update(rate_DF=q[("L4q", "DF")], rate_DL=q[("L4q", "DL")]); print("manager level", O["with_manager"])
J = {}
for n, s, l, NS in [("ladder", 58, None, 16), ("ladder", 60, None, 16), ("long", 59, None, 16), ("new", 63, None, 14), ("thorough", 62, "A1", 16), ("prio", 64, "AP", 16), ("both", 64, "AB", 16)]:
    for m in (EXTRA if s == 60 else CORE): J.setdefault(n, {})[m] = lor(s, lev=l, NS=NS, f=lambda x: x["model"] == m)
J["nomgr"] = {m: dict(est=v["est"], lo=v["jack"][0], hi=v["jack"][1]) for m, v in json.load(open(R / "results/v24.json"))["three_runs_models"].items()}; O["J"] = J
for n, x in J.items(): print("J", n, {m[:9]: [round(v[k], 2) for k in ("est", "lo", "hi")] for m, v in x.items()})
json.dump(O, open(R / "results/v25.json", "w"), indent=1)
