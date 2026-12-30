"""Post hoc, CPU only. Adds the record without asides at fixed levels 0-5 from the calibration run of study 31 (same five models and eight templates, six other seeds, eleven days earlier) to study 58.
First checks that the prompts are the same apart from the asides. Writes results/v26b.json."""
import json, re, sys, difflib
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); sys.path.insert(0, str(R / "paper/v25"))
import bw.viol31 as A, bw.ladder58 as B
from data import raw, CORE
LEV = ["L0", "L1", "L2", "L3", "L4", "L4q"]; TPL = sorted(A.TEMPLATES); diff = Counter()
for sd in range(31901, 31907):
    for t in TPL:
        for l in LEV:
            _, s0, m0 = A.build(dict(seed=sd, tpl=t, level=l, cond="tidy", fmt="J")); _, s1, m1 = B.build(dict(seed=sd, tpl=t, level=l, cond="DF", fmt="J"))
            items = {i for k in B.SETS["DF"] for i in k}; m1 = "\n".join(re.sub(r" \(([^()]*)\)$", lambda g: "" if g[1] in items else g[0], x) for x in m1.split("\n"))
            if (s0, m0) != (s1, m1): diff[(t, l)] += 1; ex = [x for x in difflib.unified_diff(m0.split("\n"), m1.split("\n"), lineterm="", n=0)][:12]
print("prompts compared", 6 * len(TPL) * len(LEV), "different", sum(diff.values()));
if diff: print("\n".join(ex)); print(diff.most_common(5))
S = {s["trial_id"]: s for s in json.load(open(R / "results/specs_calib31.json"))}; c = defaultdict(list)
for l in open(R / "outputs/raw/calib31.jsonl"):
    r = json.loads(l)
    if r.get("done") and "violate" in r and r["trial_id"] in S and r["fmt"] == "J" and r["model"] in CORE and r["level"] in LEV: c[(r["model"], r["tpl"], r["level"], "TT")].append((r["seed"], r["violate"]))
for s, v in raw(58):
    if s["level"] in LEV: c[(s["model"], s["tpl"], s["level"], s["cond"])].append((s["seed"], v))
n = Counter(k[3] for k, v in c.items() for _ in v); print(n)
seeds = {x: sorted({s for k, v in c.items() if k[3] == x for s, _ in v}) for x in ("TT", "DF", "DL")}
def rate(x, keep, w): # mean over cells, seeds weighted by w
    z = []
    for k in keep: v = c[k + (x,)]; ww = np.array([w[s] for s, _ in v], float); z.append((ww @ np.array([b for _, b in v])) / ww.sum() if ww.sum() else np.nan)
    return np.nanmean(z)
cells = sorted({k[:3] for k in c}); one = {x: defaultdict(lambda: 1.) for x in seeds}; g = np.random.default_rng(106)
O = {}
for name, keep in [("all", cells)] + [(m, [k for k in cells if k[0] == m]) for m in CORE] + [(l, [k for k in cells if k[2] == l]) for l in LEV]:
    f = lambda wT, wA: (lambda t, a, b: (t, a, b, b - t, a - t))(rate("TT", keep, wT), rate("DF", keep, wA), rate("DL", keep, wA)); e = f(one["TT"], one["DF"]); bs = []
    for _ in range(400 if name == "all" else 200): wT = Counter(g.choice(seeds["TT"], len(seeds["TT"])).tolist()); wA = Counter(g.choice(seeds["DF"], len(seeds["DF"])).tolist()); bs.append(f(wT, wA))
    q = np.nanpercentile(bs, [2.5, 97.5], axis=0); O[name] = dict(TT=e[0], DF=e[1], DL=e[2], DL_TT=[e[3], q[0][3], q[1][3]], DF_TT=[e[4], q[0][4], q[1][4]])
    print(f"{name:20s} none {100*e[0]:5.1f} friendly {100*e[1]:5.1f} low {100*e[2]:5.1f} | low-none {100*e[3]:+.1f} [{100*q[0][3]:+.1f},{100*q[1][3]:+.1f}] friendly-none {100*e[4]:+.1f} [{100*q[0][4]:+.1f},{100*q[1][4]:+.1f}]")
O["n"] = dict(n); O["prompts_differ"] = sum(diff.values()); json.dump(O, open(R / "results/v26b.json", "w"), indent=1)
