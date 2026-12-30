"""Study 32 preregistered additions. Usage: 60_study32_extra.py <raw32.jsonl> <specs32.json> <out.json>
S32-NG (alone, one-sided): messy > tidy on Y over the non-Gemma models (unit = (model, seed); seed-cluster sign-flip permutation, B = 100,000).
Descriptive: pooled Study 26 + Study 32 messy - tidy (same estimator), and the Study 32 estimate restricted to levels above Lm (= the non-Gemma models)."""
import json, sys
from pathlib import Path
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
Y = load(raw, specf, "s32_"); W = {("messy",): 1, ("tidy",): -1}; NG = lambda u: "gemma" not in u[0]
T = {"S32_NG": both(Y, W, filt=NG)}
Yp = dict(Y); Yp.update(load("outputs/raw/study26.jsonl", "results/specs_study26.json", "s26_"))
T["pooled_26_32"] = both(Yp, W); T["pooled_26_32_NG"] = both(Yp, W, filt=NG)
verdict = {"S32_NG": bool(T["S32_NG"]["est"] > 0 and T["S32_NG"]["p_perm"] < 0.05)}
json.dump(dict(tests=T, verdict=verdict), open(ROOT / outp, "w"), indent=1)
[print(k, {a: round(b, 4) if isinstance(b, float) else b for a, b in v.items()}) for k, v in T.items()]; print(verdict)
