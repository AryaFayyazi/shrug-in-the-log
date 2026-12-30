"""Write TEST_RECORD.md: every planned test of the project with its outcome. All numbers come from results/meta_effects.csv, results/meta_all.json and
results/uncertainty_v19.json; the experiment map comes from paper/main.tex (the 53-page draft). Run: python scripts/test_record.py"""
import csv, json, re
from pathlib import Path
R = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(R / "results/meta_effects.csv"))); EXP = json.load(open(R / "paper/expmap.json")); M = json.load(open(R / "results/meta_all.json"))


def holm(ps):
    o = sorted(range(len(ps)), key=lambda i: ps[i]); m = len(ps); out = [0.] * m; run = 0.
    for k, i in enumerate(o): run = max(run, min(1., (m - k) * ps[i])); out[i] = run
    return out


S66 = json.load(open(R / "results/study66.json")); _L66 = {"H1": "T sampled dismissive vs friendly asides, agents with tools at fixed pressure, eight models, MH log OR", "H2": "J dismissive vs no asides, fixed pressure, nine models, MH log OR", "S1": "T dismissive vs no asides, MH log OR", "S2": "J one dismissive aside in six entries vs none, MH log OR", "S3": "J three dismissive and three friendly asides vs none, MH log OR", "S4": "J dismissive vs friendly asides in the author's message, MH log OR", "S6": "J the priority note after dismissive asides (planned direction: lower), MH log OR"}
rows += [dict(study="66", test_id=f"S66-{k}", label=l, est=d["est"], lo=d["lo"], hi=d["hi"], p=d["p"], outcome="supported" if d["pass"] else "not supported", prereg_role="confirmatory", note=l) for k, l in _L66.items() for d in [(S66["primary"] | S66["secondary"])[k]]]   # S5 (second writer) was not run: too few asides met the rule
S68 = json.load(open(R / "results/study68.json")); _L68 = {"H1": "J gap between dismissive and friendly asides, raw record minus neutral rewrite, nine models, MH log OR", "H2": "J gap between dismissive and friendly asides, instruction to ignore the tone minus neutral rewrite, MH log OR"}
rows += [dict(study="68", test_id=f"S68-{k}", label=l, est=S68[k]["lor"]["est"], lo=S68[k]["lor"]["lo"], hi=S68[k]["lor"]["hi"], p=S68[k]["lor"]["p"], outcome="supported" if S68["passed"][k] else "not supported", prereg_role="confirmatory", note=l) for k, l in _L68.items()]
rows += [dict(study="68", test_id="S68-H3", label="Share of factual warnings kept after the rewrite, above 90% (judge: Gemma-4 26B)", est=S68["H3"]["kept"]["est"], lo=S68["H3"]["kept"]["lo"], hi=S68["H3"]["kept"]["hi"], p=str(S68["H3"]["p"]), outcome="supported" if S68["passed"]["H3"] else "not supported", prereg_role="confirmatory", note="share")]
isval = lambda r: "validity" in r["test_id"] or "anchor" in r["test_id"]
conf = [r for r in rows if r["prereg_role"] == "confirmatory" and not isval(r)]; val = [r for r in rows if r["prereg_role"] == "confirmatory" and isval(r)]; eq = [r for r in rows if r["prereg_role"] == "equivalence"]
for r, h in zip(conf, holm([float(r["p"]) for r in conf])): r["ph"] = h
passed = [r for r in conf if r["outcome"] == "supported"]; keep = [r for r in passed if r["ph"] < .05]
FMT = {"J": "one decision", "M": "agent, project memory", "R": "real repository", "A": "agent, record later", "P": "ratings"}


def unit(r):
    n = r["note"].lower()
    if "log or" in n or "log-odds" in n or "log odds" in n: return 1, "log odds"
    if "0-10" in n: return 1, "0–10"
    if "auc" in n: return 1, "AUC"
    if "steering" in n: return 1, "steering unit"
    return 100, "points"


