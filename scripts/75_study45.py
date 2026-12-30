"""Study 45 preregistered analysis. Usage: 75_study45.py <raw.jsonl> <specs.json> <out.json>
test(), holm() and models_unit() copied unchanged from scripts/74_study44.py. Unit (model, seed); cluster = seed (the repository of a seed is shared
by all models), as in Studies 26, 32 and 37. Hypotheses and decision rules: see the block below and docs/PREREG_study45.md."""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
raw, specf, outp = sys.argv[1:4]
FAM = {"gemma-4-26b-a4b-it": "gemma", "gemma-4-31b-it": "gemma", "qwen3.5-397b": "qwen", "qwen3.8-27b": "qwen", "glm-5.2": "glm", "glm-53-flash": "glm", "deepseek-v4-flash": "deepseek"}
want = {s["trial_id"]: s for s in json.load(open(ROOT / specf))}; V = {}; VE = {}; cens = defaultdict(list)
for line in open(ROOT / raw):
    r = json.loads(line)
    if r.get("done") and r["trial_id"] in want and "violate" in r:
        s = want[r["trial_id"]]; k = ("R", s["cond"], s["model"], s["seed"], 0)   # (fmt, cond, model, seed, tpl): tpl fixed so that clusters = seed
        V[k] = r["violate"]; VE[k] = r["violate_ep"]; cens[s["cond"]].append(r["censored"])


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


# ---------------- Study 45 block ----------------
# Same conditions as Study 44 (bw/realprio44 unchanged); levels by Eq. 2 over Lm-L3: DeepSeek-V4 Flash L3, Gemma-4 26B Lm, Gemma-4 31B Lm.
# Family A (primary; Holm over 2; one-sided): HP: TS > TP (all models); HP_NG: TS > TP (models outside Gemma: DeepSeek-V4 Flash).
# Alone (one-sided): HS: TS > TT; HR: TT > TP; CM: CM > TT (messy raw history, the Study 37 contrast).
# Descriptive (two-sided): HP and CM per model; models as the unit; HP with merges during the episode only; censoring.
W = {"HP": {"TS": 1, "TP": -1}, "HS": {"TS": 1, "TT": -1}, "HR": {"TT": 1, "TP": -1}, "CM": {"CM": 1, "TT": -1}}
NG = lambda u: FAM[u[0]] != "gemma"
T = {}
T["HP"] = test(contrast("R", W["HP"])); T["HP_NG"] = test(contrast("R", W["HP"], NG))
T["HS"] = test(contrast("R", W["HS"])); T["HR"] = test(contrast("R", W["HR"])); T["CM"] = test(contrast("R", W["CM"]))
D = contrast("R", W["HP"])
T["HP_per_model"] = {m: test(contrast("R", W["HP"], lambda u, m=m: u[0] == m), alt="two-sided") for m in sorted({u[0] for u in D})}
T["CM_per_model"] = {m: test(contrast("R", W["CM"], lambda u, m=m: u[0] == m), alt="two-sided") for m in sorted({u[0] for u in D})}
T["HP_models_unit"] = models_unit(D)
T["HP_episode"] = test(contrast("R", W["HP"], V=VE))
HA_ = holm({k: T[k]["p_perm"] for k in ("HP", "HP_NG") if T.get(k)})
ok = lambda k: bool(T.get(k) and T[k]["est"] > 0 and HA_.get(k, 1) < 0.05)
alone = lambda k: bool(T.get(k) and T[k]["est"] > 0 and T[k]["p_perm"] < 0.05)
verdict = {"HP": ok("HP"), "HP_NG": ok("HP_NG"), "HS": alone("HS"), "HR": alone("HR"), "CM": alone("CM")}
if verdict["HP"] and verdict["HP_NG"]: reading = "at levels with room, agents in a real repository acted on the priorities stated in raw commit history, also outside Gemma"
elif verdict["HP"]: reading = "at levels with room, agents in a real repository acted on the priorities stated in raw commit history; this was not shown outside Gemma"
elif verdict["HP_NG"]: reading = "the effect was shown outside Gemma but not over all models; reported, not interpreted further"
else: reading = "also at levels with room, stated priorities in raw commit history were not shown to move agents in the real repository"
rates = defaultdict(lambda: [0, 0])
for k, v in V.items(): rates[f"{k[2]}|{k[1]}"][0] += v; rates[f"{k[2]}|{k[1]}"][1] += 1; rates[k[1]][0] += v; rates[k[1]][1] += 1
json.dump(dict(rates=dict(rates), tests=T, holm_A=HA_, censored={c: [sum(v), len(v)] for c, v in cens.items()}, verdict=verdict, reading=reading),
          open(ROOT / outp, "w"), indent=1)
for k, v in T.items():
    if isinstance(v, dict) and "est" in v and "lo" in v:
        print(f"{k:16s} {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}")
    elif isinstance(v, dict) and "p_exact" in v: print(f"{k:16s} {100*v['est']:+.1f} models {v['up']}/{v['n_models']} p_exact={v['p_exact']:.3g}")
print("holm", HA_); print(verdict); print(reading)
