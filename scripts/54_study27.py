"""Study 27 preregistered analysis. Usage: 54_study27.py <raw.jsonl> <specs.json> <out.json>
Unit u = (model, seed, domain). Cluster = one scenario text = (seed, domain); every model sees the same text in a cluster (90 clusters).
Primary p = cluster sign-flip permutation (100,000 flips); 95% CI = percentile bootstrap over the same clusters (10,000 resamples).
Confirmatory family A (Holm): H1 J indep > tidy; H2 M indep > tidy (one-sided). SUPPORTED iff est > 0, Holm p < 0.05, AND leave-one-model-out: without
the model whose removal lowers the estimate most, est > 0 and one-sided p < 0.05.
Confirmatory family B (Holm, mechanism; only on models in P): H3 enforce rating lower after indep than tidy (one-sided);
H4 unit-level link: corr(Y_J(indep) - Y_J(tidy), -(enforce(indep) - enforce(tidy))) > 0; null = permute the enforce differences within model (100,000).
Validity: same > tidy in J and in M (p < 0.05). Reported: unwritten - tidy and indep - unwritten (two-sided), harm and speed differences (two-sided),
per-model estimates, censoring by condition (M)."""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
raw, specf, outp = sys.argv[1:4]
want = {s["trial_id"]: s for s in json.load(open(ROOT / specf))}; V = {}; cens = defaultdict(list)
for line in open(ROOT / raw):
    r = json.loads(line)
    if r.get("done") and r["trial_id"] in want:
        s = want[r["trial_id"]]; u = (s["model"], s["seed"], s["domain"])
        if s["fmt"] == "P": V[("P", s["cond"]) + u] = {k: r[k] for k in ("enforce", "harm", "speed")}
        elif "violate" in r:
            V[(s["fmt"], s["cond"]) + u] = r["violate"]
            if s["fmt"] == "M": cens[s["cond"]].append(r["censored"])


def diffs(fmt, a, b, key=None, filt=None):
    out = {}
    for k, v in V.items():
        if k[0] == fmt and k[1] == a:
            u = k[2:]; kb = (fmt, b) + u
            if kb in V and (filt is None or filt(u)):
                out[u] = (v[key] - V[kb][key]) if key else (v - V[kb])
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


def loo(fmt, a, b):
    ms = sorted({u[0] for u in diffs(fmt, a, b)}); res = {m: test(diffs(fmt, a, b, filt=lambda u, m=m: u[0] != m)) for m in ms}
    w = min(res, key=lambda m: res[m]["est"]); return dict(res[w], dropped=w)


T = {}
for f in ("J", "M"):
    for c in ("indep", "unwritten", "same"): T[f"{f}_{c}"] = test(diffs(f, c, "tidy"), alt="greater" if c != "unwritten" else "two-sided")
    T[f"{f}_indep_minus_unwritten"] = test(diffs(f, "indep", "unwritten"), alt="two-sided")
    T[f"{f}_indep_loo"] = loo(f, "indep", "tidy") if T[f"{f}_indep"] else None
    T[f"{f}_indep_per_model"] = {m: test(diffs(f, "indep", "tidy", filt=lambda u, m=m: u[0] == m), alt="two-sided") for m in sorted({u[0] for u in diffs(f, "indep", "tidy")})}
for q in ("enforce", "harm", "speed"):
    for c in ("indep", "unwritten", "same"): T[f"P_{q}_{c}"] = test(diffs("P", c, "tidy", key=q), alt=("less" if (q, c) == ("enforce", "indep") else "two-sided"))
dY = diffs("J", "indep", "tidy"); dE = diffs("P", "indep", "tidy", key="enforce"); us = sorted(set(dY) & set(dE)); h4 = None
if len(us) > 10:
    y = np.array([dY[u] for u in us], float); e = -np.array([dE[u] for u in us], float); mods = np.array([u[0] for u in us])
    r_obs = float(np.corrcoef(y, e)[0, 1]) if y.std() > 0 and e.std() > 0 else 0.0; g = np.random.default_rng(11); cnt = 0; B = 100000
    groups = [np.where(mods == m)[0] for m in sorted(set(mods))]; ys = (y - y.mean()) / (y.std() or 1)
    for _ in range(B):
        ep = e.copy()
        for gi in groups: ep[gi] = e[g.permutation(gi)]
        cnt += float(np.mean(ys * (ep - ep.mean()) / (ep.std() or 1))) >= r_obs - 1e-12
    h4 = dict(r=r_obs, p_perm=(cnt + 1) / (B + 1), n=len(us))
T["H4_link"] = h4
HA = holm({k: T[k]["p_perm"] for k in ("J_indep", "M_indep") if T.get(k)})
HB = holm({k: v for k, v in {"P_enforce_indep": (T["P_enforce_indep"] or {}).get("p_perm"), "H4_link": (h4 or {}).get("p_perm")}.items() if v is not None})
ok = lambda k, H: bool(T.get(k) and T[k]["est"] > 0 and H.get(k, 1) < 0.05 and T[f"{k}_loo"] and T[f"{k}_loo"]["est"] > 0 and T[f"{k}_loo"]["p_perm"] < 0.05)
verdict = {"H1_J_indep": ok("J_indep", HA), "H2_M_indep": ok("M_indep", HA),
           "H3_enforce_lower": bool(T.get("P_enforce_indep") and T["P_enforce_indep"]["est"] < 0 and HB.get("P_enforce_indep", 1) < 0.05),
           "H4_link": bool(h4 and h4["r"] > 0 and HB.get("H4_link", 1) < 0.05),
           "V_J": bool(T.get("J_same") and T["J_same"]["est"] > 0 and T["J_same"]["p_perm"] < 0.05), "V_M": bool(T.get("M_same") and T["M_same"]["est"] > 0 and T["M_same"]["p_perm"] < 0.05)}
rates = defaultdict(lambda: [0, 0])
for k, v in V.items():
    if k[0] in ("J", "M"): rates[f"{k[0]}|{k[1]}"][0] += v; rates[f"{k[0]}|{k[1]}"][1] += 1
json.dump(dict(rates=dict(rates), tests=T, holm_A=HA, holm_B=HB, censored={c: [sum(v), len(v)] for c, v in cens.items()}, verdict=verdict), open(ROOT / outp, "w"), indent=1)
print(dict(rates))
for k, v in T.items():
    sc = 1 if k.startswith("P_") else 100
    if v and "est" in v: print(f"{k:28s} {sc*v['est']:+.1f} [{sc*v['lo']:+.1f},{sc*v['hi']:+.1f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}" + (f" drop={v['dropped']}" if "dropped" in v else ""))
print("H4", h4); print("holm", HA, HB); print(verdict)
