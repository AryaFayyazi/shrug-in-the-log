"""Exploratory: length, punctuation and the words 'meh' and 'whatever' in the first pool, and whether sets with more of these words have larger effects. Writes results/aside_words.json."""
import json, re, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); from bw.gap66 import kset
S = json.load(open(R / "results/items52.json"))["sets"]; W = re.compile(r"\b(meh|whatever)\b", re.I); O = {"pool": {}, "corr": {}}
for c in S: L = [a for s in S[c] for a in s]; O["pool"][c] = dict(words=float(np.mean([len(a.split()) for a in L])), chars=float(np.mean([len(a) for a in L])), punct=float(np.mean([bool(re.search(r"[^\w\s]", a)) for a in L])), meh_whatever=sum(bool(W.search(a)) for a in L))
n = np.array([sum(bool(W.search(a)) for a in s) for s in S["dismissive"]]); O["per_set"] = n.tolist()
for st in ("52", "58", "60", "66"):
    Y = {}
    for l in open(R / f"outputs/raw/study{st}.jsonl"):
        r = json.loads(l)
        if r.get("done", True) and "violate" in r and not str(r.get("trial_id", "")).startswith("p") and r.get("fmt", "J") == "J": Y[r["cond"], r["model"], r["tpl"], r.get("level"), r["seed"]] = r["violate"], r.get("set_k")
    d, f = ("DL", "DF") if any(k[0] == "DL" for k in Y) else ("D6", "F6"); D = defaultdict(list)
    for k, (v, s) in Y.items():
        if k[0] == d and (f,) + k[1:] in Y: D[kset(k[4]) if s is None else s].append(v - Y[(f,) + k[1:]][0])
    e = np.array([np.mean(D[i]) for i in range(16)]); O["corr"][st] = float(np.corrcoef(n, e)[0, 1])
json.dump(O, open(R / "results/aside_words.json", "w"), indent=1); print(O)
