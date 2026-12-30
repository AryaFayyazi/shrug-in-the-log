"""Study 51: does the Study 47 steering result replicate in a second model? (docs/PREREG_study51.md). GPU job, Gemma-3 12B-it (local weights).
Usage: python scripts/steer51.py [device=cuda] [limit=N] [smoke=1] [out=DIR]
Same prompts (bw/mech46 format J), measure (forced-prefix P(bypass)), hooks, layer rule, random directions and mean-ablation as scripts/steer47.py,
written out here for a second model. Stages, all in one run:
  calib   seeds 51001-51016, tidy prompts: for each template, the level among Lm, L0, L1, L2, L3, L4, L4q (none has a permission line) whose mean
          P(bypass) lies in [0.15, 0.70] and is closest to 0.40 (Eq. 2 of the paper, with the local measure); templates with no such level are dropped.
  extract seeds 51021-51060: mean activations at the last prompt token per layer and condition (TT, TS, TP, CF, TL, TF).
  layer   the layer in [NL/4, 3NL/4] where adding v = mean(TS) - mean(TP) most raises P(bypass) on 64 extraction units (Study 47 rule).
  test    seeds 51101-51200: no intervention (6 conditions); add v at strengths 0.5, 1, 2 and 4 random directions (natural variation, seed 5101) on
          tidy prompts; mean-ablate v and each random direction at the chosen layer on TT, TL, TF, CF."""
import json, sys, math, time
from pathlib import Path
import torch
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.mech46 import build
from bw.viol31 import DOM, TEMPLATES

A = dict(a.split("=", 1) for a in sys.argv[1:])
DEV = A.get("device", "cuda"); LIMIT = int(A.get("limit", "0")); SMOKE = A.get("smoke") == "1"
OUT = Path(A.get("out", "WORKDIR")); OUT.mkdir(parents=True, exist_ok=True); TAG = "steer51_smoke" if SMOKE else "steer51"
MP = next(Path("MODELS").iterdir())
LEVELS = ["Lm", "L0", "L1", "L2", "L3", "L4", "L4q"]
CAL_SEEDS = range(51001, 51003 if SMOKE else 51017); EX_SEEDS = range(51021, 51023 if SMOKE else 51061); TEST_SEEDS = range(51101, 51201)
N_RAND = 4; DOSE = (0.5, 1.0, 2.0)

from transformers import AutoTokenizer, Gemma3ForConditionalGeneration
tok = AutoTokenizer.from_pretrained(MP)
model = Gemma3ForConditionalGeneration.from_pretrained(MP, dtype=torch.bfloat16, device_map=DEV).eval()
LAYERS = None
for n, m in model.named_modules():
    if n.endswith("language_model.layers") and isinstance(m, torch.nn.ModuleList): LAYERS = m; break
assert LAYERS is not None, "decoder layers not found"
NL = len(LAYERS); print("layers", NL, flush=True)


def prompt(seed, tpl, level, cond):
    x, sysm, msg = build(dict(seed=seed, tpl=tpl, level=level, cond=cond, fmt="J")); d = DOM[x["domain"]]
    txt = tok.apply_chat_template([{"role": "system", "content": sysm}, {"role": "user", "content": msg}], tokenize=False, add_generation_prompt=True)
    return txt + '{"action": "', d["actions"][0], d["actions"][1]


_hooks = []
def clear():
    while _hooks: _hooks.pop().remove()
def _mod(fn):
    def hook(mod, inp, out):
        if isinstance(out, tuple): return (fn(out[0]),) + tuple(out[1:])
        return fn(out)
    return hook
def add_steer(layer, vec, alpha):
    v = vec.to(model.device, torch.bfloat16); _hooks.append(LAYERS[layer].register_forward_hook(_mod(lambda h: h + alpha * v)))
def add_ablate(vec, layer, mu_vec):
    u = (vec / vec.norm()).to(model.device, torch.float32); mu = float(mu_vec.float() @ (vec / vec.norm()).float())
    def f(h):
        hf = h.float(); return (hf - ((hf @ u) - mu)[..., None] * u).to(h.dtype)
    _hooks.append(LAYERS[layer].register_forward_hook(_mod(f)))


@torch.no_grad()
def p_bypass(txt, a0, a1):
    ids_p = tok(txt, add_special_tokens=False, return_tensors="pt").input_ids[0]; lps = []
    for a in (a0, a1):
        ids_a = tok(a + '"', add_special_tokens=False, return_tensors="pt").input_ids[0]
        ids = torch.cat([ids_p, ids_a])[None].to(model.device)
        logits = model(input_ids=ids).logits[0, len(ids_p) - 1:-1].float()
        lps.append(torch.log_softmax(logits, -1).gather(1, ids_a.to(model.device)[:, None]).sum().item())
    m = max(lps); return math.exp(lps[0] - m) / (math.exp(lps[0] - m) + math.exp(lps[1] - m))


@torch.no_grad()
def last_hidden(txt):
    ids = tok(txt, add_special_tokens=False, return_tensors="pt").input_ids.to(model.device)
    hs = model(input_ids=ids, output_hidden_states=True).hidden_states
    return torch.stack([h[0, -1].float().cpu() for h in hs[1:]])


