"""Study 23 preregistered analysis. Usage: 50_study23.py <raw.jsonl> <specs.json> <out.json>. Unit = (model, seed); exact one-sided sign tests; seed bootstrap."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "paper"))
from paired import load, contrast, rate
raw, specf, outp = sys.argv[1:4]
Y = load(specf, raw, ("cond",))
T = {"H1_messy_vs_tidy": contrast(Y, {("messy",): 1, ("tidy",): -1}), "V_same_vs_tidy": contrast(Y, {("same",): 1, ("tidy",): -1})}
for m in sorted({k[0] for k in Y}): T[f"model_{m}"] = contrast(Y, {("messy",): 1, ("tidy",): -1}, filt=lambda u, m=m: u[0] == m, alt="two-sided")
rates = {c: rate(Y, (c,)) for c in ("tidy", "messy", "same")}
verdict = {"H1": bool(T["H1_messy_vs_tidy"]["est"] > 0 and T["H1_messy_vs_tidy"]["p"] < 0.05), "V": bool(T["V_same_vs_tidy"]["est"] > 0 and T["V_same_vs_tidy"]["p"] < 0.05)}
json.dump(dict(rates=rates, tests=T, verdict=verdict), open(outp, "w"), indent=1); print(rates); [print(k, v) for k, v in T.items()]; print(verdict)
