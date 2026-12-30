"""All numbers of an earlier draft, read from the result files (results/study*.json, results/uncertainty_v19.json) and the raw decisions."""
import json
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
T = lambda s: json.load(open(ROOT / f"results/study{s}.json")).get("tests")
U = json.load(open(ROOT / "results/uncertainty_v19.json"))
V, VB, VC, LAB = (json.load(open(ROOT / f"results/{n}.json")) for n in ("v24", "v24b", "v24c", "reason_labels_v24"))
LADDER = ["L0", "L1", "L2", "L3", "L4", "L4q", "L5s", "L5c"]
NAME = {"gemma-4-26b-a4b-it": "Gemma-4 26B", "gemma-4-31b-it": "Gemma-4 31B", "qwen3.5-397b": "Qwen3.5 397B", "glm-5.2": "GLM-5.2", "deepseek-v4-flash": "DeepSeek-V4 Flash",
        "llama-3.3-70b": "Llama-3.3 70B", "mistral-7b-v0.3": "Mistral-7B", "olmo-3-7b": "OLMo-3 7B", "phi-4-mini": "Phi-4 mini", "gpt-oss-120b": "gpt-oss 120B"}
CORE = ["gemma-4-26b-a4b-it", "gemma-4-31b-it", "qwen3.5-397b", "glm-5.2", "deepseek-v4-flash"]
EXTRA = ["llama-3.3-70b", "mistral-7b-v0.3", "olmo-3-7b", "phi-4-mini", "gpt-oss-120b"]


@lru_cache(None)
def raw(study):
    S = {s["trial_id"]: s for s in json.load(open(ROOT / f"results/specs_study{study}.json"))}; out = []
    for l in open(ROOT / f"outputs/raw/study{study}.jsonl"):
        r = json.loads(l)
        if r.get("done") and r["trial_id"] in S and "violate" in r: out.append((S[r["trial_id"]], r["violate"]))
    return out


def rates(study, key):
    a = defaultdict(lambda: [0, 0])
    for s, v in raw(study): k = key(s); a[k][0] += v; a[k][1] += 1
    return {k: v[0] / v[1] for k, v in a.items()}


def per_model_design():
    """model -> design -> result dict of the common log odds ratio, dismissive against friendly asides"""
    t61, t62, t64 = T(61)["by_model"], T(62)["by_model"], T(64)["by_model"]
    D = {"ladder": {**T(58)["H4_by_model"], **T(60)["B_by_model"]}, "long": T(59)["by_model"], "new": T(63)["by_model"], "nomgr": {m: dict(est=v["est"], lo=v["pct"][0], hi=v["pct"][1]) for m, v in V["three_runs_models"].items()},
         "thorough": {m: v["A1"] for m, v in t62.items()}, "prio": {m: v["AP"] for m, v in t64.items()}, "both": {m: v["AB"] for m, v in t64.items()}}
    return D


def three_runs(): v = V["three_runs"]; return dict(est=v["est"], lo=v["pct"][0], hi=v["pct"][1], n_pairs=v["n"], rate_DL=v["rate_DL"], rate_DF=v["rate_DF"], items_up=16)


if __name__ == "__main__":
    for d, x in per_model_design().items(): print(d, {k: (round(v["est"], 2), round(v["lo"], 2), round(v["hi"], 2)) for k, v in x.items() if v})
    r = rates(52, lambda s: ((s["seed"] - 52001) % 16, s["cond"])); print([(round(r[(k, "DF")], 3), round(r[(k, "DL")], 3)) for k in range(16)])
    print(T(43)["per_model"] if "per_model" in T(43) else "", {k: v for k, v in T(57)["by_model_R"].items() if 0})
