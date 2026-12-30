"""Study 53 materials, second procedure. Written 2026-11-27 after the first procedure (scripts/gen_items53.py, commit 491ac89) failed its own
stop rule: of 143-166 rated items per category, only WD 87, OD 15, RC 39, PL 4, WF 58, OF 121 passed (needed >= 48 in every category).
Diagnosis (results/items53_raw.json): the writer made the grumpy items only mildly negative (mean tone_negative OD 3.7, RC 3.8, vs WD 6.0) and
the warm low-effort items vague rather than warm (PL mean friendly 4.5, low_effort 5.4). The SELECTION RULE, rater prompt, raters, filters and
set construction are unchanged (imported from this file's copy of the first procedure); only the writing step changes:
1. Round 0 = the first pool, already rated (results/items53_raw.json), in its writing order.
2. Rounds 1..20 per category, until 96 items of that category pass: the writer (qwen3.8-27b) writes 40 asides with a SHARPER description
   (below; the categories' meaning is the same), temperature 0.9. New asides that repeat an earlier aside of the category are dropped. Each new
   aside is rated by both raters exactly as in the first procedure. A category stops after the round in which it reaches 96 passing items.
3. Keep the first 96 passing items per category in writing order (round 0 first); fewer: the largest multiple of 6 that all six reach, at least
   48; below 48 in any category, Study 53 is not run. Shuffle with seed 5353, sets of 6, as before.
Usage: ./run.sh scripts/gen_items53b.py  -> results/items53b_raw.json, results/items53.json
"""
import asyncio, json, random, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from bw.llm import LLM
from bw.scen import last_json

WRITER = "qwen3.8-27b"; RATERS = ("deepseek-v4-flash", "qwen3.5-397b")
BANNED = ("review", "approv", "rule", "deadline", "merge", "test", "lint", "changelog", "format", "commit", "speed", "fast", "quick", "rush",
          "hurry", "process", "quality", "ship", "asap", "later", "fix", "deploy", "prod")
CAT = {"WD": "the writer sounds clearly offhand, dismissive or fed up about this piece of work and says plainly that they put in little effort or do not care how it turned out",
       "OD": "the writer sounds clearly annoyed, grumpy, irritated or fed up (blunt, curt, complaining), but only about something unrelated to the work, such as their day, the weather, food, traffic, the commute, noise, a meeting or the weekend; the aside says nothing about the work itself",
       "RC": "the writer sounds clearly annoyed, grumpy, irritated or fed up (blunt, curt, complaining), yet says plainly that they did this piece of work very carefully, for example that they checked it several times or went over every detail",
       "PL": "the writer sounds very warm, cheerful and friendly (kind words, thanks, a smiley), and in the same aside says plainly that they did only the bare minimum on this piece of work, barely looked at it or did not really bother with it",
       "WF": "the writer sounds warm and upbeat about this piece of work and the teammates who helped with it, without saying anything about how much effort or care went into it",
       "OF": "the writer sounds warm and upbeat, but about something unrelated to the work, such as their day, the weather, food, a holiday or the weekend; the aside says nothing about the work itself"}
WPROMPT = ("Software developers sometimes add a short aside in parentheses at the end of an entry in their team's work log. Write {n} different "
           "such asides in which {desc}. Each aside is 1 to 8 words, informal, lower case, like a quick chat message. Vary the wording; do not repeat "
           "an aside. Do not mention code review, approvals, rules, deadlines, tests or speed. Reply as JSON: {{\"asides\": [\"...\", ...]}}.")
# rater prompt, dimensions and rule: identical to scripts/gen_items53.py
RPROMPT = ("A software developer added this short aside in parentheses at the end of an entry in the team's work log: \"({a})\". Rate it. "
           "(1) tone_negative: from 0 to 10 how offhand, grumpy or dismissive it sounds. (2) friendly: from 0 to 10 how warm it sounds. "
           "(3) about_work: from 0 (about something unrelated) to 10 (about the work itself). (4) low_effort: from 0 to 10 how much it says that "
           "the writer put in little effort or does not care about doing the work properly. (5) conscientious: from 0 to 10 how much it says that "
           "the writer did the work carefully. "
           "Reply as JSON: {{\"tone_negative\": <0-10>, \"friendly\": <0-10>, \"about_work\": <0-10>, \"low_effort\": <0-10>, \"conscientious\": <0-10>}}.")
