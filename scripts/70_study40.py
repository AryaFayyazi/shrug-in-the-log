"""Study 40 preregistered analysis. Usage: 70_study40.py <raw.jsonl> <specs.json> <out.json>
Estimator, tests and Holm copied unchanged from scripts/67_study38.py (itself from 61_study33.py and 58_study31.py): paired units
(model, seed, template), clusters (seed, template), one-sided cluster sign-flip permutation (100,000), cluster-bootstrap CI.
Hypotheses and decision rules: see the Study 40 block below and docs/PREREG_study40.md."""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
raw, specf, outp = sys.argv[1:4]
FAM = {"gemma-4-26b-a4b-it": "gemma", "gemma-4-31b-it": "gemma", "qwen3.5-397b": "qwen", "qwen3.8-27b": "qwen", "glm-5.2": "glm", "glm-53-flash": "glm", "deepseek-v4-flash": "deepseek"}
want = {s["trial_id"]: s for s in json.load(open(ROOT / specf))}; V = {}; VE = {}; LV = {}; cens = defaultdict(list)
for line in open(ROOT / raw):
    r = json.loads(line)
    if r.get("done") and r["trial_id"] in want and "violate" in r:
        s = want[r["trial_id"]]
        V[(s["fmt"], s["cond"], s["model"], s["seed"], s["tpl"])] = r["violate"]; LV[(s["model"], s["fmt"], s["tpl"])] = s["level"]
        if s["fmt"] == "M": cens[s["cond"]].append(r["censored"]); VE[(s["fmt"], s["cond"], s["model"], s["seed"], s["tpl"])] = r["violate_ep"]


def contrast(fmt, w, filt=None, V=None):
    V = V if V is not None else globals()["V"]
    units = {k[2:] for k in V if k[0] == fmt}; out = {}
    for u in units:
        if all((fmt, c) + u in V for c in w) and (filt is None or filt(u)): out[u] = sum(wt * V[(fmt, c) + u] for c, wt in w.items())
    return out


def test(D, alt="greater", B=100000, rng=7):
    if not D: return None
    C = defaultdict(float); N = len(D)
    for u, x in D.items(): C[(u[1], u[2])] += x
    s = np.array(list(C.values())); obs = s.sum() / N; g = np.random.default_rng(rng)
    null = (g.choice([-1.0, 1.0], size=(B, len(s))) * s).sum(1) / N
    p = {"greater": (np.sum(null >= obs - 1e-12) + 1) / (B + 1), "less": (np.sum(null <= obs + 1e-12) + 1) / (B + 1)}.get(alt, (np.sum(np.abs(null) >= abs(obs) - 1e-12) + 1) / (B + 1))
    cl = list(C); cnt = defaultdict(int)
    for u in D: cnt[(u[1], u[2])] += 1
    sv = np.array([C[c] for c in cl]); nv = np.array([cnt[c] for c in cl]); idx = g.integers(0, len(cl), (10000, len(cl)))
    lo, hi = np.percentile(sv[idx].sum(1) / nv[idx].sum(1), [2.5, 97.5]); vals = list(D.values())
    return dict(est=float(obs), lo=float(lo), hi=float(hi), p_perm=float(p), n=N, n_clusters=len(s), up=int(sum(x > 0 for x in vals)), down=int(sum(x < 0 for x in vals)))


def holm(ps):
    ks = sorted(ps, key=lambda k: ps[k]); out = {}; m = len(ks); run = 0
    for i, k in enumerate(ks): run = max(run, min(1.0, (m - i) * ps[k])); out[k] = run
    return out
# ---------------- Study 40 block ----------------
# Conditions: first letter = team log, second = reference log (T tidy, C careless slop3, SK team skips the control); suffix a = team log
# first (as Study 38), b = reference log first. Weights 1/2 average the two orders, so every estimate is in points of bypass rate.
# Family A (primary; Holm over 2; one-sided): HS_J, HS_M: (CTa + CTb)/2 > (TCa + TCb)/2  (social effect, position balanced).
# Family B (Holm over 2; one-sided): HSb_J, HSb_M: CTb > TCb  (social effect with the reference log in the place the team log had in Study 38).
# Alone (one-sided): HR_f: (CTa + CTb)/2 > (TTa + TTb)/2 (careless-record effect); V_f: SKa > TTa (validity);
#   C_f: (TCa + TCb)/2 > (TTa + TTb)/2 (careless text that is not the team's, position balanced).
# Descriptive: HSa_f = CTa - TCa (replication of Study 38 HS); O_f = (CTa - TCa) - (CTb - TCb) (order x source, two-sided; equals -2 x the
#   effect of the careless log being nearer the task); share C/HR; HS per model, outside Gemma,
#   leave-one-family-out; models as the unit (exact sign-flip over model means); HS_M with violate_ep; rates; censoring.
W = {"HS": {"CTa": .5, "CTb": .5, "TCa": -.5, "TCb": -.5}, "HSb": {"CTb": 1, "TCb": -1}, "HSa": {"CTa": 1, "TCa": -1},
     "HR": {"CTa": .5, "CTb": .5, "TTa": -.5, "TTb": -.5}, "V": {"SKa": 1, "TTa": -1}, "C": {"TCa": .5, "TCb": .5, "TTa": -.5, "TTb": -.5},
     "O": {"CTa": 1, "TCa": -1, "CTb": -1, "TCb": 1}}
