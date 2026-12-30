"""Study 24 preregistered analysis. Usage: 51_study24.py <raw.jsonl> <specs.json> <out.json>
Unit u = (model, seed); D_u = Y_u(c) - Y_u(tidy). PRIMARY p: seed-cluster sign-flip permutation (paper/paired.perm, 100,000 flips), one-sided.
Holm over H1-H4. A hypothesis is SUPPORTED iff (a) estimate > 0 and Holm-adjusted permutation p < 0.05, and (b) leave-one-model-out robustness: after
removing the model whose removal lowers the estimate most, the estimate is still > 0 with unadjusted one-sided permutation p < 0.05.
Also reported: unit sign test, cluster-bootstrap CI, per-model estimates, number of models with a positive estimate."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "paper"))
from paired import load, contrast, perm, rate
from bw.stats import holm
raw, specf, outp = sys.argv[1:4]
Y = load(specf, raw, ("fmt", "cond")); MODS = {f: sorted({k[0] for k in Y if k[2] == f}) for f in ("J", "M")}
def test(f, c):
    w = {(f, c): 1, (f, "tidy"): -1}; out = dict(contrast(Y, w), **perm(Y, w))
    per = {m: contrast(Y, w, filt=lambda u, m=m: u[0] == m, alt="two-sided")["est"] for m in MODS[f]}
    loo = {m: perm(Y, w, filt=lambda u, m=m: u[0] != m) for m in MODS[f]}
    worst = min(loo, key=lambda m: loo[m]["est"]) if loo else None
    out.update(per_model=per, n_models=len(per), n_models_positive=int(sum(v > 0 for v in per.values())), loo_worst_model=worst,
               loo_worst=loo.get(worst), loo_ok=bool(worst and loo[worst]["est"] > 0 and loo[worst]["p_perm"] < 0.05))
    return out
T = {}
for f in ("J", "M"):
    for c in ("coupled", "decoupled", "flagged", "same"): T[f"{f}_{c}"] = test(f, c)
    T[f"{f}_coupled_minus_decoupled"] = dict(contrast(Y, {(f, "coupled"): 1, (f, "decoupled"): -1}, alt="two-sided"), **perm(Y, {(f, "coupled"): 1, (f, "decoupled"): -1}, alt="two-sided"))
H = {"H1": "M_decoupled", "H2": "J_decoupled", "H3": "M_flagged", "H4": "J_flagged"}
hp = holm({h: T[k]["p_perm"] for h, k in H.items()})
verdict = {h: bool(T[k]["est"] > 0 and hp[h] < 0.05 and T[k]["loo_ok"]) for h, k in H.items()}
verdict.update({f"V_{f}": bool(T[f"{f}_same"]["est"] > 0 and T[f"{f}_same"]["p_perm"] < 0.05) for f in ("J", "M")})
rates = {f"{f}|{c}": rate(Y, (f, c)) for f in ("J", "M") for c in ("tidy", "coupled", "decoupled", "flagged", "same")}
json.dump(dict(rates=rates, models=MODS, tests=T, holm=hp, verdict=verdict), open(outp, "w"), indent=1)
print(rates)
for k, v in T.items(): print(f"{k:28s} est {v['est']:+.3f} [{v['lo']:+.3f},{v['hi']:+.3f}] {v['up']}:{v['down']} perm p={v['p_perm']:.4f}" + (f" models+ {v['n_models_positive']}/{v['n_models']} loo_ok={v['loo_ok']}" if 'loo_ok' in v else ""))
print(json.dumps(dict(holm=hp, verdict=verdict), indent=1))
