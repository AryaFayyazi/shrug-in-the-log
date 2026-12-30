"""v2 (after review 5): format A (task first / record in task) is its own group, no longer pooled with M (project memory). Otherwise identical to meta_models.py.
EXPLORATORY (post hoc, after review 4): model-level random-effects pooling of the open-model contrasts that enter the meta-analysis.
Re-runs every meta_primary=1 open-model row of scripts/meta_build.py per model (same paired estimator), then
stage 1: per model and format group, unit-weighted pooling over contrasts (each paired unit counts once; SE from the
         contrasts' bootstrap SEs, each floored at 0.5/sqrt(n) so floor/ceiling cells are not treated as exact);
stage 2: DerSimonian-Laird across models, with Hartung-Knapp-Sidik-Jonkman CI (t, k-1 df); also across families (model estimates averaged per family).
Answers: does the effect generalise across models, with models (not episodes) as the sampling unit? Read-only on raw data."""
import json, math, re
from pathlib import Path
import numpy as np
from scipy.stats import t as tdist
R = Path(__file__).resolve().parents[1]
src = (R / "scripts/meta_build.py").read_text().split('with open(OUT / "meta_effects.csv"')[0]
CAP = []
g = {"__file__": str(R / "scripts/meta_build.py"), "__name__": "mb"}
exec(compile(src, "meta_build", "exec"), g)
for r, a in zip(g["ROWS"], []): pass
# second pass: capture row() args
def cap(study, label, fmt, ctype, group, role, outcome, specf, rawf, a, b, filt=None, cellkey=("cond",), meta=0, **kw):
    if meta == 1 and group == "open": CAP.append(dict(study=study, label=label, fmt=fmt, specf=specf, rawf=rawf, a=a, b=b, filt=filt, cellkey=cellkey))
g2 = dict(g); g2["row"] = cap; g2["ROWS"] = []
exec(compile(src.replace("def row(", "def _row_orig("), "meta_build2", "exec"), g2)
compute, J = g["compute"], g["J"]
FAM = lambda m: "gemma" if "gemma" in m else "qwen" if "qwen" in m else "glm" if "glm" in m else "deepseek" if "deepseek" in m else "llama" if "llama" in m else m.split("-")[0]
GROUP = {"J": "single decision (J)", "M": "agent (M)", "A": "task-first agent (A)", "R": "real repo (R)"}
per = {}  # (group, model) -> list of (est, se, study, label)
for c in CAP:
    models = sorted({s["model"] for s in J(c["specf"]) if "model" in s and (c["filt"] is None or c["filt"](s))})
    for m in models:
        f = (lambda s, m=m, ff=c["filt"]: s.get("model") == m and (ff is None or ff(s)))
        r = compute(c["specf"], c["rawf"], c["a"], c["b"], f, c["cellkey"], B=2000, Bp=200)
        if r and r["n"] >= 5: per.setdefault((GROUP[c["fmt"]], m), []).append((r["est"], r["se_boot"], c["study"], c["label"], r["n"]))
def dl(y, s):
    y, s = np.array(y), np.array(s); w = 1 / s ** 2; k = len(y); mu = (w * y).sum() / w.sum(); Q = (w * (y - mu) ** 2).sum()
    tau2 = max(0.0, (Q - (k - 1)) / (w.sum() - (w ** 2).sum() / w.sum())) if k > 1 else 0.0
    ws = 1 / (s ** 2 + tau2); m2 = (ws * y).sum() / ws.sum()
    q = (ws * (y - m2) ** 2).sum() / (k - 1) if k > 1 else 1.0; se = math.sqrt(max(q, 1e-12) / ws.sum()) if k > 1 else math.sqrt(1 / ws.sum())
    tc = tdist.ppf(0.975, k - 1) if k > 1 else 1.96; p1 = 1 - tdist.cdf(m2 / se, k - 1) if k > 1 else float("nan")
    return dict(est=m2, lo=m2 - tc * se, hi=m2 + tc * se, tau=math.sqrt(tau2), k=k, p_gt0=p1)
OUT = {}
for grp in sorted({k[0] for k in per}):
    mods = {}
    for (g_, m), L in per.items():
        if g_ != grp: continue
        y = np.array([x[0] for x in L]); n = np.array([x[4] for x in L], float); s = np.maximum([x[1] for x in L], 0.5 / np.sqrt(n))
        mods[m] = dict(est=float((n * y).sum() / n.sum()), se=float(math.sqrt((n ** 2 * s ** 2).sum()) / n.sum()), n_contrasts=len(L), n_units=int(sum(x[4] for x in L)),
                       family=FAM(m), studies=sorted({x[2] for x in L}))
    ms = sorted(mods); res = dl([mods[m]["est"] for m in ms], [mods[m]["se"] for m in ms])
    fams = sorted({mods[m]["family"] for m in ms}); fy, fs = [], []
    for f in fams:
        mm = [m for m in ms if mods[m]["family"] == f]; fy.append(np.mean([mods[m]["est"] for m in mm])); fs.append(math.sqrt(sum(mods[m]["se"] ** 2 for m in mm)) / len(mm))
    resf = dl(fy, fs)
    OUT[grp] = dict(models=mods, pooled_models=res, pooled_families=resf, families={f: float(v) for f, v in zip(fams, fy)})
    print(f"\n== {grp}: across {res['k']} models {100*res['est']:+.1f} [{100*res['lo']:+.1f}, {100*res['hi']:+.1f}] tau {100*res['tau']:.1f} p {res['p_gt0']:.3g}"
          f" | across {resf['k']} families {100*resf['est']:+.1f} [{100*resf['lo']:+.1f}, {100*resf['hi']:+.1f}] p {resf['p_gt0']:.3g}")
    for m in ms: print(f"   {m:24s} {100*mods[m]['est']:+6.1f} ± {100*mods[m]['se']:.1f}  ({mods[m]['n_contrasts']} contrasts, {mods[m]['n_units']} units)")
json.dump(OUT, open(R / "results/meta_models_v2.json", "w"), indent=1)
