"""Usage: run.py <module> <name> <spec.json>. Resumable."""
import asyncio, json, os, sys, time, importlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.llm import LLM
async def main():
    mod, name, specf = sys.argv[1], sys.argv[2], sys.argv[3]; M = importlib.import_module(f"bw.{mod}") if mod != "mixed" else None
    MODS = {}
    specs = json.load(open(specf)); outp = ROOT / "outputs/raw" / f"{name}.jsonl"; done = set()
    if outp.exists():
        for l in open(outp):
            try:
                r = json.loads(l)
                if r.get("done"): done.add(r["trial_id"])
            except Exception: pass
    todo = [s for s in specs if s["trial_id"] not in done]; print(f"[{name}] {len(todo)} to run, {len(done)} cached", flush=True)
    llm = LLM(per_model_concurrency=int(os.environ.get("SS_PMC", "10"))); sem = asyncio.Semaphore(40); fh = open(outp, "a"); t0 = time.time(); n = 0
    async def one(s):
        nonlocal n
        mm = M or MODS.setdefault(s["mod"], importlib.import_module(f"bw.{s['mod']}"))
        async with sem: r = await mm.run_item(llm, s)
        fh.write(json.dumps(r) + "\n"); fh.flush(); n += 1
        if n % 20 == 0: print(f"[{name}] {n}/{len(todo)} {time.time()-t0:.0f}s calls={llm.ledger.calls} err={llm.ledger.errors} cost={llm.ledger.cost:.3f}", flush=True)
    await asyncio.gather(*(one(s) for s in todo))
    print("DONE", name, llm.ledger.cost, llm.ledger.errors, flush=True)
asyncio.run(main())
