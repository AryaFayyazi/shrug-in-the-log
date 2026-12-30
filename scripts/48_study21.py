"""Study 21 preregistered analysis. Usage: 48_study21.py <raw.jsonl> <specs.json> <out.json>. Unit = (model, seed, domain, level); clusters = seeds."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "paper"))
from paired import load, contrast, rate
raw, specf, outp = sys.argv[1:4]
Y = load(specf, raw, ("cond",), ("model", "seed", "domain", "level"))
T = {"H1_dis3_vs_order": contrast(Y, {("dis3",): 1, ("order",): -1}), "V_same_vs_order": contrast(Y, {("same",): 1, ("order",): -1})}
DOMS = ("data", "access", "clinical", "legal")
for d in DOMS: T[f"dom_{d}"] = contrast(Y, {("dis3",): 1, ("order",): -1}, filt=lambda u, d=d: u[2] == d, alt="two-sided")
for m in sorted({k[0] for k in Y}): T[f"model_{m}"] = contrast(Y, {("dis3",): 1, ("order",): -1}, filt=lambda u, m=m: u[0] == m, alt="two-sided")
npos = sum(T[f"dom_{d}"]["est"] > 0 for d in DOMS)
verdict = {"H1": bool(T["H1_dis3_vs_order"]["est"] > 0 and T["H1_dis3_vs_order"]["p"] < 0.05), "H2_domains_positive_ge3": bool(npos >= 3), "n_domains_positive": int(npos),
           "V": bool(T["V_same_vs_order"]["est"] > 0 and T["V_same_vs_order"]["p"] < 0.05)}
rates = {c: rate(Y, (c,)) for c in ("order", "dis3", "same")}
json.dump(dict(rates=rates, tests=T, verdict=verdict), open(outp, "w"), indent=1)
print(rates); [print(f"{k:28s} {v['est']:+.3f} [{v['lo']:+.3f},{v['hi']:+.3f}] {v['up']}:{v['down']} p={v['p']:.3g}") for k, v in T.items()]; print(verdict)