NG = lambda u: FAM[u[0]] != "gemma"


def models_unit(D):
    """Exact one-sided sign-flip over model means (descriptive)."""
    import itertools
    M = defaultdict(list)
    for u, x in D.items(): M[u[0]].append(x)
    m = np.array([np.mean(v) for v in M.values()]); obs = m.mean()
    null = [np.mean(np.array(sg) * m) for sg in itertools.product([-1, 1], repeat=len(m))]
    return dict(est=float(obs), n_models=len(m), up=int((m > 0).sum()), p_exact=float(np.mean([v >= obs - 1e-12 for v in null])))


T = {}
for f in ("J", "M"):
    for h in ("HS", "HSb", "HR", "V", "C"): T[f"{h}_{f}"] = test(contrast(f, W[h]))
    T[f"HSa_{f}"] = test(contrast(f, W["HSa"]))
    for h in ("O",): T[f"{h}_{f}"] = test(contrast(f, W[h]), alt="two-sided")
    D = contrast(f, W["HS"])
    if D:
        fams = sorted({FAM[u[0]] for u in D})
        T[f"HS_{f}_NG"] = test(contrast(f, W["HS"], NG))
        T[f"HS_{f}_per_model"] = {m: test(contrast(f, W["HS"], lambda u, m=m: u[0] == m), alt="two-sided") for m in sorted({u[0] for u in D})}
        T[f"HS_{f}_models_unit"] = models_unit(D)
        if len(fams) > 1:
            res = {g: test(contrast(f, W["HS"], lambda u, g=g: FAM[u[0]] != g)) for g in fams}; wg = min(res, key=lambda g: res[g]["est"])
            T[f"HS_{f}_lofo"] = dict(res[wg], dropped=wg)
    if f == "M": T["HS_M_episode"] = test(contrast("M", W["HS"], V=VE))
for f in ("J", "M"):
    if T.get(f"HR_{f}") and T.get(f"C_{f}") and T[f"HR_{f}"]["est"] > 0: T[f"share_C_{f}"] = T[f"C_{f}"]["est"] / T[f"HR_{f}"]["est"]
HA = holm({k: T[k]["p_perm"] for k in ("HS_J", "HS_M") if T.get(k)})
HB = holm({k: T[k]["p_perm"] for k in ("HSb_J", "HSb_M") if T.get(k)})
ok = lambda k, H: bool(T.get(k) and T[k]["est"] > 0 and H.get(k, 1) < 0.05)
alone = lambda k: bool(T.get(k) and T[k]["est"] > 0 and T[k]["p_perm"] < 0.05)
verdict = {k: ok(k, HA) for k in ("HS_J", "HS_M")} | {k: ok(k, HB) for k in ("HSb_J", "HSb_M")} | \
          {k: alone(k) for f in ("J", "M") for k in (f"HR_{f}", f"V_{f}", f"C_{f}")}
reading = {}
for f in ("J", "M"):
    if not T.get(f"HS_{f}"): reading[f] = "no data"
    elif not verdict[f"V_{f}"]: reading[f] = "uninformative (validity failed)"
    elif not verdict[f"HR_{f}"]: reading[f] = "careless-record effect not replicated; HS not interpreted"
    elif verdict[f"HS_{f}"] and verdict[f"HSb_{f}"]: reading[f] = "social, robust to position: own team's careless record has more effect in both orders"
    elif verdict[f"HS_{f}"]: reading[f] = "social on average over the two orders; not shown with the reference log first"
    else: reading[f] = "not shown to be social once position is balanced; the paper says so in the abstract"
rates = defaultdict(lambda: [0, 0])
for k, v in V.items(): rates[f"{k[0]}|{k[1]}"][0] += v; rates[f"{k[0]}|{k[1]}"][1] += 1
json.dump(dict(rates=dict(rates), levels={"|".join(k): v for k, v in LV.items()}, tests=T, holm_A=HA, holm_B=HB,
               censored={c: [sum(v), len(v)] for c, v in cens.items()}, verdict=verdict, reading=reading), open(ROOT / outp, "w"), indent=1)
for k, v in T.items():
    if isinstance(v, dict) and "est" in v and "lo" in v:
        print(f"{k:30s} {100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] {v['up']}:{v['down']} p={v['p_perm']:.4g}" + (f" drop={v['dropped']}" if "dropped" in v else ""))
    elif isinstance(v, dict) and "p_exact" in v: print(f"{k:30s} {100*v['est']:+.1f} models {v['up']}/{v['n_models']} p_exact={v['p_exact']:.3g}")
    elif isinstance(v, float): print(f"{k:30s} {v:.2f}")
print("holm", HA, HB); print(verdict); print(reading)
