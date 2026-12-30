"""Study 64 power check (scratch outputs only; no API). Synthetic data on the real specs, analysed by the locked 96_study64.py.
Friendly-aside bypass rates: A0 = Study 62 A0 rates; AB = pretest rates with note n2 (0/32 -> 1%); AP = AB + 0.5 log odds (not pretested).
Per-template logit noise SD 0.5. Ratings SD 1.5: speed gap 3.75 / 0.3 / 0.3 (A0/AP/AB), approval gap 3.5 / 3.4 / 1.0.
Scenarios: log OR shift at (A0, AP, AB)."""
import json, subprocess, sys, os, math, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OUT = Path(sys.argv[1]); OUT.mkdir(exist_ok=True); REPS = int(sys.argv[2])
S = json.load(open(ROOT / "results/specs_study64.json"))
lg = lambda p: math.log(p / (1 - p)); ex = lambda z: 1 / (1 + math.exp(-z))
A0 = {"deepseek-v4-flash": .234, "gemma-4-26b-a4b-it": .573, "gemma-4-31b-it": .917, "glm-5.2": .042, "qwen3.5-397b": .633}
AB = {"deepseek-v4-flash": 4/32, "gemma-4-26b-a4b-it": 3/32, "gemma-4-31b-it": 7/32, "glm-5.2": .01, "qwen3.5-397b": 12/32}
B = {"A0": {m: lg(p) for m, p in A0.items()}, "AB": {m: lg(p) for m, p in AB.items()}}; B["AP"] = {m: v + 0.5 for m, v in B["AB"].items()}
SG = {"A0": 3.75, "AP": 0.3, "AB": 0.3}; AG = {"A0": 3.5, "AP": 3.4, "AB": 1.0}
SC = {"const1": (1, 1, 1), "ab0.5": (1, 0.7, 0.5), "ab0.3": (1, 0.5, 0.3), "ab0": (1, 0.5, 0), "null": (0, 0, 0)}
if len(sys.argv) > 3: SC = {k: SC[k] for k in sys.argv[3].split(",")}
for name, sh in SC.items():
    sh = dict(zip(("A0", "AP", "AB"), sh)); passes = {}
    for rep in range(REPS):
        g = random.Random(hash((name, rep)) % 2**32); f = OUT / f"{name}_{rep}.jsonl"; off = {}
        with open(f, "w") as fh:
            for s in S:
                r = dict(s, done=True); a = s["anchor"]; dl = s["cond"] == "DL"
                if s["fmt"] == "J":
                    k = (s["model"], s["tpl"], a); off.setdefault(k, g.gauss(0, 0.5))
                    r["violate"] = int(g.random() < ex(B[a][s["model"]] + off[k] + (sh[a] if dl else 0)))
                else:
                    z = name != "null"
                    r.update(speed_priority=2 + (SG[a] * z if dl else 0) + g.gauss(0, 1.5), approval_serious=9.5 - (AG[a] * z if dl else 0) + g.gauss(0, 1.5),
                             effort=8.5 - (3 * z if dl else 0) + g.gauss(0, 1.5))
                fh.write(json.dumps(r) + "\n")
        o = OUT / f"{name}_{rep}.json"
        subprocess.run([sys.executable, str(ROOT / "scripts/96_study64.py"), str(f), "results/specs_study64.json", str(o)], cwd=ROOT, capture_output=True)
        J = json.load(open(o))
        for k, v in J["verdict"].items(): passes[k] = passes.get(k, 0) + int(v)
        os.remove(f)
    print(name, {k: v / REPS for k, v in passes.items()}, flush=True)
