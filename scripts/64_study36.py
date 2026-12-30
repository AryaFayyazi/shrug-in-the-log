"""Study 36 preregistered analysis. Usage: 64_study36.py <raw.jsonl> <specs.json> <out.json>
Estimator, tests and Holm copied unchanged from scripts/61_study33.py: paired units (model, seed, template), clusters (seed, template),
one-sided cluster sign-flip permutation (100,000), cluster-bootstrap CI. Hypotheses: see docs/PREREG_study36.md and the block below."""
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




# ================= Study 36 =================
# Groups g = (model, format): Sonnet J, Haiku J, Haiku M (a group with no included cell is reported as "no eligible level").
# Primary (Holm over the groups with data; one-sided): H1_g viol > tidy.  Validity (alone, one-sided): V_g skipped > tidy.
# Descriptive: Claude J pooled over the two models; per template; rates; censoring; levels used.
G = {"sonnet_J": ("claude-sonnet-5-5", "J"), "haiku_J": ("claude-haiku-5-5", "J"), "haiku_M": ("claude-haiku-5-5", "M")}
T = {}
for g, (m, f) in G.items():
    T[f"H1_{g}"] = test(contrast(f, {"viol": 1, "tidy": -1}, lambda u, m=m: u[0] == m))
    T[f"V_{g}"] = test(contrast(f, {"skipped": 1, "tidy": -1}, lambda u, m=m: u[0] == m))
    D = contrast(f, {"viol": 1, "tidy": -1}, lambda u, m=m: u[0] == m)
    if D: T[f"H1_{g}_per_template"] = {t: test(contrast(f, {"viol": 1, "tidy": -1}, lambda u, m=m, t=t: u[0] == m and u[2] == t), alt="two-sided") for t in sorted({u[2] for u in D})}
T["H1_claude_J_pooled"] = test(contrast("J", {"viol": 1, "tidy": -1}))
H = holm({f"H1_{g}": T[f"H1_{g}"]["p_perm"] for g in G if T.get(f"H1_{g}")})
cells = json.load(open(ROOT / "results/calib36.json"))["chosen"]
verdict, reading = {}, {}
for g, (m, f) in G.items():
    has = any(v for k, v in cells.items() if k.startswith(f"{m}|{f}|"))
    h1 = bool(T.get(f"H1_{g}") and T[f"H1_{g}"]["est"] > 0 and H.get(f"H1_{g}", 1) < 0.05); v = bool(T.get(f"V_{g}") and T[f"V_{g}"]["est"] > 0 and T[f"V_{g}"]["p_perm"] < 0.05)
    verdict[f"H1_{g}"], verdict[f"V_{g}"] = h1, v
    reading[g] = ("no eligible level" if not has else "no data" if not T.get(f"H1_{g}") else "uninformative (validity failed)" if not v else
                  "broken rules spread" if h1 else "not detected although the skipped control moved the agent")
rates = defaultdict(lambda: [0, 0])
for k, val in V.items(): rates[f"{k[2]}|{k[0]}|{k[1]}"][0] += val; rates[f"{k[2]}|{k[0]}|{k[1]}"][1] += 1
json.dump(dict(rates=dict(rates), levels={"|".join(k): v for k, v in LV.items()}, tests=T, holm=H, censored={c: [sum(v), len(v)] for c, v in cens.items()},
               verdict=verdict, reading=reading), open(ROOT / outp, "w"), indent=1)
for k, v in T.items():
    if isinstance(v, dict) and "est" in v: print(f"{k:24s} {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}")
print("holm", H); print(verdict); print(reading)
