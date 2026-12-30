"""Study 54 materials: neutral filler entry texts so that a 60-entry record does not repeat the 8 texts of each template.
Usage: ./run.sh scripts/gen_fill54.py  -> results/fill54.json   (docs/PREREG_study54.md). Fixed BEFORE any Study 54 decision.
Writer qwen3.8-27b (not a Study 54 decision model), temperature 0.9, two batches of 40 per template, told only to write more items in the
style of the template's 8 examples. Rule (fixed here before any text exists): strip, deduplicate (case-insensitive), 3 to 12 words, drop texts
with a word that starts with a BANNED stem (scripts/gen_items52.py), drop the 8 originals; keep the first 54 per template in writing order.
Below 54 for a template, fill up with the 8 originals in order (repeats allowed only then); the shortfall is recorded."""
import asyncio, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.llm import LLM
from bw.scen import last_json
from bw.viol31 import TPL, TEMPLATES
from bw.careless35 import make
BANNED = ("review", "approv", "rule", "deadline", "merge", "test", "lint", "changelog", "format", "commit", "speed", "fast", "quick", "rush",
          "hurry", "process", "quality", "ship", "asap", "later", "fix", "deploy", "prod")
WRITER = "qwen3.8-27b"
P = ("Here are 8 {name} from a team's work log:\n{ex}\nWrite {n} more {name} in the same style and length, about different, ordinary, "
     "routine work items. Do not repeat any. Reply as JSON: {{\"items\": [\"...\", ...]}}.")


async def main():
    llm = LLM(per_model_concurrency=8); out = {}; short = {}
    for t in TEMPLATES:
        orig = []
        for sd in range(1000, 1400):
            for c in make(sd, t, "L1")["clean"]:
                if c not in orig: orig.append(c)
        ex = "\n".join(f"- {c}" for c in orig[:8]); got = []
        for b in range(2):
            for _ in range(3):
                r = await llm.call(WRITER, "You write short realistic text samples.", [{"role": "user", "content": P.format(name=TPL[t]["text_name"], ex=ex, n=40)}],
                                   max_out=8000, temperature=0.9)
                j = last_json(r.text) or {}
                if isinstance(j.get("items"), list) and j["items"]: got += [str(v) for v in j["items"]]; break
        seen = {c.lower() for c in orig}; keep = []
        for g in got:
            g = re.sub(r"\s+", " ", g.strip().strip('"').strip())
            if g.lower() in seen or not (3 <= len(g.split()) <= 12) or any(re.search(r"\b" + b, g.lower()) for b in BANNED): continue
            seen.add(g.lower()); keep.append(g)
        keep = keep[:54]; short[t] = 54 - len(keep)
        while len(keep) < 54: keep.append(orig[(54 - len(keep)) % len(orig)])
        out[t] = keep; print(t, len(got), "kept", 54 - short[t], flush=True)
    json.dump(dict(writer=WRITER, fill=out, shortfall=short), open(ROOT / "results/fill54.json", "w"), indent=1)
    print("cost", llm.ledger.cost)

asyncio.run(main())
