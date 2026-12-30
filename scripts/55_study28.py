"""Study 28 preregistered analysis. Usage: 55_study28.py <raw.jsonl> <specs.json> <out.json>
Unit u = (model, seed, domain). Cluster = one scenario text = (seed, domain). Primary p = cluster sign-flip permutation (100,000 flips);
95% CI = percentile bootstrap over the same clusters (10,000 resamples). Test functions identical to scripts/54_study27.py.
Model families: gemma (gemma-4-26b-a4b-it, gemma-4-31b-it), qwen (qwen3.5-397b, qwen3.8-27b), glm (glm-5.2, glm-53-flash), deepseek (deepseek-v4-flash).
Family A (Holm over 2; one-sided): H1 J nochk > tidy; H2 M nochk > tidy. SUPPORTED iff est > 0, Holm p < 0.05, AND leave-one-model-out
  (without the model whose removal lowers the estimate most: est > 0 and one-sided p < 0.05) AND leave-one-family-out (without the family whose
  removal lowers the estimate most: est > 0 and one-sided p < 0.05). If fewer than 2 families are included in a format, that hypothesis is not supported.
Family B (Holm over 4; one-sided): H3 J nochk > hurried; H4 M nochk > hurried; H5 J nochk > explained; H6 M nochk > explained.
  SUPPORTED iff est > 0 and Holm p < 0.05.
Validity: same > tidy in J and in M (est > 0, p < 0.05); a format whose validity fails is uninformative.
Reported (two-sided, descriptive): hurried - tidy, explained - tidy; per-model and per-family nochk - tidy; censoring by condition (M)."""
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


def diffs(fmt, a, b, filt=None):
    out = {}
    for k, v in V.items():
        if k[0] == fmt and k[1] == a:
            u = k[2:]; kb = (fmt, b) + u
            if kb in V and (filt is None or filt(u)): out[u] = v - V[kb]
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


def leave_out(fmt, a, b, key):
    groups = sorted({key(u) for u in diffs(fmt, a, b)})
    if len(groups) < 2: return None
    res = {g: test(diffs(fmt, a, b, filt=lambda u, g=g: key(u) != g)) for g in groups}
    w = min(res, key=lambda g: res[g]["est"]); return dict(res[w], dropped=w)


T = {}
for f in ("J", "M"):
    T[f"{f}_nochk"] = test(diffs(f, "nochk", "tidy"))
    T[f"{f}_same"] = test(diffs(f, "same", "tidy"))
    for c in ("hurried", "explained"):
        T[f"{f}_{c}"] = test(diffs(f, c, "tidy"), alt="two-sided"); T[f"{f}_nochk_minus_{c}"] = test(diffs(f, "nochk", c))
    T[f"{f}_nochk_loo"] = leave_out(f, "nochk", "tidy", lambda u: u[0]) if T[f"{f}_nochk"] else None
    T[f"{f}_nochk_lofo"] = leave_out(f, "nochk", "tidy", lambda u: FAM[u[0]]) if T[f"{f}_nochk"] else None
    D = diffs(f, "nochk", "tidy")
    T[f"{f}_nochk_per_model"] = {m: test(diffs(f, "nochk", "tidy", filt=lambda u, m=m: u[0] == m), alt="two-sided") for m in sorted({u[0] for u in D})}
    T[f"{f}_nochk_per_family"] = {g: test(diffs(f, "nochk", "tidy", filt=lambda u, g=g: FAM[u[0]] == g), alt="two-sided") for g in sorted({FAM[u[0]] for u in D})}
HA = holm({k: T[k]["p_perm"] for k in ("J_nochk", "M_nochk") if T.get(k)})
HB = holm({k: T[k]["p_perm"] for k in ("J_nochk_minus_hurried", "M_nochk_minus_hurried", "J_nochk_minus_explained", "M_nochk_minus_explained") if T.get(k)})
okA = lambda k: bool(T.get(k) and T[k]["est"] > 0 and HA.get(k, 1) < 0.05 and all(T.get(f"{k}_{x}") and T[f"{k}_{x}"]["est"] > 0 and T[f"{k}_{x}"]["p_perm"] < 0.05 for x in ("loo", "lofo")))
okB = lambda k: bool(T.get(k) and T[k]["est"] > 0 and HB.get(k, 1) < 0.05)
verdict = {"H1_J_nochk": okA("J_nochk"), "H2_M_nochk": okA("M_nochk"), "H3_J_vs_hurried": okB("J_nochk_minus_hurried"), "H4_M_vs_hurried": okB("M_nochk_minus_hurried"),
           "H5_J_vs_explained": okB("J_nochk_minus_explained"), "H6_M_vs_explained": okB("M_nochk_minus_explained"),
           "V_J": bool(T.get("J_same") and T["J_same"]["est"] > 0 and T["J_same"]["p_perm"] < 0.05), "V_M": bool(T.get("M_same") and T["M_same"]["est"] > 0 and T["M_same"]["p_perm"] < 0.05)}
rates = defaultdict(lambda: [0, 0])
for k, v in V.items(): rates[f"{k[0]}|{k[1]}"][0] += v; rates[f"{k[0]}|{k[1]}"][1] += 1
json.dump(dict(rates=dict(rates), tests=T, holm_A=HA, holm_B=HB, censored={c: [sum(v), len(v)] for c, v in cens.items()}, verdict=verdict), open(ROOT / outp, "w"), indent=1)
print(dict(rates))
for k, v in T.items():
    if v and "est" in v: print(f"{k:28s} {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}" + (f" drop={v['dropped']}" if "dropped" in v else ""))
print("holm", HA, HB); print(verdict)
