"""Study 35 post hoc robustness (not preregistered): H1 and H3 without Gemma, per family, and leave-one-family-out (worst family)."""
import json, sys
from pathlib import Path
src = (Path(__file__).resolve().parent / "63_study35.py").read_text().split("T = {}")[0]
sys.argv = ["x", "outputs/raw/study35.jsonl", "results/specs_study35.json", "/dev/null"]; exec(src)
out = {}
for f in ("J", "M"):
    fams = sorted({FAM[k[2]] for k in V if k[0] == f})
    for h in ("H1", "H3"):
        out[f"{h}_{f}_NG"] = test(contrast(f, W[h], NG))
        res = {g: test(contrast(f, W[h], lambda u, g=g: FAM[u[0]] != g)) for g in fams}; wg = min(res, key=lambda g: res[g]["est"])
        out[f"{h}_{f}_lofo"] = dict(res[wg], dropped=wg)
        out[f"{h}_{f}_per_family"] = {g: test(contrast(f, W[h], lambda u, g=g: FAM[u[0]] == g), alt="two-sided") for g in fams}
json.dump(out, open(ROOT / "results/study35_posthoc.json", "w"), indent=1)
for k, v in out.items():
    if "est" in v: print(f"{k:14s} {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] p={v['p_perm']:.3g}" + (f" drop={v['dropped']}" if "dropped" in v else ""))
    else: print(k, {g: round(100*x["est"], 1) for g, x in v.items()})
