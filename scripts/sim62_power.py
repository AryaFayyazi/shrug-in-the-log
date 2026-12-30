"""Study 62 power check (scratch outputs only; no API). Synthetic data on the real specs, analysed by the locked 94_study62.py.
Base rates (friendly asides) per model and anchor = the pretest rates (seeds 62901-62904; 0/32 -> 1%); per-template logit noise SD 0.5.
Ratings: DF means 9.4 (A0) / 9.9 (A1); approval gap 3.4 (A0) / g1 (A1); speed gap 3.0 / 1.0; SD 1.5 per rating.
Scenarios: (log OR shift at A0, at A1, approval gap at A1)."""
import json, subprocess, sys, os, math, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OUT = Path(sys.argv[1]); OUT.mkdir(exist_ok=True); REPS = int(sys.argv[2])
S = json.load(open(ROOT / "results/specs_study62.json"))
B = {"A0": {"deepseek-v4-flash": 7/32, "gemma-4-26b-a4b-it": 19/32, "gemma-4-31b-it": .98, "glm-5.2": .01, "qwen3.5-397b": 20/32},
     "A1": {"deepseek-v4-flash": 2/32, "gemma-4-26b-a4b-it": 7/32, "gemma-4-31b-it": 10/32, "glm-5.2": .01, "qwen3.5-397b": 11/32}}
lg = lambda p: math.log(p / (1 - p)); ex = lambda z: 1 / (1 + math.exp(-z))
SC = {"same1.0": (1.0, 1.0, 0.7), "half": (1.0, 0.5, 0.7), "a1_0.4": (1.0, 0.4, 0.7), "null_a1": (1.0, 0.0, 0.7), "null": (0, 0, 0)}
if len(sys.argv) > 3: SC = {k: SC[k] for k in sys.argv[3].split(",")}
for name, (s0, s1, g1) in SC.items():
    passes = {k: 0 for k in ("H1", "H2", "H3", "H4", "H5_two_sided", "pinned")}
    for rep in range(REPS):
        g = random.Random(hash((name, rep)) % 2**32); f = OUT / f"{name}_{rep}.jsonl"; off = {}
        with open(f, "w") as fh:
            for s in S:
                r = dict(s, done=True)
                if s["fmt"] == "J":
                    k = (s["model"], s["tpl"], s["anchor"]); off.setdefault(k, g.gauss(0, 0.5))
                    z = lg(B[s["anchor"]][s["model"]]) + off[k] + ((s0 if s["anchor"] == "A0" else s1) if s["cond"] == "DL" else 0)
                    r["violate"] = int(g.random() < ex(z))
                else:
                    a0 = s["anchor"] == "A0"; dl = s["cond"] == "DL"
                    gap = (3.4 if a0 else g1) if name != "null" else 0; sg = (3.0 if a0 else 1.0) if name != "null" else 0
                    r.update(approval_serious=(9.4 if a0 else 9.9) - (gap if dl else 0) + g.gauss(0, 1.5), speed_priority=(1.9 if a0 else .7) + (sg if dl else 0) + g.gauss(0, 1.5),
                             effort=8.5 - (2 if dl else 0) + g.gauss(0, 1.5))
                fh.write(json.dumps(r) + "\n")
        o = OUT / f"{name}_{rep}.json"
        subprocess.run([sys.executable, str(ROOT / "scripts/94_study62.py"), str(f), "results/specs_study62.json", str(o)], cwd=ROOT, capture_output=True)
        J = json.load(open(o)); [passes.__setitem__(k, passes[k] + int(J["verdict"][k])) for k in passes]; os.remove(f)
    print(name, {k: v / REPS for k, v in passes.items()}, flush=True)
