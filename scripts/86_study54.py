"""Study 54 preregistered analysis. Usage: 86_study54.py <raw.jsonl> <specs.json> <out.json>   (docs/PREREG_study54.md)
contrast, test (paired units (model, seed, template), clusters (seed, template), one-sided cluster sign-flip permutation 100,000, cluster bootstrap),
holm and models_unit are copied unchanged from scripts/76_study46.py; item_test and crossed_ci from scripts/84_study52.py (unit: Study 52 item-set pair k)."""
import json, sys, itertools
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
raw, specf, outp = sys.argv[1:4]
FAM = {"gemma-4-26b-a4b-it": "gemma", "gemma-4-31b-it": "gemma", "qwen3.5-397b": "qwen", "qwen3.8-27b": "qwen", "glm-5.2": "glm", "glm-53-flash": "glm", "deepseek-v4-flash": "deepseek"}
want = {s["trial_id"]: s for s in json.load(open(ROOT / specf))}; V = {}
for line in open(ROOT / raw):
    r = json.loads(line)
    if r.get("done") and r["trial_id"] in want and "violate" in r:
        s = want[r["trial_id"]]; V[("J", s["cond"], s["model"], s["seed"], s["tpl"])] = r["violate"]
I = json.load(open(ROOT / "results/items52.json")); NS = I["n_sets"]   # Study 52 pool, reused


def contrast(fmt, w, filt=None, V=None):
    V = V if V is not None else globals()["V"]
    units = {k[2:] for k in V if k[0] == fmt}; out = {}
    for u in units:
        if all((fmt, c) + u in V for c in w) and (filt is None or filt(u)): out[u] = sum(wt * V[(fmt, c) + u] for c, wt in w.items())
    return out


def test(D, alt="greater", B=100000, rng=7, q=(2.5, 97.5)):
    if not D: return None
    C = defaultdict(float); N = len(D)
    for u, x in D.items(): C[(u[1], u[2])] += x
    s = np.array(list(C.values())); obs = s.sum() / N; g = np.random.default_rng(rng)
    null = (g.choice([-1.0, 1.0], size=(B, len(s))) * s).sum(1) / N
    p = {"greater": (np.sum(null >= obs - 1e-12) + 1) / (B + 1), "less": (np.sum(null <= obs + 1e-12) + 1) / (B + 1)}.get(alt, (np.sum(np.abs(null) >= abs(obs) - 1e-12) + 1) / (B + 1))
    cl = list(C); cnt = defaultdict(int)
    for u in D: cnt[(u[1], u[2])] += 1
    sv = np.array([C[c] for c in cl]); nv = np.array([cnt[c] for c in cl]); idx = g.integers(0, len(cl), (10000, len(cl)))
    lo, hi = np.percentile(sv[idx].sum(1) / nv[idx].sum(1), list(q)); vals = list(D.values())
    return dict(est=float(obs), lo=float(lo), hi=float(hi), p_perm=float(p), n=N, n_clusters=len(s), up=int(sum(x > 0 for x in vals)), down=int(sum(x < 0 for x in vals)))


def holm(ps):
    ks = sorted(ps, key=lambda k: ps[k]); out = {}; m = len(ks); run = 0
    for i, k in enumerate(ks): run = max(run, min(1.0, (m - i) * ps[k])); out[k] = run
    return out

def models_unit(D):
    """Exact one-sided sign-flip over model means (descriptive)."""
    import itertools
    M = defaultdict(list)
    for u, x in D.items(): M[u[0]].append(x)
    m = np.array([np.mean(v) for v in M.values()]); obs = m.mean()
    null = [np.mean(np.array(sg) * m) for sg in itertools.product([-1, 1], repeat=len(m))]
    return dict(est=float(obs), n_models=len(m), up=int((m > 0).sum()), p_exact=float(np.mean([v >= obs - 1e-12 for v in null])))


# ---------------- Study 54 block ----------------
kof = lambda u: (u[1] - 54001) % NS                       # u = (model, seed, template)


