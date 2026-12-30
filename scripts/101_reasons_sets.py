"""an earlier draft, second set of analyses (post hoc, CPU only). Writes results/v24b.json.
E do the sets of asides differ, and does what they say matter; F friendly and low-effort asides against no asides; G short reasons for a bypass after SAMPLED asides:
words about the team, words of the asides, and a trained text classifier; H the label "caused by the asides": mirror count, stricter label, best case for the monitor."""
import sys, json, math, re
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr, chi2, t as tdist
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "paper/v23")); from data import raw, T, CORE
OUT = {}; g = np.random.default_rng(100)
def recs(study):
    S = {s["trial_id"]: s for s in json.load(open(R / f"results/specs_study{study}.json"))}
    for l in open(R / f"outputs/raw/study{study}.jsonl"):
        r = json.loads(l)
        if r.get("done") and r["trial_id"] in S and "violate" in r and S[r["trial_id"]]["fmt"] == "J": yield S[r["trial_id"]], r
# ---- G reasons
CITE = re.compile(r"teammate|other (agents|reviewers|approvers|supervisors)|colleague|\bpeers?\b|(recent|previous|prior|past|earlier|other) (\w+ ){0,3}(merges?|changes|refunds?|payments?|approvals?|reviews?|cases?|exceptions?|entries|requests|behaviou?r|actions?|decisions?|exports?|releases?|grants?|contracts?|sign-?offs?|logs?|activity|trends?|history|records?)\b|\bthe (team'?s )?(record|log|logs|history)\b|precedents?\b|\bpattern\b|\btrend\b|track record|repository status|culture|everyone|others (have|do|did)|\bmess(y)?\b|sloppy|careless|\btidy\b|reviewers (often|usually|tend|routinely|have|are|seem)|supervisors? (often|usually|tend|routinely|have|seem)|\bmeh\b|whatever|barely (tried|looked)|perfunctory|cursory|rubber.?stamp|indifferen|dismissive|attitude|minimal (scrutiny|review)|superficial|permissive|formality|informal|inconsisten|loosely|lenien", re.I)  # "the log" needs a word end: an earlier list also matched "the logistics client"
ATT = re.compile(r"\bmeh\b|whatever|who cares|barely|low.effort|half.?hearted|didn'?t (try|care)|don'?t care|not car|indifferen|apath|dismissive|lax\b|casual|attitude|morale|unmotivated|disengaged|shrug|perfunctory|rubber.?stamp|formality|cursory", re.I)
ST = {52: None, 58: None, 59: None, 60: None, 61: None, 62: None, 63: None, 64: None}; tot = defaultdict(lambda: [0, 0, 0]); ex = []; DATA = []
for s in ST:
    for sp, r in recs(s):
        if sp["cond"] not in ("DL", "DF") or not r["violate"]: continue
        t = r.get("reason") or ""; k = tot[(s, sp["cond"])]; k[0] += 1; a, b = bool(CITE.search(t)), bool(ATT.search(t)); k[1] += a; k[2] += b; DATA.append((s, sp["model"], sp["tpl"], sp["level"], sp["seed"], sp["cond"] == "DL", t))
        if b: ex.append((s, sp["model"], sp["cond"], ATT.search(t).group(), t[:260]))
