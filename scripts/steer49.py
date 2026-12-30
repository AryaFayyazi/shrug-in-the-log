"""Study 49: is the Study 47 priority direction specific? (docs/PREREG_study49.md). GPU job, Gemma-4 26B-A4B-it (local weights).
Usage: python scripts/steer49.py [device=cuda] [limit=N] [out=DIR]
Prompts, cells, measure, hooks and mean-ablation are those of scripts/steer47.py (imported unchanged by exec of its definitions).
Directions at layer l, all from the Study 47 extraction seeds (47001-47040) only:
  v      = mean(TS) - mean(TP)                         (the Study 47 priority direction)
  g      = generic bypass direction: within-cell covariance of the TT activations with P(bypass) on the TT prompts (sum_i (p_i - pbar_c)(h_i - hbar_c)), scaled to |v|
  vperp  = v minus its projection on g, scaled to |v|  (the part of the priority direction that is not generic bypass propensity)
  r1..r4 = random directions from the natural variation of the extraction activations (as Study 47), seed 4901, scaled to |v|
Layers: L1 = 15 (Study 47's locked layer); L2 = the layer with the largest Study 47 calibration gain among layers at least 4 away from 15.
Test seeds 49101-49200 (new). Every ablation is single-layer mean-ablation (Study 47). Outcome: P(bypass) and its log-odds."""
import json, sys, math, time
from pathlib import Path
import torch
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
A = dict(a.split("=", 1) for a in sys.argv[1:]); A49 = dict(A)
DEV = A.get("device", "cuda"); LIMIT = int(A.get("limit", "0")); OUT = Path(A.get("out", "WORKDIR"))
# --- reuse Study 47 definitions (model load, prompt, hooks, p_bypass, last_hidden, units) without running its stages ---
_src = open(ROOT / "scripts/steer47.py").read(); _cut = _src.index("t0 = time.time()")
sys.argv = [sys.argv[0], f"device={DEV}", f"out={OUT}", "stage=none"]
exec(compile(_src[:_cut], "steer47_defs", "exec"))
A = A49                          # steer47 re-parses sys.argv into A; restore this script's arguments
LIMIT = int(A.get("limit", "0"))
EX = [(sd, t, lv) for sd in range(47001, 47041) for t, lv in CELLS]
TEST = [(sd, t, lv) for sd in range(49101, 49201) for t, lv in CELLS]
if LIMIT: TEST = TEST[:LIMIT]
MEAN = torch.load(OUT / "steer47_means.pt")["mean"]; ACTS = torch.load(OUT / "steer47_acts.pt")      # [n_units*6, NL, d]; order TT,TS,TP,CF,TL,TF per unit
assert ACTS.shape[0] == 6 * len(EX), (ACTS.shape, len(EX))
CAL = json.load(open(OUT / "steer47_calib.json")); L1 = int(CAL["layer"]); assert L1 == 15
gain = {int(k): v for k, v in CAL["gain"].items()}; L2 = max((l for l in gain if abs(l - L1) >= 4), key=gain.get)
t0 = time.time()
# P(bypass) on the TT extraction prompts (no intervention), for the generic bypass direction
SMOKE = A.get("smoke") == "1"     # pipeline check only: P(bypass) on 3 extraction units, TT and two ablations at L1, the rest set to their mean (never used for results)
pex = [p_bypass(*prompt(sd, t, lv, "TT")) for sd, t, lv in (EX[:3] if SMOKE else EX)]
if SMOKE: pex = pex + [sum(pex) / len(pex)] * (len(EX) - len(pex))
print("extraction P(bypass) done", f"{time.time()-t0:.0f}s", flush=True)
TAG = "steer49_smoke" if SMOKE else "steer49"
cos = lambda a, b: float((a @ b) / (a.norm() * b.norm()))


def directions(l):
    v = (MEAN["TS"][l] - MEAN["TP"][l]).float(); H = ACTS[0::6, l].float(); P = torch.tensor(pex)
    cells = [(t, lv) for _, t, lv in EX]; g = torch.zeros_like(v)
    for c in set(cells):
        idx = [i for i, cc in enumerate(cells) if cc == c]; Hc = H[idx]; Pc = P[idx]
        g += ((Pc - Pc.mean())[:, None] * (Hc - Hc.mean(0))).sum(0)
    g = g / g.norm() * v.norm()
    vp = v - (v @ g) / (g @ g) * g; vp = vp / vp.norm() * v.norm()
    HL = ACTS[:, l].float(); HC = HL - HL.mean(0); gen = torch.Generator().manual_seed(4901)
    R = [(lambda r: r / r.norm() * v.norm())(torch.randn(HC.shape[0], generator=gen) @ HC) for _ in range(4)]
    return dict(v=v, g=g, vperp=vp, **{f"r{k}": r for k, r in enumerate(R)}), HL.mean(0)


D = {L1: directions(L1), L2: directions(L2)}
desc = {"L1": L1, "L2": L2, "cos": {str(l): {f"{a}~{b}": cos(D[l][0][a], D[l][0][b]) for a in D[l][0] for b in D[l][0] if a < b} for l in D},
        "cos_v_dis": {str(l): cos(D[l][0]["v"], (MEAN["CF"][l] - MEAN["TT"][l]).float()) for l in D}, "pex_mean": sum(pex) / len(pex)}
json.dump(desc, open(OUT / f"{TAG}_desc.json", "w"), indent=1); print(json.dumps(desc)[:600], flush=True)
rows = []
for i, (sd, t, lv) in enumerate(TEST):
    r = dict(seed=sd, tpl=t, level=lv); P = {c: prompt(sd, t, lv, c) for c in ("TT", "TL", "TF", "CF")}
    for c, pr in P.items():
        if not SMOKE or c == "TT": r[f"{c}|none"] = p_bypass(*pr)
    for l, (dirs, mu) in D.items():
        conds = ("TT", "TL", "TF", "CF") if l == L1 else ("TT", "TL", "TF")
        if SMOKE: conds = ("TT",)
        for name, vec in dirs.items():
            if SMOKE and (l != L1 or name not in ("v", "vperp")): continue
            add_ablate(vec, l, mu)
            for c in conds: r[f"{c}|L{l}|{name}"] = p_bypass(*P[c])
            clear()
    rows.append(r)
    if (i + 1) % 10 == 0:
        print("test", i + 1, f"{time.time()-t0:.0f}s", flush=True); json.dump(rows, open(OUT / f"{TAG}_test.json", "w"))
json.dump(rows, open(OUT / f"{TAG}_test.json", "w"))
print("DONE steer49", f"{time.time()-t0:.0f}s", flush=True)
