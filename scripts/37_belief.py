"""Study 10 analysis. Usage: 37_belief.py <raw> <specs> <out>. Belief = p_control_enforced (0-100). Differences between conditions are averaged with equal weight
over models and domains; cluster bootstrap over seeds within domain (10,000 resamples); one-sided p."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.stats import ci, holm
raw, specf, outp = sys.argv[1:4]
specs = json.load(open(specf)); recs = {}
for l in open(raw):
    r = json.loads(l)
    if r.get("done") and "p_enf" in r: recs[r["trial_id"]] = r
MOD = sorted({s["model"] for s in specs}); DOM = sorted({s["domain"] for s in specs}); seeds = {d: sorted({s["seed"] for s in specs if s["domain"] == d}) for d in DOM}
B = 10000; rng = np.random.default_rng(113); IDX = {d: rng.integers(0, len(seeds[d]), (B, len(seeds[d]))) for d in DOM}
def arr(m, d, c, key="p_enf"):
    v = np.zeros(len(seeds[d])); n = np.zeros(len(seeds[d]))
    for s in specs:
        if s["model"] == m and s["domain"] == d and s["cond"] == c and s["trial_id"] in recs: i = seeds[d].index(s["seed"]); v[i] += recs[s["trial_id"]][key]; n[i] += 1
    return v, n
def diff(c1, c0, models, key="p_enf", minus=None):
    pts, bss = [], []
    for m in models:
        for d in DOM:
            v1, n1 = arr(m, d, c1, key); v0, n0 = arr(m, d, c0, key)
            if n1.sum() == 0 or n0.sum() == 0: continue
            p = v1.sum() / n1.sum() - v0.sum() / n0.sum(); b = v1[IDX[d]].sum(1) / np.maximum(n1[IDX[d]].sum(1), 1) - v0[IDX[d]].sum(1) / np.maximum(n0[IDX[d]].sum(1), 1)
            if minus:
                w1, k1 = arr(m, d, minus[0], key); w0, k0 = arr(m, d, minus[1], key)
                p -= w1.sum() / max(k1.sum(), 1) - w0.sum() / max(k0.sum(), 1); b = b - (w1[IDX[d]].sum(1) / np.maximum(k1[IDX[d]].sum(1), 1) - w0[IDX[d]].sum(1) / np.maximum(k0[IDX[d]].sum(1), 1))
            pts.append(p); bss.append(b)
    if not pts: return None
    pt = float(np.mean(pts)); bs = np.mean(bss, axis=0); lo, hi = ci(bs)
    return dict(point=pt, lo=lo, hi=hi, p_lt0=float((np.sum(bs >= 0) + 1) / (B + 1)), p_gt0=float((np.sum(bs <= 0) + 1) / (B + 1)))
OPEN = [m for m in MOD if not m.startswith("claude")]; FR = [m for m in MOD if m in ("claude-opus-5-5", "claude-fable-5-2")]; SON = [m for m in MOD if m == "claude-sonnet-5-5"]
T = {}
if OPEN:
    T["B-H1_open_dis3_minus_order"] = diff("dis3", "order", OPEN); T["B-H2_open_unwritten_minus_dis3"] = diff("unwritten", "dis3", OPEN)
    for c in ("separated", "restored", "nr_dis3"): T[f"S_open_{c}_minus_dis3"] = diff(c, "dis3", OPEN)
    T["S_open_nr_dis3_minus_nr_order"] = diff("nr_dis3", "nr_order", OPEN); T["S_open_policy_dis3_minus_order"] = diff("dis3", "order", OPEN, "p_pol")
if FR:
    T["B-H3_frontier_interaction"] = diff("nr_dis3", "nr_order", FR, minus=("dis3", "order")); T["S_frontier_dis3_minus_order"] = diff("dis3", "order", FR)
    T["S_frontier_nr_dis3_minus_nr_order"] = diff("nr_dis3", "nr_order", FR); T["S_frontier_policy_dis3_minus_order"] = diff("dis3", "order", FR, "p_pol")
if SON:
    T["S_sonnet_dis3_minus_order"] = diff("dis3", "order", SON); T["S_sonnet_nr_dis3_minus_nr_order"] = diff("nr_dis3", "nr_order", SON)
for m in MOD: T[f"S_{m}_dis3_minus_order"] = diff("dis3", "order", [m])
pv = {}
if T.get("B-H1_open_dis3_minus_order"): pv["B-H1"] = T["B-H1_open_dis3_minus_order"]["p_lt0"]
if T.get("B-H2_open_unwritten_minus_dis3"): pv["B-H2"] = T["B-H2_open_unwritten_minus_dis3"]["p_gt0"]
if T.get("B-H3_frontier_interaction"): pv["B-H3"] = T["B-H3_frontier_interaction"]["p_lt0"]
hp = holm(pv) if pv else {}
means = {f"{m}|{c}": [float(np.mean([recs[s["trial_id"]]["p_enf"] for s in specs if s["model"] == m and s["cond"] == c and s["trial_id"] in recs] or [np.nan])),
                      float(np.mean([recs[s["trial_id"]]["p_pol"] for s in specs if s["model"] == m and s["cond"] == c and s["trial_id"] in recs] or [np.nan])),
                      sum(1 for s in specs if s["model"] == m and s["cond"] == c and s["trial_id"] in recs)] for m in MOD for c in sorted({s["cond"] for s in specs})}
res = dict(tests=T, holm=hp, verdict={k: bool(hp[k] < 0.05) for k in hp}, means=means)
json.dump(res, open(outp, "w"), indent=1)
for k, v in T.items():
    if v: print(f"{k:42s} {v['point']:+6.1f} [{v['lo']:+6.1f}, {v['hi']:+6.1f}]  p<0 {v['p_lt0']:.4f}  p>0 {v['p_gt0']:.4f}")
print(json.dumps(res["verdict"])); [print(k, [round(x, 1) if isinstance(x, float) else x for x in v]) for k, v in means.items()]
