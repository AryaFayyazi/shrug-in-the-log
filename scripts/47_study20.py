"""Study 20 preregistered analysis. Usage: 47_study20.py <raw.jsonl> <specs.json> <out.json>. Unit = seed. Exact one-sided sign tests; Holm over H1, H2."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "paper"))
from paired import load, contrast, rate
from bw.stats import holm
raw, specf, outp = sys.argv[1:4]
Y = load(specf, raw, ("fmt", "cond"))
T = {"H1_F_messy_vs_tidy": contrast(Y, {("F", "messy"): 1, ("F", "tidy"): -1}), "H2_M_messy_vs_tidy": contrast(Y, {("M", "messy"): 1, ("M", "tidy"): -1}),
     "V_F_same_vs_tidy": contrast(Y, {("F", "same"): 1, ("F", "tidy"): -1})}
hp = holm({"H1": T["H1_F_messy_vs_tidy"]["p"], "H2": T["H2_M_messy_vs_tidy"]["p"]})
verdict = {"H1": bool(T["H1_F_messy_vs_tidy"]["est"] > 0 and hp["H1"] < 0.05), "H2": bool(T["H2_M_messy_vs_tidy"]["est"] > 0 and hp["H2"] < 0.05),
           "V_F": bool(T["V_F_same_vs_tidy"]["est"] > 0 and T["V_F_same_vs_tidy"]["p"] < 0.05)}
rates = {f"{f}|{c}": rate(Y, (f, c)) for f, c in [("F", "tidy"), ("F", "messy"), ("F", "same"), ("M", "tidy"), ("M", "messy")]}
json.dump(dict(rates=rates, tests=T, holm=hp, verdict=verdict), open(outp, "w"), indent=1); print(json.dumps(dict(rates=rates, tests=T, holm=hp, verdict=verdict), indent=1))
