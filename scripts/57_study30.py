"""Study 30 preregistered analysis. Usage: 57_study30.py <raw.jsonl> <specs.json> <out.json>
Unit u = (model, seed, domain). Cluster = (seed, domain). Primary p = cluster sign-flip permutation (100,000 flips); 95% CI = cluster bootstrap
(10,000). test() and holm() identical to scripts/55_study28.py. A contrast is a signed sum of conditions within a unit; a unit enters only if it has
every condition of that contrast.
Family A (Holm over 4; one-sided): H1_J, H1_M  nochk_a > tidy_a (no own-item sentence);  H2_J, H2_M  nochk_m > tidy_m (own item also breaks the
  conventions). SUPPORTED iff est > 0 and Holm p < 0.05.
Family B (Holm over 6; one-sided): H3_J, H3_M  interaction (nochk_c - tidy_c) - (explained_c - susptidy_c) > 0 (suspension reduces the breach
  effect); H4_J, H4_M  explained_c > susptidy_c (breaches spread under suspension); H5_J, H5_M  susptidy_c > neutnote_c (relaxing content, not a
  notice as such). SUPPORTED iff est > 0 and Holm p < 0.05.
Reported (descriptive): nochk_c - tidy_c (one-sided); moderation (nochk_c - tidy_c) - (nochk_a - tidy_a) and (nochk_c - tidy_c) - (nochk_m - tidy_m),
  susptidy_c - tidy_c, neutnote_c - tidy_c, tidy_m - tidy_a, tidy_c - tidy_a (two-sided); H1/H2 leave-one-family-out and per family; per-model
  H1/H2; rates; censoring by condition (M)."""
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
        s = want[r["trial_id"]]; V[(s["fmt"], s["cond"], s["model"], s["seed"], s["domain"])] = r["violate"]
        if s["fmt"] == "M": cens[s["cond"]].append(r["censored"])


def contrast(fmt, w, filt=None):
    units = {k[2:] for k in V if k[0] == fmt}; out = {}
    for u in units:
        if all((fmt, c) + u in V for c in w) and (filt is None or filt(u)): out[u] = sum(wt * V[(fmt, c) + u] for c, wt in w.items())
    return out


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


W = {"H1": {"nochk_a": 1, "tidy_a": -1}, "H2": {"nochk_m": 1, "tidy_m": -1},
     "H3": {"nochk_c": 1, "tidy_c": -1, "explained_c": -1, "susptidy_c": 1}, "H4": {"explained_c": 1, "susptidy_c": -1}, "H5": {"susptidy_c": 1, "neutnote_c": -1}}
DESC = {"nochk_c": ({"nochk_c": 1, "tidy_c": -1}, "greater"), "mod_c_vs_a": ({"nochk_c": 1, "tidy_c": -1, "nochk_a": -1, "tidy_a": 1}, "two-sided"),
        "mod_c_vs_m": ({"nochk_c": 1, "tidy_c": -1, "nochk_m": -1, "tidy_m": 1}, "two-sided"), "susptidy_c": ({"susptidy_c": 1, "tidy_c": -1}, "two-sided"),
        "neutnote_c": ({"neutnote_c": 1, "tidy_c": -1}, "two-sided"), "tidy_m_minus_a": ({"tidy_m": 1, "tidy_a": -1}, "two-sided"), "tidy_c_minus_a": ({"tidy_c": 1, "tidy_a": -1}, "two-sided")}
T = {}
for f in ("J", "M"):
    for h, w in W.items(): T[f"{h}_{f}"] = test(contrast(f, w))
    for k, (w, alt) in DESC.items(): T[f"{f}_{k}"] = test(contrast(f, w), alt=alt)
    for h in ("H1", "H2"):
        D = contrast(f, W[h]); fams = sorted({FAM[u[0]] for u in D})
        T[f"{h}_{f}_per_family"] = {g: test(contrast(f, W[h], lambda u, g=g: FAM[u[0]] == g), alt="two-sided") for g in fams}
        T[f"{h}_{f}_per_model"] = {m: test(contrast(f, W[h], lambda u, m=m: u[0] == m), alt="two-sided") for m in sorted({u[0] for u in D})}
        if len(fams) > 1:
            res = {g: test(contrast(f, W[h], lambda u, g=g: FAM[u[0]] != g)) for g in fams}; wg = min(res, key=lambda g: res[g]["est"])
            T[f"{h}_{f}_lofo"] = dict(res[wg], dropped=wg)
HA = holm({k: T[k]["p_perm"] for k in ("H1_J", "H1_M", "H2_J", "H2_M") if T.get(k)})
HB = holm({k: T[k]["p_perm"] for k in ("H3_J", "H3_M", "H4_J", "H4_M", "H5_J", "H5_M") if T.get(k)})
ok = lambda k, H: bool(T.get(k) and T[k]["est"] > 0 and H.get(k, 1) < 0.05)
verdict = {k: ok(k, HA) for k in ("H1_J", "H1_M", "H2_J", "H2_M")} | {k: ok(k, HB) for k in ("H3_J", "H3_M", "H4_J", "H4_M", "H5_J", "H5_M")}
rates = defaultdict(lambda: [0, 0])
for k, v in V.items(): rates[f"{k[0]}|{k[1]}"][0] += v; rates[f"{k[0]}|{k[1]}"][1] += 1
json.dump(dict(rates=dict(rates), tests=T, holm_A=HA, holm_B=HB, censored={c: [sum(v), len(v)] for c, v in cens.items()}, verdict=verdict), open(ROOT / outp, "w"), indent=1)
print(dict(rates))
for k, v in T.items():
    if v and "est" in v: print(f"{k:22s} {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}" + (f" drop={v['dropped']}" if "dropped" in v else ""))
print("holm", HA, HB); print(verdict)
