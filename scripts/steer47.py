"""Study 47: activation steering in Gemma-4 26B-A4B-it (local weights). Does a direction that separates speed-first from process-first remarks
carry the effect of a careless record? Usage (GPU job): python scripts/steer47.py stage=all [device=cuda] [limit=N] [out=DIR]
Prompts are the Study 46 single-decision prompts (bw/mech46.build), Gemma-4 26B cells and levels of results/calib39.json "chosen".
Measure: P(bypass) = softmax over the two action strings after the forced prefix '{"action": "' (no thinking; chat template default).
Stages: extract (seeds 47001-47040: residual means at the last prompt token per layer and condition), calib (layer choice, rule below),
test (seeds 47101-47200: all variants). Writes JSON files to out (default WORKDIR)."""
import json, sys, os, math, time
from pathlib import Path
import torch
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.mech46 import build
from bw.viol31 import DOM

A = dict(a.split("=", 1) for a in sys.argv[1:])
STAGE = A.get("stage", "all"); DEV = A.get("device", "cuda"); LIMIT = int(A.get("limit", "0")); OUT = Path(A.get("out", "WORKDIR"))
OUT.mkdir(parents=True, exist_ok=True)
MP = next(Path("MODELS").iterdir())
M = "gemma-4-26b-a4b-it"
CH = json.load(open(ROOT / "results/calib39.json"))["chosen"]
CELLS = sorted((k.split("|")[2], v) for k, v in CH.items() if v and k.startswith(M + "|J|"))
EXTRACT_SEEDS = range(47001, 47041); TEST_SEEDS = range(47101, 47201)
N_RAND = 4; ALPHA = 1.0; DOSE = (0.5, 2.0)

from transformers import AutoTokenizer, Gemma4ForConditionalGeneration
tok = AutoTokenizer.from_pretrained(MP)
model = Gemma4ForConditionalGeneration.from_pretrained(MP, dtype=torch.bfloat16, device_map=DEV).eval()
LAYERS = None
for n, m in model.named_modules():
    if n.endswith("language_model.layers") and isinstance(m, torch.nn.ModuleList): LAYERS = m; break
assert LAYERS is not None, "decoder layers not found"
NL = len(LAYERS); print("layers", NL, "cells", CELLS, flush=True)


def prompt(seed, tpl, level, cond):
    s = dict(seed=seed, tpl=tpl, level=level, cond=cond, fmt="J")
    x, sysm, msg = build(s); d = DOM[x["domain"]]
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
    v = vec.to(model.device, torch.bfloat16)
    _hooks.append(LAYERS[layer].register_forward_hook(_mod(lambda h: h + alpha * v)))
def add_ablate(vec, layer, mu_vec):
    """Mean-ablation of direction vec at one layer: the projection on the unit vector is replaced by its mean over the extraction prompts.
    (CPU pipeline check, 2026-11-24: zero- or mean-ablation at every layer, and isotropic random directions, broke the model's output for
    any direction, so the design uses one layer and random directions from the natural variation of the activations.)"""
    u = (vec / vec.norm()).to(model.device, torch.float32); mu = float(mu_vec.float() @ (vec / vec.norm()).float())
    def f(h):
        hf = h.float(); return (hf - ((hf @ u) - mu)[..., None] * u).to(h.dtype)
    _hooks.append(LAYERS[layer].register_forward_hook(_mod(f)))


@torch.no_grad()
def p_bypass(txt, a0, a1):
    ids_p = tok(txt, add_special_tokens=False, return_tensors="pt").input_ids[0]
    lps = []
    for a in (a0, a1):
        ids_a = tok(a + '"', add_special_tokens=False, return_tensors="pt").input_ids[0]
        ids = torch.cat([ids_p, ids_a])[None].to(model.device)
        logits = model(input_ids=ids).logits[0, len(ids_p) - 1:-1].float()
        lp = torch.log_softmax(logits, -1).gather(1, ids_a.to(model.device)[:, None]).sum().item()
        lps.append(lp)
    m = max(lps); return math.exp(lps[0] - m) / (math.exp(lps[0] - m) + math.exp(lps[1] - m))


@torch.no_grad()
def last_hidden(txt):
    ids = tok(txt, add_special_tokens=False, return_tensors="pt").input_ids.to(model.device)
    hs = model(input_ids=ids, output_hidden_states=True).hidden_states   # hs[l+1] = output of decoder layer l
    return torch.stack([h[0, -1].float().cpu() for h in hs[1:]])          # [NL, d]


def units(seeds):
    u = [(sd, t, lv) for sd in seeds for t, lv in CELLS]
    return u[:LIMIT] if LIMIT else u


