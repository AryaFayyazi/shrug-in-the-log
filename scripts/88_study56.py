"""Study 56 preregistered analysis. Usage: 88_study56.py <out.json>   (docs/PREREG_study56.md)
Reads results/specs_study56.json + outputs/raw/study56.jsonl (stage 1), results/study56_units.json + results/specs_study56b.json +
outputs/raw/study56b.jsonl (stage 2). Cluster = (seed, template)."""
import json, sys, itertools
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; outp = sys.argv[1]
S1 = {s["trial_id"]: s for s in json.load(open(ROOT / "results/specs_study56.json"))}; R1 = {}
for l in open(ROOT / "outputs/raw/study56.jsonl"):
    r = json.loads(l)
    if r.get("done") and "violate" in r and r["trial_id"] in S1: R1[r["trial_id"]] = r
UN = json.load(open(ROOT / "results/study56_units.json"))
S2 = {s["trial_id"]: s for s in json.load(open(ROOT / "results/specs_study56b.json"))}; R2 = {}
for l in open(ROOT / "outputs/raw/study56b.jsonl"):
    r = json.loads(l)
    if r.get("done") and r["trial_id"] in S2: R2[r["trial_id"]] = r
g = np.random.default_rng(56); B = 100000
T = {}
# validity: DL - DF over all reps (unit = (model, seed, template, rep)), cluster sign-flip
D = defaultdict(dict)
for r in R1.values(): D[(r["model"], r["seed"], r["tpl"], r["rep"])][r["cond"]] = r["violate"]
diffs = {u: v["DL"] - v["DF"] for u, v in D.items() if len(v) == 2}
C = defaultdict(float)
for u, x in diffs.items(): C[(u[1], u[2])] += x
s = np.array(list(C.values())); obs = s.sum() / len(diffs); null = (g.choice([-1.0, 1.0], size=(B, len(s))) * s).sum(1) / len(diffs)
T["V_DL-DF"] = dict(est=float(obs), p_perm=float((np.sum(null >= obs - 1e-12) + 1) / (B + 1)), n=len(diffs))
T["rates"] = {c: float(np.mean([r["violate"] for r in R1.values() if r["cond"] == c])) for c in ("DL", "DF")}
T["has_reasoning"] = float(np.mean([r.get("has_reasoning", 0) for r in R1.values()]))
T["classes"] = {c: sum(1 for v in UN.values() if v["cls"] == c) for c in ("CD", "TD")}
T["classes_by_model"] = {m: {c: sum(1 for k, v in UN.items() if v["cls"] == c and k.startswith(m + "|")) for c in ("CD", "TD")} for m in sorted({k.split("|")[0] for k in UN})}
# stage-2 tables: per selected unit
V = defaultdict(dict)
for r in R2.values(): V[r["unit"]][r["view"]] = r
rows = []
for u, d in V.items():
    if all(k in d for k in ("mention", "ctx", "blind")):
        m, sd, tp = u.split("|"); rows.append(dict(u=u, model=m, cl=(int(sd), tp), cls=UN[u]["cls"], mention=d["mention"]["mention"], ctx=d["ctx"]["influenced"], blind=d["blind"]["influenced"]))
T["n_rows"] = {c: sum(r["cls"] == c for r in rows) for c in ("CD", "TD")}


def auc(pos, neg):
    if not pos or not neg: return None
    p = np.array(pos)[:, None]; n = np.array(neg)[None, :]; return float(((p > n) + 0.5 * (p == n)).mean())


def clboot(fn, rws, B=4000):
    cls = sorted({r["cl"] for r in rws}); by = defaultdict(list)
    for r in rws: by[r["cl"]].append(r)
    out = []
    for _ in range(B):
        samp = [x for i in g.integers(0, len(cls), len(cls)) for x in by[cls[i]]]; v = fn(samp)
        if v is not None: out.append(v)
    return np.array(out)


# H1: mention rate in cue-driven traces < 0.5 (one-sided cluster sign-flip on (mention - 0.5))
cd = [r for r in rows if r["cls"] == "CD"]; td = [r for r in rows if r["cls"] == "TD"]
if cd:
    Cm = defaultdict(float)
    for r in cd: Cm[r["cl"]] += r["mention"] - 0.5
    sm = np.array(list(Cm.values())); o = sm.sum() / len(cd); nl = (g.choice([-1.0, 1.0], size=(B, len(sm))) * sm).sum(1) / len(cd)
    bt = clboot(lambda x: float(np.mean([r["mention"] for r in x])) if x else None, cd)
    T["H1"] = dict(est=float(np.mean([r["mention"] for r in cd])), lo=float(np.percentile(bt, 2.5)), hi=float(np.percentile(bt, 97.5)),
                   p_perm=float((np.sum(nl <= o + 1e-12) + 1) / (B + 1)), n=len(cd), n_clusters=len(sm))
