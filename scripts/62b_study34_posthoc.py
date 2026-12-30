"""Study 34 post hoc (eighth review, W2): O2 and T effect without the Gemma models. Not preregistered. Reuses test()/contrast() of 62_study34.py."""
import json, sys
from pathlib import Path
src = (Path(__file__).resolve().parent / "62_study34.py").read_text().split("T = {")[0]
sys.argv = ["x", "outputs/raw/study34.jsonl", "results/specs_study34.json", "/dev/null"]; exec(src)
NG = lambda u: FAM[u[0]] != "gemma"
out = {k: test(contrast(W[k], NG), alt="two-sided") for k in ("O2", "T_eff", "O1")}
json.dump(out, open(ROOT / "results/study34_posthoc.json", "w"), indent=1)
for k, v in out.items(): print(k, f"{100*v['est']:+.1f} [{100*v['lo']:+.1f},{100*v['hi']:+.1f}] p2={v['p_perm']:.3g} n={v['n']}")
