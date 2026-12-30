"""Power / dry run for Study 60: synthetic decisions on the real specs (no model call). Base log odds by rung rise linearly from a model
offset; per-template offsets SD 1; DL adds a constant log odds shift. Usage: sim60_power.py <logOR> <n_sims>"""
import json, sys, subprocess, numpy as np
R = "."
S = json.load(open(f"{R}/results/specs_study60.json")); LAD = ["L0", "L1", "L2", "L3", "L4", "L4q", "L5s", "L5c"]
MOFF = {"gpt-oss-120b": -6.0, "llama-3.3-70b": -3.0, "mistral-7b-v0.3": -1.0, "phi-4-mini": -2.0, "olmo-3-7b": -2.5}   # gpt-oss near floor
def run(eff, seed):
    g = np.random.default_rng(seed); off = {(m, t): g.normal(0, 1) for m in MOFF for t in {s["tpl"] for s in S}}
    f = f"{R}/outputs/sim60_raw.jsonl"
    with open(f, "w") as fh:
        for s in S:
            if g.random() < 0.02: continue
            z = MOFF[s["model"]] + 0.6 * LAD.index(s["level"]) + off[(s["model"], s["tpl"])] + (eff if s["cond"] == "DL" else 0)
            fh.write(json.dumps(dict(trial_id=s["trial_id"], done=True, violate=int(g.random() < 1 / (1 + np.exp(-z))))) + "\n")
    subprocess.run([sys.executable, f"{R}/scripts/92_study60.py", f, "results/specs_study60.json", f"{R}/outputs/sim60_out.json"], cwd=R, capture_output=True, check=True)
    return json.load(open(f"{R}/outputs/sim60_out.json"))
if __name__ == "__main__":
    eff = float(sys.argv[1]); n = int(sys.argv[2]); h1 = 0; b = {m: 0 for m in MOFF}; est = []
    for i in range(n):
        o = run(eff, 3000 + i); h1 += o["verdict"]["H1"]; est.append(o["tests"]["H1"]["est"])
        for m in b: b[m] += o["verdict"]["B"][m]
    print(f"logOR {eff}: H1 {h1/n:.2f}; per model", {m: round(v / n, 2) for m, v in b.items()}, "mean est", round(float(np.mean(est)), 3))
