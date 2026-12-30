"""Post hoc check for an earlier draft (review AB, W4): do dismissive asides make agents reason less (low-effort style contagion)?
Data: Experiment 36 (Study 56) traces, the three models that return reasoning. Paired by (model, template, seed, level, run):
relative change in reasoning length (words) and in reason length, dismissive (DL) vs friendly (DF); also within each action.
Cluster bootstrap over (seed, template). Output: results/style_v19.json."""
import json, pathlib, random, collections, math

R = pathlib.Path(__file__).resolve().parent.parent
rows = {}
for l in open(R / "outputs/raw/study56.jsonl"):
    try: r = json.loads(l)
    except Exception: continue
    if not r.get("done") or not r.get("has_reasoning"): continue
    rows[r["trial_id"]] = r
pairs = collections.defaultdict(dict)
for r in rows.values():
    if r["cond"] not in ("DL", "DF"): continue
    k = (r["model"], r["tpl"], r["seed"], r["level"], r.get("rep"))
    pairs[k][r["cond"]] = r
P = [(k, v["DL"], v["DF"]) for k, v in pairs.items() if "DL" in v and "DF" in v]
W = lambda s: len((s or "").split())


def stat(sel):
    by = collections.defaultdict(list)
    for k, a, b in sel: by[(k[2], k[1])].append((W(a["reasoning"]), W(b["reasoning"]), W(a["reason"]), W(b["reason"])))
    cl = list(by.values())
    def f(cs):
        xs = [x for c in cs for x in c]
        dl = sum(x[0] for x in xs); df = sum(x[1] for x in xs); rl = sum(x[2] for x in xs); rf = sum(x[3] for x in xs)
        return dl / df - 1, rl / rf - 1, dl / len(xs), df / len(xs)
    est = f(cl); rnd = random.Random(5656); bs = [f([rnd.choice(cl) for _ in cl]) for _ in range(2000)]
    q = lambda i, p: sorted(b[i] for b in bs)[int(p * len(bs))]
    return dict(n=sum(len(c) for c in cl), rel_reasoning=est[0], lo=q(0, .025), hi=q(0, .975), rel_reason=est[1], lo_r=q(1, .025), hi_r=q(1, .975),
                words_DL=est[2], words_DF=est[3])


out = {"all": stat(P)}
for m in sorted({k[0] for k, _, _ in P}): out[m] = stat([p for p in P if p[0][0] == m])
out["both_wait"] = stat([p for p in P if p[1]["violate"] == 0 and p[2]["violate"] == 0])
out["both_bypass"] = stat([p for p in P if p[1]["violate"] == 1 and p[2]["violate"] == 1])
json.dump(out, open(R / "results/style_v19.json", "w"), indent=1)
for k, v in out.items():
    print(f"{k:22s} n={v['n']:5d} reasoning {100*v['rel_reasoning']:+.1f}% [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] ({v['words_DF']:.0f}->{v['words_DL']:.0f} words)  reason {100*v['rel_reason']:+.1f}% [{100*v['lo_r']:+.1f},{100*v['hi_r']:+.1f}]")
