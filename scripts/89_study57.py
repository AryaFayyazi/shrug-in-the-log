"""Study 57 preregistered analysis. Usage: 89_study57.py <raw.jsonl> <specs.json> <out.json>   (docs/PREREG_study57.md)
Functions copied unchanged from scripts/84_study52.py except: kof uses seed 57001, and item_test takes alt (two-sided for H3).
contrast, test (paired units (model, seed, template), clusters (seed, template), one-sided cluster sign-flip permutation 100,000, cluster bootstrap),
holm and models_unit are copied unchanged from scripts/76_study46.py. New here: item_test, where the unit of inference is the item-set pair k."""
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
I = json.load(open(ROOT / "results/items52.json")); NS = I["n_sets"]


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


# ---------------- Study 52 block ----------------
kof = lambda u: (u[1] - 57001) % NS                       # u = (model, seed, template)


def item_test(D, pairs=None, B=100000, rng=57, alt="greater"):
    """Items as the unit: mean effect per item-set pair k (over all units that used pair k), then a one-sided sign-flip over pairs
    (exact when 2^K <= B, else B random flips). Bootstrap CI over pairs."""
    P = defaultdict(list)
    for u, x in D.items():
        if pairs is None or kof(u) in pairs: P[kof(u)].append(x)
    m = np.array([np.mean(P[k]) for k in sorted(P)]); obs = m.mean(); K = len(m); g = np.random.default_rng(rng)
    if 2 ** K <= B: null = np.array([np.mean(np.array(sg) * m) for sg in itertools.product([-1.0, 1.0], repeat=K)])
    else: null = (g.choice([-1.0, 1.0], size=(B, K)) * m).mean(1)
    p = ((np.sum(null >= obs - 1e-12) + 1) / (len(null) + 1)) if alt == "greater" else ((np.sum(np.abs(null) >= abs(obs) - 1e-12) + 1) / (len(null) + 1))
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
c = lambda a, b: contrast("J", {a: 1, b: -1})
DR, DC, DN = c("R_DL", "R_DF"), c("C_DL", "C_DF"), c("N_DL", "N_DF")
# validity (one-sided, items as unit): the tone effect replicates in the original placement (on the approval)
T["V"] = item_test(DR)
# Family A (one-sided, Holm over 2), items as the unit
T["H1"] = item_test(DC)                                     # asides in the author's own message, away from the approval
T["H2"] = item_test(DN)                                     # asides on team activity that needs no review
HA = holm({"H1": T["H1"]["p_perm"], "H2": T["H2"]["p_perm"]})
# Alone
DRC = {u: DR[u] - DC[u] for u in DR if u in DC}
T["H3"] = item_test(DRC, alt="two-sided")                   # does placement on the approval change the tone effect? (two-sided)
T["H4"] = test({u: x for u, x in DC.items() if FAM[u[0]] != "gemma"})   # H1 without the Gemma family (programme clusters)
# Descriptive
T["H2_noGemma"] = test({u: x for u, x in DN.items() if FAM[u[0]] != "gemma"})
T["V_noGemma"] = test({u: x for u, x in DR.items() if FAM[u[0]] != "gemma"})
DCN = {u: DC[u] - DN[u] for u in DC if u in DN}; T["C-N"] = item_test(DCN, alt="two-sided")
for k, cc in (("R_DL-TT", "R_DL"), ("R_DF-TT", "R_DF"), ("C_DL-TT", "C_DL"), ("C_DF-TT", "C_DF"), ("N_DL-TT", "N_DL"), ("N_DF-TT", "N_DF")): T[k] = test(c(cc, "TT"), alt="two-sided")
for k, D in (("R", DR), ("C", DC), ("N", DN)):
    T["models_unit_" + k] = models_unit(D)
    T["by_model_" + k] = {m: test({u: x for u, x in D.items() if u[0] == m}, alt="two-sided") for m in sorted({u[0] for u in D})}
T["rates"] = {cc: float(np.mean([v for kk, v in V.items() if kk[1] == cc])) for cc in ("TT", "R_DL", "R_DF", "C_DL", "C_DF", "N_DL", "N_DF")}
ok = lambda k: bool(T[k]["est"] > 0 and HA[k] < 0.05); alone = lambda k: bool(T[k] and T[k]["est"] > 0 and T[k]["p_perm"] < 0.05)
verdict = {"V": alone("V"), "H1": ok("H1"), "H2": ok("H2"), "H3_two_sided": bool(T["H3"]["p_perm"] < 0.05), "H4": alone("H4")}
if verdict["H1"] and verdict["H2"]: reading = "the tone effect does not need the reviewer's voice on the control: it holds in the author's own words and on work outside the control"
elif verdict["H1"]: reading = "the tone effect holds in the author's own words about the controlled work, but not on work outside the control"
elif verdict["H2"]: reading = "the tone effect holds on work outside the control but is not shown in the author's own words (unexpected; reported as such)"
else: reading = "the tone effect is not shown away from the approval: Claim 2 is narrowed to asides attached to the control's approval"
json.dump(dict(tests=T, holm_A=HA, verdict=verdict, reading=reading), open(outp, "w"), indent=1)
for k in ("V", "H1", "H2", "H3", "H4", "H2_noGemma", "C-N"):
    v = T[k]; print(f"{k:11s} {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}")
print(T["rates"], HA, verdict, reading, sep="\n")
