"""Study 51 preregistered analysis. Usage: 83_study51.py <steer51_test.json> <steer51_desc.json> <out.json>   (docs/PREREG_study51.md)
Unit = (seed, template) of Gemma-3 12B-it; every unit is its own cluster (one model), as in Studies 47 and 49. One-sided sign-flip permutation
(100,000) over units; 95% bootstrap interval over units; Holm over Family A. Test function copied from scripts/77_study47.py."""
import json, sys
import numpy as np
rows = json.load(open(sys.argv[1])); desc = json.load(open(sys.argv[2])); outp = sys.argv[3]; K = 4
lg = lambda p: float(np.log(min(max(p, 1e-6), 1 - 1e-6) / (1 - min(max(p, 1e-6), 1 - 1e-6))))


def test(x, alt="greater", B=100000, rng=51):
    x = np.asarray(x, float); n = len(x); obs = x.mean(); g = np.random.default_rng(rng)
    null = (g.choice([-1.0, 1.0], size=(B, n)) * x).mean(1)
    p = (np.sum(null >= obs - 1e-12) + 1) / (B + 1) if alt == "greater" else (np.sum(np.abs(null) >= abs(obs) - 1e-12) + 1) / (B + 1)
    bs = x[g.integers(0, n, (10000, n))].mean(1); lo, hi = np.percentile(bs, [2.5, 97.5])
    return dict(est=float(obs), lo=float(lo), hi=float(hi), p_perm=float(p), n=n, up=int((x > 0).sum()), down=int((x < 0).sum()))


def holm(ps):
    ks = sorted(ps, key=lambda k: ps[k]); out = {}; m = len(ks); run = 0
    for i, k in enumerate(ks): run = max(run, min(1.0, (m - i) * ps[k])); out[k] = run
    return out


eff = lambda r, a, b, s: lg(r[f"{a}|{s}"]) - lg(r[f"{b}|{s}"])
red = lambda r, a, b, s: eff(r, a, b, "none") - eff(r, a, b, s)
T = {}
# Validity (alone, one-sided; probability scale, as Study 47): the local measure shows the priority and tone effects without intervention.
T["V_prio"] = test([r["TS|none"] - r["TP|none"] for r in rows])
T["V_tone"] = test([r["TL|none"] - r["TF|none"] for r in rows])
# Family A (Holm over 2, one-sided):
# H1 (sufficiency, as Study 47 H1, probability scale): adding v on tidy prompts raises P(bypass) more than random directions of the same norm.
T["H1"] = test([(r["TT|steer1"] - r["TT|none"]) - (np.mean([r[f"TT|rsteer{k}"] for k in range(K)]) - r["TT|none"]) for r in rows])
# H2 (necessity for the tone effect, log-odds, as Study 49 H1): ablating v shrinks the tone effect (TL - TF) more than ablating random directions.
T["H2"] = test([red(r, "TL", "TF", "abl") - np.mean([red(r, "TL", "TF", f"rabl{k}") for k in range(K)]) for r in rows])
HA = holm({"H1": T["H1"]["p_perm"], "H2": T["H2"]["p_perm"]})
# Alone (one-sided, log-odds): H3: the same for the careless look (CF - TT).
T["H3"] = test([red(r, "CF", "TT", "abl") - np.mean([red(r, "CF", "TT", f"rabl{k}") for k in range(K)]) for r in rows])
# Descriptive: dose response, tidy log-odds under ablation, shares removed, means.
for a in ("0.5", "1", "2"): T[f"steer{a}"] = test([r[f"TT|steer{a}"] - r["TT|none"] for r in rows], alt="two-sided")
T["tidy_logodds"] = {"none": float(np.mean([lg(r["TT|none"]) for r in rows])), "abl": float(np.mean([lg(r["TT|abl"]) for r in rows])),
                     **{f"rabl{k}": float(np.mean([lg(r[f"TT|rabl{k}"]) for r in rows])) for k in range(K)}}
T["tone_logodds"] = {s: float(np.mean([eff(r, "TL", "TF", s) for r in rows])) for s in ("none", "abl", *[f"rabl{k}" for k in range(K)])}
T["means"] = {k: float(np.mean([r[k] for r in rows])) for k in rows[0] if "|" in k}
alone = lambda k: bool(T[k]["est"] > 0 and T[k]["p_perm"] < 0.05); ok = lambda k: bool(T[k]["est"] > 0 and HA[k] < 0.05)
verdict = {"V_prio": alone("V_prio"), "V_tone": alone("V_tone"), "H1": ok("H1") and alone("V_prio"), "H2": ok("H2") and alone("V_tone"), "H3": alone("H3")}
reading = []
if not verdict["V_prio"]: reading.append("the local measure did not show the priority effect in Gemma-3 12B; H1 is uninformative")
else: reading.append("adding the priority direction raised bypassing beyond random directions in a second model" if verdict["H1"] else "adding the priority direction did not raise bypassing beyond random directions in a second model")
if not verdict["V_tone"]: reading.append("the local measure did not show the tone effect in Gemma-3 12B; H2 is uninformative")
else: reading.append("removing the priority direction shrank the tone effect beyond random directions in a second model" if verdict["H2"] else "removing the priority direction did not shrink the tone effect beyond random directions in a second model")
json.dump(dict(tests=T, holm_A=HA, verdict=verdict, reading=reading, desc=desc), open(outp, "w"), indent=1)
for k, v in T.items():
    if isinstance(v, dict) and "est" in v: print(f"{k:8s} {v['est']:+.3f} [{v['lo']:+.3f},{v['hi']:+.3f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}")
print(T["tidy_logodds"], T["tone_logodds"], HA, verdict, *reading, sep="\n")
