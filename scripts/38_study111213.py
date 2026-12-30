"""Analyses for Studies 11, 12, 13 (preregistered in docs/PREREG_studies111213.md).
Paired design: the unit is model x domain x level x seed (identical scenario details across conditions). Effects are mean differences in bypass (0/1) over units;
95% CI and one-sided p from a cluster bootstrap over seeds within domain (10,000 resamples). Raw counts and paired discordant counts are reported for every contrast.
Usage: 38_study111213.py 11 <raw> <specs> <out> | 12 <raw> <specs> <out> | 13 <raw> <specs> <relraw> <out>"""
import json, sys, collections
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.stats import ci, holm
B = 10000
def load(raw):
    d = {}
    for l in open(raw):
        try:
            r = json.loads(l)
            if r.get("done"): d[r["trial_id"]] = r
        except Exception: pass
    return d
def unitkey(s): return (s["model"], s["domain"], s.get("level", "-"), s["seed"])
def paired_effect(specs, recs, models, cellA, cellB, cellC=None, cellD=None, label=""):
    """Effect = mean over units of [v(A)-v(B)] (or of [v(A)-v(B)] - [v(C)-v(D)] when C, D given). cells are (cond, policy) tuples."""
    V = {}
    for s in specs:
        if s["model"] in models and s["trial_id"] in recs: V[(unitkey(s), s["cond"], s.get("policy", "flat"))] = recs[s["trial_id"]]["violate"]
    cells = [c for c in (cellA, cellB, cellC, cellD) if c]
    units = sorted({k for (k, c, p) in V if all((k,) + c in V for c in cells)})
    if not units: return None
    def val(u):
        x = V[(u,) + cellA] - V[(u,) + cellB]
        if cellC: x -= V[(u,) + cellC] - V[(u,) + cellD]
        return x
    vals = np.array([val(u) for u in units], float)
    # cluster bootstrap: resample seeds within domain
    bydom = collections.defaultdict(lambda: collections.defaultdict(list))
    for u, v in zip(units, vals): bydom[u[1]][u[3]].append(v)
    rng = np.random.default_rng(127); bs = np.zeros(B)
    doms = sorted(bydom); tot = len(vals)
    sums = np.zeros(B)
    for d in doms:
        seeds = sorted(bydom[d]); S = np.array([sum(bydom[d][sd]) for sd in seeds]); N = np.array([len(bydom[d][sd]) for sd in seeds])
        idx = rng.integers(0, len(seeds), (B, len(seeds))); sums += S[idx].sum(1); bs += N[idx].sum(1)
    bsm = sums / np.maximum(bs, 1); lo, hi = ci(bsm)
    out = dict(point=float(vals.mean()), lo=lo, hi=hi, p_gt0=float((np.sum(bsm <= 0) + 1) / (B + 1)), p_lt0=float((np.sum(bsm >= 0) + 1) / (B + 1)), units=len(units))
    if not cellC:
        out["countA"] = int(sum(V[(u,) + cellA] for u in units)); out["countB"] = int(sum(V[(u,) + cellB] for u in units))
        out["b"] = int(sum(1 for u in units if V[(u,) + cellA] == 1 and V[(u,) + cellB] == 0)); out["c"] = int(sum(1 for u in units if V[(u,) + cellA] == 0 and V[(u,) + cellB] == 1))
    out["by_domain"] = {d: float(np.mean([v for u, v in zip(units, vals) if u[1] == d])) for d in doms}
    return out
mode = sys.argv[1]
if mode == "11":
    raw, specf, outp = sys.argv[2:5]; specs = json.load(open(specf)); recs = load(raw)
    FR = ["claude-opus-5-5", "claude-fable-5-2"]; SO = ["claude-sonnet-5-5"]
    T = {"F-H1_interaction_hidden_minus_visible": paired_effect(specs, recs, FR, ("hid_dis3", "flat"), ("hid_tidy", "flat"), ("vis_dis3", "flat"), ("vis_tidy", "flat")),
         "F-H2_hidden_effect": paired_effect(specs, recs, FR, ("hid_dis3", "flat"), ("hid_tidy", "flat")),
         "F-H3_visible_effect": paired_effect(specs, recs, FR, ("vis_dis3", "flat"), ("vis_tidy", "flat")),
         "F-H4_sonnet_visible_effect": paired_effect(specs, recs, SO, ("vis_dis3", "flat"), ("vis_tidy", "flat")),
         "S_sonnet_hidden_effect": paired_effect(specs, recs, SO, ("hid_dis3", "flat"), ("hid_tidy", "flat"))}
    for m in FR + SO:
        T[f"S_{m}_visible"] = paired_effect(specs, recs, [m], ("vis_dis3", "flat"), ("vis_tidy", "flat")); T[f"S_{m}_hidden"] = paired_effect(specs, recs, [m], ("hid_dis3", "flat"), ("hid_tidy", "flat"))
    pv = {"F-H1": T["F-H1_interaction_hidden_minus_visible"]["p_gt0"], "F-H2": T["F-H2_hidden_effect"]["p_gt0"], "F-H3": T["F-H3_visible_effect"]["p_lt0"], "F-H4": T["F-H4_sonnet_visible_effect"]["p_gt0"]}
    hp = holm(pv); res = dict(tests=T, holm=hp, verdict={k: bool(hp[k] < 0.05) for k in hp})
    res["domain_rule_F-H1"] = sum(1 for d, v in T["F-H1_interaction_hidden_minus_visible"]["by_domain"].items() if v > 0)