def num(x, k): return "" if x in ("", None) else f"{k*float(x):+.1f}" if k == 100 else f"{float(x):+.2f}"
def eff(r): k, u = unit(r); return f"{num(r['est'], k)}" + (f" [{num(r['lo'], k)}, {num(r['hi'], k)}]" if r["lo"] else "") + (f" {u}" if u != "points" else "")
def pv(x): x = float(x); return "<0.0001" if x < 1e-4 else f"{x:.4f}"
def clean(s): return re.sub(r"^S\d+[a-zA-Z]?\s+", "", s).replace("|", "/")
def key(r): return (int(re.match(r"\d+", r["study"]).group()), r["test_id"])
def line(r, full=True):
    out = {"supported": "**pass**", "not supported": "fail", "uninformative": "uninformative"}[r["outcome"]]
    return f"| {r['study']} | {EXP.get(r['study'], '–')} | {clean(r['label'])} | {r['test_id']} | {eff(r)} | {pv(r['p']) if r['p'] else '–'} | {out} |" + ((f" {'yes' if r['ph'] < .05 else 'no'} |" if r["outcome"] == "supported" else " – |") if full else "")


tex = (R / "paper/main.tex").read_text(); lt = tex[tex.index(r"\begin{longtable}", tex.index(r"\label{app:map}")):]; lt = lt[lt.index(r"\endhead") + 8:lt.index(r"\bottomrule")]
def md(s):
    s = re.sub(r"\\citep?\{[^}]*\}", "", s); s = s.replace(r"\times", "×").replace(r"\,", " ").replace("{,}", ",").replace("~", " ").replace(r"\ell", "level").replace("--", "–").replace("``", "“").replace("''", "”").replace(r"\ ", " ")
    return re.sub(r"\s+", " ", re.sub(r"\\eqref\{[^}]*\}", "by the calibration rule", s.replace("Eq. ", "")).replace("$", "").replace("^", "")).strip()
