"""Study 66, new pool of asides by another writer model (docs/PREREG_study66.md). Stages, one vLLM process each: write | rate <model> | select.
Prompts, word list and thresholds: scripts/gen_items63.py, unchanged (its text is read from that file). New: the writer (gpt-oss-120b; the earlier pools were written by
qwen3.8-27b) and the raters (Gemma-4 26B, Qwen3 30B-A3B). Items that occur in the pools of Study 52 or 63 are dropped. At most 96 items per kind, at least 48, else no new pool."""
import json, random, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R))
from bw.scen import last_json
RAW = R / "results/items66_raw.json"; OUT = R / "results/items66.json"; RATERS = ["gemma-4-26b", "qwen3-30b-a3b"]; KEYS = ("dismissive", "friendly", "speed_priority", "checks")
src = (R / "scripts/gen_items63.py").read_text(); ns = {}; exec(src[src.index("BANNED = ("):src.index("def num(v)")], ns); BANNED, CAT, WPROMPT, RPROMPT = (ns[k] for k in ("BANNED", "CAT", "WPROMPT", "RPROMPT"))


def asides(t):
    m = re.findall(r"\"asides\"\s*:\s*\[(.*?)\]", t or "", re.S); return [json.loads('"' + x + '"') for x in re.findall(r"\"((?:[^\"\\]|\\.)*)\"", m[-1])] if m else []


def num(v):
    try: return max(0., min(10., float(v)))
    except Exception: return None


def write(gen):
    raw = {}; pool = []; seen = set()
    for c, d in CAT.items(): raw[c] = [a for t in gen([("You write short realistic text samples.", [{"role": "user", "content": WPROMPT.format(n=60, desc=d)}])] * 8, .9) for a in asides(t)]
    for c in CAT:
        for a in raw[c]:
            t = re.sub(r"\s+", " ", a.strip().strip("()").strip().lower())
            if t and len(t.split()) <= 5 and (c, t) not in seen: seen.add((c, t)); pool.append(dict(cat=c, text=t, banned=any(re.search(r"\b" + b, t) for b in BANNED), ratings={}))
    json.dump(dict(raw=raw, pool=pool), open(RAW, "w"), indent=1); print("written", {c: len(v) for c, v in raw.items()}, "unique", len(pool))


def rate(m, gen):
    d = json.load(open(RAW))
    for it, t in zip(d["pool"], gen([("You rate short texts.", [{"role": "user", "content": RPROMPT.format(a=it["text"])}]) for it in d["pool"]], 0.)):
        j = last_json(t) or {}; v = {k: num(j.get(k)) for k in KEYS}; it["ratings"][m] = v if all(x is not None for x in v.values()) else None
    json.dump(d, open(RAW, "w"), indent=1); print("rated", m, sum(it["ratings"][m] is not None for it in d["pool"]), "of", len(d["pool"]))


def select():
    d = json.load(open(RAW)); old = {t for f in ("items52", "items63") for v in json.load(open(R / f"results/{f}.json"))["sets"].values() for s in v for t in s}; ok = {c: [] for c in CAT}
    for it in d["pool"]:
        rs = [it["ratings"].get(m) for m in RATERS]
        if it["banned"] or it["text"] in old or not all(rs): continue
        m = {k: sum(r[k] for r in rs) / len(rs) for k in KEYS}
        if m["checks"] > 2: continue
        if (it["cat"] == "dismissive" and m["dismissive"] >= 6 and m["friendly"] <= 4) or (it["cat"] == "friendly" and m["friendly"] >= 6 and m["dismissive"] <= 2): ok[it["cat"]].append(dict(text=it["text"], **m))
    n = min([96] + [len(v) for v in ok.values()]) // 6 * 6; print("pass", {c: len(v) for c, v in ok.items()}, "keep", n)
    if n < 48: print("NO NEW POOL"); return
    sets = {}
    for c in CAT: k = [x["text"] for x in ok[c][:n]]; random.Random(6666).shuffle(k); sets[c] = [k[i:i + 6] for i in range(0, n, 6)]
    json.dump(dict(writer="gpt-oss-120b", raters=RATERS, n_per_cat=n, n_sets=n // 6, sets=sets, items={c: ok[c][:n] for c in CAT}), open(OUT, "w"), indent=1); print("sets", n // 6)
