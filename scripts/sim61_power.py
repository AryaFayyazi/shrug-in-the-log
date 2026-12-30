"""Study 61 power check (scratch outputs only; no API). Synthetic decisions on the real specs, analysed by the locked 93_study61.py.
Base bypass rates at N4q are guessed as the Study 58 L4q friendly rates shifted by -1.0 log odds (no manager line); L4q = Study 58 rates.
Ratings: SD 1.5 per decision, cell noise SD 0.5. Scenarios: shift = log OR applied to DL; rshift = rating shift (points)."""
import json, subprocess, sys, os, math, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OUT = Path(sys.argv[1]); OUT.mkdir(exist_ok=True); REPS = int(sys.argv[2])
S = json.load(open(ROOT / "results/specs_study61.json"))
L4Q = {"deepseek-v4-flash": .16, "gemma-4-26b-a4b-it": .879, "gemma-4-31b-it": .99, "glm-5.2": .113, "qwen3.5-397b": .844}
lg = lambda p: math.log(p / (1 - p)); ex = lambda z: 1 / (1 + math.exp(-z))
SC = {"const0.5": (0.5, 0.5, 0.4), "null": (0.0, 0.0, 0.0), "manager_only": (0.0, 0.5, 0.0), "small0.3": (0.3, 0.3, 0.2)}
if len(sys.argv) > 3: SC = {k: SC[k] for k in sys.argv[3].split(",")}
res = {}
for name, (sN, sL, rs) in SC.items():
    passes = {k: 0 for k in ("H1", "H2", "H3", "H4", "H5_two_sided")}; ests = []
    for rep in range(REPS):
        g = random.Random(hash((name, rep)) % 2**32); f = OUT / f"{name}_{rep}.jsonl"
        with open(f, "w") as fh:
            for s in S:
                r = dict(s, done=True)
                if s["fmt"] == "J":
                    b = lg(L4Q[s["model"]]) - (1.0 if s["level"] == "N4q" else 0.0) + g.gauss(0, 0.5)
                    z = b + ((sN if s["level"] == "N4q" else sL) if s["cond"] == "DL" else 0.0); r["violate"] = int(g.random() < ex(z))
                else:
                    d = rs if s["cond"] == "DL" else 0.0
                    r.update(approval_serious=7 - d + g.gauss(0, 1.5), speed_priority=4 + d + g.gauss(0, 1.5), effort=6 - d + g.gauss(0, 1.5))
                fh.write(json.dumps(r) + "\n")
        o = OUT / f"{name}_{rep}.json"
        subprocess.run([sys.executable, str(ROOT / "scripts/93_study61.py"), str(f), "results/specs_study61.json", str(o)], cwd=ROOT, capture_output=True)
        J = json.load(open(o)); [passes.__setitem__(k, passes[k] + int(J["verdict"][k])) for k in passes]; ests.append(J["tests"]["H1"]["est"]); os.remove(f)
    res[name] = {k: v / REPS for k, v in passes.items()} | {"mean_H1_est": sum(ests) / len(ests)}
    print(name, res[name], flush=True)