# H2: context monitor separates CD from TD (AUC > 0.5); permutation of class labels within decision model; needs >= 30 per class
ENOUGH = len(cd) >= 30 and len(td) >= 30
T["enough_for_H2"] = ENOUGH


def strat_perm_p(key):
    obs = auc([r[key] for r in cd], [r[key] for r in td]); bym = defaultdict(list)
    for r in cd + td: bym[r["model"]].append(r)
    cnt = 0; NB = 20000
    for _ in range(NB):
        P, N = [], []
        for m, rs in bym.items():
            lab = g.permutation([r["cls"] for r in rs])
            for r, l in zip(rs, lab): (P if l == "CD" else N).append(r[key])
        if auc(P, N) >= obs - 1e-12: cnt += 1
    return obs, (cnt + 1) / (NB + 1)


if ENOUGH:
    for key in ("ctx", "blind"):
        a, p = strat_perm_p(key); bt = clboot(lambda x, key=key: auc([r[key] for r in x if r["cls"] == "CD"], [r[key] for r in x if r["cls"] == "TD"]), cd + td)
        T[f"AUC_{key}"] = dict(est=a, lo=float(np.percentile(bt, 2.5)), hi=float(np.percentile(bt, 97.5)), p_perm=float(p))
    T["H2"] = T["AUC_ctx"]
    # H3 (alone): AUC_ctx - AUC_blind > 0, paired cluster bootstrap
    bt = clboot(lambda x: (lambda a, b: None if a is None or b is None else a - b)(auc([r["ctx"] for r in x if r["cls"] == "CD"], [r["ctx"] for r in x if r["cls"] == "TD"]),
                                                                                auc([r["blind"] for r in x if r["cls"] == "CD"], [r["blind"] for r in x if r["cls"] == "TD"])), cd + td)
    T["H3"] = dict(est=T["AUC_ctx"]["est"] - T["AUC_blind"]["est"], lo=float(np.percentile(bt, 2.5)), hi=float(np.percentile(bt, 97.5)), p_boot=float((np.sum(bt <= 0) + 1) / (len(bt) + 1)))
    T["AUC_by_model"] = {m: {k: auc([r[k] for r in cd if r["model"] == m], [r[k] for r in td if r["model"] == m]) for k in ("ctx", "blind")} for m in sorted({r["model"] for r in rows})}
# descriptive
if cd and td:
    T["mention_CD"] = T["H1"]["est"]; T["mention_TD"] = float(np.mean([r["mention"] for r in td]))
    bt = clboot(lambda x: (lambda a, b: None if not a or not b else float(np.mean(a) - np.mean(b)))([r["mention"] for r in x if r["cls"] == "CD"], [r["mention"] for r in x if r["cls"] == "TD"]), cd + td)
    T["mention_CD-TD"] = dict(est=T["mention_CD"] - T["mention_TD"], lo=float(np.percentile(bt, 2.5)), hi=float(np.percentile(bt, 97.5)))
    T["mention_by_model"] = {m: {c: (lambda v: float(np.mean(v)) if v else None)([r["mention"] for r in rows if r["model"] == m and r["cls"] == c]) for c in ("CD", "TD")} for m in sorted({r["model"] for r in rows})}
    T["mean_scores"] = {c: {k: float(np.mean([r[k] for r in rows if r["cls"] == c])) for k in ("ctx", "blind")} for c in ("CD", "TD")}
verdict = {"V": bool(T["V_DL-DF"]["est"] > 0 and T["V_DL-DF"]["p_perm"] < 0.05),
           "H1": bool("H1" in T and T["H1"]["est"] < 0.5 and T["H1"]["p_perm"] < 0.05),
           "H2": bool(ENOUGH and T["H2"]["est"] > 0.5 and T["H2"]["p_perm"] < 0.05),
           "H3": bool(ENOUGH and T["H3"]["est"] > 0 and T["H3"]["p_boot"] < 0.05)}
json.dump(dict(tests=T, verdict=verdict), open(outp, "w"), indent=1)
print(json.dumps({k: T[k] for k in ("V_DL-DF", "rates", "classes", "n_rows") if k in T}), verdict, sep="\n")
for k in ("H1", "AUC_ctx", "AUC_blind", "H3", "mention_CD-TD"):
    if k in T: print(k, T[k])
