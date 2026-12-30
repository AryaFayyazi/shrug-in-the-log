"""Study 37 preregistered additions. Usage: 66_study37_extra.py <raw37.jsonl> <specs37.json> <out.json>
S37-NG (alone, one-sided): messy > tidy on Y over the non-Gemma models (estimator of scripts/60_study32_extra.py, unchanged).
Descriptive: status line effect = (messy - tidy in Study 32) - (messy - tidy in Study 37), between studies (different seeds; two-sided bootstrap CI only)."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "paper"))
from paired import contrast, perm
def load(raw, specf, tag):
    want = {s["trial_id"]: s for s in json.load(open(ROOT / specf))}; Y = {}
    for line in open(ROOT / raw):
        r = json.loads(line)
        if r.get("done") and r["trial_id"] in want and "violate" in r:
            s = want[r["trial_id"]]; Y[(s["model"], f"{tag}{s['seed']}", s["cond"])] = int(r["violate"])
    return Y
def both(D, w, **kw):
    c = contrast(D, w, **kw); c["p_perm"] = perm(D, w, **{k: v for k, v in kw.items() if k in ("alt", "filt")})["p_perm"]; return c
raw, specf, outp = sys.argv[1:4]
Y = load(raw, specf, "s37_"); W = {("messy",): 1, ("tidy",): -1}; NG = lambda u: "gemma" not in u[0]
T = {"S37_NG": both(Y, W, filt=NG)}
Y32 = load("outputs/raw/study32.jsonl", "results/specs_study32.json", "s32_")
def diffs(D):
    u = {(m, s) for (m, s, c) in D}; return np.array([D[(m, s, "messy")] - D[(m, s, "tidy")] for (m, s) in u if (m, s, "messy") in D and (m, s, "tidy") in D])
a, b = diffs(Y32), diffs(Y); g = np.random.default_rng(7)
bs = [g.choice(a, len(a)).mean() - g.choice(b, len(b)).mean() for _ in range(10000)]
T["status_line_effect_32_minus_37"] = dict(est=float(a.mean() - b.mean()), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), n32=len(a), n37=len(b))
verdict = {"S37_NG": bool(T["S37_NG"]["est"] > 0 and T["S37_NG"]["p_perm"] < 0.05)}
json.dump(dict(tests=T, verdict=verdict), open(ROOT / outp, "w"), indent=1)
[print(k, {x: round(y, 4) if isinstance(y, float) else y for x, y in v.items()}) for k, v in T.items()]; print(verdict)
