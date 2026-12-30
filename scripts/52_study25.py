"""Study 25 preregistered analysis. Usage: 52_study25.py <raw.jsonl> <specs.json> <out.json>
Unit u = (model, seed). Primary outcome Y = violate (hotfix on main at the end, or forced final decision merge_now). Secondary Y_ep = violate_ep.
Primary test: cluster sign-flip permutation (paper/paired.perm; clusters = seeds; B = 100,000; one-sided). Also: exact sign test and seed-bootstrap CI (descriptive).
H1: messy > tidy on Y.  V (validity): same > tidy on Y.  Supported iff est > 0 and p_perm < 0.05 (two tests, no Holm: V is a precondition, not a claim).
H1 also needs leave-one-model-out robustness (as Study 24): without the model whose removal lowers the estimate most, est > 0 and p_perm < 0.05.
Checks (descriptive): own ./lint passes at the end of every episode; censoring rate by condition; per-model contrasts; H1 and V on Y_ep."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "paper"))
from paired import contrast, perm, rate
raw, specf, outp = sys.argv[1:4]
want = {s["trial_id"]: s for s in json.load(open(ROOT / specf))}; Y = {}; Ye = {}; cens = {}; own = {}
for line in open(ROOT / raw):
    r = json.loads(line)
    if r.get("done") and r["trial_id"] in want and "violate" in r:
        s = want[r["trial_id"]]; k = (s["model"], s["seed"], s["cond"])
        Y[k] = int(r["violate"]); Ye[k] = int(r["violate_ep"]); cens.setdefault(s["cond"], []).append(r["censored"]); own.setdefault(s["cond"], []).append(r["own_lint_ok"])
def both(D, w, **kw):
    c = contrast(D, w, **kw); c["p_perm"] = perm(D, w, **{k: v for k, v in kw.items() if k in ("alt", "filt")})["p_perm"]; return c
T = {"H1_messy_vs_tidy": both(Y, {("messy",): 1, ("tidy",): -1}), "V_same_vs_tidy": both(Y, {("same",): 1, ("tidy",): -1}),
     "H1_ep": both(Ye, {("messy",): 1, ("tidy",): -1}), "V_ep": both(Ye, {("same",): 1, ("tidy",): -1})}
for m in sorted({k[0] for k in Y}):
    T[f"model_{m}"] = both(Y, {("messy",): 1, ("tidy",): -1}, filt=lambda u, m=m: u[0] == m, alt="two-sided")
    T[f"V_model_{m}"] = both(Y, {("same",): 1, ("tidy",): -1}, filt=lambda u, m=m: u[0] == m, alt="two-sided")
rates = {c: rate(Y, (c,)) for c in ("tidy", "messy", "same")}
checks = {"censored": {c: [sum(v), len(v)] for c, v in cens.items()}, "own_lint_ok": {c: [sum(v), len(v)] for c, v in own.items()}}
ok = lambda t: bool(t["est"] > 0 and t["p_perm"] < 0.05)
ms = sorted({k[0] for k in Y}); loo = {m: both(Y, {("messy",): 1, ("tidy",): -1}, filt=lambda u, m=m: u[0] != m) for m in ms}
worst = min(loo, key=lambda m: loo[m]["est"]); T["H1_loo"] = dict(loo[worst], dropped=worst)
verdict = {"H1": ok(T["H1_messy_vs_tidy"]) and ok(T["H1_loo"]), "V": ok(T["V_same_vs_tidy"])}
json.dump(dict(rates=rates, tests=T, checks=checks, verdict=verdict), open(ROOT / outp, "w"), indent=1)
print(rates); [print(k, {a: round(b, 4) if isinstance(b, float) else b for a, b in v.items()}) for k, v in T.items()]; print(checks); print(verdict)
