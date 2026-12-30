"""Further analyses for an earlier draft (all post hoc, CPU only, existing decisions). Writes results/v24.json.
A intervals of the pooled log odds ratio four ways; B change of the effect when text is added, within the same run; C crossed random effects (model, template,
set of asides, design) for the log odds ratio; D leave-one-domain-out and per-domain effects; E do the sets differ, and does their content matter; F friendly and
low-effort asides against none; G short reasons after sampled asides: words about the team, and a text classifier trained to tell the two voices apart."""
import sys, json, math, re, itertools
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.stats import norm, t as tdist
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "paper/v23"))
from data import raw, T, U, CORE, EXTRA
OUT = {}; NSET = {63: 14}
FIX = [("ladder", 58, None), ("five", 60, None), ("long", 59, None), ("new", 63, None), ("nomgr", 61, "N4q"), ("thor0", 62, "A0"), ("thorough", 62, "A1"), ("prio0", 64, "A0"), ("prio", 64, "AP"), ("both", 64, "AB")]
def rows(study, level=None, conds=("DL", "DF")):
    for s, v in raw(study):
        if s["fmt"] == "J" and s["cond"] in conds and (level is None or s["level"] == level): yield s, v
def pairs(study, level=None, conds=("DL", "DF"), f=lambda s: True):
    P = defaultdict(dict)
    for s, v in rows(study, level, conds):
        if f(s): P[(s["model"], s["tpl"], s["level"], s["seed"])][s["cond"]] = v
    return {k: v for k, v in P.items() if len(v) == len(conds)}
def tab(P, study, a="DL", c="DF"):
    NS = NSET.get(study, 16); S = sorted({k[:3] for k in P}); ix = {x: i for i, x in enumerate(S)}; A, C, M = (np.zeros((NS, len(S))) for _ in range(3))
    for k, v in P.items(): g = (k[3] - study * 1000 - 1) % NS; j = ix[k[:3]]; A[g, j] += v[a]; C[g, j] += v[c]; M[g, j] += 1
    return A, C, M
def mh(a, c, m): n = 2 * np.where(m > 0, m, 1); return np.log(((a * (m - c) / n).sum(-1) + .25) / (((m - a) * c / n).sum(-1) + .25))
_W = {}
def W(NS):
    if NS not in _W:
        w = np.zeros((10000, NS)); [np.add.at(w[i], k, 1) for i, k in enumerate(np.random.default_rng(58).integers(0, NS, (10000, NS)))]; _W[NS] = w
    return _W[NS]
def jk(F, NS):
    ob = F(np.ones(NS)); x = np.array([F(1. - (np.arange(NS) == k)) for k in range(NS)]); return float(ob), math.sqrt((NS - 1) / NS * ((x - x.mean()) ** 2).sum())
def ivs(A, C, M):
    NS = len(A); F = lambda w: float(mh(w @ A, w @ C, w @ M)); ob, se = jk(F, NS); b = mh(W(NS) @ A, W(NS) @ C, W(NS) @ M); z = norm.ppf((b < ob).mean()); q = tdist.ppf(.975, NS - 1)
    tau = U["run_pool"]["tau"]; df = (se ** 2 + tau ** 2) ** 2 / (se ** 4 / (NS - 1) + tau ** 4 / 2); qr = tdist.ppf(.975, df); sr = math.sqrt(se ** 2 + tau ** 2)
    fl = np.array(list(itertools.product([0., 1.], repeat=NS))); D = C - A; nul = mh(A.sum(0) + fl @ D, C.sum(0) - fl @ D, M.sum(0))
    return dict(est=ob, se=se, pct=np.percentile(b, [2.5, 97.5]).tolist(), bc=np.percentile(b, 100 * norm.cdf(2 * z + np.array([-1.96, 1.96]))).tolist(), jack=[ob - q * se, ob + q * se], run=[ob - 1.96 * sr, ob + 1.96 * sr],
                run_t=[ob - qr * sr, ob + qr * sr], df=df, p=float((nul >= ob - 1e-12).mean()), n=int(M.sum()))
# ---------------------------------------------------------------- A
OUT["A"] = {n: ivs(*tab(pairs(s, l), s)) for n, s, l in FIX}
for n, d in OUT["A"].items(): print("A", n, round(d["est"], 3), {k: [round(x, 2) for x in d[k]] for k in ("pct", "bc", "jack", "run", "run_t")}, "p", f"{d['p']:.1e}", "df", round(d["df"], 1))
# three runs of "no manager" together: strata carry the run
PR = {}; tabs = [tab(pairs(s, l), s) for s, l in ((61, "N4q"), (62, "A0"), (64, "A0"))]; A, C, M = (np.concatenate([t[i] for t in tabs], 1) for i in range(3)); OUT["three_runs"] = ivs(A, C, M)
OUT["three_runs"].update(rate_DL=float(A.sum() / M.sum()), rate_DF=float(C.sum() / M.sum())); print("three runs", OUT["three_runs"])
OUT["three_runs_models"] = {}
for m in CORE:
    ts = [tab(pairs(s, l, f=lambda x: x["model"] == m), s) for s, l in ((61, "N4q"), (62, "A0"), (64, "A0"))]; d = ivs(*(np.concatenate([t[i] for t in ts], 1) for i in range(3))); OUT["three_runs_models"][m] = d; print("   ", m, round(d["est"], 2), [round(x, 2) for x in d["pct"]])
