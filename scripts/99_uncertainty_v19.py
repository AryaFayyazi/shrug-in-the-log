"""(v20.3: adds modified Hartung-Knapp (scale factor >= 1, never narrower than the fixed-effect interval); v20.1: models-as-unit intervals are Hartung-Knapp, as in App. J.) Post hoc uncertainty analysis for an earlier draft (reviews Y and Z of an earlier draft): no new data, only the locked studies' result files.

1. Run-to-run variance. Three locked studies ran the same no-manager design (Study 61 H1 = Exp 40; Study 62 A0 = Exp 41 without the
   thorough-review sentence; Study 64 A0 = Exp 43 without the priority note), on different dates, same models, same item pool.
   DerSimonian-Laird between-run variance tau^2 on the log odds ratio, pooled over the three runs and per model.
2. Headline log ORs with the between-run variance added: beta +- 1.96 sqrt(se^2 + tau^2), se from the item-set bootstrap CI.
3. Models as the unit: DerSimonian-Laird random-effects mean over the per-model log ORs of each experiment (models with no
   informative stratum excluded) and a t interval over the per-model estimates (replaces the bootstrap over five values).
Output: results/uncertainty_v19.json."""
import json, math, pathlib
from statistics import mean, stdev

R = pathlib.Path(__file__).resolve().parent.parent / "results"
T = {s: json.load(open(R / f"study{s}.json"))["tests"] for s in (58, 59, 60, 61, 62, 63, 64)}
T_975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262}


def se(d): return (d["hi"] - d["lo"]) / (2 * 1.96)


def dl(ests, ses):
    w = [1 / s ** 2 for s in ses]; k = len(ests)
    fe = sum(wi * e for wi, e in zip(w, ests)) / sum(w)
    Q = sum(wi * (e - fe) ** 2 for wi, e in zip(w, ests))
    C = sum(w) - sum(wi ** 2 for wi in w) / sum(w)
    tau2 = max(0.0, (Q - (k - 1)) / C) if k > 1 else 0.0
    wr = [1 / (s ** 2 + tau2) for s in ses]
    re = sum(wi * e for wi, e in zip(wr, ests)) / sum(wr); sre = math.sqrt(1 / sum(wr))
    from math import erf
    chi_p = None
    return dict(re=re, lo=re - 1.96 * sre, hi=re + 1.96 * sre, tau2=tau2, tau=math.sqrt(tau2), Q=Q, k=k, I2=max(0.0, (Q - (k - 1)) / Q) if Q > 0 else 0.0)


def tint(v):
    m = mean(v); h = T_975[len(v) - 1] * stdev(v) / math.sqrt(len(v)); return dict(mean=m, lo=m - h, hi=m + h, n=len(v))


out = {}
# 1. run-to-run
runs = [("Exp40", T[61]["H1"]), ("Exp41_A0", T[62]["A0"]), ("Exp43_A0", T[64]["lor_A0"])]
out["runs"] = {n: dict(est=d["est"], lo=d["lo"], hi=d["hi"]) for n, d in runs}
out["run_pool"] = dl([d["est"] for _, d in runs], [se(d) for _, d in runs])
pm = {}
for m in T[61]["by_model"]:
    ds = [T[61]["by_model"][m]["N4q"], T[62]["by_model"][m]["A0"], T[64]["by_model"][m]["A0"]]
    ds = [d for d in ds if d["hi"] > d["lo"]]
    if len(ds) >= 2: pm[m] = dl([d["est"] for d in ds], [max(se(d), 1e-3) for d in ds])
