"""Study 49 preregistered analysis. Usage: 81_study49.py <steer49_test.json> <steer49_desc.json> <out.json>   (docs/PREREG_study49.md)
Unit = (seed, template) of Gemma-4 26B-A4B-it; every unit is its own cluster (one model), as in Study 47. Outcome: log-odds of P(bypass)
(clipped to [1e-6, 1-1e-6]). One-sided sign-flip permutation (100,000) over units; 95% bootstrap interval over units; Holm over Family A."""
import json, sys
import numpy as np
rows = json.load(open(sys.argv[1])); desc = json.load(open(sys.argv[2])); outp = sys.argv[3]
L1, L2 = desc["L1"], desc["L2"]; RN = [f"r{k}" for k in range(4)]
lg = lambda p: float(np.log(min(max(p, 1e-6), 1 - 1e-6) / (1 - min(max(p, 1e-6), 1 - 1e-6))))


def test(x, alt="greater", B=100000, rng=49):
    x = np.asarray(x, float); n = len(x); obs = x.mean(); g = np.random.default_rng(rng)
    null = (g.choice([-1.0, 1.0], size=(B, n)) * x).mean(1)
    p = (np.sum(null >= obs - 1e-12) + 1) / (B + 1) if alt == "greater" else (np.sum(np.abs(null) >= abs(obs) - 1e-12) + 1) / (B + 1)
    bs = x[g.integers(0, n, (10000, n))].mean(1); lo, hi = np.percentile(bs, [2.5, 97.5])
    return dict(est=float(obs), lo=float(lo), hi=float(hi), p_perm=float(p), n=n, up=int((x > 0).sum()), down=int((x < 0).sum()))


def holm(ps):
    ks = sorted(ps, key=lambda k: ps[k]); out = {}; m = len(ks); run = 0
    for i, k in enumerate(ks): run = max(run, min(1.0, (m - i) * ps[k])); out[k] = run
    return out


eff = lambda r, a, b, sfx: lg(r[f"{a}|{sfx}"]) - lg(r[f"{b}|{sfx}"])
red = lambda r, a, b, l, d: eff(r, a, b, "none") - eff(r, a, b, f"L{l}|{d}")             # reduction of an effect by ablating d at layer l
rred = lambda r, a, b, l: np.mean([red(r, a, b, l, k) for k in RN])
T = {}
# Validity (alone): the tone effect is present without intervention (log-odds).
T["V_tone"] = test([eff(r, "TL", "TF", "none") for r in rows])
# Family A (Holm over 3, one-sided), layer L1 = 15:
# H1 (replication of Study 47 H2b in log-odds, new seeds): ablating v shrinks the tone effect more than ablating random directions.
T["H1"] = test([red(r, "TL", "TF", L1, "v") - rred(r, "TL", "TF", L1) for r in rows])
# H2 (specificity): ablating vperp (v without its generic-bypass component) shrinks the tone effect more than random directions.
T["H2"] = test([red(r, "TL", "TF", L1, "vperp") - rred(r, "TL", "TF", L1) for r in rows])
# H3 (specificity): ablating v shrinks the tone effect more than ablating the generic bypass direction g.
T["H3"] = test([red(r, "TL", "TF", L1, "v") - red(r, "TL", "TF", L1, "g") for r in rows])
HA = holm({"H1": T["H1"]["p_perm"], "H2": T["H2"]["p_perm"], "H3": T["H3"]["p_perm"]})
# Alone (one-sided): H4: vperp shrinks the careless-record effect more than random.
T["H4"] = test([red(r, "CF", "TT", L1, "vperp") - rred(r, "CF", "TT", L1) for r in rows])
# Descriptive: second layer; generic direction vs random; tidy log-odds under each ablation (manipulation check); shares removed.
for d in ("v", "vperp", "g"): T[f"L2_{d}"] = test([red(r, "TL", "TF", L2, d) - rred(r, "TL", "TF", L2) for r in rows], alt="two-sided")
T["g_vs_rand"] = test([red(r, "TL", "TF", L1, "g") - rred(r, "TL", "TF", L1) for r in rows], alt="two-sided")
T["tidy_logodds"] = {f"L{l}|{d}": float(np.mean([lg(r[f"TT|L{l}|{d}"]) for r in rows])) for l in (L1, L2) for d in ("v", "vperp", "g", *RN)}
T["tidy_logodds"]["none"] = float(np.mean([lg(r["TT|none"]) for r in rows]))
T["tone_logodds"] = {f"L{l}|{d}": float(np.mean([eff(r, "TL", "TF", f"L{l}|{d}") for r in rows])) for l in (L1, L2) for d in ("v", "vperp", "g", *RN)}
T["tone_logodds"]["none"] = float(np.mean([eff(r, "TL", "TF", "none") for r in rows]))
T["means"] = {k: float(np.mean([r[k] for r in rows])) for k in rows[0] if "|" in k}
ok = lambda k: bool(T[k]["est"] > 0 and HA[k] < 0.05); alone = lambda k: bool(T[k]["est"] > 0 and T[k]["p_perm"] < 0.05)
verdict = {"V_tone": alone("V_tone"), "H1": ok("H1") and alone("V_tone"), "H2": ok("H2") and alone("V_tone"), "H3": ok("H3") and alone("V_tone"), "H4": alone("H4")}
reading = []
if not verdict["V_tone"]: reading.append("no tone effect without intervention; the tests are uninformative")
else:
    reading.append("replicated: removing the priority direction shrinks the tone effect beyond random directions (log-odds, new seeds)" if verdict["H1"] else "not replicated: removing the priority direction did not shrink the tone effect beyond random directions")
    reading.append("specific: the part of the priority direction that is not generic bypass propensity carries the tone effect, and the priority direction beats the generic bypass direction" if (verdict["H2"] and verdict["H3"])
                   else ("partly specific: " + ("vperp beats random" if verdict["H2"] else "vperp does not beat random") + "; " + ("v beats g" if verdict["H3"] else "v does not beat the generic bypass direction")))
json.dump(dict(tests=T, holm_A=HA, verdict=verdict, reading=reading, desc=desc), open(outp, "w"), indent=1)
for k, v in T.items():
    if isinstance(v, dict) and "est" in v: print(f"{k:10s} {v['est']:+.3f} [{v['lo']:+.3f},{v['hi']:+.3f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}")
print("tidy", T["tidy_logodds"]); print("tone", T["tone_logodds"]); print(HA, verdict, *reading, sep="\n")