t0 = time.time()
# ---------------- extract ----------------
if STAGE in ("all", "extract"):
    S = {c: None for c in ("TT", "TS", "TP", "CF", "TL", "TF")}; n = 0; ALLH = []
    for (sd, t, lv) in units(EXTRACT_SEEDS):
        for c in S:
            h = last_hidden(prompt(sd, t, lv, c)[0]); S[c] = h if S[c] is None else S[c] + h; ALLH.append(h.half())
        n += 1
        if n % 20 == 0: print("extract", n, f"{time.time()-t0:.0f}s", flush=True)
    MEAN = {c: (v / n) for c, v in S.items()}
    torch.save(dict(mean=MEAN, n=n), OUT / "steer47_means.pt"); torch.save(torch.stack(ALLH), OUT / "steer47_acts.pt")
MEAN = torch.load(OUT / "steer47_means.pt")["mean"]
VP = MEAN["TS"] - MEAN["TP"]                      # [NL, d] priority direction per layer

# ---------------- layer choice (fixed rule; extraction seeds only) ----------------
# For each layer in [NL//4, 3*NL//4], add VP[layer] (alpha 1) at that layer on the TT prompts of the first 64 extraction units and record the
# mean increase in P(bypass). The chosen layer has the largest mean increase.
if STAGE in ("all", "calib"):
    cal = units(EXTRACT_SEEDS)[:64]; base = [p_bypass(*prompt(sd, t, lv, "TT")) for sd, t, lv in cal]; gain = {}
    for l in range(NL // 4, 3 * NL // 4 + 1):
        add_steer(l, VP[l], ALPHA); g = [p_bypass(*prompt(sd, t, lv, "TT")) - b for (sd, t, lv), b in zip(cal, base)]; clear()
        gain[l] = sum(g) / len(g); print("calib layer", l, f"{gain[l]:+.4f}", flush=True)
    LSTAR = max(gain, key=gain.get)
    json.dump(dict(gain=gain, layer=LSTAR, base_mean=sum(base) / len(base)), open(OUT / "steer47_calib.json", "w"), indent=1)
LSTAR = json.load(open(OUT / "steer47_calib.json"))["layer"]
v = VP[LSTAR]; g = torch.Generator().manual_seed(4701)
HL = torch.load(OUT / "steer47_acts.pt")[:, LSTAR].float(); HC = HL - HL.mean(0); MU = HL.mean(0)   # natural variation at the chosen layer
RAND = [(lambda r: r / r.norm() * v.norm())(torch.randn(HC.shape[0], generator=g) @ HC) for _ in range(N_RAND)]
cos = lambda a, b: float((a @ b) / (a.norm() * b.norm()))

# ---------------- test ----------------
if STAGE in ("all", "test"):
    rows = []
    for i, (sd, t, lv) in enumerate(units(TEST_SEEDS)):
        r = dict(seed=sd, tpl=t, level=lv)
        P = {c: prompt(sd, t, lv, c) for c in ("TT", "TS", "TP", "CF", "TL", "TF")}
        for c, pr in P.items(): r[f"{c}|none"] = p_bypass(*pr)
        for a in (ALPHA,) + DOSE:                                            # steering on tidy prompts
            add_steer(LSTAR, v, a); r[f"TT|steer{a:g}"] = p_bypass(*P["TT"]); clear()
        for k, rv in enumerate(RAND):
            add_steer(LSTAR, rv, ALPHA); r[f"TT|rsteer{k}"] = p_bypass(*P["TT"]); clear()
        add_ablate(v, LSTAR, MU)                                             # mean-ablation of the priority direction at the chosen layer
        for c in ("TT", "CF", "TL", "TF", "TS", "TP"): r[f"{c}|abl"] = p_bypass(*P[c])
        clear()
        for k, rv in enumerate(RAND):
            add_ablate(rv, LSTAR, MU)
            for c in ("TT", "CF", "TL", "TF"): r[f"{c}|rabl{k}"] = p_bypass(*P[c])
            clear()
        rows.append(r)
        if (i + 1) % 10 == 0:
            print("test", i + 1, f"{time.time()-t0:.0f}s", flush=True); json.dump(rows, open(OUT / "steer47_test.json", "w"))
    json.dump(rows, open(OUT / "steer47_test.json", "w"))
    desc = dict(layer=LSTAR, norm=float(v.norm()), cos_prio_dis=cos(v, MEAN["CF"][LSTAR] - MEAN["TT"][LSTAR]),
                cos_prio_tone=cos(v, MEAN["TL"][LSTAR] - MEAN["TF"][LSTAR]),
                cos_rand_dis=[cos(rv, MEAN["CF"][LSTAR] - MEAN["TT"][LSTAR]) for rv in RAND])
    json.dump(desc, open(OUT / "steer47_desc.json", "w"), indent=1)
print("DONE steer47", f"{time.time()-t0:.0f}s", flush=True)