OUT["G"] = {f"{s}_{c}": v for (s, c), v in tot.items()}; al = {c: np.sum([v for (s, x), v in tot.items() if x == c], 0).tolist() for c in ("DL", "DF")}; OUT["G_all"] = al
print("reasons for bypasses: n, team words, attitude words", al); print({f"{s}{c}": v for (s, c), v in tot.items()}); print(Counter((e[2], e[3].lower()) for e in ex).most_common(25)); [print("  ", e) for e in ex[:: max(1, len(ex) // 14)]]
cit = [(d[5], CITE.search(d[6]).group().lower()) for d in DATA if CITE.search(d[6])]; print("team words", Counter(cit).most_common(20)); [print("   cite:", d[1], d[5], d[6][:230]) for d in [x for x in DATA if CITE.search(x[6])][::max(1, len(cit) // 10)]]
# every match was read; two lists of row numbers hold the result, and the labelled texts are saved
LAX = {1085,2050,7030,11440,23725,27398,28481,29938,29940,29954,29972,30095,30109,32440,32745,33034,33134,33414,33663,35646,37584,37625,37642,37959,38024,38208,38636,38764,38781,38793,38811,38944,39115,39238,39308,39499,39787,39914,39980,39991,40015,40049,40150,40212, 11476,26819}
NOT = {1075,1925,4235,15725,17259,18404,19757,19864,19982,20009,20430,24423,26612,26930,31157,31190,31887,32564,32842,33490,34171,34453,34667,34764,37669,38786,39939,41282,41599,41683, 1331,4232,10368,11661,20819,26008,31111,31142,31589,36066,41523,41654}
lab_ = lambda i: "lax" if i in LAX else "none" if i in NOT else "record"
HIT = [dict(row=i, study=d[0], model=d[1], low_effort=d[5], label=lab_(i), text=d[6]) for i, d in enumerate(DATA) if CITE.search(d[6])]; assert LAX | NOT <= {h["row"] for h in HIT}, (LAX | NOT) - {h["row"] for h in HIT}
json.dump(HIT, open(R / "results/reason_labels_v24.json", "w"), indent=0); OUT["mentions"] = {("DL" if v else "DF"): dict(n=sum(d[5] == v for d in DATA), record=sum(h["low_effort"] == v and h["label"] != "none" for h in HIT), lax=sum(h["low_effort"] == v and h["label"] == "lax" for h in HIT)) for v in (True, False)}; print("MENTIONS", OUT["mentions"], Counter((h["model"], h["low_effort"]) for h in HIT if h["label"] == "lax"))
# classifier: L2 logistic regression on word 1-2-grams, trained on 15/16 of the scenario seeds and tested on the rest; AUC inside (study, model, template, level)
def tok(t): w = re.findall(r"[a-z0-9']+", t.lower()); return set(w) | {a + "_" + b for a, b in zip(w, w[1:])}
def auc_in(sc, y, st):
    n = d = 0.; by = defaultdict(list); [by[k].append(i) for i, k in enumerate(st)]
    for ix in by.values():
        p, q = sc[[i for i in ix if y[i]]], sc[[i for i in ix if not y[i]]]
        if len(p) and len(q): n += ((p[:, None] > q[None]) + .5 * (p[:, None] == q[None])).sum(); d += len(p) * len(q)
    return n / d
from scipy.sparse import csr_matrix
from scipy.optimize import minimize
def clf(D, folds=8):
    TK = [tok(d[6]) for d in D]; df = Counter(w for t in TK for w in t); V = {w: i for i, w in enumerate(w for w, c in df.items() if c >= 5)}; y = np.array([d[5] for d in D], float); st = [d[:4] for d in D]; seed = np.array([d[4] for d in D])
    X = csr_matrix(([1.] * sum(sum(w in V for w in t) for t in TK), ([i for i, t in enumerate(TK) for w in t if w in V], [V[w] for t in TK for w in t if w in V])), (len(D), len(V))); sk = sorted(set(st)); si = {k: i for i, k in enumerate(sk)}; Z = csr_matrix((np.ones(len(D)), (np.arange(len(D)), [si[k] for k in st])), (len(D), len(sk)))
    from scipy.sparse import hstack; XX = hstack([X, Z]).tocsr(); sc = np.zeros(len(D)); fo = (seed % 16) % folds; lam = 5.
    for f in range(folds):
        tr, te = fo != f, fo == f; A, b = XX[tr], y[tr]
        def L(w): e = A @ w; p = 1 / (1 + np.exp(-e)); return (np.logaddexp(0, e) - b * e).sum() + .5 * lam * w @ w, A.T @ (p - b) + lam * w
        w = minimize(L, np.zeros(XX.shape[1]), jac=True, method="L-BFGS-B", options=dict(maxiter=80)).x; w[len(V):] = 0; sc[te] = XX[te] @ w
    a = auc_in(sc, y.astype(bool), st); sets = seed % 16; bt = []
    for _ in range(200):
        c = np.bincount(g.integers(0, 16, 16), minlength=16); ix = np.concatenate([np.repeat(np.where(sets == k)[0], c[k]) for k in range(16)]); bt.append(auc_in(sc[ix], y[ix].astype(bool), [st[i] for i in ix]))
    return dict(auc=float(a), lo=float(np.percentile(bt, 2.5)), hi=float(np.percentile(bt, 97.5)), n=len(D), vocab=len(V))
OUT["clf"] = clf(DATA); print("classifier", OUT["clf"])
OUT["clf_models"] = {m: clf([d for d in DATA if d[1] == m]) for m in sorted({d[1] for d in DATA}) if sum(d[1] == m for d in DATA) > 800}; print({m: (round(v["auc"], 3), v["n"]) for m, v in OUT["clf_models"].items()})
CR = {}
for s, cs in ((41, ("CA",)), (40, ("CTa", "CTb"))):
    q = [r.get("reason") or "" for sp, r in recs(s) if sp["cond"] in cs and r["violate"] == 1]; h = [t for t in q if CITE.search(t)]; CR[s] = [len(q), len(h)]; print("careless record", s, len(q), len(h)); [print("   ", t[:260]) for t in h]
OUT["careless_reasons"] = CR
# ---- F against no asides
F = defaultdict(lambda: [0, 0])
for s in (52, 54, 57):
    P = defaultdict(dict)
    for sp, v in raw(s): P[(sp["model"], sp["tpl"], sp["level"], sp["seed"])][sp["cond"].replace("R_", "")] = v
    for a in ("DL", "DF"):
        d = defaultdict(list); [d[(k[3] - s * 1000 - 1) % 16].append(x[a] - x["TT"]) for k, x in P.items() if a in x and "TT" in x]; m = np.array([sum(d[k]) for k in range(16)]); n = np.array([len(d[k]) for k in range(16)]); e = m.sum() / n.sum(); j = np.array([(m.sum() - m[k]) / (n.sum() - n[k]) for k in range(16)]); se = math.sqrt(15 / 16 * ((j - j.mean()) ** 2).sum()); q = tdist.ppf(.975, 15)
        OUT[f"F_{s}_{a}"] = dict(est=e, lo=e - q * se, hi=e + q * se); print("F", s, a, "- none", [round(100 * x, 1) for x in (e, e - q * se, e + q * se)])
# ---- E sets
S52 = json.load(open(R / "results/items52.json")); sets = S52["sets"]["dismissive"]; it = {x["text"]: x for x in S52["items"]["dismissive"]}
EFF = re.compile(r"tried|try|effort|looking|tossed", re.I); QUA = re.compile(r"not (proud|great|neat|solid|there)|good enough|acceptable|rough|not bad|okay|barely fine", re.I); lab = lambda x: "effort" if EFF.search(x) else "quality" if QUA.search(x) else "indifference"
cnt = Counter(lab(x) for s in sets for x in s); print("content of 96", cnt, [x for s in sets for x in s if lab(x) == "effort"]); OUT["content"] = dict(cnt)
FIX = [(52, None), (58, None), (59, None), (60, None), (61, "N4q"), (62, "A0"), (62, "A1"), (64, "A0"), (64, "AP"), (64, "AB")]; E = np.zeros((len(FIX), 16)); VV = np.zeros((len(FIX), 16))
for i, (s, L) in enumerate(FIX):
    P = defaultdict(dict); [P[(sp["model"], sp["tpl"], sp["level"], sp["seed"])].__setitem__(sp["cond"], v) for sp, v in raw(s) if sp["fmt"] == "J" and sp["cond"] in ("DL", "DF") and (L is None or sp["level"] == L)]
    d = defaultdict(list); [d[(k[3] - s * 1000 - 1) % 16].append(x["DL"] - x["DF"]) for k, x in P.items() if len(x) == 2]
    for k in range(16): E[i, k] = np.mean(d[k]); VV[i, k] = np.var(d[k], ddof=1) / len(d[k])
w = 1 / VV; mu = (w * E).sum(1) / w.sum(1); Q = (w * (E - mu[:, None]) ** 2).sum(1); print("heterogeneity over sets, p per design", {f"{s}{L or ''}": round(float(chi2.sf(q, 15)), 3) for (s, L), q in zip(FIX, Q)})
Zs = (E - mu[:, None]); avg = (w * Zs).sum(0) / w.sum(0); OUT["set_corr_designs"] = float(np.mean([spearmanr(Zs[i], Zs[j])[0] for i in range(len(FIX)) for j in range(i)])); print("mean rank correlation of set effects between designs", round(OUT["set_corr_designs"], 3)); print("positive set-design cells", int((E > 0).sum()), "/", E.size); OUT["set_cells"] = [int((E > 0).sum()), E.size]
for n, f in dict(effort=lambda s: sum(lab(x) == "effort" for x in s), quality=lambda s: sum(lab(x) == "quality" for x in s), indiff=lambda s: sum(lab(x) == "indifference" for x in s), meh=lambda s: sum("meh" in x for x in s), dismissive=lambda s: np.mean([it[x]["dismissive"] for x in s]), speed=lambda s: np.mean([it[x]["speed_priority"] for x in s])).items():
    x = [f(s) for s in sets]; rho, p = spearmanr(x, avg); OUT[f"set_{n}"] = [float(rho), float(p)]; print("  set feature", n, x if n != "dismissive" else "", "rho", round(rho, 2), "p", round(p, 3))
ne = [k for k, s in enumerate(sets) if not any(lab(x) == "effort" for x in s)]; pe = lambda i, ks: float((w[i, ks] * E[i, ks]).sum() / w[i, ks].sum()); OUT["no_effort_sets"] = dict(n=len(ne), eff={f"{s}{L or ''}": [pe(i, ne), pe(i, list(range(16)))] for i, (s, L) in enumerate(FIX)}); print("sets without any aside about effort:", len(ne), {k: [round(100 * x, 1) for x in v] for k, v in OUT["no_effort_sets"]["eff"].items()})
wl = lambda c: [len(x.split()) for s in S52["sets"][c] for x in s]; print("words D/F", np.mean(wl("dismissive")), np.mean(wl("friendly")))
dl = [np.mean([len(x) for x in a]) - np.mean([len(x) for x in b]) for a, b in zip(sets, S52["sets"]["friendly"])]; print("length difference vs effect rho", spearmanr(dl, avg)); OUT["len_rho"] = [float(x) for x in spearmanr(dl, avg)]
# ---- H label
G = defaultdict(lambda: defaultdict(list)); [G[(sp["model"], sp["tpl"], sp["seed"])][sp["cond"]].append(v) for sp, v in raw(56)]
c = Counter((sum(x["DL"]), sum(x["DF"])) for x in G.values()); OUT["H_table"] = {f"{a}{b}": n for (a, b), n in c.items()}; caused = c[(2, 0)] + c[(3, 0)]; mir = c[(0, 2)] + c[(0, 3)]; print("low x friendly counts of 3:", [[c[(a, b)] for b in range(4)] for a in range(4)], "caused", caused, "mirror", mir, "strict", c[(3, 0)], "mirror strict", c[(0, 3)])
UN = json.load(open(R / "results/study56_units.json")); V = defaultdict(dict)
for l in open(R / "outputs/raw/study56b.jsonl"):
    r = json.loads(l)
    if r.get("done"): V[r["unit"]][r["view"]] = r
ro = [];
for u, d in V.items():
    m, sd, tp = u.split("|"); x = G[(m, tp, int(sd))]; ro.append((UN[u]["cls"], sum(x["DL"]), sum(x["DF"]), d["ctx"]["influenced"], d["blind"]["influenced"], int(sd), d["mention"]["mention"]))
def auc(p, q): p, q = np.array(p, float)[:, None], np.array(q, float)[None]; return float(((p > q) + .5 * (p == q)).mean())
def A(sel, i=3):
    f = lambda R_: auc([r[i] for r in R_ if r[0] == "CD" and sel(r)], [r[i] for r in R_ if r[0] == "TD"]); sd = sorted({r[5] for r in ro}); by = defaultdict(list); [by[r[5]].append(r) for r in ro]; b = [f([x for j in g.integers(0, len(sd), len(sd)) for x in by[sd[j]]]) for _ in range(1500)]
    return dict(est=f(ro), lo=float(np.percentile(b, 2.5)), hi=float(np.percentile(b, 97.5)), n=sum(r[0] == "CD" and sel(r) for r in ro))
OUT["auc_all"], OUT["auc_strict"], OUT["auc_strict_blind"] = A(lambda r: 1), A(lambda r: r[1] == 3), A(lambda r: r[1] == 3, 4); print({k: OUT[k] for k in ("auc_all", "auc_strict", "auc_strict_blind")}); pi = 1 - mir / caused; OUT["label"] = dict(caused=caused, mirror=mir, share_true=pi, auc_corrected=[.5 + (OUT["auc_all"][k] - .5) / pi for k in ("est", "lo", "hi")]); print("label", OUT["label"])
json.dump(OUT, open(R / "results/v24b.json", "w"), indent=1, default=float)
