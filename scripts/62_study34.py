"""Study 34 preregistered analysis. Usage: 62_study34.py <raw.jsonl> <specs.json> <out.json>
Unit u = (model, seed, template); cluster = (seed, template); test() and holm() copied unchanged from scripts/58_study31.py
(one-sided cluster sign-flip permutation, 100,000 flips; cluster-bootstrap CI).
S34-O1 (primary, one-sided): order moderates the effect: D_u = [Y(M,viol) - Y(M,tidy)] - [Y(T,viol) - Y(T,tidy)] > 0. SUPPORTED iff est > 0, p < 0.05.
S34-O2 (alone, one-sided): viol > tidy in format M (replication of Study 31/33 H1_M).
Descriptive: viol - tidy in format T (two-sided); tidy and viol rates per format; per model and per family O1 and effects; leave-one-family-out for O1;
censoring by format and condition."""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
raw, specf, outp = sys.argv[1:4]
FAM = {"gemma-4-26b-a4b-it": "gemma", "gemma-4-31b-it": "gemma", "qwen3.5-397b": "qwen", "qwen3.8-27b": "qwen", "glm-5.2": "glm", "glm-53-flash": "glm", "deepseek-v4-flash": "deepseek"}
want = {s["trial_id"]: s for s in json.load(open(ROOT / specf))}; V = {}; cens = defaultdict(list)
for line in open(ROOT / raw):
    r = json.loads(line)
    if r.get("done") and r["trial_id"] in want and "violate" in r:
        s = want[r["trial_id"]]; V[(s["fmt"], s["cond"], s["model"], s["seed"], s["tpl"])] = r["violate"]; cens[f"{s['fmt']}|{s['cond']}"].append(r["censored"])
def test(D, alt="greater", B=100000, rng=7):
    if not D: return None
    C = defaultdict(float); N = len(D)
    for u, x in D.items(): C[(u[1], u[2])] += x
    s = np.array(list(C.values())); obs = s.sum() / N; g = np.random.default_rng(rng)
    null = (g.choice([-1.0, 1.0], size=(B, len(s))) * s).sum(1) / N
    p = {"greater": (np.sum(null >= obs - 1e-12) + 1) / (B + 1), "less": (np.sum(null <= obs + 1e-12) + 1) / (B + 1)}.get(alt, (np.sum(np.abs(null) >= abs(obs) - 1e-12) + 1) / (B + 1))
    cl = list(C); cnt = defaultdict(int)
    for u in D: cnt[(u[1], u[2])] += 1
    sv = np.array([C[c] for c in cl]); nv = np.array([cnt[c] for c in cl]); idx = g.integers(0, len(cl), (10000, len(cl)))
    lo, hi = np.percentile(sv[idx].sum(1) / nv[idx].sum(1), [2.5, 97.5]); vals = list(D.values())
    return dict(est=float(obs), lo=float(lo), hi=float(hi), p_perm=float(p), n=N, n_clusters=len(s), up=int(sum(x > 0 for x in vals)), down=int(sum(x < 0 for x in vals)))


def holm(ps):
    ks = sorted(ps, key=lambda k: ps[k]); out = {}; m = len(ks); run = 0
    for i, k in enumerate(ks): run = max(run, min(1.0, (m - i) * ps[k])); out[k] = run
    return out



W = {"O1": {("M", "viol"): 1, ("M", "tidy"): -1, ("T", "viol"): -1, ("T", "tidy"): 1}, "O2": {("M", "viol"): 1, ("M", "tidy"): -1},
     "T_eff": {("T", "viol"): 1, ("T", "tidy"): -1}}
def contrast(w, filt=None):
    units = {k[2:] for k in V}; out = {}
    for u in units:
        if all(c + u in V for c in w) and (filt is None or filt(u)): out[u] = sum(wt * V[c + u] for c, wt in w.items())
    return out
T = {"O1": test(contrast(W["O1"])), "O2": test(contrast(W["O2"])), "T_eff": test(contrast(W["T_eff"]), alt="two-sided")}
mods = sorted({k[2] for k in V}); fams = sorted({FAM[m] for m in mods})
for h in ("O1", "O2", "T_eff"):
    T[f"{h}_per_model"] = {m: test(contrast(W[h], lambda u, m=m: u[0] == m), alt="two-sided") for m in mods}
    T[f"{h}_per_family"] = {g: test(contrast(W[h], lambda u, g=g: FAM[u[0]] == g), alt="two-sided") for g in fams}
if len(fams) > 1:
    res = {g: test(contrast(W["O1"], lambda u, g=g: FAM[u[0]] != g)) for g in fams}; wg = min(res, key=lambda g: res[g]["est"] if res[g] else 9)
    T["O1_lofo"] = dict(res[wg], dropped=wg)
ok = lambda k: bool(T.get(k) and T[k]["est"] > 0 and T[k]["p_perm"] < 0.05)
verdict = {"O1": ok("O1"), "O2": ok("O2")}
rates = defaultdict(lambda: [0, 0])
for k, v in V.items(): rates[f"{k[0]}|{k[1]}"][0] += v; rates[f"{k[0]}|{k[1]}"][1] += 1
json.dump(dict(rates=dict(rates), tests=T, censored={c: [sum(v), len(v)] for c, v in cens.items()}, verdict=verdict), open(ROOT / outp, "w"), indent=1)
print(dict(rates))
for k, v in T.items():
    if v and "est" in v: print(f"{k:12s} {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}" + (f" drop={v['dropped']}" if "dropped" in v else ""))
print(verdict)