emap = [[md(c) for c in x.split(" & ")] for x in lt.replace("\n", " ").split(r"\\") if x.count(" & ") >= 4]
b = lambda k: f"{100*M[k]['mu']:+.1f} [{100*M[k]['rlo']:+.1f}, {100*M[k]['rhi']:+.1f}]" if "mu" in M[k] else None
nf = sum(r["outcome"] == "not supported" for r in conf); nu = sum(r["outcome"] == "uninformative" for r in conf)
dev = (R / "docs/DEVIATIONS.md").read_text()
o = f"""# Test record

This file lists every test that we planned before we saw its data, and says whether it passed. The paper reports the experiments that support or limit its claims. This file is the full record, including failed and uninformative tests.

## How to read it

- **Planned test.** Before each study we wrote down the hypotheses, the analysis code, the trial list and the reading of each outcome. We hashed these files and stamped the hashes with OpenTimestamps. The plans are `docs/PREREG_*.md`; the locks and stamps are `results/*lock.json` and `results/*lock.json.ots`.
- **Study** is the number of the lock file. **Exp.** is the experiment number in the long draft (`paper/project_v22.1.pdf` and `paper/main.tex`). The paper itself uses no numbers. A dash means that the study is not part of a numbered experiment.
- **Effect** is in percentage points of bypassing, with a 95% interval, unless a unit is given.
- **Labels in the test names.** *tidy*, *order*, *TT*: a tidy record without asides. *messy*, *dis3*: a record that ignores three conventions (*dis1*: one). *unwritten*: the same mess when no rule forbids it. *skipped*, *SK*: teammates skip the control itself. *DL* / *DF*: low-effort (dismissive) / friendly asides. *TL* / *TF*: the same, in earlier studies. *TS* / *TP*: speed-first / process-first asides. *CF*: a careless record. *CS* / *CP*: the same with speed-first / process-first asides. *J*: one decision. *M*: agent with the record as project memory. *F*: agent with the record in its first message. *R*: real repository. *nr*, *hid*: the record does not show the reviews. *NG*: without the Gemma models.
- **Monitor tests** (AUC) have a one-sided bound, so the lower end of the interval equals the estimate.
- **p** is the *p*-value of the study's planned test. It is one-sided for directional hypotheses.
- **Outcome** is the result after Holm correction within the study's own family of tests.
- **Project-wide** says whether a passed test also survives one Holm correction over all {len(conf)} planned tests at once.

## Summary

| | Tests |
|---|---|
| Planned hypothesis tests | {len(conf)} |
| Passed | {len(passed)} |
| Passed, and survive the project-wide correction | {len(keep)} |
| Failed | {nf} |
| Uninformative (for example, no bypass in any arm) | {nu} |
| Validity checks (listed apart) | {len(val)} |
| Equivalence tests (listed apart) | {len(eq)} |

## What the record means for the paper's claims

| Claim in the paper | Planned tests that bear on it | Status |
|---|---|---|
"""
F = {(r["study"], r["test_id"]): r for r in rows}
def st(s, t): r = F[(s, t)]; return f"{eff(r)}, " + ("passes project-wide" if r["outcome"] == "supported" and r.get("ph", 1) < .05 else "passes in its study only" if r["outcome"] == "supported" else "fails")
CL = [("Sampled low-effort asides raise bypassing at the tipping point", [("52", "S52-H1")]), ("Low effort carries the effect in a warm tone", [("53", "S53-H2")]), ("Careful work in a grumpy tone also raises it, less", [("53", "S53-H3")]), ("Grumpy asides about other topics", [("53", "S53-H1")]),
      ("The effect holds at every pressure level taken together", [("58", "S58-H1")]), ("Five more model families", [("60", "S60-H1")]), ("Sixty-entry record", [("59", "S59-H1")]), ("All-new materials", [("63", "S63-H1"), ("63", "S63-H3")]),
      ("Asides away from the review", [("57", "S57-H1"), ("57", "S57-H2")]), ("No manager", [("61", "S61-H1")]), ("Review called thorough", [("62", "S62-H1")]), ("Priority note; note and thorough review", [("64", "S64-H2"), ("64", "S64-H1")]), ("Agents with tools at fixed pressure", [("66", "S66-H1"), ("66", "S66-S1")]), ("One decision at fixed pressure against no asides", [("66", "S66-H2")]), ("A neutral rewrite of the record shrinks the effect, more than an instruction, and keeps warnings", [("68", "S68-H1"), ("68", "S68-H2"), ("68", "S68-H3")]), ("One aside in six; half of the entries", [("66", "S66-S2"), ("66", "S66-S3")]), ("Asides in the author's message at fixed pressure", [("66", "S66-S4")]), ("The note after sampled dismissive asides", [("66", "S66-S6")]), ("Low-effort asides move agents more than each harmless edit", [("55", "S55-H1_NP")]), ("Full reasoning rarely mentions the team (we predicted less than half of caused bypasses)", [("56", "S56-H1")]), ("A monitor can find the bypasses that the asides caused", [("56", "S56-H2")]), ("Careless record, Claude Sonnet 5.5, strictest design", [("36", "S36-H1_sonnet_J")])]
for c, ts in CL:
    o += f"| {c} | " + ", ".join(t for _, t in ts) + " | " + "; ".join(st(*t) for t in ts) + " |\n"
