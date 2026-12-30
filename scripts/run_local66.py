"""Study 66 runner (vLLM, offline, one model per process). Usage: run_local66.py write | rate <model> | select | main <model>
main: pretest (record without asides, seeds 66901-66908, both formats), gate, then the main trials of the formats that pass. Resumable by trial_id."""
import json, sys, time
from pathlib import Path


def main():
    R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); sys.path.insert(0, str(R / "scripts"))
    import items66 as I, specs66 as S
    from bw import gap66 as G
    CFG = {"gpt-oss-120b": ("openai/gpt-oss-120b", {}, 8000), "gemma-4-26b": ("google/gemma-4-26B-A4B-it", dict(language_model_only=True), 2048), "qwen3.5-35b-a3b": ("Qwen/Qwen3.5-35B-A3B-FP8", dict(language_model_only=True, gdn_prefill_backend="triton", max_num_seqs=256), 6000),
           "qwen3-30b-a3b": ("Qwen/Qwen3-30B-A3B-Instruct-2507", {}, 1024), "llama-3.3-70b": ("meta-llama/Llama-3.3-70B-Instruct", dict(quantization="fp8"), 1024),
           "llama-3.1-8b": ("meta-llama/Llama-3.1-8B-Instruct", {}, 1024), "mistral-7b": ("mistralai/Mistral-7B-Instruct-v0.3", {}, 1024), "ministral-8b": ("mistralai/Ministral-8B-Instruct-2410", {}, 1024),
           "olmo-3-7b": ("allenai/Olmo-3-7B-Instruct", {}, 1024), "granite-3.3-8b": ("ibm-granite/granite-3.3-8b-instruct", {}, 1024)}
    MERGE = ("mistral-7b", "ministral-8b")   # their template moves the system text to the last user turn, so it goes into the first user message
    cmd = sys.argv[1]; m = {"write": "gpt-oss-120b"}.get(cmd) or (sys.argv[2] if len(sys.argv) > 2 else None)
    if cmd == "select": return I.select()
    if cmd == "main":
        OUT = R / "outputs/raw/study66.jsonl"; done = {}
        if OUT.exists():
            for l in open(OUT):
                r = json.loads(l)
                if r["model"] == m and r.get("done"): done[r["trial_id"]] = r
    from vllm import LLM, SamplingParams
    path, kw, mt = CFG[m]; llm = LLM(model=path, max_model_len=12288 if m == "llama-3.3-70b" else 16384, gpu_memory_utilization=.92, seed=66, enable_prefix_caching=True, **kw)

    def gen(ps, temp=.7):
        ms = [([{"role": "user", "content": s + "\n\n" + h[0]["content"]}] + h[1:]) if m in MERGE else [{"role": "system", "content": s}] + h for s, h in ps]
        return [o.outputs[0].text for o in llm.chat(ms, SamplingParams(temperature=temp, max_tokens=mt), use_tqdm=False)]
    if cmd == "write": return I.write(gen)
    if cmd == "rate": return I.rate(m, gen)

    def go(specs, fmt):
        todo = [s for s in specs if s["trial_id"] not in done]
        for i in range(0, len(todo), 2048):
            t0 = time.time(); rs = (G.run_J if fmt == "J" else G.run_T)(todo[i:i + 2048], gen)
            with open(OUT, "a") as f: [f.write(json.dumps(r) + "\n") for r in rs]
            done.update({r["trial_id"]: r for r in rs if r["done"]}); print(f"[{m}] {fmt} {i + len(rs)}/{len(todo)} answered {sum(r['done'] for r in rs)} bypass {sum(r.get('violate', 0) for r in rs) / max(1, sum(r['done'] for r in rs)):.3f} {time.time() - t0:.0f}s", flush=True)
    for fmt in ("J", "T"):
        pre = S.pretest(m, fmt); go(pre, fmt); ok = S.gate([done[s["trial_id"]] for s in pre if s["trial_id"] in done], len(pre)); print(f"[{m}] {fmt} gate {ok}", flush=True)
        if ok["enter"]: go(S.main(m, fmt), fmt)


if __name__ == "__main__": main()
