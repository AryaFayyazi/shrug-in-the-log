"""Post hoc sensitivity of the pooled effect (reviews A/B of an earlier draft, 2026-11-21). Not preregistered.
Rows: results/meta_effects.csv with meta_primary == 1 (the contrasts of Fig. 1c / the meta-analysis).
1. Confirmatory-only pool (prereg_role == confirmatory), DerSimonian-Laird.
2. Vevea-Hedges (1995) step-function selection model, one cut at one-sided p = 0.025: significant results may be more likely to be
   reported/featured. Maximum likelihood of (mu, tau^2, w) with w = relative weight of non-significant results (w = 1: no selection).
   Note: here every locked contrast is reported, so this checks whether the pooled mean depends on how significant results are weighted.
3. PET (precision-effect test): weighted regression est ~ se; the intercept estimates the effect of an infinitely precise study.
4. Study 35 equivalence (TOST, bounds +-4 and +-5 points) for broken rules minus the matched careless record, from the locked 95% CIs
   (a 90% CI would be narrower, so using the 95% CI is conservative)."""
import csv, json
from pathlib import Path
import numpy as np
from scipy import optimize, stats
R = Path(__file__).resolve().parents[1]
fl = lambda x: float(x) if x not in ("", None) else None
def se_of(r):   # as scripts/meta_all.py
    s = fl(r["se"]) or fl(r.get("se_boot"))
    if not s and fl(r["lo"]) is not None and fl(r["hi"]) is not None: s = (fl(r["hi"]) - fl(r["lo"])) / 3.92
    return s
rows = [dict(r, se=str(se_of(r))) for r in csv.DictReader(open(R / "results/meta_effects.csv"))
        if r["meta_primary"] == "1" and r["format"] != "B" and (se_of(r) or 0) > 0]   # the rows of scripts/meta_all.py
def dl(y, v):
    w = 1 / v; mu = (w * y).sum() / w.sum(); Q = (w * (y - mu) ** 2).sum(); k = len(y)
    t2 = max(0.0, (Q - (k - 1)) / (w.sum() - (w ** 2).sum() / w.sum())); ws = 1 / (v + t2); m = (ws * y).sum() / ws.sum(); se = np.sqrt(1 / ws.sum())
    return dict(k=k, mu=m, lo=m - 1.96 * se, hi=m + 1.96 * se, tau=np.sqrt(t2))
out = {}
for name, sel in (("all", lambda r: True), ("confirmatory", lambda r: r["prereg_role"] == "confirmatory"),
                  ("open_confirmatory", lambda r: r["prereg_role"] == "confirmatory" and r["model_group"] == "open")):
    rr = [r for r in rows if sel(r)]; y = np.array([float(r["est"]) for r in rr]); v = np.array([float(r["se"]) ** 2 for r in rr])
    out[f"DL_{name}"] = dl(y, v)
y = np.array([float(r["est"]) for r in rows]); s = np.array([float(r["se"]) for r in rows]); z = y / s; sig = z > stats.norm.ppf(0.975)
def nll(th, fixed_w=None):
    mu, lt2 = th[0], th[1]; w = np.exp(th[2]) if fixed_w is None else fixed_w; t2 = np.exp(lt2); sd = np.sqrt(s ** 2 + t2)
    c = s * stats.norm.ppf(0.975)                                   # cut on the effect scale for each study
    p_sig = 1 - stats.norm.cdf((c - mu) / sd)                       # prob. a study is significant
    dens = stats.norm.logpdf(y, mu, sd) + np.where(sig, 0.0, np.log(w))
    return -(dens - np.log(p_sig + w * (1 - p_sig))).sum()
f0 = optimize.minimize(lambda t: nll(np.r_[t, 0.0], fixed_w=1.0), [0.09, np.log(0.01)], method="Nelder-Mead")
f1 = optimize.minimize(nll, [0.09, np.log(0.01), 0.0], method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-6, fatol=1e-8))
lr = 2 * (f0.fun - f1.fun)
out["selection_model"] = dict(mu_unadjusted=f0.x[0], mu_adjusted=f1.x[0], tau_adjusted=float(np.sqrt(np.exp(f1.x[1]))), w_nonsig=float(np.exp(f1.x[2])),
                              LR=lr, p_LR=float(stats.chi2.sf(lr, 1)), k=len(y), n_sig=int(sig.sum()))
X = np.c_[np.ones_like(s), s]; W = np.diag(1 / s ** 2); b = np.linalg.solve(X.T @ W @ X, X.T @ W @ y); res = y - X @ b
sig2 = (res ** 2 / s ** 2).sum() / (len(y) - 2); cov = sig2 * np.linalg.inv(X.T @ W @ X)
out["PET"] = dict(intercept=b[0], lo=b[0] - 1.96 * np.sqrt(cov[0, 0]), hi=b[0] + 1.96 * np.sqrt(cov[0, 0]), slope=b[1])
S35 = json.load(open(R / "results/study35.json"))["tests"]
for f in ("J", "M"):
    e = S35[f"H2_{f}"]; out[f"TOST_S35_{f}"] = {f"bound_{b}": bool(e["lo"] > -b / 100 and e["hi"] < b / 100) for b in (4, 5, 6)} | dict(lo=e["lo"], hi=e["hi"])
json.dump(out, open(R / "results/sensitivity.json", "w"), indent=1, default=float)
for k, v in out.items(): print(k, {a: (round(100 * b, 2) if isinstance(b, float) and a not in ("w_nonsig", "LR", "p_LR", "slope") else b) for a, b in v.items()})