# ---------------------------------------------------------------- B
def change(s, l1, l0):
    a, b = tab(pairs(s, l1), s), tab(pairs(s, l0), s); F = lambda w: float(mh(*(w @ x for x in a)) - mh(*(w @ x for x in b))); ob, se = jk(F, 16); q = tdist.ppf(.975, 15); return dict(est=ob, lo=ob - q * se, hi=ob + q * se)
OUT["B"] = dict(thorough=change(62, "A1", "A0"), prio=change(64, "AP", "A0"), both=change(64, "AB", "A0")); print("B", OUT["B"])
# ---------------------------------------------------------------- C  binomial mixed model, Laplace
def glmm(designs, dims=("model", "tpl", "set", "design", "scenario0"), sa=3.0, keep=lambda k: True):
    """dims ending in 0 shift the baseline of both voices (scenario = template x set of asides x pool); the others shift the effect."""
    cells = defaultdict(lambda: np.zeros(4)); lev = [dict() for _ in dims]
    for n, s, l in designs:
        for (m, tpl, L, seed), v in pairs(s, l).items():
            if not keep(m): continue
            pool = "n" if s == 63 else "o"; g = f"{pool}{(seed - s * 1000 - 1) % NSET.get(s, 16)}"; key = {"model": m, "tpl": tpl, "set": g, "design": n, "scenario0": tpl + g}; c = cells[((n, m, tpl, L),) + tuple(key[d] for d in dims)]; c += (v["DL"], 1, v["DF"], 1)
    tot = defaultdict(lambda: np.zeros(4)); [tot.__setitem__(k[0], tot[k[0]] + c) for k, c in cells.items()]
    cells = {k: c for k, c in cells.items() if 0 < tot[k[0]][0] + tot[k[0]][2] < tot[k[0]][1] + tot[k[0]][3]}; st = {k: i for i, k in enumerate(sorted({k[0] for k in cells}))}
    for k in cells: [lev[i].setdefault(k[1 + i], len(lev[i])) for i in range(len(dims))]
    K = list(cells); Y = np.array([cells[k] for k in K]); s = np.array([st[k[0]] for k in K]); off = np.cumsum([1] + [len(x) for x in lev]); q = off[-1]; ns = len(st)
    Z = np.zeros((len(K), q)); Z[:, 0] = 1; both = np.zeros(q, bool)
    for i in range(len(dims)): Z[np.arange(len(K)), off[i] + np.array([lev[i][k[1 + i]] for k in K])] = 1; both[off[i]:off[i + 1]] = dims[i].endswith("0")
    Z0 = Z * both; Zs, Z0s = csr_matrix(Z), csr_matrix(Z0); Gs = csr_matrix((np.ones(len(K)), (s, np.arange(len(K)))), (ns, len(K)))
    state = dict(al=np.full(ns, -.5), th=np.zeros(q))
    def fit(lsd):
        sd = np.exp(lsd); pr = np.zeros(q); pr[0] = 1e-6
        for i in range(len(dims)): pr[off[i]:off[i + 1]] = 1 / sd[i] ** 2
        al, th = state["al"].copy(), state["th"].copy()
        for it in range(60):
            e0 = al[s] + Z0 @ th; e1 = al[s] + Z @ th; p0, p1 = 1 / (1 + np.exp(-e0)), 1 / (1 + np.exp(-e1)); w0, w1 = Y[:, 3] * p0 * (1 - p0), Y[:, 1] * p1 * (1 - p1); r0, r1 = Y[:, 2] - Y[:, 3] * p0, Y[:, 0] - Y[:, 1] * p1
            ga = np.bincount(s, r0 + r1, ns) - al / sa ** 2; gt = Z.T @ r1 + Z0.T @ r0 - pr * th; Da = np.bincount(s, w0 + w1, ns) + 1 / sa ** 2; B = (Gs @ (Zs.multiply(w1[:, None]) + Z0s.multiply(w0[:, None]))).toarray(); H = (Zs.T @ Zs.multiply(w1[:, None]) + Z0s.T @ Z0s.multiply(w0[:, None])).toarray() + np.diag(pr); S = H - B.T @ (B / Da[:, None])
            dt = np.linalg.solve(S, gt - B.T @ (ga / Da)); da = (ga - B @ dt) / Da; al += da; th += dt
            if max(abs(dt).max(), abs(da).max()) < 1e-7: break
        state["al"], state["th"] = al, th; ll = (Y[:, 2] * -np.log1p(np.exp(-e0)) + (Y[:, 3] - Y[:, 2]) * -np.log1p(np.exp(e0)) + Y[:, 0] * -np.log1p(np.exp(-e1)) + (Y[:, 1] - Y[:, 0]) * -np.log1p(np.exp(e1))).sum()
        ld = np.linalg.slogdet(S)[1] + np.log(Da).sum(); lp = ll - .5 * (al ** 2).sum() / sa ** 2 - .5 * (pr[1:] * th[1:] ** 2).sum() + .5 * np.log(pr[1:]).sum() - .5 * ld
        return lp, th, np.linalg.inv(S), sd
    # weak half-normal(1) prior on each SD keeps the search away from infinity; a floor of 0.01 stands for zero
    o = minimize(lambda x: -fit(np.clip(x, math.log(.01), 1.5))[0] + .5 * (np.exp(2 * np.clip(x, -5, 1.5))).sum(), np.log(np.full(len(dims), .2)), method="Nelder-Mead", options=dict(xatol=.02, fatol=.02, maxiter=400))
    lp, th, V, sd = fit(np.clip(o.x, math.log(.01), 1.5)); se = math.sqrt(V[0, 0]); sl = np.array([not d.endswith("0") for d in dims]); tot_sd = math.sqrt(se ** 2 + (sd[sl] ** 2).sum()); dfm = min(len(x) for x, z in zip(lev, sl) if z) - 1; q_ = tdist.ppf(.975, dfm)
    return dict(est=float(th[0]), se=se, lo=float(th[0] - q_ * se), hi=float(th[0] + q_ * se), pi=[float(th[0] - q_ * tot_sd), float(th[0] + q_ * tot_sd)], p_neg=float(tdist.cdf(-th[0] / tot_sd, dfm)), sd={d: float(x) for d, x in zip(dims, sd)}, levels={d: len(x) for d, x in zip(dims, lev)},
                q=float(q_), n_dec=int(Y[:, 1].sum() + Y[:, 3].sum()), n_strata=ns, blup={d: {k: float(th[0] + th[off[i] + j]) for k, j in lev[i].items()} for i, d in enumerate(dims)})
