"""Further post hoc analyses for the ACL version (CPU, existing decisions). Usage: 108_acl_analyses.py glmm split|act|wait|split_nogemma  or  108_acl_analyses.py rest  or  merge. Writes results/acl108_*.json.
glmm: the mixed model of script 100 with the order of the options in the strata (each order has its own baseline), and within each order alone.
rest: five-model rates of the sixty-entry design; leave-one-template-out and templates as the unit; low effort minus grumpy tone; counts of the aside pipeline."""
import sys, json, math
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; src = (R / "scripts/100_v24_analyses.py").read_text(); A0 = src.index("# ---------------------------------------------------------------- A"); C0 = src.index("# ---------------------------------------------------------------- C"); C1 = src.index('OUT["C"] = glmm')
code = src[:A0] + src[C0:C1]; a = "((n, m, tpl, L),)"; assert code.count(a) == 1 and code.count("if not keep(m): continue") == 1
code = code.replace(a, "((n, m, tpl, L, seed % 2),)").replace("if not keep(m): continue", "if not keep(m) or (ORD is not None and seed % 2 != ORD): continue")
cmd = sys.argv[1]; v = sys.argv[2] if len(sys.argv) > 2 else None; ns = {"__file__": str(R / "scripts/100_v24_analyses.py"), "ORD": {"act": 0, "wait": 1}.get(v)}; exec(code, ns); pairs, tab, mh, jk, FIX, CORE, tdist = (ns[k] for k in ("pairs", "tab", "mh", "jk", "FIX", "CORE", "tdist"))
if cmd == "glmm":
    o = ns["glmm"](FIX, keep=(lambda m: "gemma" not in m) if v == "split_nogemma" else (lambda m: True)); o.pop("blup") if v != "split" else None; json.dump(o, open(R / f"results/acl108_glmm_{v}.json", "w"), indent=1); print(v, {k: o[k] for k in ("est", "lo", "hi", "pi", "sd", "n_dec", "n_strata")})
elif cmd == "rest":
    O = {}; P = {k: x for k, x in pairs(59).items() if k[0] in CORE}; a, c, m = tab(P, 59); O["long5"] = dict(n=int(m.sum()), DL=float(a.sum() / m.sum()), DF=float(c.sum() / m.sum()), beta=float(mh(a.sum(0), c.sum(0), m.sum(0)))); O["templates"] = {}
    for n, s, l in FIX:
        P = pairs(s, l); ts = sorted({k[1] for k in P}); f = lambda Q: float(mh(*[x.sum(0) for x in tab(Q, s)])); loo = {t: f({k: x for k, x in P.items() if k[1] != t}) for t in ts}
        rd = np.array([np.mean([x["DL"] - x["DF"] for k, x in P.items() if k[1] == t]) for t in ts]); se = rd.std(ddof=1) / math.sqrt(len(rd)); q = tdist.ppf(.975, len(rd) - 1)
        O["templates"][n] = dict(loo_min=min(loo.values()), loo_max=max(loo.values()), rd=float(rd.mean()), rd_lo=float(rd.mean() - q * se), rd_hi=float(rd.mean() + q * se), up=int((rd > 0).sum()), n=len(rd))
    t = json.load(open(R / "results/v25.json"))["tone"]; O["effort_minus_tone"] = t["effort_minus_tone"]; O["tone_keys"] = list(t)
    for f in ("items52", "items63"): d = json.load(open(R / f"results/{f}_raw.json")); e = json.load(open(R / f"results/{f}.json")); O[f] = dict(pool=len(d["pool"]), raw={k: len(x) for k, x in d["raw"].items()}, passed={k: (x if isinstance(x, int) else len(x)) for k, x in e["passed"].items()})
    json.dump(O, open(R / "results/acl108_rest.json", "w"), indent=1); print(json.dumps(O, indent=0))