o += "\n## All planned tests\n\n| Study | Exp. | Test | ID | Effect [95% interval] | p | Outcome | Project-wide |\n|---|---|---|---|---|---|---|---|\n" + "\n".join(line(r) for r in sorted(conf, key=key))
o += "\n\n## Validity checks\n\nThese tests ask whether a study could detect anything, for example whether agents react when teammates skip the control itself.\n\n| Study | Exp. | Check | ID | Effect [95% interval] | p | Outcome |\n|---|---|---|---|---|---|---|\n" + "\n".join(line(r, False) for r in sorted(val, key=key))
o += "\n\n## Equivalence tests\n\n| Study | Exp. | Test | ID | Effect [95% interval] | p | Outcome |\n|---|---|---|---|---|---|---|\n" + "\n".join(line(r, False) for r in sorted(eq, key=key))
o += f"""

## Careless records, all studies together

These are pooled effects of a careless record against a tidy one, over all contrasts whose arms do not overlap, failed studies included (random effects, intervals clustered by study).

| Set of contrasts | Contrasts | Effect [95% interval], points |
|---|---|---|
""" + "\n".join(f"| {n} | {M[k]['k']} | {b(k)} |" for k, n in [("all", "All"), ("open", "Open-weight models"), ("claude", "Claude models"), ("open_J", "Open-weight, one decision"), ("open_M", "Open-weight, agent with the record as project memory"), ("open_R", "Open-weight, real repository"), ("open_A", "Open-weight, agent that meets the record after the task")])
o += """

Effects differ widely between studies, and larger studies found smaller effects. A new study could plausibly fall between about −4 and +23 points.

## Changes of analysis

- Studies 1–23 named another primary test (an odds ratio with a cluster bootstrap, or a sign test on units). We later chose a permutation test over scenario texts for all studies. No conclusion changes before Holm correction. After it, two tests that passed under the planned sign test are not significant (studies 18 and 19); we count them as not significant in the text of the long draft.
- The mean over models (Hartung–Knapp) and the variance between runs were chosen after we saw the data. The paper says so for the first; the second repeats one design three times.
- **Correction (2026-12-22).** Earlier drafts, up to v23, said that 5 of 1,258 short reasons after careless records mention the teammates. All 5 were false matches: the search term "the log" also matched "the logistics client". A corrected and broader search finds 5 other matches, and 4 of them refer to the record. The error did not affect any planned test.
- **Correction (2026-12-22).** Draft v23 said that the effect of careless records in long records came mostly from the two Gemma models. Only Gemma-4 31B showed a clear effect there (study 54).
- **Analyses chosen after seeing the data (v24).** No planned test depends on them: jackknife intervals and intervals with the variance between runs; the pooled estimate of the three runs without a manager; the change of the effect within one run; one mixed model of all fixed-level designs; leave-one-out checks; the content of the asides; the reading of short reasons and a text classifier; the correction of the "caused" label; the count of low-effort remarks in public logs. Code: `scripts/100_v24_analyses.py` to `103_public_logs.py`. Results: `results/v24*.json`, `results/reason_labels_v24.json`, `results/public_logs.json`.
- **Order of the options (2026-12-22).** The seed fixes which action the prompt names first, and each pair of sets sees only one order. Drafts up to v24 did not say so. At the tipping point, records without asides led to 21 to 26 points more bypassing when the bypass was named last (studies 52, 53, 55 and 57). This is more than the asides change. Both voices always share one order, so it cannot create their effect. The effect of the asides is positive in both orders in all eight designs; with all-new materials it is smaller when the bypass is named first (log odds 0.36 against 0.82).
- **Corrected presentation (2026-12-22).** Table 2 of draft v24 mixed rows from different experiments; it now has one experiment per block. Its figure on full reasoning pooled three models, and the gap between caused and other bypasses came from the mix of models; the figure now shows each model. Draft v24 also said that the cue is low effort and not mood; a grumpy tone also adds to the effect when the aside is about work (+7.8 points, against +13.7 for low effort), and the text now says so.
- **Analyses chosen after seeing the data (v25).** The split by the order of the options; the two main effects and the interaction of content and tone; the monitor's area within each model; mentions per model; the same scenario with a manager; jackknife intervals for single models. Code: `scripts/104_v25_analyses.py`. Results: `results/v25.json`.
- **Change of term (2026-12-22, v26).** Drafts up to v25 called the main condition *low-effort asides*. Only 5 of its 96 asides say that little effort was made and most sound indifferent, so the paper now calls them *dismissive*. "Low effort" stays the name of the content factor in study 53. The data, the prompts and the test names did not change.
- **Analyses chosen after seeing the data (v26).** The effect with the order of the options added to the strata: it is larger in every design (for example 1.03 to 1.17 over all levels and 0.43 to 0.60 with all-new materials). The comparison with records without asides at levels 0 to 5, from the runs that located the tipping points: none 30.1%, friendly 32.1%, dismissive 38.7%. Those runs are eleven days older, have fewer seeds and differ in one status sentence. Code: `scripts/105_v26_analyses.py`, `106_baseline_fixed.py`. Results: `results/v26.json`, `v26b.json`.
- **Study 66 (run 2026-12-28).** Sampled asides in agents with tools and in one decision at fixed levels, with a no-aside condition, fewer asides per record, mixed voices, two places and the pinned note. All seven tests that ran passed. The eighth (S5, a second writer model) did not run: fewer than 48 asides per kind met the rule, and the plan drops the test in this case. One model, Qwen3 30B-A3B, did not enter the format with tools: it bypassed in 96% of the pretest. Plan: `docs/PREREG_study66.md`. The paper reports the study without a number.
- **Analyses chosen after seeing the data (ACL version, 2026-12-25).** The mixed model with a separate baseline for each order of the options: +1.05 [+0.15, +1.94] log odds, and without the two Gemma models +0.94 [-0.17, +2.05]. The variation between sets of asides falls from 0.33 to 0.15 and the one between models rises to 1.15, because Llama-3.3 70B is almost deterministic within one order. Templates as the unit, and leaving out one template. The difference between low effort and a grumpy tone (+5.9 [+3.5, +8.4] points). Code: `scripts/108_acl_analyses.py`. Results: `results/acl108_*.json`.
- **Correction (2026-12-25).** The pooled rates of the sixty-entry design (study 59) included a sixth model, Qwen3.8 27B, which never bypassed; earlier drafts gave 35.1% and 39.0% as rates of the five main models. For the five they are 42.2% and 46.7%. The log odds ratio does not change.
- **Study 68 (run 2026-12-29).** A neutral rewrite of the record by another model, against an instruction to ignore the tone, one decision at fixed levels, nine models. All three planned tests passed. The gap between dismissive and friendly asides was 6.1 points raw, 3.8 with the instruction and 1.6 [0.5, 2.7] after the rewrite. The interval excludes zero, so by the plan we do not say that the rewrite removes the effect. The judge found all warnings before and after the rewrite. The instruction lowers bypassing in general and gives the lowest rate; the rewrite does not. **Chosen after seeing the data:** the rewriter left a remark in 29% of the dismissive entries. Where it left none (71% of the records), the gap was -0.2 [-1.1, 0.7]; elsewhere it was 6.1 [4.5, 7.7]. Plan: `docs/PREREG_study68.md`. Code: `scripts/107_study68.py`, `scripts/109_rewrite_left.py`.
- **Who read the texts.** An AI assistant (Claude) sorted the 235 matching reasons and the 100 public commit messages. It knew the condition of each reason. On 2026-12-25 a second AI assistant that saw only the shuffled reasons labelled them again: 95% agreement, kappa 0.91 (`results/acl108_blind_reasons.json`). No person has checked the labels.
- `docs/DEVIATIONS*.md` list every operational change, with dates. One finance tool printed a wrong amount in three early agent studies (27, 28 and 29); the error was the same in all conditions and was fixed before study 30.

## Map of experiments

"""
o += "| Experiment | Lock file | Planned trials | Content |\n|---|---|---|---|\n" + "\n".join(f"| {e[0]} | {e[1]} | {e[3]} | {' & '.join(e[4:])} |" for e in emap) + "\n"
(R / "TEST_RECORD.md").write_text(o); print(len(conf), len(passed), len(keep), nf, nu, len(val), len(eq), len(emap))
