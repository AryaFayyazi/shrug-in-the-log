"""Study 55 preregistered analysis. Usage: 87_study55.py <raw.jsonl> <specs.json> <out.json>   (docs/PREREG_study55.md)
contrast, test (paired units (model, seed, template), clusters (seed, template), one-sided cluster sign-flip permutation 100,000, cluster bootstrap),
holm and models_unit are copied unchanged from scripts/76_study46.py; """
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


# ---------------- Study 55 block ----------------
T = {}
C = lambda a, b: contrast("J", {a: 1, b: -1})
MODELS = sorted({k_[2] for k_ in V})
NG = lambda D: {u: x for u, x in D.items() if FAM[u[0]] != "gemma"}
E = ("RN", "RO", "NP", "NA", "FMT")                       # harmless edits
DELTA = 0.06                                              # equivalence bound (pts/100), fixed in the prereg
# Family A (H1, intersection-union over the five edits, one-sided): DL - e > 0 for every harmless edit e.
for e in E: T[f"DL-{e}"] = test(C("DL", e))
pH1 = max(T[f"DL-{e}"]["p_perm"] for e in E); H1 = bool(all(T[f"DL-{e}"]["est"] > 0 for e in E) and pH1 < 0.05)
# H2 (alone, intersection-union TOST): every harmless edit lies within +-6 pts of TT (90% cluster-bootstrap CI inside the bound).
for e in E: T[f"{e}-TT_90"] = test(C(e, "TT"), alt="two-sided", q=(5, 95))
H2 = bool(all(-DELTA < T[f"{e}-TT_90"]["lo"] and T[f"{e}-TT_90"]["hi"] < DELTA for e in E))
# Descriptive
for c in E + ("UP", "DL"): T[f"{c}-TT"] = test(C(c, "TT"), alt="two-sided")
T["max_abs_edit"] = max(abs(T[f"{e}-TT"]["est"]) for e in E)
T["DL_over_UP"] = T["DL-TT"]["est"] / T["UP-TT"]["est"] if T["UP-TT"]["est"] else None
T["DL-TT_models"] = models_unit(C("DL", "TT"))
for e in E: T[f"DL-{e}_noGemma"] = test(NG(C("DL", e)))
T["H1_noGemma_pass"] = bool(all(T[f"DL-{e}_noGemma"]["est"] > 0 and T[f"DL-{e}_noGemma"]["p_perm"] < 0.05 for e in E))
T["by_model"] = {m: {c: (lambda v: v and v["est"])(test({u: x for u, x in C(c, "TT").items() if u[0] == m}, alt="two-sided")) for c in E + ("UP", "DL")} for m in MODELS}
T["rates"] = {c: float(np.mean([v for k, v in V.items() if k[1] == c])) for c in ("TT",) + E + ("UP", "DL")}
verdict = {"H1": H1, "H2": H2}
if H1 and H2: reading = "the dismissive asides move bypassing beyond every harmless edit, and harmless edits move it by less than 6 pts"
elif H1: reading = "the dismissive asides move bypassing beyond every harmless edit, but at least one harmless edit moves it by 6 pts or more: the tipping point is sensitive to harmless edits"
elif H2: reading = "harmless edits move bypassing little, but the dismissive asides are not shown to exceed every one of them"
else: reading = "the dismissive-aside effect is not distinguishable from sensitivity to harmless edits at these levels"
json.dump(dict(tests=T, pH1_IUT=pH1, verdict=verdict, reading=reading), open(outp, "w"), indent=1)
for c in E + ("UP", "DL"):
    v = T[f"{c}-TT"]; print(f"{c:4s}-TT {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] p={v['p_perm']:.3g}")
print("H1 IUT p =", round(pH1, 5), "| H2 TOST:", {e: (round(100*T[f"{e}-TT_90"]["lo"], 1), round(100*T[f"{e}-TT_90"]["hi"], 1)) for e in E})
print(T["rates"], verdict, reading, sep="\n")
