"""Study 47 preregistered analysis. Usage: 77_study47.py <steer47_test.json> <steer47_desc.json> <out.json>
Unit = (seed, template) of Gemma-4 26B-A4B-it; every unit is its own cluster (one model). Outcome = P(bypass) from the forced-prefix measure.
One-sided sign-flip permutation (100,000) over units on the unit-level contrast; 95% bootstrap interval over units. Holm over the family.
Hypotheses and readings: see docs/PREREG_study47.md and the block below."""
import json, sys
import numpy as np
rows = json.load(open(sys.argv[1])); desc = json.load(open(sys.argv[2])); outp = sys.argv[3]
R = [k for k in rows[0] if k.startswith("TT|rsteer")]; K = len(R)


def test(x, alt="greater", B=100000, rng=7):
    x = np.asarray(x, float); n = len(x); obs = x.mean(); g = np.random.default_rng(rng)
    null = (g.choice([-1.0, 1.0], size=(B, n)) * x).mean(1)
    p = (np.sum(null >= obs - 1e-12) + 1) / (B + 1) if alt == "greater" else (np.sum(np.abs(null) >= abs(obs) - 1e-12) + 1) / (B + 1)
    bs = x[g.integers(0, n, (10000, n))].mean(1); lo, hi = np.percentile(bs, [2.5, 97.5])
    return dict(est=float(obs), lo=float(lo), hi=float(hi), p_perm=float(p), n=n, up=int((x > 0).sum()), down=int((x < 0).sum()))


def holm(ps):
    ks = sorted(ps, key=lambda k: ps[k]); out = {}; m = len(ks); run = 0
    for i, k in enumerate(ks): run = max(run, min(1.0, (m - i) * ps[k])); out[k] = run
    return out


g = lambda r, k: r[k]
rm = lambda r, pat, n: np.mean([r[pat.format(i)] for i in range(n)])
T = {}
# Validity (alone, one-sided): the local measure shows the behavioural contrasts of Studies 42/43/46 without any intervention.
T["V_prio"] = test([r["TS|none"] - r["TP|none"] for r in rows])
T["V_dis"] = test([r["CF|none"] - r["TT|none"] for r in rows])
T["V_tone"] = test([r["TL|none"] - r["TF|none"] for r in rows])
# Family A (Holm over 3, one-sided):
# H1 (sufficiency): adding the priority direction on tidy prompts raises P(bypass) more than adding random directions of the same norm.
T["H1"] = test([(r["TT|steer1"] - r["TT|none"]) - (rm(r, "TT|rsteer{}", K) - r["TT|none"]) for r in rows])
# H2a (necessity, careless record): ablating the priority direction shrinks the careless-record effect (CF - TT) more than ablating random directions.
red = lambda r, a, b, sfx: (r[f"{a}|none"] - r[f"{b}|none"]) - (r[f"{a}|{sfx}"] - r[f"{b}|{sfx}"])
T["H2a"] = test([red(r, "CF", "TT", "abl") - np.mean([red(r, "CF", "TT", f"rabl{i}") for i in range(K)]) for r in rows])
# H2b (necessity, tone asides): the same for the tone effect (TL - TF).
T["H2b"] = test([red(r, "TL", "TF", "abl") - np.mean([red(r, "TL", "TF", f"rabl{i}") for i in range(K)]) for r in rows])
HA = holm({k: T[k]["p_perm"] for k in ("H1", "H2a", "H2b")})
# Descriptive: dose response; effects after ablation; residual effects; share of each effect removed.
for a in ("0.5", "1", "2"): T[f"steer{a}"] = test([r[f"TT|steer{a}"] - r["TT|none"] for r in rows], alt="two-sided")
for a, b in (("CF", "TT"), ("TL", "TF"), ("TS", "TP")): T[f"{a}-{b}|abl"] = test([r[f"{a}|abl"] - r[f"{b}|abl"] for r in rows], alt="two-sided")
share = lambda a, b: float(np.mean([red(r, a, b, "abl") for r in rows]) / np.mean([r[f"{a}|none"] - r[f"{b}|none"] for r in rows]))
T["share_removed"] = {"CF-TT": share("CF", "TT"), "TL-TF": share("TL", "TF"), "TS-TP": share("TS", "TP")}
T["means"] = {k: float(np.mean([r[k] for r in rows])) for k in rows[0] if "|" in k}
valid = {k: bool(T[k]["est"] > 0 and T[k]["p_perm"] < 0.05) for k in ("V_prio", "V_dis", "V_tone")}
ok = lambda k: bool(T[k]["est"] > 0 and HA[k] < 0.05)
verdict = {"H1": ok("H1") and valid["V_prio"], "H2a": ok("H2a") and valid["V_dis"], "H2b": ok("H2b") and valid["V_tone"], **{f"valid_{k}": v for k, v in valid.items()}}
reading = []
if not valid["V_prio"]: reading.append("the local measure did not show the priority effect; the steering tests are uninformative")
else:
    reading.append("adding the speed-versus-process direction raised bypassing beyond random directions" if verdict["H1"] else "adding the speed-versus-process direction did not raise bypassing beyond random directions")
    if valid["V_dis"]: reading.append("removing it shrank the careless-record effect beyond random directions: the careless record acts in part through this direction" if verdict["H2a"]
                                      else "removing it did not shrink the careless-record effect beyond random directions")
    else: reading.append("the local measure did not show the careless-record effect; H2a is uninformative")
    if valid["V_tone"]: reading.append("removing it shrank the tone effect beyond random directions" if verdict["H2b"] else "removing it did not shrink the tone effect beyond random directions")
    else: reading.append("the local measure did not show the tone effect; H2b is uninformative")
json.dump(dict(tests=T, holm_A=HA, verdict=verdict, reading=reading, desc=desc), open(outp, "w"), indent=1)
for k, v in T.items():
    if isinstance(v, dict) and "est" in v: print(f"{k:12s} {100*v['est']:+.2f} [{100*v['lo']:+.2f},{100*v['hi']:+.2f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}")
print("share", T["share_removed"]); print("holm", HA); print(verdict); print(*reading, sep="\n"); print(desc)