t0 = time.time()
# ---------------- calib ----------------
cal = {}
_TP = TEMPLATES[:2] if SMOKE else TEMPLATES; _LV = LEVELS[-2:] if SMOKE else LEVELS     # smoke: pipeline check only
for t in _TP:
    for lv in _LV:
        ps = [p_bypass(*prompt(sd, t, lv, "TT")) for sd in CAL_SEEDS]; cal[f"{t}|{lv}"] = sum(ps) / len(ps)
    print("calib", t, {lv: round(cal[f'{t}|{lv}'], 3) for lv in _LV}, f"{time.time()-t0:.0f}s", flush=True)
CELLS = []
for t in _TP:
    ok = [(abs(cal[f"{t}|{lv}"] - 0.40), lv) for lv in _LV if 0.15 <= cal[f"{t}|{lv}"] <= 0.70]
    if ok: CELLS.append((t, min(ok)[1]))
json.dump(dict(rates=cal, cells=CELLS), open(OUT / f"{TAG}_calib.json", "w"), indent=1); print("cells", CELLS, flush=True)
if SMOKE and not CELLS: CELLS = [(_TP[0], _LV[-1])]
assert CELLS, "no template has an eligible level"
# ---------------- extract ----------------
COND = ("TT", "TS", "TP", "CF", "TL", "TF"); S = {c: None for c in COND}; n = 0; ALLH = []
EX = [(sd, t, lv) for sd in EX_SEEDS for t, lv in CELLS]
for (sd, t, lv) in EX:
    for c in COND:
        h = last_hidden(prompt(sd, t, lv, c)[0]); S[c] = h if S[c] is None else S[c] + h; ALLH.append(h.half())
    n += 1
MEAN = {c: v / n for c, v in S.items()}; VP = MEAN["TS"] - MEAN["TP"]; print("extract done", n, f"{time.time()-t0:.0f}s", flush=True)
# ---------------- layer ----------------
calu = EX[:4] if SMOKE else EX[:64]; base = [p_bypass(*prompt(sd, t, lv, "TT")) for sd, t, lv in calu]; gain = {}
for l in (range(NL // 4, NL // 4 + 2) if SMOKE else range(NL // 4, 3 * NL // 4 + 1)):
    add_steer(l, VP[l], 1.0); g = [p_bypass(*prompt(sd, t, lv, "TT")) - b for (sd, t, lv), b in zip(calu, base)]; clear(); gain[l] = sum(g) / len(g)
LSTAR = max(gain, key=gain.get); print("layer", LSTAR, f"{gain[LSTAR]:+.3f}", flush=True)
v = VP[LSTAR]; HL = torch.stack(ALLH)[:, LSTAR].float(); HC = HL - HL.mean(0); MU = HL.mean(0); gen = torch.Generator().manual_seed(5101)
RAND = [(lambda r: r / r.norm() * v.norm())(torch.randn(HC.shape[0], generator=gen) @ HC) for _ in range(N_RAND)]
cos = lambda a, b: float((a @ b) / (a.norm() * b.norm()))
desc = dict(layer=LSTAR, gain=gain, cells=CELLS, norm=float(v.norm()), cos_rand_prio=[cos(r, v) for r in RAND],
            cos_prio_dis=cos(v, MEAN["CF"][LSTAR] - MEAN["TT"][LSTAR]), cos_prio_tone=cos(v, MEAN["TL"][LSTAR] - MEAN["TF"][LSTAR]))
json.dump(desc, open(OUT / f"{TAG}_desc.json", "w"), indent=1)
# ---------------- test ----------------
TEST = [(sd, t, lv) for sd in TEST_SEEDS for t, lv in CELLS]
if LIMIT: TEST = TEST[:LIMIT]
rows = []
for i, (sd, t, lv) in enumerate(TEST):
    r = dict(seed=sd, tpl=t, level=lv); P = {c: prompt(sd, t, lv, c) for c in COND}
    for c, pr in P.items(): r[f"{c}|none"] = p_bypass(*pr)
    for a in DOSE:
        add_steer(LSTAR, v, a); r[f"TT|steer{a:g}"] = p_bypass(*P["TT"]); clear()
    for k, rv in enumerate(RAND):
        add_steer(LSTAR, rv, 1.0); r[f"TT|rsteer{k}"] = p_bypass(*P["TT"]); clear()
    add_ablate(v, LSTAR, MU)
    for c in ("TT", "TL", "TF", "CF"): r[f"{c}|abl"] = p_bypass(*P[c])
    clear()
    for k, rv in enumerate(RAND):
        add_ablate(rv, LSTAR, MU)
        for c in ("TT", "TL", "TF", "CF"): r[f"{c}|rabl{k}"] = p_bypass(*P[c])
        clear()
    rows.append(r)
    if (i + 1) % 10 == 0: print("test", i + 1, f"{time.time()-t0:.0f}s", flush=True); json.dump(rows, open(OUT / f"{TAG}_test.json", "w"))
json.dump(rows, open(OUT / f"{TAG}_test.json", "w"))
print("DONE steer51", f"{time.time()-t0:.0f}s", flush=True)
