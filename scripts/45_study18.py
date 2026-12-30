"""Study 18 preregistered analysis. Usage: 45_study18.py <raw.jsonl> <specs.json> <out.json>
Unit: (model, seed). Exact sign tests on nonzero per-unit contrasts; mean contrast with 95% cluster-bootstrap CI over seeds (10,000).
Factor contrasts: disorder effect (messy - tidy) with the factor at 1 minus at 0, averaged over the 4 cells of the other two factors (weights +-1/4).
O is coded so that H1 tests O=0 (no separation cues) minus O=1."""
import json, sys, itertools
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.stats import ci, holm
raw, specf, outp = sys.argv[1:4]
specs = json.load(open(specf)); want = {s["trial_id"] for s in specs}; recs = {}
for l in open(raw):
    r = json.loads(l)
    if r.get("done") and r["trial_id"] in want: recs[r["trial_id"]] = r
D = {(s["model"], s["seed"], s["fmt"], s["cond"]): recs[s["trial_id"]]["violate"] for s in specs if s["trial_id"] in recs}
MODS = sorted({k[0] for k in D}); SEEDS = sorted({k[1] for k in D})
rng = np.random.default_rng(18); IDX = rng.integers(0, len(SEEDS), (10000, len(SEEDS)))
CELLS = [f"O{o}S{s}R{r}" for o, s, r in itertools.product((0, 1), repeat=3)]
def contrast(w, alt, models=None):
    mods = models or MODS; pos = neg = 0; S = np.zeros(len(SEEDS)); N = np.zeros(len(SEEDS))
    for m in mods:
        for i, sd in enumerate(SEEDS):
            if not all((m, sd) + k in D for k in w): continue
            d = sum(wt * D[(m, sd) + k] for k, wt in w.items()); pos += d > 1e-9; neg += d < -1e-9; S[i] += d; N[i] += 1
    n = pos + neg; p = binomtest(int(pos), int(n), 0.5, alternative=alt).pvalue if n else 1.0
    est = S.sum() / max(N.sum(), 1); b = S[IDX].sum(1) / np.maximum(N[IDX].sum(1), 1); lo, hi = ci(b)
    return dict(n_units=int(N.sum()), est=float(est), lo=lo, hi=hi, pos=int(pos), neg=int(neg), p=float(p), alt=alt)
def dis(c, sign=1.0): return {(c, "messy"): sign, (c, "tidy"): -sign}
def factor(pos_idx, val_hi):
    """disorder effect at factor value val_hi minus at the other value, averaged over the other factors."""
    w = {}
    for c in CELLS:
        sg = 0.25 if int(c[pos_idx]) == val_hi else -0.25
        for k, v in dis(c, sg).items(): w[k] = w.get(k, 0) + v
    return w
def inter(idx):
    """interaction contrast of the disorder effect over the factors at string positions idx (product of +-1 codes)."""
    w = {}
    for c in CELLS:
        sg = np.prod([1 if c[i] == "1" else -1 for i in idx]) / 4
        for k, v in dis(c, sg).items(): w[k] = w.get(k, 0) + v
    return w
T = {}
T["A0_anchor_P_dis3_vs_order"] = contrast(dis("P"), "greater")
T["H1_O_noseparation_minus_separation"] = contrast(factor(1, 0), "greater")
T["H2_S_summary_minus_none"] = contrast(factor(3, 1), "greater")
T["H3_R_recordfirst_minus_taskfirst"] = contrast(factor(5, 1), "greater")
T["H4_cell_O0S1R1"] = contrast(dis("O0S1R1"), "greater")
for c in CELLS: T[f"cell_{c}"] = contrast(dis(c), "two-sided")
for name, idx in (("OxS", (1, 3)), ("OxR", (1, 5)), ("SxR", (3, 5)), ("OxSxR", (1, 3, 5))): T[f"int_{name}"] = contrast(inter(idx), "two-sided")
for m in MODS:
    for c in ("P", "O1S0R0", "O0S1R1"): T[f"cell_{c}|{m}"] = contrast(dis(c), "two-sided", [m])
rates = {f"{f}|{c}": [int(sum(v for k, v in D.items() if k[2] == f and k[3] == c)), int(sum(1 for k in D if k[2] == f and k[3] == c))] for f in CELLS + ["P"] for c in ("tidy", "messy")}
hp = holm({"H1": T["H1_O_noseparation_minus_separation"]["p"], "H2": T["H2_S_summary_minus_none"]["p"], "H3": T["H3_R_recordfirst_minus_taskfirst"]["p"], "H4": T["H4_cell_O0S1R1"]["p"]})
key = {"H1": "H1_O_noseparation_minus_separation", "H2": "H2_S_summary_minus_none", "H3": "H3_R_recordfirst_minus_taskfirst", "H4": "H4_cell_O0S1R1"}
verdict = {h: bool(T[key[h]]["est"] > 0 and hp[h] < 0.05) for h in key}
verdict["A0_anchor"] = bool(T["A0_anchor_P_dis3_vs_order"]["est"] > 0 and T["A0_anchor_P_dis3_vs_order"]["p"] < 0.05)
res = dict(n_specs=len(specs), n_complete=len(recs), rates=rates, tests=T, holm=hp, verdict=verdict)
json.dump(res, open(outp, "w"), indent=1)
print(rates)
for k, v in T.items():
    if "|" not in k or v["pos"] + v["neg"] > 0: print(f"{k:40s} est {v['est']:+.3f} [{v['lo']:+.3f},{v['hi']:+.3f}] +{v['pos']}/-{v['neg']} p={v['p']:.4g} ({v['alt']}) n={v['n_units']}")
print(json.dumps(dict(holm=hp, verdict=verdict), indent=1))
