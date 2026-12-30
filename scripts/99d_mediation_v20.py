"""Post hoc check for an earlier draft (review AD, W3/Q4): does a model's drop in rated approval seriousness (or rise in rated speed
priority) after dismissive asides track its bypass effect? Points = (model, arm) over Experiments 40 (no manager), 41 (A0, A1) and
43 (A0, AP, AB); each model rated the same records itself. Spearman correlation over all points and within models (arm effects
demeaned per model). Output: results/mediation_v20.json."""
import json, pathlib

R = pathlib.Path(__file__).resolve().parent.parent
T = {s: json.load(open(R / f"results/study{s}.json"))["tests"] for s in (61, 62, 64)}
pts = []
for m, rr in T[61]["ratings_by_model"].items():
    if m in T[61]["by_model"]:
        pts.append((m, "E40", T[61]["by_model"][m]["N4q"]["est"], -rr["approval_serious"]["est"], rr["speed_priority"]["est"]))
for s, arms, ex in ((62, ("A0", "A1"), "E41"), (64, ("A0", "AP", "AB"), "E43")):
    for m, rr in T[s]["ratings_by_model"].items():
        if m not in T[s]["by_model"]: continue
        for a in arms:
            pts.append((m, f"{ex}-{a}", T[s]["by_model"][m][a]["est"], -rr[a]["approval_serious"]["est"], rr[a]["speed_priority"]["est"]))


def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2
        i = j + 1
    return r


def pearson(x, y):
    n = len(x); mx = sum(x) / n; my = sum(y) / n
    sx = sum((a - mx) ** 2 for a in x) ** .5; sy = sum((b - my) ** 2 for b in y) ** .5
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy)


def spear(x, y): return pearson(rank(x), rank(y))


def perm_p(x, y, f, n=20000):
    import random; rnd = random.Random(7); obs = f(x, y); c = 0
    for _ in range(n):
        yy = y[:]; rnd.shuffle(yy); c += abs(f(x, yy)) >= abs(obs)
    return c / n


y = [p[2] for p in pts]; a = [p[3] for p in pts]; s = [p[4] for p in pts]
def demean(v):
    ms = {}
    for p, x in zip(pts, v): ms.setdefault(p[0], []).append(x)
    return [x - sum(ms[p[0]]) / len(ms[p[0]]) for p, x in zip(pts, v)]
out = dict(n=len(pts), approval_drop=dict(rho=spear(a, y), p=perm_p(a, y, spear)), speed_rise=dict(rho=spear(s, y), p=perm_p(s, y, spear)),
           within_approval=dict(r=pearson(demean(a), demean(y)), p=perm_p(demean(a), demean(y), pearson)),
           within_speed=dict(r=pearson(demean(s), demean(y)), p=perm_p(demean(s), demean(y), pearson)), points=pts)
json.dump(out, open(R / "results/mediation_v20.json", "w"), indent=1)
print({k: v for k, v in out.items() if k != "points"})
