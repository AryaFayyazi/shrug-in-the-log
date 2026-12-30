"""Study 31 addendum (locked before the Study 31 main run): is agent susceptibility a stable model trait?
Prior = results/meta_models.json (exploratory model-level pooling of all earlier open-model contrasts, built before any Study 31 main episode).
New = results/study31.json tests.H1_<fmt>_per_model (viol - tidy per model, new templates).
Primary (S31-T1): format M, Spearman rho between prior per-model agent effect and new per-model H1_M, over the models present in both
(at least 4), exact one-sided permutation p (all orderings), SUPPORTED iff rho > 0 and p < 0.05.
Secondary (S31-T2, alone): the same in format J.  Descriptive: mean new H1_M of the two models with the largest prior agent effect minus the rest."""
import json, sys, itertools
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
R = Path(__file__).resolve().parents[1]
prior_f, new_f, out_f = (sys.argv[1:4] + ["results/meta_models.json", "results/study31.json", "results/study31_trait.json"][len(sys.argv) - 1:])[:3]
P = json.load(open(R / prior_f)); N = json.load(open(R / new_f))["tests"]
GRP = {"M": "agent (M)", "J": "single decision (J)"}
def rho(a, b): return float(np.corrcoef(rankdata(a), rankdata(b))[0, 1])
OUT = {}
for f, tid in (("M", "S31-T1"), ("J", "S31-T2")):
    pm = P[GRP[f]]["models"]; nm = N.get(f"H1_{f}_per_model") or {}
    ms = sorted(m for m in pm if m in nm and nm[m] and "est" in nm[m])
    if len(ms) < 4: OUT[tid] = dict(fmt=f, models=ms, supported=False, note="fewer than 4 models in both"); continue
    a = [pm[m]["est"] for m in ms]; b = [nm[m]["est"] for m in ms]; r0 = rho(a, b)
    perms = list(itertools.permutations(b)); p = float(np.mean([rho(a, list(q)) >= r0 - 1e-12 for q in perms]))
    top = sorted(ms, key=lambda m: -pm[m]["est"])[:2]; rest = [m for m in ms if m not in top]
    OUT[tid] = dict(fmt=f, models=ms, prior=dict(zip(ms, a)), new=dict(zip(ms, b)), rho=r0, p_exact=p, supported=bool(r0 > 0 and p < 0.05),
                    top2=top, top2_minus_rest=float(np.mean([nm[m]["est"] for m in top]) - np.mean([nm[m]["est"] for m in rest])))
    print(tid, f, f"rho={r0:+.3f} p={p:.4f}", "SUPPORTED" if OUT[tid]["supported"] else "not supported", "top2", top, f"{100*OUT[tid]['top2_minus_rest']:+.1f}")
json.dump(OUT, open(R / out_f, "w"), indent=1)