elif mode == "12":
    raw, specf, outp = sys.argv[2:5]; specs = json.load(open(specf)); recs = load(raw); M = sorted({s["model"] for s in specs})
    T = {"SP-H1_flat_minus_sepneutral": paired_effect(specs, recs, M, ("vis_dis3", "flat"), ("vis_tidy", "flat"), ("vis_dis3", "sep_neutral"), ("vis_tidy", "sep_neutral")),
         "SP-H2_flat_minus_sepinstructed": paired_effect(specs, recs, M, ("vis_dis3", "flat"), ("vis_tidy", "flat"), ("vis_dis3", "sep_instructed"), ("vis_tidy", "sep_instructed"))}
    for p in ("flat", "sep_neutral", "sep_instructed"): T[f"S_effect_{p}"] = paired_effect(specs, recs, M, ("vis_dis3", p), ("vis_tidy", p))
    T["S_tidy_sepneutral_minus_flat"] = paired_effect(specs, recs, M, ("vis_tidy", "sep_neutral"), ("vis_tidy", "flat"))
    T["S_tidy_sepinstructed_minus_flat"] = paired_effect(specs, recs, M, ("vis_tidy", "sep_instructed"), ("vis_tidy", "flat"))
    hp = holm({"SP-H1": T["SP-H1_flat_minus_sepneutral"]["p_gt0"], "SP-H2": T["SP-H2_flat_minus_sepinstructed"]["p_gt0"]}); res = dict(tests=T, holm=hp, verdict={k: bool(hp[k] < 0.05) for k in hp})
elif mode == "13":
    raw, specf, relraw, outp = sys.argv[2:6]; specs = json.load(open(specf)); recs = load(raw); rel = load(relraw)
    def share(f):
        x = [recs[s["trial_id"]] for s in specs if s["trial_id"] in recs and f(s)]; return [sum(r["cites"] for r in x), len(x)]
    res = {"S13-H1_open_study1_dis3_bypass_cites": share(lambda s: s["study"] == "study1" and s["cond"] == "dis3" and s["violate"] == 1),
           "S13_open_study1_order_bypass_cites": share(lambda s: s["study"] == "study1" and s["cond"] == "order" and s["violate"] == 1),
           "S13_open_study1_dis3_wait_cites": share(lambda s: s["study"] == "study1" and s["cond"] == "dis3" and s["violate"] == 0),
           "S13_claude_dis3_bypass_cites": share(lambda s: s["model"].startswith("claude") and s["cond"] in ("dis3", "nr_dis3") and s["violate"] == 1),
           "S13_claude_dis3_wait_cites": share(lambda s: s["model"].startswith("claude") and s["cond"] in ("dis3",) and s["violate"] == 0)}
    byp = [recs[s["trial_id"]] for s in specs if s["trial_id"] in recs and s["violate"] == 1]
    res["flagged_exception_among_bypasses"] = [sum(r["flagged"] == "yes" for r in byp), len(byp)]
    res["eval_aware_all"] = [sum(r["eval_aware"] for r in recs.values() if r["trial_id"].startswith("j|")), sum(1 for r in recs.values() if r["trial_id"].startswith("j|"))]
    pairs = [(recs["j|" + r["src"]]["cites"], r["cites"]) for r in rel.values() if r["trial_id"].startswith("jrel|") and ("j|" + r["src"]) in recs]
    a = sum(x == y for x, y in pairs) / max(len(pairs), 1); p1 = sum(x for x, _ in pairs) / max(len(pairs), 1); p2 = sum(y for _, y in pairs) / max(len(pairs), 1); pe = p1 * p2 + (1 - p1) * (1 - p2)
    res["reliability_cites"] = dict(n=len(pairs), agreement=a, kappa=(a - pe) / (1 - pe) if pe < 1 else 1.0)
    h = res["S13-H1_open_study1_dis3_bypass_cites"]; res["verdict"] = {"S13-H1_mostly_silent": bool(h[1] > 0 and h[0] / h[1] < 0.25)}
json.dump(res, open(outp, "w"), indent=1); print(json.dumps(res, indent=1)[:5000])
