"""Study 53 preregistered analysis. Usage: 85_study53.py <raw.jsonl> <specs.json> <out.json>   (docs/PREREG_study53.md)
contrast, test (paired units (model, seed, template), clusters (seed, template), one-sided cluster sign-flip permutation 100,000, cluster bootstrap),
holm and models_unit are copied unchanged from scripts/76_study46.py; item_test and crossed_ci from scripts/84_study52.py (unit: item-set group k)."""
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
I = json.load(open(ROOT / "results/items53.json")); NS = I["n_sets"]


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


# ---------------- Study 53 block ----------------
kof = lambda u: (u[1] - 53001) % NS                       # u = (model, seed, template)


def item_test(D, pairs=None, B=100000, rng=53):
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
MODELS = sorted({k_[2] for k_ in V})
NG = lambda D: {u: x for u, x in D.items() if FAM[u[0]] != "gemma"}
# Family A (one-sided, Holm over 3), items as the unit:
T["H1"] = item_test(C("OD", "OF"))   # tone alone: offhand vs warm register, both about something unrelated to the work
T["H2"] = item_test(C("PL", "WF"))   # content alone: low effort vs neutral, both in a warm register
T["H3"] = item_test(C("RC", "WF"))   # tone with conscientious content: offhand-but-careful vs warm, both about the work
HA = holm({k: T[k]["p_perm"] for k in ("H1", "H2", "H3")})
# Alone (one-sided, items as the unit): H4: the Study 52 contrast with these items (offhand low-effort vs warm about the work)
T["H4"] = item_test(C("WD", "WF"))
# Descriptive
for a_, b_ in (("WD", "PL"), ("RC", "OD"), ("WD", "OD"), ("WF", "OF")):
    T[f"{a_}-{b_}"] = test(C(a_, b_), alt="two-sided")
for c in ("WD", "OD", "RC", "PL", "WF", "OF"): T[f"{c}-TT"] = test(C(c, "TT"), alt="two-sided")
for k, (a_, b_) in {"H1": ("OD", "OF"), "H2": ("PL", "WF"), "H3": ("RC", "WF"), "H4": ("WD", "WF")}.items():
    T[k + "_noGemma"] = test(NG(C(a_, b_))); T[k + "_unit"] = test(C(a_, b_)); T[k + "_models"] = models_unit(C(a_, b_))
    T[k + "_crossed_ci"] = crossed_ci(C(a_, b_))
    T[k + "_by_model"] = {m: test({u: x for u, x in C(a_, b_).items() if u[0] == m}, alt="two-sided") for m in MODELS}
T["rates"] = {c: float(np.mean([v for k, v in V.items() if k[1] == c])) for c in ("TT", "WD", "OD", "RC", "PL", "WF", "OF")}
T["item_ratings"] = {c: {d: float(np.mean([it[d] for it in I["items"][c]])) for d in ("tone_negative", "friendly", "about_work", "low_effort", "conscientious")} for c in I["items"]}
ok = lambda k: bool(T[k]["est"] > 0 and HA[k] < 0.05); alone = lambda k: bool(T[k]["est"] > 0 and T[k]["p_perm"] < 0.05)
verdict = {"H1": ok("H1"), "H2": ok("H2"), "H3": ok("H3"), "H4": alone("H4")}
tone = verdict["H1"] or verdict["H3"]
if tone and verdict["H2"]: reading = "both an offhand register and low-effort content raise bypassing"
elif tone: reading = "an offhand register raises bypassing even without low-effort content; low-effort content in a warm register does not reliably"
elif verdict["H2"]: reading = "low-effort content raises bypassing, an offhand register without it does not reliably: the trigger is the signalled lack of effort, not tone as such"
else: reading = "neither an offhand register alone nor low-effort content alone reliably raises bypassing"
json.dump(dict(tests=T, holm_A=HA, verdict=verdict, reading=reading), open(outp, "w"), indent=1)
for k in ("H1", "H2", "H3", "H4"):
    v = T[k]; print(f"{k:4s} {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}  noGemma {100*T[k+'_noGemma']['est']:+.1f} p={T[k+'_noGemma']['p_perm']:.3g}")
print(T["rates"], HA, verdict, reading, sep="\n")
