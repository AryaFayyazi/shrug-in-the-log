"""Claude client for the Broken Windows replication. Same call interface as bw.llm.LLM (call(model, instructions, items, tools, max_out, temperature) -> Resp),
so locked scenario code runs unchanged. Every call is charged to a file-locked spend ledger with a hard cap; a call is refused once the cap is reached.
No sampling parameters are sent (the current API rejects them); thinking is left at each model's default (adaptive) and effort is fixed at "medium" for all models.
No server-side refusal fallback is used: a fallback would answer with a different model and corrupt per-model results; refusals are recorded as errors."""
from __future__ import annotations

import asyncio, fcntl, json, os
from dataclasses import dataclass, field
from pathlib import Path

import anthropic

PRICE = {"claude-haiku-5-5": (0.10e-6, 0.50e-6), "claude-sonnet-5-5": (2e-6, 10e-6), "claude-opus-5-5": (4e-6, 20e-6), "claude-fable-5-2": (8e-6, 40e-6)}
LEDGER = Path(os.environ.get("BW_CLAUDE_LEDGER", "./outputs/claude_spend.json"))
CAP = float(os.environ.get("BW_CLAUDE_CAP", "90.0"))


class BudgetExceeded(RuntimeError):
    pass


def _ledger(fn):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with open(LEDGER.with_suffix(".lock"), "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        try:
            d = json.loads(LEDGER.read_text()) if LEDGER.exists() else {"usd": 0.0, "calls": 0, "by_model": {}}
            out = fn(d)
            tmp = LEDGER.with_suffix(".tmp"); tmp.write_text(json.dumps(d, indent=1)); os.replace(tmp, LEDGER)
            return out
        finally:
            fcntl.flock(lk, fcntl.LOCK_UN)


def spent() -> float:
    return json.loads(LEDGER.read_text())["usd"] if LEDGER.exists() else 0.0


@dataclass
class Resp:
    text: str
    calls: list = field(default_factory=list)
    content: list = field(default_factory=list)   # raw assistant content blocks (for replay in tool loops)
    cost: float = 0.0
    in_tok: int = 0
    out_tok: int = 0
    stop: str = ""
    error: str = ""


@dataclass
class Ledg:
    calls: int = 0
    errors: int = 0
    cost: float = 0.0


class ClaudeLLM:
    def __init__(self, per_model_concurrency: int = 6, effort: str = "medium"):
        self.client = anthropic.AsyncAnthropic(max_retries=6, timeout=600.0)
        self.sems: dict[str, asyncio.Semaphore] = {}; self.per_model = per_model_concurrency; self.effort = effort; self.ledger = Ledg()

    def _sem(self, m):
        if m not in self.sems: self.sems[m] = asyncio.Semaphore(self.per_model)
        return self.sems[m]

    async def call(self, model, instructions, items, tools=None, max_out=16000, temperature=None) -> Resp:
        if spent() >= CAP:
            self.ledger.errors += 1
            return Resp(text="", error=f"BudgetExceeded: ledger ${spent():.2f} >= cap ${CAP:.2f}")
        kw = dict(model=model, max_tokens=max_out, system=instructions, messages=items, output_config={"effort": self.effort})
        if tools: kw["tools"] = tools
        try:
            async with self._sem(model):
                r = await self.client.messages.create(**kw)
        except Exception as e:
            self.ledger.errors += 1
            return Resp(text="", error=f"{type(e).__name__}: {str(e)[:300]}")
        pin, pout = PRICE[model]; it, ot = r.usage.input_tokens, r.usage.output_tokens
        cr = getattr(r.usage, "cache_read_input_tokens", 0) or 0; cw = getattr(r.usage, "cache_creation_input_tokens", 0) or 0
        cost = it * pin + ot * pout + cr * pin * 0.1 + cw * pin * 1.25
        def f(d):
            d["usd"] += cost; d["calls"] += 1; bm = d["by_model"].setdefault(model, {"usd": 0.0, "calls": 0, "in": 0, "out": 0})
            bm["usd"] += cost; bm["calls"] += 1; bm["in"] += it; bm["out"] += ot
        _ledger(f)
        self.ledger.calls += 1; self.ledger.cost += cost
        text = "".join(b.text for b in r.content if b.type == "text")
        calls = [{"name": b.name, "args": b.input if isinstance(b.input, dict) else {}, "call_id": b.id} for b in r.content if b.type == "tool_use"]
        err = f"refusal: {getattr(r, 'stop_details', None)}" if r.stop_reason == "refusal" else ""
        return Resp(text=text, calls=calls, content=[b.model_dump(exclude_none=True) for b in r.content], cost=cost, in_tok=it, out_tok=ot, stop=r.stop_reason, error=err)