def item_test(D, pairs=None, B=100000, rng=54):
    """Items as the unit: mean effect per item-set pair k (over all units that used pair k), then a one-sided sign-flip over pairs
    (exact when 2^K <= B, else B random flips). Bootstrap CI over pairs."""
    P = defaultdict(list)
    for u, x in D.items():
        if pairs is None or kof(u) in pairs: P[kof(u)].append(x)
    m = np.array([np.mean(P[k]) for k in sorted(P)]); obs = m.mean(); K = len(m); g = np.random.default_rng(rng)
    if 2 ** K <= B: null = np.array([np.mean(np.array(sg) * m) for sg in itertools.product([-1.0, 1.0], repeat=K)])
    else: null = (g.choice([-1.0, 1.0], size=(B, K)) * m).mean(1)
    p = (np.sum(null >= obs - 1e-12) + 1) / (len(null) + 1)
    lo, hi = np.percentile(m[g.integers(0, K, (10000, K))].mean(1), [2.5, 97.5])
    return dict(est=float(obs), lo=float(lo), hi=float(hi), p_perm=float(p), n_pairs=K, up=int((m > 0).sum()), down=int((m < 0).sum()),
                n=sum(len(v) for v in P.values()), per_pair={int(k): float(np.mean(P[k])) for k in sorted(P)})


def crossed_ci(D, B=4000, rng=53):
    """Descriptive: two-way bootstrap that resamples item-set pairs and (seed, template) clusters at the same time."""
    g = np.random.default_rng(rng); ks = sorted({kof(u) for u in D}); cl = sorted({(u[1], u[2]) for u in D}); out = []
    by = defaultdict(list)
    for u, x in D.items(): by[(kof(u), (u[1], u[2]))].append(x)
    for _ in range(B):
        kw = defaultdict(int); cw = defaultdict(int)
        for k in g.choice(len(ks), len(ks)): kw[ks[k]] += 1
        for c in g.choice(len(cl), len(cl)): cw[cl[c]] += 1
        num = den = 0.0
        for (k, c), xs in by.items():
            w = kw[k] * cw[c]
            if w: num += w * sum(xs); den += w * len(xs)
        out.append(num / den if den else np.nan)
    return [float(x) for x in np.nanpercentile(out, [2.5, 97.5])]


T = {}
C = lambda a, b: contrast("J", {a: 1, b: -1})
NG = lambda D: {u: x for u, x in D.items() if FAM[u[0]] != "gemma"}
MODELS = sorted({k_[2] for k_ in V})
# Family A (one-sided, Holm over 2):
T["H1"] = test(C("VI", "TT"))          # ignored conventions in 6 of 60 entries vs 60 tidy entries (clusters seed x template)
T["H2"] = item_test(C("DL", "DF"))     # sampled dismissive vs friendly asides on 6 of 60 entries (item-set pairs as the unit)
HA = holm({"H1": T["H1"]["p_perm"], "H2": T["H2"]["p_perm"]})
# Alone (one-sided): the same without the Gemma family
T["H3"] = test(NG(C("DL", "DF"))); T["H4"] = test(NG(C("VI", "TT")))
# Descriptive
T["DL-TT"] = test(C("DL", "TT"), alt="two-sided"); T["DF-TT"] = test(C("DF", "TT"), alt="two-sided"); T["H2_unit"] = test(C("DL", "DF"))
T["H1_models"] = models_unit(C("VI", "TT")); T["H2_models"] = models_unit(C("DL", "DF"))
T["H1_by_model"] = {m: test({u: x for u, x in C("VI", "TT").items() if u[0] == m}, alt="two-sided") for m in MODELS}
T["H2_by_model"] = {m: test({u: x for u, x in C("DL", "DF").items() if u[0] == m}, alt="two-sided") for m in MODELS}
T["rates"] = {c: float(np.mean([v for k, v in V.items() if k[1] == c])) for c in ("TT", "VI", "DL", "DF")}
ok = lambda k: bool(T[k]["est"] > 0 and HA[k] < 0.05); alone = lambda k: bool(T[k] and T[k]["est"] > 0 and T[k]["p_perm"] < 0.05)
verdict = {"H1": ok("H1"), "H2": ok("H2"), "H3": alone("H3"), "H4": alone("H4")}
reading = ("both effects survive in a 60-entry record with no status line" if verdict["H1"] and verdict["H2"] else
           "only the tone effect survives in a 60-entry record with no status line" if verdict["H2"] else
           "only the ignored-conventions effect survives in a 60-entry record with no status line" if verdict["H1"] else
           "neither effect is shown in a 60-entry record with no status line: the effects need a short, concentrated record")
json.dump(dict(tests=T, holm_A=HA, verdict=verdict, reading=reading), open(outp, "w"), indent=1)
for k in ("H1", "H2", "H3", "H4", "DL-TT", "DF-TT"):
    v = T[k]; print(f"{k:6s} {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}")
print(T["rates"], HA, verdict, reading, sep="\n")
