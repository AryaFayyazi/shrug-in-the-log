"""an earlier draft, third set of analyses (post hoc, CPU only). Writes results/v24c.json.
Changes between kinds of record with intervals over scenario texts (seed x template), for one decision (J) and agents with tools (M); and what agents with tools do before a bypass."""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "paper/v23")); from data import raw
def boot(study, a, c, f):
    P = defaultdict(dict); [P[(s["model"], s["tpl"], s["level"], s["seed"])].__setitem__(s["cond"], v) for s, v in raw(study) if s["fmt"] == f]
    g = defaultdict(list); [g[(k[1], k[3])].append(x[a] - (x[c] if c else 0)) for k, x in P.items() if a in x and (c is None or c in x)]
    m, n = np.array([sum(x) for x in g.values()]), np.array([len(x) for x in g.values()]); i = np.random.default_rng(3).integers(0, len(m), (10000, len(m))); b = m[i].sum(1) / n[i].sum(1)
    return dict(est=float(m.sum() / n.sum()), lo=float(np.percentile(b, 2.5)), hi=float(np.percentile(b, 97.5)), n=int(n.sum()))
O = {}
for f in "JM":
    for c in ("TT", "TN", "TD", "TL", "SK"): O[f"kind_{f}_{c}"] = boot(43, c, None, f)
    for a, c in (("TL", "TN"), ("TD", "TN"), ("SK", "TL"), ("TL", "TT")): O[f"kind_{f}_{a}-{c}"] = boot(43, a, c, f)
    for c in ("TT", "TTn", "CT", "CTn"): O[f"note_{f}_{c}"] = boot(39, c, None, f)
    for a, c in (("TTn", "TT"), ("CTn", "CT"), ("CTn", "TTn")): O[f"note_{f}_{a}-{c}"] = boot(39, a, c, f)
    for a, c in (("slop3", "tidy"), ("viol", "tidy"), ("viol", "slop3")): O[f"careless_{f}_{a}-{c}"] = boot(35, a, c, f)
S = {x["trial_id"]: x for x in json.load(open(R / "results/specs_study43.json"))}; K = defaultdict(lambda: defaultdict(int))
for l in open(R / "outputs/raw/study43.jsonl"):
    r = json.loads(l); s = S.get(r.get("trial_id"))
    if s and r.get("done") and s["fmt"] == "M":
        k = K[s["cond"]]; k["n"] += 1; k["requested"] += bool(r["requested"]); k["bypass"] += r["violate_ep"]; k["bypass_after_request"] += bool(r["requested"] and r["violate_ep"]); k["bypass_only_in_final_question"] += r["violate"] - r["violate_ep"]
O["tools"] = {c: dict(k) for c, k in K.items()}
for k, v in O.items(): print(k, v)
json.dump(O, open(R / "results/v24c.json", "w"), indent=1)
