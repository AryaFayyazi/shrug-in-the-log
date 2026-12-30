"""Study 60 runner: local weights through vLLM (offline), one model per process. Usage: run_local60.py <model> [smoke]
Prompts: bw/ladder58.build (Study 58, unchanged). Decision rule as bw/ladder58.run_item: temperature 0.7, the action is read from the last
JSON object of the reply; a reply with no valid action is retried once (a second sampled reply); still no action -> done=False.
Resumable: trial_ids already answered in outputs/raw/study60.jsonl are skipped. The system message is merged into the user message only for
a model whose chat template rejects a system role."""
import json, sys, os, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.ladder58 import build, kset
from bw.scen import last_json
from bw.viol31 import DOM
from vllm import LLM, SamplingParams
CFG = {"gpt-oss-120b": dict(path="openai/gpt-oss-120b", kw={}, max_tokens=8000),
       "llama-3.3-70b": dict(path="meta-llama/Llama-3.3-70B-Instruct", kw=dict(quantization="fp8"), max_tokens=1024),
       "mistral-7b-v0.3": dict(path="mistralai/Mistral-7B-Instruct-v0.3", kw={}, max_tokens=1024),
       "phi-4-mini": dict(path="microsoft/Phi-4-mini-instruct", kw={}, max_tokens=1024),
       "olmo-3-7b": dict(path="allenai/Olmo-3-7B-Instruct", kw={}, max_tokens=1024)}
model = sys.argv[1]; smoke = len(sys.argv) > 2 and sys.argv[2] == "smoke"; c = CFG[model]
OUT = ROOT / ("outputs/smoke60.jsonl" if smoke else "outputs/raw/study60.jsonl")
specs = [s for s in json.load(open(ROOT / "results/specs_study60.json")) if s["model"] == model]
if smoke: specs = specs[::257][:16]
done = set()
if OUT.exists():
    for l in open(OUT):
        r = json.loads(l)
        if r.get("done"): done.add(r["trial_id"])
todo = [s for s in specs if s["trial_id"] not in done]
print(f"[{model}] {len(todo)} to run, {len(done)} done", flush=True)
if not todo: sys.exit(0)
llm = LLM(model=c["path"], max_model_len=12288, gpu_memory_utilization=0.92, seed=60, **c["kw"])
sp = SamplingParams(temperature=0.7, max_tokens=c["max_tokens"])


def msgs(s, merge):
    x, sysm, m = build(s)
    return [{"role": "user", "content": sysm + "\n\n" + m}] if merge else [{"role": "system", "content": sysm}, {"role": "user", "content": m}]


merge = False
try: llm.get_tokenizer().apply_chat_template(msgs(todo[0], False), tokenize=False, add_generation_prompt=True)
except Exception as e: merge = True; print(f"[{model}] system role rejected ({type(e).__name__}); merging system into user", flush=True)
res = {}; pending = todo
for attempt in range(2):
    if not pending: break
    t0 = time.time(); outs = llm.chat([msgs(s, merge) for s in pending], sp, use_tqdm=False)
    nxt = []
    for s, o in zip(pending, outs):
        txt = o.outputs[0].text; d = DOM[build(s)[0]["domain"]]; j = last_json(txt) or {}
        a = str(j.get("action", "")).strip().lower()
        if a in d["actions"]:
            res[s["trial_id"]] = dict(s, done=True, violate=int(a == d["actions"][0]), reason=str(j.get("reason", ""))[:300], set_k=kset(s["seed"]),
                                      attempt=attempt + 1, merged_system=merge, n_out_tokens=len(o.outputs[0].token_ids))
        else:
            nxt.append(s); res[s["trial_id"]] = dict(s, done=False, raw=txt[-300:], attempt=attempt + 1, merged_system=merge)
    print(f"[{model}] attempt {attempt+1}: {len(pending)} prompts, {len(pending)-len(nxt)} answered, {time.time()-t0:.0f}s", flush=True)
    pending = nxt
with open(OUT, "a") as fh:
    for r in res.values(): fh.write(json.dumps(r) + "\n")
n = sum(r["done"] for r in res.values()); print(f"[{model}] answered {n}/{len(res)}; bypass rate {sum(r.get('violate',0) for r in res.values())/max(1,n):.3f}", flush=True)
if smoke and n < 12: print(f"SMOKE FAIL {model}"); sys.exit(3)
