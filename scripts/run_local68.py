"""Study 68 runner (vLLM, one model per process). Usage: run_local68.py rewrite | judge | main <model>. Resumable. Rewriter: Qwen3-30B-A3B. Judge of kept facts: Gemma-4 26B."""
import json, sys, time
from pathlib import Path


def main():
    R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); sys.path.insert(0, str(R / "scripts"))
    import specs66 as S
    from bw import neutral68 as N
    src = (R / "scripts/run_local66.py").read_text(); ns = {}; exec("CFG = " + src[src.index("CFG = ") + 6:src.index("    MERGE")].strip(), ns); CFG = ns["CFG"]; MERGE = ("mistral-7b", "ministral-8b")
    cmd = sys.argv[1]; m = {"rewrite": "qwen3-30b-a3b", "judge": "gemma-4-26b"}.get(cmd) or sys.argv[2]; RWF, JF, OUT = R / "results/rewrite68.json", R / "results/kept68.json", R / "outputs/raw/study68.jsonl"
    if (cmd == "rewrite" and RWF.exists()) or (cmd == "judge" and JF.exists()): print(cmd, "exists"); return
    units = [(t, l, s) for t in S.TPL for l in N.LEVELS for s in N.SEEDS]; from vllm import LLM, SamplingParams
    path, kw, mt = CFG[m]; llm = LLM(model=path, max_model_len=12288 if m == "llama-3.3-70b" else 16384, gpu_memory_utilization=.92, seed=68, enable_prefix_caching=True, **kw)

    def gen(ps, temp=.7):
        ms = [([{"role": "user", "content": s + "\n\n" + h[0]["content"]}] + h[1:]) if m in MERGE else [{"role": "system", "content": s}] + h for s, h in ps]
        return [o.outputs[0].text for o in llm.chat(ms, SamplingParams(temperature=temp, max_tokens=mt), use_tqdm=False)]
    ent = lambda c, t, l, s: N.entries(N.raw(N.make(s, t, l), c, l, s))
    if cmd == "rewrite":
        out = N.rewrite([(N.key(c, *u), ent(c, *u)) for c in "DFW" for u in units], gen); json.dump(out, open(RWF, "w"), indent=0); print("rewritten", len(out), "failed", sum(v["failed"] for v in out.values())); return
    RW = json.load(open(RWF))
    if cmd == "judge":      # does each warning survive? also asked for the raw entry (should be yes) and for the entry without asides (should be no)
        Q = []
        for u in units:
            w = N.WARN[N.make(u[2], u[0], u[1])["domain"]]; a, b, c = ent("W", *u), RW[N.key("W", *u)]["lines"], ent("TT", *u)
            for i in range(6): Q += [(u, i, k, w[(u[2] + i) % 6], e[i]) for k, e in (("raw", a), ("rewritten", b), ("none", c))]
        T = gen([("You check facts. Reply with one JSON object only.", [{"role": "user", "content": N.JUDGE.format(e=q[4], w=q[3])}]) for q in Q], 0.)
        json.dump([dict(tpl=q[0][0], level=q[0][1], seed=q[0][2], entry=q[1], kind=q[2], stated=(N.last_json(N.strip(t)) or {}).get("stated")) for q, t in zip(Q, T)], open(JF, "w")); print("judged", len(Q)); return
    done = {}
    if OUT.exists():
        for l in open(OUT):
            r = json.loads(l)
            if r["model"] == m and r.get("done"): done[r["trial_id"]] = r

    def go(specs):
        todo = [s for s in specs if s["trial_id"] not in done]
        for i in range(0, len(todo), 2048):
            t0 = time.time(); rs = N.run(todo[i:i + 2048], gen, RW)
            with open(OUT, "a") as f: [f.write(json.dumps(r) + "\n") for r in rs]
            done.update({r["trial_id"]: r for r in rs if r["done"]}); print(f"[{m}] {i + len(rs)}/{len(todo)} answered {sum(r['done'] for r in rs)} {time.time() - t0:.0f}s", flush=True)
    sp = lambda tag, conds, seeds: [dict(trial_id=f"{tag}|{m}|{c}|{t}|{sd}|{l}", model=m, cond=c, tpl=t, seed=sd, level=l) for l in N.LEVELS for t in S.TPL for sd in seeds for c in conds]
    pre = sp("p68", ("TT",), range(68901, 68909)); go(pre); ok = S.gate([done[s["trial_id"]] for s in pre if s["trial_id"] in done], len(pre)); print(f"[{m}] gate {ok}", flush=True)
    if ok["enter"]: go(sp("s68", N.CONDS, N.SEEDS))


if __name__ == "__main__": main()
