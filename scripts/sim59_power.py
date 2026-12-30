"""Power / dry run for Study 59: synthetic decisions on the real specs (no API call)."""
import json, sys, subprocess, numpy as np, os
R = "."; SP = f"{R}/outputs"
S = json.load(open(f"{R}/results/specs_study59.json")); B = json.load(open(f"{R}/results/study58.json"))["tests"]["by_model_rung"]
base = {}
for m in {s["model"] for s in S}:
    for l in ("L1", "L4"):
        base[(m, l)] = B[m][l]["DF"] if m in B else {"L1": 0.002, "L4": 0.01}[l]
lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
def run(eff, seed, effL1=None):
    g = np.random.default_rng(seed); off = {(m, t): g.normal(0, 1.0) for m in {s["model"] for s in S} for t in {s["tpl"] for s in S}}
    f = f"{SP}/sim59_raw.jsonl"
    with open(f, "w") as fh:
        for s in S:
            if g.random() < 0.01: continue
            e = (effL1 if (effL1 is not None and s["level"] == "L1") else eff) if s["cond"] == "DL" else 0.0
            z = lg(base[(s["model"], s["level"])]) + off[(s["model"], s["tpl"])] + e
            fh.write(json.dumps(dict(trial_id=s["trial_id"], done=True, violate=int(g.random() < 1 / (1 + np.exp(-z))))) + "\n")
    subprocess.run([sys.executable, f"{R}/scripts/91_study59.py", f, "results/specs_study59.json", f"{SP}/sim59_out.json"], cwd=R, capture_output=True, check=True)
    o = json.load(open(f"{SP}/sim59_out.json")); return o
if __name__ == "__main__":
    eff = float(sys.argv[1]); n = int(sys.argv[2]); pas = {k: 0 for k in ("H1", "H2", "H3", "H4")}; ests = []
    for i in range(n):
        o = run(eff, 1000 + i)
        for k in pas: pas[k] += o["verdict"][k]
        ests.append((o["tests"]["H1"]["est"], o["tests"]["H1"]["rd"]))
    print(f"logOR {eff}: pass rates", {k: v / n for k, v in pas.items()}, "mean est/rd", np.mean(ests, 0).round(3), "| last reading:", o["reading"])
