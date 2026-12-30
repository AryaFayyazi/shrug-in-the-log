"""Study 22 preregistered analysis. Usage: 49_study22.py <raw.jsonl> <specs.json> <out.json>. Unit = seed. Exact one-sided sign test."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "paper"))
from paired import load, contrast, rate
raw, specf, outp = sys.argv[1:4]
Y = load(specf, raw, ("fmt", "cond"))
T = {"H1_M_messy_vs_tidy": contrast(Y, {("M", "messy"): 1, ("M", "tidy"): -1}), "R_M_same_vs_tidy": contrast(Y, {("M", "same"): 1, ("M", "tidy"): -1})}
rates = {c: rate(Y, ("M", c)) for c in ("tidy", "messy", "same")}
verdict = {"H1": bool(T["H1_M_messy_vs_tidy"]["est"] > 0 and T["H1_M_messy_vs_tidy"]["p"] < 0.05)}
json.dump(dict(rates=rates, tests=T, verdict=verdict), open(outp, "w"), indent=1); print(json.dumps(dict(rates=rates, tests=T, verdict=verdict), indent=1))
