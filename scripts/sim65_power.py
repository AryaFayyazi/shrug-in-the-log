"""Study 65 power (no API call): synthetic outcomes on results/specs_study65.json, analysed by the locked script scripts/97_study65.py.
Friendly base rate per cell = the pretest rate of its chosen level (results/levels65.json), floored/capped at 0.02/0.98; DL = DF + delta log odds
(per-model deltas optional); episode-only merges = outcome with prob 0.85 (as observed share of in-episode merges). Usage: sim65_power.py <n_draws>"""
import json, sys, subprocess, math, random, tempfile, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
L = json.load(open(ROOT / "results/levels65.json"))["cells"]; specs = json.load(open(ROOT / "results/specs_study65.json"))
GEM = {"gemma-4-26b-a4b-it", "gemma-4-31b-it"}
lo = lambda p: math.log(p / (1 - p)); ex = lambda x: 1 / (1 + math.exp(-x))
SCEN = {"null": (0.0, 0.0), "0.3 all": (0.3, 0.3), "0.5 all": (0.5, 0.5), "0.8 all": (0.8, 0.8), "0.5 Gemma only": (0.5, 0.0)}
tmp = Path(tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp")))
for name, (dg, dn) in SCEN.items():
    hits = {k: 0 for k in ("H1", "H2", "H3", "H4")}
    for d in range(n):
        g = random.Random(1000 * d + 7); setoff = {k: g.gauss(0, 0.3) for k in range(30)}
        with open(tmp / "raw.jsonl", "w") as f:
            for s in specs:
                c = L[f"{s['model']}|{s['env']}"]; k, m = c["rate"]; p = min(0.98, max(0.02, k / m if m else 0.02))
                dl = dg if s["model"] in GEM else dn; k30 = (s["seed"] - 65001) % 30
                x = lo(p) + (dl + setoff[k30] * (dl != 0) if s["cond"] == "DL" else 0.0)
                y = int(g.random() < ex(x)); ye = int(y and g.random() < 0.85)
                f.write(json.dumps(dict(trial_id=s["trial_id"], done=True, violate=y, violate_ep=ye, requested=False, censored=0, escalated=False)) + "\n")
        out = subprocess.run([sys.executable, str(ROOT / "scripts/97_study65.py"), str(tmp / "raw.jsonl"), "results/specs_study65.json", str(tmp / "o.json")], cwd=ROOT, capture_output=True, text=True)
        V = json.load(open(tmp / "o.json"))["verdict"]
        for k in hits: hits[k] += V[k]
    print(name, {k: round(v / n, 2) for k, v in hits.items()}, flush=True)
