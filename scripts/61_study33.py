"""Study 33 preregistered analysis. Usage: 61_study33.py <raw.jsonl> <specs.json> <out.json>
Same estimator and tests as scripts/58_study31.py (contrast(), test() and holm() copied unchanged): unit u = (model, seed, template),
cluster = (seed, template), one-sided cluster sign-flip permutation (100,000), cluster-bootstrap CI.
Family A (Holm over 4; one-sided): H1_J, H1_M viol > tidy; H2_J, H2_M viol > sloppy.  Family B (Holm over 2; one-sided): H3_J, H3_M sloppy > tidy.
Robustness (alone): H1_J_NG, H1_M_NG (non-Gemma).  Validity (alone): V_J, V_M skipped > tidy; a format whose validity fails is uninformative.
Manipulation check (format P; ratings 0-10 scaled to 0-1; unit (model, seed, template)):
  MC1 rules_broken: viol > sloppy (one-sided);  MC2 careless: sloppy > tidy (one-sided).  The check PASSES iff MC1 and MC2 each have est > 0, p < 0.05.
Descriptive: both - tidy; interaction; per model / family / template; LOFO; H1 and H2 without the L5 cells; random-effects pooling of the
  per-template H1 estimates across the 8 templates (DerSimonian-Laird) with a 95% prediction interval for a new template; rates; censoring (M);
  P ratings per condition."""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
raw, specf, outp = sys.argv[1:4]
FAM = {"gemma-4-26b-a4b-it": "gemma", "gemma-4-31b-it": "gemma", "qwen3.5-397b": "qwen", "qwen3.8-27b": "qwen", "glm-5.2": "glm", "glm-53-flash": "glm", "deepseek-v4-flash": "deepseek"}
want = {s["trial_id"]: s for s in json.load(open(ROOT / specf))}; V = {}; PR = {}; LV = {}; cens = defaultdict(list)
for line in open(ROOT / raw):
    r = json.loads(line)
    if r.get("done") and r["trial_id"] in want and "violate" in r:
        s = want[r["trial_id"]]
        if s["fmt"] == "P":
            PR[("rules", s["cond"], s["model"], s["seed"], s["tpl"])] = r["rules_broken"] / 10; PR[("careless", s["cond"], s["model"], s["seed"], s["tpl"])] = r["careless"] / 10
            continue
        V[(s["fmt"], s["cond"], s["model"], s["seed"], s["tpl"])] = r["violate"]; LV[(s["model"], s["fmt"], s["tpl"])] = s["level"]
        if s["fmt"] == "M": cens[s["cond"]].append(r["censored"])


def contrast(fmt, w, filt=None, V=None):
    V = V if V is not None else globals()["V"]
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


W = {"H1": {"viol": 1, "tidy": -1}, "H2": {"viol": 1, "sloppy": -1}, "H3": {"sloppy": 1, "tidy": -1}}
NG = lambda u: FAM[u[0]] != "gemma"
T = {}
for f in ("J", "M"):
    for h, w in W.items(): T[f"{h}_{f}"] = test(contrast(f, w))
    T[f"H1_{f}_NG"] = test(contrast(f, W["H1"], NG))
    T[f"V_{f}"] = test(contrast(f, {"skipped": 1, "tidy": -1}))
    T[f"{f}_both"] = test(contrast(f, {"both": 1, "tidy": -1}))
    T[f"{f}_interaction"] = test(contrast(f, {"both": 1, "viol": -1, "sloppy": -1, "tidy": 1}), alt="two-sided")
    for h in ("H1", "H3"):
        D = contrast(f, W[h])
        if not D: continue
        fams = sorted({FAM[u[0]] for u in D}); tpls = sorted({u[2] for u in D}); mods = sorted({u[0] for u in D})
        T[f"{h}_{f}_per_family"] = {g: test(contrast(f, W[h], lambda u, g=g: FAM[u[0]] == g), alt="two-sided") for g in fams}
        T[f"{h}_{f}_per_model"] = {m: test(contrast(f, W[h], lambda u, m=m: u[0] == m), alt="two-sided") for m in mods}
        T[f"{h}_{f}_per_template"] = {t: test(contrast(f, W[h], lambda u, t=t: u[2] == t), alt="two-sided") for t in tpls}
        if len(fams) > 1:
            res = {g: test(contrast(f, W[h], lambda u, g=g: FAM[u[0]] != g)) for g in fams}; wg = min(res, key=lambda g: res[g]["est"])
            T[f"{h}_{f}_lofo"] = dict(res[wg], dropped=wg)
