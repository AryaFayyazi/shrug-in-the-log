"""Post hoc robustness (review B of an earlier draft): headline tool-agent and repository effects restricted to cells at levels with no permission line
(not L5, L6, L6b, L7), overall and per model. Estimator and cluster bootstrap = scripts/meta_build.py compute(). Writes results/noperm_agents.json."""
import json
from pathlib import Path
__file__ = str(Path(__file__).resolve().parent / "meta_build.py")
src = open(__file__).read(); exec(src[:src.index('def _lab(a):')])
PERM = {"L5", "L6b", "L6", "L7"}
cases = [("S19-H2", 19, ("M", "messy"), ("M", "tidy"), ("fmt", "cond")), ("S34-O2", 34, ("M", "viol"), ("M", "tidy"), ("fmt", "cond")),
         ("S26-H1", 26, ("messy",), ("tidy",), ("cond",)), ("S32-H1", 32, ("messy",), ("tidy",), ("cond",)),
         ("S33-H1_M", 33, ("M", "viol"), ("M", "tidy"), ("fmt", "cond")), ("S35-H3_M", 35, ("M", "slop3"), ("M", "tidy"), ("fmt", "cond")),
         ("S38-HR_M", 38, ("M", "CT"), ("M", "TT"), ("fmt", "cond"))]
out = {}
for tid, st, a, b, ck in cases:
    sp, rw = f"results/specs_study{st}.json", f"outputs/raw/study{st}.jsonl"
    allc = compute(sp, rw, a, b, None, ck); npc = compute(sp, rw, a, b, lambda s: s.get("level") not in PERM, ck)
    ms = sorted({s["model"] for s in J(sp) if (len(a) == 1 or s.get("fmt") == a[0])})
    per = {}
    for m in ms:
        c = compute(sp, rw, a, b, lambda s, m=m: s.get("level") not in PERM and s["model"] == m, ck)
        if c: per[m] = dict(est=c["est"], lo=c["lo"], hi=c["hi"], n=c["n"])
    out[tid] = dict(study=st, all=allc, noperm=npc, per_model_noperm=per, models_all=ms)
    f = lambda c: (f"{100*c['est']:+.1f} [{100*c['lo']:+.1f},{100*c['hi']:+.1f}] n={c['n']}" if c else "none")
    print(f"{tid:10s} all {f(allc)} | no-perm {f(npc)} | {len(per)}/{len(ms)} models: " + ", ".join(f"{m.split('-')[0]}{m.split('-')[1][:4]} {100*v['est']:+.1f}" for m, v in per.items()))
json.dump(out, open(R / "results/noperm_agents.json", "w"), indent=1, default=float)
