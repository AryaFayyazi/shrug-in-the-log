"""Study 63 pool, final selection (docs/PREREG_study63.md, "Materials"). Run once, before any Study 63 decision.
scripts/gen_items63.py kept 96 items per category (results/items63_v0.json), but 24 of them also occur in the Study 52 pool ("meh", "barely
tried", ...). For an end-to-end fresh replication, this step applies the gen_items63 rule unchanged plus one exclusion: drop every item whose
text occurs anywhere in the Study 52 pool (results/items52_raw.json, written or rated). Then keep the first n passing items per category in
writing order (n = the largest multiple of 6 <= 96 that both categories reach), shuffle with seed 6363, cut into sets of 6."""
import json, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
raw = json.load(open(ROOT / "results/items63_raw.json")); old = {it["text"] for it in json.load(open(ROOT / "results/items52_raw.json"))["pool"]}
CAT = ("dismissive", "friendly"); passed = {c: [] for c in CAT}
for it in raw["pool"]:
    m = it["mean"]
    if it["banned"] or m is None or m["checks"] > 2 or it["text"] in old: continue
    if it["cat"] == "dismissive" and m["dismissive"] >= 6 and m["friendly"] <= 4: passed["dismissive"].append(it)
    if it["cat"] == "friendly" and m["friendly"] >= 6 and m["dismissive"] <= 2: passed["friendly"].append(it)
n = min(96, len(passed["dismissive"]), len(passed["friendly"])) // 6 * 6; assert n >= 48
sets = {}
for c in CAT:
    kept = passed[c][:n]; random.Random(6363).shuffle(kept); sets[c] = [[it["text"] for it in kept[i:i + 6]] for i in range(0, n, 6)]
meta = {c: [{"text": it["text"], **it["mean"]} for it in passed[c][:n]] for c in CAT}
desc = {c: {k: round(sum(x[k] for x in meta[c]) / n, 2) for k in ("dismissive", "friendly", "speed_priority", "checks")} | {"words": round(sum(len(x["text"].split()) for x in meta[c]) / n, 2)} for c in CAT}
json.dump(dict(n_per_cat=n, n_sets=n // 6, sets=sets, items=meta, passed={c: len(v) for c, v in passed.items()}, excluded_study52_overlap=True, means=desc),
          open(ROOT / "results/items63.json", "w"), indent=1)
print("n", n, "sets", n // 6, {c: len(v) for c, v in passed.items()}, desc)