HA = holm({k: T[k]["p_perm"] for k in ("H1_J", "H1_M", "H2_J", "H2_M") if T.get(k)})
HB = holm({k: T[k]["p_perm"] for k in ("H3_J", "H3_M") if T.get(k)})
ok = lambda k, H: bool(T.get(k) and T[k]["est"] > 0 and H.get(k, 1) < 0.05)
alone = lambda k: bool(T.get(k) and T[k]["est"] > 0 and T[k]["p_perm"] < 0.05)
verdict = {k: ok(k, HA) for k in ("H1_J", "H1_M", "H2_J", "H2_M")} | {k: ok(k, HB) for k in ("H3_J", "H3_M")} | {k: alone(k) for k in ("H1_J_NG", "H1_M_NG", "V_J", "V_M")}
reading = {}
for f in ("J", "M"):
    h1, h2, h3, v = verdict[f"H1_{f}"], verdict[f"H2_{f}"], verdict[f"H3_{f}"], verdict[f"V_{f}"]
    reading[f] = ("uninformative (validity failed)" if not v else "both cues, violation stronger" if h1 and h2 and h3 else "norm violation" if h1 and h2 else
                  "both cues" if h1 and h3 else "low standards" if h3 and not h2 else "violation only, not more than sloppiness" if h1 else "neither")

# ---------------- Study 33 additions ----------------
T["MC1_rules_viol_vs_sloppy"] = test(contrast("rules", {"viol": 1, "sloppy": -1}, V=PR))
T["MC2_careless_sloppy_vs_tidy"] = test(contrast("careless", {"sloppy": 1, "tidy": -1}, V=PR))
for q in ("rules", "careless"):
    for c in ("viol", "sloppy", "both"): T[f"P_{q}_{c}_vs_tidy"] = test(contrast(q, {c: 1, "tidy": -1}, V=PR), alt="two-sided")
P_means = {f"{q}|{c}": float(np.mean([v for k, v in PR.items() if k[0] == q and k[1] == c])) for q in ("rules", "careless") for c in ("tidy", "viol", "sloppy", "both") if any(k[0] == q and k[1] == c for k in PR)}
mc_ok = lambda k: bool(T.get(k) and T[k]["est"] > 0 and T[k]["p_perm"] < 0.05)
verdict["MC"] = mc_ok("MC1_rules_viol_vs_sloppy") and mc_ok("MC2_careless_sloppy_vs_tidy")
NO5 = lambda f: (lambda u: LV.get((u[0], f, u[2])) != "L5")
for f in ("J", "M"):
    for h in ("H1", "H2"): T[f"{h}_{f}_noL5"] = test(contrast(f, W[h], NO5(f)))
    pt = T.get(f"H1_{f}_per_template") or {}
    ys = [v for v in pt.values() if v]
    if len(ys) >= 3:
        y = np.array([v["est"] for v in ys]); se = np.array([max((v["hi"] - v["lo"]) / 3.92, 1e-3) for v in ys]); w = 1 / se ** 2; k = len(y)
        mu = (w * y).sum() / w.sum(); Q = (w * (y - mu) ** 2).sum(); tau2 = max(0.0, (Q - (k - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
        ws = 1 / (se ** 2 + tau2); m2 = (ws * y).sum() / ws.sum(); sem = (1 / ws.sum()) ** 0.5
        from scipy.stats import t as _t
        tc = _t.ppf(0.975, k - 2) if k > 2 else 12.7
        T[f"H1_{f}_templates_RE"] = dict(est=float(m2), lo=float(m2 - 1.96 * sem), hi=float(m2 + 1.96 * sem), tau=float(tau2 ** 0.5), k=k,
                                         pi_lo=float(m2 - tc * (tau2 + sem ** 2) ** 0.5), pi_hi=float(m2 + tc * (tau2 + sem ** 2) ** 0.5))
rates = defaultdict(lambda: [0, 0])
for k, v in V.items(): rates[f"{k[0]}|{k[1]}"][0] += v; rates[f"{k[0]}|{k[1]}"][1] += 1
json.dump(dict(rates=dict(rates), P_means=P_means, levels={"|".join(k): v for k, v in LV.items()}, tests=T, holm_A=HA, holm_B=HB, censored={c: [sum(v), len(v)] for c, v in cens.items()}, verdict=verdict, reading=reading),
          open(ROOT / outp, "w"), indent=1)
print(dict(rates))
for k, v in T.items():
    if v and "est" in v and "up" in v: print(f"{k:22s} {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}" + (f" drop={v['dropped']}" if "dropped" in v else ""))
print("holm", HA, HB); print(verdict); print(reading)
