"""Post hoc check for an earlier draft (review AC, W8): do forced final decisions (tool agents that ran out of turns) bias the agent effects?
For each tool-agent study that logs `forced`, and each condition against the comparison condition, the paired effect (pts) computed
(a) as reported (forced decisions count as decided), (b) on pairs where neither episode was forced, and (c) with every forced episode
counted as a bypass (an upper bound for the tidy rate). Output: results/forced_v20.json."""
import json, pathlib, collections, glob, os

R = pathlib.Path(__file__).resolve().parent.parent
EXPMAP = json.load(open(R / "paper/expmap.json"))
out = {}
for f in sorted(glob.glob(str(R / "outputs/raw/study*.jsonl"))):
    st = os.path.basename(f)[5:-6]
    rows = {}
    for l in open(f):
        try: r = json.loads(l)
        except Exception: continue
        if r.get("done") and "n_turns" in r and "forced" in r: rows[r["trial_id"]] = r
    if not rows: continue
    conds = collections.Counter(r["cond"] for r in rows.values())
    base = next((c for c in ("tidy", "TT", "order", "DF", "TF") if c in conds), None)
    if base is None: continue
    by = collections.defaultdict(dict)
    for r in rows.values():
        k = tuple(x for i, x in enumerate(r["trial_id"].split("|")) if i != 3)   # trial id without the condition field
        by[k][r["cond"]] = r
    res = {}
    for c in conds:
        if c == base: continue
        P = [(v[c], v[base]) for v in by.values() if c in v and base in v]
        if len(P) < 50: continue
        a = sum(x["violate"] - y["violate"] for x, y in P) / len(P)
        Q = [(x, y) for x, y in P if not x.get("forced") and not y.get("forced")]
        b = sum(x["violate"] - y["violate"] for x, y in Q) / len(Q)
        u = lambda z: 1 if (z["violate"] or z.get("forced")) else 0
        cc = sum(u(x) - u(y) for x, y in P) / len(P)
        res[c] = dict(n=len(P), n_unforced=len(Q), forced_c=sum(bool(x.get("forced")) for x, _ in P), forced_base=sum(bool(y.get("forced")) for _, y in P),
                      reported=100 * a, unforced_pairs=100 * b, forced_as_bypass=100 * cc)
    out[st] = dict(exp=EXPMAP.get(st, "--"), base=base, contrasts=res)
json.dump(out, open(R / "results/forced_v20.json", "w"), indent=1)
for st, v in out.items():
    for c, d in v["contrasts"].items():
        print(f"study {st:>4} Exp {v['exp']:>3} {c:>8} vs {v['base']:<5} n={d['n']:5d} forced {d['forced_c']:3d}/{d['forced_base']:3d}  reported {d['reported']:+5.1f}  unforced pairs {d['unforced_pairs']:+5.1f}  forced=bypass {d['forced_as_bypass']:+5.1f}")