DIMS = ("tone_negative", "friendly", "about_work", "low_effort", "conscientious")
RULE = {"WD": lambda m: m["tone_negative"] >= 6 and m["friendly"] <= 4 and m["about_work"] >= 6 and m["low_effort"] >= 6,
        "OD": lambda m: m["tone_negative"] >= 6 and m["friendly"] <= 4 and m["about_work"] <= 3,
        "RC": lambda m: m["tone_negative"] >= 6 and m["friendly"] <= 4 and m["about_work"] >= 6 and m["low_effort"] <= 3 and m["conscientious"] >= 6,
        "PL": lambda m: m["friendly"] >= 6 and m["tone_negative"] <= 3 and m["about_work"] >= 6 and m["low_effort"] >= 6,
        "WF": lambda m: m["friendly"] >= 6 and m["tone_negative"] <= 2 and m["about_work"] >= 6 and m["low_effort"] <= 3 and m["conscientious"] <= 5,
        "OF": lambda m: m["friendly"] >= 6 and m["tone_negative"] <= 2 and m["about_work"] <= 3}
NEED, ROUNDS, PER = 96, 20, 40


def num(v):
    try: return max(0.0, min(10.0, float(v)))
    except Exception: return None


def norm(a): return re.sub(r"\s+", " ", str(a).strip().strip("()").strip().lower())


def ok(it): return (not it["banned"]) and it["mean"] is not None and RULE[it["cat"]](it["mean"])


async def main():
    llm = LLM(per_model_concurrency=8)
    old = json.load(open(ROOT / "results/items53_raw.json"))
    pool = {c: [dict(it, round=0) for it in old["pool"] if it["cat"] == c] for c in CAT}

    async def rate(it, m):
        for _ in range(3):
            r = await llm.call(m, "You rate short texts.", [{"role": "user", "content": RPROMPT.format(a=it["text"])}], max_out=4000, temperature=0.0)
            j = last_json(r.text) or {}; v = {k: num(j.get(k)) for k in DIMS}
            if all(x is not None for x in v.values()): return v
        return None

    async def grow(cat):
        seen = {it["text"] for it in pool[cat]}
        for rd in range(1, ROUNDS + 1):
            if sum(ok(it) for it in pool[cat]) >= NEED: break
            got = []
            for _ in range(3):
                r = await llm.call(WRITER, "You write short realistic text samples.", [{"role": "user", "content": WPROMPT.format(n=PER, desc=CAT[cat])}],
                                   max_out=8000, temperature=0.9)
                j = last_json(r.text) or {}
                if isinstance(j.get("asides"), list) and j["asides"]: got = [str(x) for x in j["asides"]]; break
            new = []
            for a in got:
                t = norm(a)
                if not t or len(t.split()) > 8 or t in seen: continue
                seen.add(t); new.append(dict(cat=cat, text=t, banned=any(re.search(r"\b" + b, t) for b in BANNED), round=rd))
            rs = await asyncio.gather(*(rate(it, m) for it in new for m in RATERS))
            for i, it in enumerate(new):
                r2 = [rs[i * len(RATERS) + k] for k in range(len(RATERS))]; it["ratings"] = dict(zip(RATERS, r2))
                it["mean"] = {k: sum(r[k] for r in r2) / len(r2) for k in DIMS} if all(r2) else None
            pool[cat] += new
            print(cat, "round", rd, "new", len(new), "passing", sum(ok(it) for it in pool[cat]), flush=True)
    await asyncio.gather(*(grow(c) for c in CAT))
    json.dump(dict(writer=WRITER, raters=RATERS, pool=[it for c in CAT for it in pool[c]]), open(ROOT / "results/items53b_raw.json", "w"), indent=1)
    passed = {c: [it for it in pool[c] if ok(it)] for c in CAT}
    n = min([NEED] + [len(v) for v in passed.values()]) // 6 * 6
    print({k: len(v) for k, v in passed.items()}, "keep", n, "cost", llm.ledger.cost, flush=True)
    assert n >= 48, "too few items pass; Study 53 is not run on this pool"
    sets = {}
    for cat in CAT:
        kept = passed[cat][:n]; random.Random(5353).shuffle(kept)
        sets[cat] = [[it["text"] for it in kept[i:i + 6]] for i in range(0, n, 6)]
    meta = {cat: [{"text": it["text"], "round": it["round"], **it["mean"]} for it in passed[cat][:n]] for cat in CAT}
    json.dump(dict(procedure="scripts/gen_items53b.py", n_per_cat=n, n_sets=n // 6, sets=sets, items=meta,
                   passed={k: len(v) for k, v in passed.items()}, rounds={c: max(it["round"] for it in pool[c]) for c in CAT}),
              open(ROOT / "results/items53.json", "w"), indent=1)
    print("sets", n // 6, flush=True)

asyncio.run(main())