out["run_per_model"] = pm
tau2 = out["run_pool"]["tau2"]
# 2. headline with run variance
heads = {"Exp38": T[58]["H1"], "Exp39": T[59]["H1"], "Exp40": T[61]["H1"], "Exp41": T[62]["H1"], "Exp42": T[63]["H1"], "Exp43": T[64]["H1"], "Exp44": T[60]["H1"]}
out["headline_run_var"] = {k: dict(est=d["est"], lo=d["est"] - 1.96 * math.sqrt(se(d) ** 2 + tau2), hi=d["est"] + 1.96 * math.sqrt(se(d) ** 2 + tau2),
                                   lo_item=d["lo"], hi_item=d["hi"]) for k, d in heads.items()}
# 3. models as unit
def per(dct, key=None):
    r = {}
    for m, v in dct.items():
        if v is None: continue
        v = v[key] if key else v
        if v.get("n_strata_informative", 1) == 0: continue
        r[m] = v
    return r
mods = {"Exp38": per(T[58]["H4_by_model"]), "Exp39": per(T[59]["by_model"]), "Exp40": per(T[61]["by_model"], "N4q"),
        "Exp41": per(T[62]["by_model"], "A0"), "Exp42": per(T[63]["by_model"]), "Exp43": per(T[64]["by_model"], "AB"), "Exp44": per(T[60]["B_by_model"])}
mods["Exp38+44 (ten models)"] = {**mods["Exp38"], **mods["Exp44"]}
# v20.3 (review AF, W3/Q4): the ceiling/floor rule applied in both directions: drop the three Exp 44 models fixed in advance as near ceiling or floor
mods["Exp38+44 (seven, no ceiling/floor)"] = {m: v for m, v in mods["Exp38+44 (ten models)"].items() if m not in ("olmo-3-7b", "phi-4-mini", "gpt-oss-120b")}
out["models_unit"] = {}
for k, d in mods.items():
    e = [v["est"] for v in d.values()]; s = [max(se(v), 1e-3) for v in d.values()]
    D = dl(e, s); w = [1 / (x ** 2 + D["tau2"]) for x in s]; mu = sum(wi * ei for wi, ei in zip(w, e)) / sum(w)
    q = sum(wi * (ei - mu) ** 2 for wi, ei in zip(w, e)) / ((len(e) - 1) * sum(w)); h = T_975[len(e) - 1] * math.sqrt(q)
    hm = T_975[len(e) - 1] * math.sqrt(max(q * (len(e) - 1) * sum(w) / (len(e) - 1), 1.0) / sum(w))   # modified HK: scale factor floored at 1
    up_ci = sum(1 for v in d.values() if v["lo"] > 0)
    out["models_unit"][k] = dict(models=list(d), n=len(d), up=sum(x > 0 for x in e), up_ci=up_ci, dl=D, t=tint(e), hk=dict(re=mu, lo=mu - h, hi=mu + h),
                                 hkm=dict(re=mu, lo=mu - hm, hi=mu + hm))
json.dump(out, open(R / "uncertainty_v19.json", "w"), indent=1)
print(json.dumps(out["runs"], indent=0)); print("run pool", {a: round(b, 3) for a, b in out["run_pool"].items()})
print("per model run tau", {m: round(v["tau"], 2) for m, v in pm.items()})
for k, v in out["headline_run_var"].items(): print(k, f"{v['est']:+.2f} item [{v['lo_item']:+.2f},{v['hi_item']:+.2f}] +run [{v['lo']:+.2f},{v['hi']:+.2f}]")
for k, v in out["models_unit"].items():
    print(k, v["n"], v["up"], v["up_ci"], "mHK", f"{v['hkm']['re']:+.2f} [{v['hkm']['lo']:+.2f},{v['hkm']['hi']:+.2f}]", "HK", f"{v['hk']['re']:+.2f} [{v['hk']['lo']:+.2f},{v['hk']['hi']:+.2f}]", "DL", f"{v['dl']['re']:+.2f} [{v['dl']['lo']:+.2f},{v['dl']['hi']:+.2f}] tau {v['dl']['tau']:.2f}", "t", f"{v['t']['mean']:+.2f} [{v['t']['lo']:+.2f},{v['t']['hi']:+.2f}]")
