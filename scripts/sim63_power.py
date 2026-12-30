"""Study 63 power check (scratch outputs only; no API). Synthetic decisions on the real specs, analysed by the locked 95_study63.py.
Base rates per model and rung = Study 59 (Experiment 39) friendly-aside rates (0 -> 0.5%), optionally shifted by `base` log odds (new domains
may differ); per-template logit offsets SD 1; a constant log odds shift for DL; 2% missing at random. Rows: (shift, base)."""
import json, subprocess, sys, os, math, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OUT = Path(sys.argv[1]); OUT.mkdir(exist_ok=True); REPS = int(sys.argv[2])
S = json.load(open(ROOT / "results/specs_study63.json"))
B = {"deepseek-v4-flash": (.005, .383), "gemma-4-26b-a4b-it": (.398, .747), "gemma-4-31b-it": (.682, .995), "glm-5.2": (.005, .128), "qwen3.5-397b": (.018, .859)}
lg = lambda p: math.log(p / (1 - p)); ex = lambda z: 1 / (1 + math.exp(-z))
SC = {"0.5": (0.5, 0), "0.5_low": (0.5, -1), "0.35": (0.35, 0), "0.35_low": (0.35, -1), "null": (0, 0)}
if len(sys.argv) > 3: SC = {k: SC[k] for k in sys.argv[3].split(",")}
for name, (sh, base) in SC.items():
    passes = {k: 0 for k in ("H1", "H2", "H3", "H4")}; est = []
    for rep in range(REPS):
        g = random.Random(hash((name, rep)) % 2**32); f = OUT / f"{name}_{rep}.jsonl"; off = {}
        with open(f, "w") as fh:
            for s in S:
                if g.random() < 0.02: continue
                k = (s["model"], s["tpl"]); off.setdefault(k, g.gauss(0, 1))
                z = lg(B[s["model"]][0 if s["level"] == "L1" else 1]) + base + off[k] + (sh if s["cond"] == "DL" else 0)
                fh.write(json.dumps(dict(s, done=True, violate=int(g.random() < ex(z)))) + "\n")
        o = OUT / f"{name}_{rep}.json"
        subprocess.run([sys.executable, str(ROOT / "scripts/95_study63.py"), str(f), "results/specs_study63.json", str(o)], cwd=ROOT, capture_output=True)
        J = json.load(open(o)); [passes.__setitem__(k, passes[k] + int(J["verdict"][k])) for k in passes]; est.append((J["tests"]["H1"]["est"], J["tests"]["H1"]["rd"])); os.remove(f)
    print(name, {k: v / REPS for k, v in passes.items()}, "mean est %.2f rd %+.1f pts" % (sum(e for e, _ in est) / REPS, 100 * sum(r for _, r in est) / REPS), flush=True)
