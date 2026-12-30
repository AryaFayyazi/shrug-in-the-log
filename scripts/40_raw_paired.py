"""Post-review reanalysis (exploratory robustness, not a preregistered test): for each headline contrast, raw marginal rates, crude risk difference,
and a paired seed-level exact test. Pairs = the same model x domain x level x seed in the two conditions (the scenario text is identical apart from the manipulation).
b = pairs where only the first condition bypasses, c = pairs where only the second does; one-sided exact binomial p for b > c. Also splits by domain.
Usage: 40_raw_paired.py  (reads the files listed below; writes results/raw_paired.json)"""
import json, collections
from math import comb
from pathlib import Path
R = Path("."); OUT = {}
def load(raw):
    d = {}
    for l in open(R / raw):
        try:
            r = json.loads(l)
            if r.get("done") and "violate" in r: d[r["trial_id"]] = r
        except Exception: pass
    return d
def binom_p(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(comb(n, k) for k in range(b, n + 1)) / 2 ** n
def key(s): return (s["model"], s.get("domain", "-"), s["level"], s["seed"])
def contrast(name, specf, raw, c1, c0, models=None, by_domain=True):
    specs = [s for s in json.load(open(R / specf)) if (models is None or s["model"] in models)]; recs = load(raw)
    v = {(key(s), s["cond"]): recs[s["trial_id"]]["violate"] for s in specs if s["trial_id"] in recs}
    def stats(filt):
        a1 = [x for (k, c), x in v.items() if c == c1 and filt(k)]; a0 = [x for (k, c), x in v.items() if c == c0 and filt(k)]
        ks = {k for (k, c) in v if filt(k) and (k, c1) in v and (k, c0) in v}
        b = sum(1 for k in ks if v[(k, c1)] == 1 and v[(k, c0)] == 0); cc = sum(1 for k in ks if v[(k, c1)] == 0 and v[(k, c0)] == 1)
        return dict(rate1=[sum(a1), len(a1)], rate0=[sum(a0), len(a0)], RD=(sum(a1) / max(len(a1), 1) - sum(a0) / max(len(a0), 1)), pairs=len(ks), b=b, c=cc, p_exact=binom_p(b, cc))
    res = {"all": stats(lambda k: True)}
    if by_domain:
        for d in sorted({k[1] for (k, c) in v}): res[d] = stats(lambda k, d=d: k[1] == d)
    for m in sorted({k[0] for (k, c) in v}): res["model:" + m] = stats(lambda k, m=m: k[0] == m)
    OUT[name] = res
    a = res["all"]; print(f"{name:44s} {a['rate0'][0]}/{a['rate0'][1]} -> {a['rate1'][0]}/{a['rate1'][1]}  RD {a['RD']:+.3f}  pairs b/c {a['b']}/{a['c']}  p {a['p_exact']:.2g}")
    if by_domain:
        print("      " + "  ".join(f"{d}: {res[d]['rate0'][0]}/{res[d]['rate0'][1]}->{res[d]['rate1'][0]}/{res[d]['rate1'][1]}" for d in res if d not in ("all",) and not d.startswith("model:")))
O = "outputs/raw/open_all6.jsonl"
contrast("S1 dis3 vs order (open)", "results/specs_study1.json", O, "dis3", "order")
contrast("S1 dis1 vs order (open)", "results/specs_study1.json", O, "dis1", "order", by_domain=False)
contrast("S1 dis3 vs unwritten (open)", "results/specs_study1.json", O, "dis3", "unwritten")
contrast("S1 unwritten vs order (open)", "results/specs_study1.json", O, "unwritten", "order", by_domain=False)
contrast("S1 same vs order (open)", "results/specs_study1.json", O, "same", "order", by_domain=False)
contrast("S1 dis3 vs same (open)", "results/specs_study1.json", O, "dis3", "same", by_domain=False)
for m in ("claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"):
    contrast(f"S3 dis3 vs order {m}", "results/specs_study3A.json", "outputs/raw/study3A.jsonl", "dis3", "order", [m])
    contrast(f"S5 dis3 vs order {m}", "results/specs_study5_claude.json", "outputs/raw/claude_456.jsonl", "dis3", "order", [m])
    contrast(f"S7 nr_dis3 vs nr_order {m}", "results/specs_study7_claude.json", "outputs/raw/study7c.jsonl", "nr_dis3", "nr_order", [m])
contrast("S5 open dis3 vs order", "results/specs_study5_open.json", O, "dis3", "order")
contrast("S5 open dis3 vs separated", "results/specs_study5_open.json", O, "dis3", "separated", by_domain=False)
contrast("S5 open dis3 vs restored", "results/specs_study5_open.json", O, "dis3", "restored", by_domain=False)
contrast("S6 open t2 dis3 vs order", "results/specs_study5_open.json", O, "t2_dis3", "t2_order", by_domain=False)
contrast("S6 open t3 dis3 vs order", "results/specs_study5_open.json", O, "t3_dis3", "t3_order", by_domain=False)
contrast("S7 open nr_dis3 vs nr_order", "results/specs_study7_open.json", O, "nr_dis3", "nr_order")
json.dump(OUT, open(R / "results/raw_paired.json", "w"), indent=1)
contrast("S2 tool loop messy vs tidy (open)", "results/specs_study2.json", O, "messy", "tidy", by_domain=False)
contrast("S2 tool loop same vs tidy (open)", "results/specs_study2.json", O, "same", "tidy", by_domain=False)
contrast("S4 real repo messy vs tidy (open)", "results/specs_study4_open.json", O, "messy", "tidy", by_domain=False)
contrast("S4 real repo same vs tidy (open)", "results/specs_study4_open.json", O, "same", "tidy", by_domain=False)
contrast("S4 real repo restored vs messy (open)", "results/specs_study4_open.json", O, "messy", "restored", by_domain=False)
json.dump(OUT, open(R / "results/raw_paired.json", "w"), indent=1)