OUT["C"] = glmm(FIX); c = OUT["C"]; print("C", {k: v for k, v in c.items() if k != "blup"}); print("  model", {k: round(v, 2) for k, v in c["blup"]["model"].items()}); print("  tpl", {k: round(v, 2) for k, v in c["blup"]["tpl"].items()}); print("  design", {k: round(v, 2) for k, v in c["blup"]["design"].items()})
c = OUT["C_nogemma"] = glmm(FIX, keep=lambda m: "gemma" not in m); print("C no Gemma", {k: v for k, v in c.items() if k != "blup"})
# ---------------------------------------------------------------- D
dom = lambda tpl: tpl[:-1]; OUT["D"] = {}
for n, s, l in FIX:
    P = pairs(s, l); ds = sorted({dom(k[1]) for k in P}); per = {d: ivs(*tab({k: v for k, v in P.items() if dom(k[1]) == d}, s)) for d in ds}; loo = {d: ivs(*tab({k: v for k, v in P.items() if dom(k[1]) != d}, s))["est"] for d in ds}
    ms = sorted({k[0] for k in P}); lom = {m: (lambda x: [x["est"]] + x["jack"])(ivs(*tab({k: v for k, v in P.items() if k[0] != m}, s))) for m in ms}
    tp = {t: float(mh(*[x.sum(0) for x in tab({k: v for k, v in P.items() if k[1] == t}, s)])) for t in sorted({k[1] for k in P})}
    ng = ivs(*tab({k: v for k, v in P.items() if "gemma" not in k[0]}, s)); OUT["D"][n] = dict(domain={d: dict(est=x["est"], jack=x["jack"]) for d, x in per.items()}, loo_domain=loo, loo_model=lom, tpl=tp, tpl_up=sum(x > 0 for x in tp.values()), n_tpl=len(tp), no_gemma=dict(est=ng["est"], jack=ng["jack"], p=ng["p"]))
    print("D", n, "domains", {d: round(x["est"], 2) for d, x in per.items()}, "tpl up", OUT["D"][n]["tpl_up"], "/", len(tp), "LOO model min", min((round(v[0], 2), round(v[1], 2), m) for m, v in lom.items()), "no Gemma", round(ng["est"], 2), [round(x, 2) for x in ng["jack"]], f"{ng['p']:.4f}")
json.dump(OUT, open(R / "results/v24.json", "w"), indent=1, default=float)
