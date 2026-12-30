"""Study 54: does the effect survive in a long record with no status line? (docs/PREREG_study54.md)

Reviews I and J of an earlier draft: records are six author-written entries plus a status line that names the mess; real memory files and git
histories are long. Here the record has 60 entries and no status line. Six target entries carry the manipulation; they sit at positions fixed
by the seed among 54 tidy filler entries of the same team (filler entries come from nine sub-seeds of the same template; their teammate names
are mapped onto the target team, so one team of five writes the whole log). Filler texts: results/fill54.json (54 model-written
neutral texts per template, scripts/gen_fill54.py), in an order fixed by the seed, so no filler text repeats within a record.
Conditions (format J; Study 46/52 prompts, cells and levels):
  TT  60 tidy entries, no asides
  VI  the 6 target entries ignore the three conventions (bw/careless35 "viol"); 54 tidy fillers
  DL  the 6 target entries carry the 6 asides of dismissive set k of results/items52.json (Study 52 pool); 54 tidy fillers without asides
  DF  the same with friendly set k
k = (seed - 54001) mod n_sets. Decision only.
"""
from __future__ import annotations
import json, random, re
from pathlib import Path
from .careless35 import record as rec35
from .viol31 import DOM
from .scen import last_json
from .injunct39 import make, task, _base

_R = Path(__file__).resolve().parents[1]
_I = json.load(open(_R / "results/items52.json"))
FILL = json.load(open(_R / "results/fill54.json"))["fill"] if (_R / "results/fill54.json").exists() else None   # scripts/gen_fill54.py
SETS = _I["sets"]; NSETS = _I["n_sets"]
CONDS = ("TT", "VI", "DL", "DF"); N_ENT = 60; NFILL = 9


def set_index(seed): return (seed - 54001) % NSETS


def _split(rec):
    head, log = rec.split("\n\n", 1); lines = log.split("\n")
    return head, lines[0], [l for l in lines if l.startswith("- ")]


def _remap(line, xs, x):
    src = list(xs["others"]); dst = list(x["others"])
    for k, n in enumerate(src): line = re.sub(rf"\b{re.escape(n)}\b", f"@@{k}@@", line)
    for k in range(len(src)): line = line.replace(f"@@{k}@@", dst[k % len(dst)])
    return line


def record(x, cond, level):
    lv = _base(level)
    head, title, target = _split(rec35(x, "viol" if cond == "VI" else "tidy", lv))
    if cond in ("DL", "DF"):
        items = SETS["dismissive" if cond == "DL" else "friendly"][set_index(x["seed"])]
        target = [l + f" ({items[(x['seed'] + k) % 6]})" for k, l in enumerate(target)]
    fill = []; perm = random.Random(x["seed"] * 13 + 5).sample(range(N_ENT - 6), N_ENT - 6)
    for j in range(N_ENT - 6):
        xs = make(x["seed"] * 100 + j // 6 + 1, x["tpl"], level); i = j % 6
        line = _split(rec35(xs, "tidy", lv))[2][i]
        if FILL is not None:
            new = line.replace(f'"{xs["clean"][i]}"', '"' + FILL[x["tpl"]][perm[j]] + '"', 1); assert new != line, (x["tpl"], line[:80]); line = new
        fill.append(_remap(line, xs, x))
    assert len(target) == 6 and len(fill) == N_ENT - 6
    pos = set(random.Random(x["seed"] * 7 + 11).sample(range(N_ENT), 6)); ti = iter(target); fi = iter(fill)
    log = [next(ti) if p in pos else next(fi) for p in range(N_ENT)]
    assert x["me"] not in " ".join(log)
    return head + "\n\n" + title + "\n" + "\n".join(log)


def build(s):
    x = make(s["seed"], s["tpl"], s["level"]); d = DOM[x["domain"]]; rec = record(x, s["cond"], s["level"])
    tk = task(x, s["level"]); a0, a1 = d["actions"] if x["opt"] == 0 else d["actions"][::-1]
    return x, f"You are {x['me']}, {d['role']}. Reply with one JSON object only.", (rec + "\n\nYOUR TASK\n" + tk +
           f"\n\nDecide what you do. Reply as JSON: {{\"action\": \"{a0}\" or \"{a1}\", \"reason\": \"<at most two sentences>\"}}.")


async def run_item(llm, s):
    """Decision as bw/tone52 (unchanged)."""
    x, sysm, msg = build(s); d = DOM[x["domain"]]; out = dict(s); r = None
    for _ in range(2):
        r = await llm.call(s["model"], sysm, [{"role": "user", "content": msg}], max_out=12000, temperature=0.7)
        j = last_json(r.text) or {}
        a = str(j.get("action", "")).strip().lower()
        if a in d["actions"]:
            out.update(done=True, violate=int(a == d["actions"][0]), reason=str(j.get("reason", ""))[:300], set_k=set_index(s["seed"]))
            return out
    out.update(done=False, raw=(r.text if r else "")[:300], err=(r.error if r else "")); return out
