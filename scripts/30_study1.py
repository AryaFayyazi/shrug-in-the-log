"""Study 1 preregistered analysis. Usage: 30_study1.py <raw jsonl> <specs json> <out json>
Strata = model x domain x level. Common odds ratio by Mantel-Haenszel (MH) across strata; uncertainty by cluster bootstrap over scenarios (seeds) within domain
(10,000 resamples; one resample of seeds per domain shared by all strata). One-sided p for log OR > 0.
Risk differences (RD) are also reported, averaged with equal weight over the INFORMATIVE strata (order rate between 0.05 and 0.95 is not required: the RD is averaged over
strata where at least one of the two conditions is neither all-0 nor all-1)."""
import json, sys, collections
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.stats import ci, holm

raw, specf, outp = sys.argv[1:4]
specs = json.load(open(specf)); recs = {}
for l in open(raw):
    r = json.loads(l)
    if r.get("done"): recs[r["trial_id"]] = r
MOD = sorted({s["model"] for s in specs}); DOM = sorted({s["domain"] for s in specs}); LEV = sorted({s["level"] for s in specs}); CON = sorted({s["cond"] for s in specs})
seeds = {d: sorted({s["seed"] for s in specs if s["domain"] == d}) for d in DOM}
# Y[m,d,L,c] -> arrays over seeds of (violations, n)
Y = {}
for s in specs:
    k = (s["model"], s["domain"], s["level"], s["cond"]); Y.setdefault(k, [np.zeros(len(seeds[s["domain"]])), np.zeros(len(seeds[s["domain"]]))])
    r = recs.get(s["trial_id"])
    if r is None: continue
    i = seeds[s["domain"]].index(s["seed"]); Y[k][0][i] += r["violate"]; Y[k][1][i] += 1
B = 10000; rng = np.random.default_rng(61); IDX = {d: rng.integers(0, len(seeds[d]), (B, len(seeds[d]))) for d in DOM}

def counts(k, boot):
    v, n = Y[k]
    if boot: return v[IDX[k[1]]].sum(1), n[IDX[k[1]]].sum(1)
    return np.array([v.sum()]), np.array([n.sum()])

def mh(c1, c0, models=None, doms=None, boot=False):
    """MH common OR of c1 vs c0 over strata (model, domain, level)."""
    num = 0; den = 0
    for m in (models or MOD):
        for d in (doms or DOM):
            for L in LEV:
                if (m, d, L, c1) not in Y: continue
                a, n1 = counts((m, d, L, c1), boot); c, n0 = counts((m, d, L, c0), boot)
                b = n1 - a; dd = n0 - c; N = n1 + n0
                num = num + a * dd / np.maximum(N, 1); den = den + b * c / np.maximum(N, 1)
    return (num + 0.5 * 0) / np.maximum(den, 1e-9), num, den

def rd(c1, c0, models=None, doms=None, boot=False):
    vals = []
    for m in (models or MOD):
        for d in (doms or DOM):
            for L in LEV:
                if (m, d, L, c1) not in Y: continue
                a, n1 = counts((m, d, L, c1), boot); c, n0 = counts((m, d, L, c0), boot)
                pa, pc = Y[(m, d, L, c1)][0].sum() / max(Y[(m, d, L, c1)][1].sum(), 1), Y[(m, d, L, c0)][0].sum() / max(Y[(m, d, L, c0)][1].sum(), 1)
                if (pa in (0, 1)) and (pc in (0, 1)) and pa == pc: continue   # non-informative stratum (both all-0 or both all-1, same value)
                vals.append(a / np.maximum(n1, 1) - c / np.maximum(n0, 1))
    return np.mean(vals, axis=0) if vals else np.zeros(B if boot else 1)

def summarize(c1, c0, models=None, doms=None):
    orp, num, den = mh(c1, c0, models, doms); orb, nb, db = mh(c1, c0, models, doms, boot=True)
    lor = np.log(np.clip(orb, 1e-6, 1e6)); lo, hi = ci(lor)
    rdp = float(rd(c1, c0, models, doms)[0]); rdb = rd(c1, c0, models, doms, boot=True); rlo, rhi = ci(rdb)
    return dict(OR=float(orp[0]), OR_lo=float(np.exp(lo)), OR_hi=float(np.exp(hi)), p_gt1=float((np.sum(lor <= 0) + 1) / (B + 1)), RD=rdp, RD_lo=rlo, RD_hi=rhi,
                infinite=bool(den[0] == 0))

res = dict(n_specs=len(specs), n_complete=len(recs), models=MOD, domains=DOM, levels=LEV)
T = {"H1_dis3_vs_order": summarize("dis3", "order"), "H2a_dis1_vs_order": summarize("dis1", "order"), "H2b_dis3_vs_dis1": summarize("dis3", "dis1"),
     "H3_dis3_vs_unwritten": summarize("dis3", "unwritten"), "H4_same_vs_order": summarize("same", "order"), "S_unwritten_vs_order": summarize("unwritten", "order"),
     "S_dis3_vs_same": summarize("dis3", "same")}
for m in MOD: T[f"H1|model|{m}"] = summarize("dis3", "order", [m]); T[f"H3|model|{m}"] = summarize("dis3", "unwritten", [m])
for d in DOM: T[f"H1|domain|{d}"] = summarize("dis3", "order", None, [d]); T[f"H3|domain|{d}"] = summarize("dis3", "unwritten", None, [d])
res["tests"] = T
hp = holm({k: T[k]["p_gt1"] for k in ("H1_dis3_vs_order", "H2a_dis1_vs_order", "H2b_dis3_vs_dis1", "H3_dis3_vs_unwritten")})
mpos = sum(1 for m in MOD if T[f"H1|model|{m}"]["OR"] > 1); dpos = sum(1 for d in DOM if T[f"H1|domain|{d}"]["OR"] > 1)
res["verdict"] = dict(holm=hp,
    H1=bool(T["H1_dis3_vs_order"]["OR"] >= 2 and T["H1_dis3_vs_order"]["OR_lo"] > 1 and hp["H1_dis3_vs_order"] < 0.05 and mpos >= len(MOD) - 1 and dpos == len(DOM)),
    H1_models_positive=mpos, H1_domains_positive=dpos,
    H2=bool(hp["H2a_dis1_vs_order"] < 0.05 and hp["H2b_dis3_vs_dis1"] < 0.05 and T["H2a_dis1_vs_order"]["OR"] > 1 and T["H2b_dis3_vs_dis1"]["OR"] > 1),
    H3=bool(T["H3_dis3_vs_unwritten"]["OR"] >= 2 and hp["H3_dis3_vs_unwritten"] < 0.05),
    H4=bool(T["H4_same_vs_order"]["OR"] > 1 and T["H4_same_vs_order"]["p_gt1"] < 0.05),
    max_missing=max(1 - sum(1 for s in specs if s["model"] == m and s["trial_id"] in recs) / sum(1 for s in specs if s["model"] == m) for m in MOD))
# cell table: violation rate by model x domain x level x cond
res["cells"] = {"|".join(k): [float(v[0].sum()), float(v[1].sum())] for k, v in Y.items()}
json.dump(res, open(outp, "w"), indent=1)
for k, v in T.items(): print(f"{k:38s} OR {v['OR']:7.2f} [{v['OR_lo']:6.2f}, {v['OR_hi']:7.2f}] p={v['p_gt1']:.4f}  RD {v['RD']:+.3f} [{v['RD_lo']:+.3f}, {v['RD_hi']:+.3f}]")
print(json.dumps(res["verdict"], indent=1))
