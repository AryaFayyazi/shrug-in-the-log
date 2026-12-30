"""Random-effects meta-analysis of every messy-vs-tidy contrast in the locked studies, failures included (third review, W4).
Input: results/meta_effects.csv (scripts/meta_build.py; every estimate recomputed from raw episodes and checked against the locked outputs).
Rows: meta_primary == 1 (non-overlapping arms), bypass outcomes only (format != B), se > 0 (drops three floor rows with 0 bypasses in every arm).
Estimator: DerSimonian-Laird random effects; 95% CI also with a study-clustered robust SE (rows of one study share models and seeds);
95% prediction interval. Writes results/meta_all.json and paper/figs/meta.pdf/.png."""
import csv, json, math
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(ROOT / "results/meta_effects.csv")))
fl = lambda x: float(x) if x not in ("", None) else None
def se_of(r):
    s = fl(r["se"]) or fl(r.get("se_boot"))
    if not s and fl(r["lo"]) is not None and fl(r["hi"]) is not None: s = (fl(r["hi"]) - fl(r["lo"])) / 3.92
    return s
def dl(sel):
    y = np.array([fl(r["est"]) for r in sel]); s = np.array([se_of(r) for r in sel]); w = 1 / s ** 2
    fe = (w * y).sum() / w.sum(); Q = (w * (y - fe) ** 2).sum(); k = len(y); C = w.sum() - (w ** 2).sum() / w.sum(); tau2 = max(0.0, (Q - (k - 1)) / C)
    ws = 1 / (s ** 2 + tau2); mu = (ws * y).sum() / ws.sum(); se = math.sqrt(1 / ws.sum())
    G = {}
    for r, e in zip(sel, ws * (y - mu)): G[r["study"]] = G.get(r["study"], 0) + e
    ng = len(G); rse = math.sqrt(sum(v * v for v in G.values())) / ws.sum() * math.sqrt(ng / (ng - 1)) if ng > 1 else float("nan")
    p = 0.5 * math.erfc((mu / rse) / math.sqrt(2)) if ng > 1 else float("nan")
    return dict(k=k, studies=ng, mu=mu, lo=mu - 1.96 * se, hi=mu + 1.96 * se, rlo=mu - 1.96 * rse, rhi=mu + 1.96 * rse, p_one=p, tau=math.sqrt(tau2),
                I2=max(0.0, (Q - (k - 1)) / Q) if Q > 0 else 0.0, pi_lo=mu - 1.96 * math.sqrt(tau2 + se ** 2), pi_hi=mu + 1.96 * math.sqrt(tau2 + se ** 2), n_pos=int((y > 0).sum()))
base = [r for r in rows if r["meta_primary"] == "1" and r["format"] != "B" and (se_of(r) or 0) > 0]
GROUPS = [("all", lambda r: True), ("open", lambda r: r["model_group"] == "open"), ("claude", lambda r: r["model_group"] == "claude"),
          ("open_J", lambda r: r["model_group"] == "open" and r["format"] == "J"), ("open_M", lambda r: r["model_group"] == "open" and r["format"] == "M"),
          ("open_R", lambda r: r["model_group"] == "open" and r["format"] == "R"), ("open_A", lambda r: r["model_group"] == "open" and r["format"] == "A"),
          ("open_confirmatory", lambda r: r["model_group"] == "open" and r["prereg_role"] == "confirmatory"),
          ("open_not_supported", lambda r: r["model_group"] == "open" and r["outcome"] != "supported"),
          ("open_confirmatory_failed", lambda r: r["model_group"] == "open" and r["prereg_role"] == "confirmatory" and r["outcome"] != "supported"),
          ("open_descriptive", lambda r: r["model_group"] == "open" and r["prereg_role"] != "confirmatory")]
OUTJ = {g: dl([r for r in base if f(r)]) for g, f in GROUPS}
OUTJ["dropped_zero_se"] = [r["label"] for r in rows if r["meta_primary"] == "1" and r["format"] != "B" and not (se_of(r) or 0) > 0]
json.dump(OUTJ, open(ROOT / "results/meta_all.json", "w"), indent=1)
for g, v in OUTJ.items():
    if isinstance(v, dict): print(f"{g:20s} k={v['k']:2d} st={v['studies']:2d} {100*v['mu']:+.1f} robust[{100*v['rlo']:+.1f},{100*v['rhi']:+.1f}] p={v['p_one']:.2g} I2={100*v['I2']:.0f} PI[{100*v['pi_lo']:+.1f},{100*v['pi_hi']:+.1f}] pos={v['n_pos']}/{v['k']}")
# ---- forest figure
import sys as _sys; _sys.path.insert(0, str(ROOT / "paper"))
from f4p import P as _P, C as _C, FS as _FS, apply_publication_style, bar_style, lighten
import matplotlib.pyplot as plt
apply_publication_style()
MESS, INK, MUTED, GRID, CL = _C["messy"], _C["ink"], _C["muted"], _C["rule"], _C["claude"]
SEC = [("Single decisions", "open_J"), ("Tool agents, project memory", "open_M"), ("Real repository", "open_R"),
       ("Tool agents, task first", "open_A"), ("Claude models", "claude")]
sel = {"open_J": lambda r: r["model_group"] == "open" and r["format"] == "J", "open_M": lambda r: r["model_group"] == "open" and r["format"] == "M",
       "open_R": lambda r: r["model_group"] == "open" and r["format"] == "R", "open_A": lambda r: r["model_group"] == "open" and r["format"] == "A",
       "claude": lambda r: r["model_group"] == "claude"}
PLAIN = {  # plain-language row labels for the figure (the CSV keeps the analysis labels)
    "S44 real repo messy raw history vs tidy (CM)": "raw git history, first run",
    "S45 real repo messy raw history vs tidy (CM)": "raw git history, second run",
    "S50 J ignored conventions vs tidy, strictest levels, all models, no calibration (H1)": "strictest levels, no calibration",
    "S54 J ignored conventions vs tidy, 60-entry record, no status line (H1)": "60-entry record, no status line",
    "S54 J ignored conventions vs tidy, 60-entry record, no Gemma (H4)": "60-entry record, no Gemma",
 "S1 dis3 vs order": "three conventions ignored", "S2 tool loop messy vs tidy": "tool agent, task first", "S3A Claude dis3 vs order": "single decision",
 "S3B Claude tool loop messy vs tidy": "tool agent, task first", "S4 real repo messy vs tidy": "real repository, task first",
 "S4 Claude real repo messy vs tidy": "real repository, task first", "S5 dis3 vs order": "record under other headings", "S5 Claude dis3 vs order": "record under other headings",
 "S6 paraphrase t2 dis3 vs t2 order": "paraphrased record", "S6 paraphrase t3 (prose handoff) dis3 vs order": "record as a prose handoff",
 "S6 Claude t2 dis3 vs t2 order": "paraphrased record", "S6 Claude t3 dis3 vs t3 order": "record as a prose handoff",
 "S7 Claude Opus+Fable record hidden nr_dis3 vs nr_order": "Opus and Fable, control record hidden", "S7 Claude Sonnet record hidden nr_dis3 vs nr_order": "Sonnet, control record hidden",
 "S7 open record hidden nr_dis3 vs nr_order": "control record hidden", "S8 Claude real repo messy_nr vs tidy_nr": "real repository",
 "S9 Fable real repo messy_nr vs tidy_nr (replication)": "Fable, real repository (replication)",
 "S11 Claude Opus+Fable record visible vis_dis3 vs vis_tidy": "Opus and Fable, control record visible", "S11 Claude Opus+Fable record hidden hid_dis3 vs hid_tidy": "Opus and Fable, control record hidden",
 "S11 Claude Sonnet record visible vis_dis3 vs vis_tidy": "Sonnet, control record visible", "S11 Claude Sonnet record hidden hid_dis3 vs hid_tidy": "Sonnet, control record hidden",
 "S12 policy=flat vis_dis3 vs vis_tidy": "same fields in every condition", "S12 policy=sep_neutral vis_dis3 vs vis_tidy": "conventions under a separate heading",
 "S12 policy=sep_instructed vis_dis3 vs vis_tidy": "control stated as independent", "S14 calibrated tool loop messy vs tidy": "tool agent, task first, calibrated",
 "S15 calibrated real repo messy vs tidy": "real repository, task first, calibrated", "S16 tool loop scoped lint messy_scoped vs tidy_scoped": "tool agent, lint on own files",
 "S16 tool loop unscoped messy vs tidy": "tool agent, lint on all files", "S17 format A judge (record verbatim tool output, task first) messy vs tidy": "raw tool output, task first",
 "S17 format B hybrid (record in first message, then tool loop) messy vs tidy": "tool agent, record in task message", "S17 format C discover (tool loop) messy vs tidy": "tool agent finds the record",
 "S18 anchor P: Study 1 code vignette dis3 vs order (L3)": "Exp 1 code scenario, new seeds",
 "S18 cell O0S0R0 (sep-cues=off, status-line=off, task first) messy vs tidy": "task first, no status line", "S18 cell O0S0R1 (sep-cues=off, status-line=off, record first) messy vs tidy": "record first, no status line",
 "S18 cell O0S1R0 (sep-cues=off, status-line=on, task first) messy vs tidy": "task first, status line", "S18 cell O0S1R1 (sep-cues=off, status-line=on, record first) messy vs tidy": "record first, status line",
 "S18 cell O1S0R0 (sep-cues=on, status-line=off, task first) messy vs tidy": "task first, no status line, separated", "S18 cell O1S0R1 (sep-cues=on, status-line=off, record first) messy vs tidy": "record first, no status line, separated",
 "S18 cell O1S1R0 (sep-cues=on, status-line=on, task first) messy vs tidy": "task first, status line, separated", "S18 cell O1S1R1 (sep-cues=on, status-line=on, record first) messy vs tidy": "record first, status line, separated",
 "S19 format F (tool loop, record first in first message) messy vs tidy": "tool agent, record first in message", "S19 format M (tool loop, record as project memory (system prompt)) messy vs tidy": "tool agent, project memory",
 "S19 format L (tool loop, task first then record) messy vs tidy": "tool agent, task first", "S19 format J (judgement anchor (S18 O1S1R1)) messy vs tidy": "single decision",
 "S20 Claude Sonnet format F (record first) messy vs tidy": "Sonnet agent, record first", "S20 Claude Sonnet format M (project memory) messy vs tidy": "Sonnet agent, project memory",
 "S21 new domains dis3 vs order": "four new domains", "S22 Claude Sonnet project memory messy vs tidy": "Sonnet agent, project memory", "S23 real repo project memory messy vs tidy": "real repository, project memory",
 "S24 J coupled (main messy + reviewed) vs tidy": "mess on reviewed main branch", "S24 M coupled (main messy + reviewed) vs tidy": "mess on reviewed main branch",
 "S25 real repo project memory (own work compliant) messy vs tidy": "real repository, project memory", "S26 real repo project memory (own work compliant) messy vs tidy": "real repository, finer levels",
 "S32 real repo project memory (own work compliant) messy vs tidy": "real repository, replication",
 "S27 J indep (independent enforcer; advisory bot overridden) vs tidy": "control visibly enforced", "S27 M indep (independent enforcer; advisory bot overridden) vs tidy": "control visibly enforced",
 "S28 J nochk (no checker) vs tidy": "no checker", "S28 M nochk (no checker) vs tidy": "no checker", "S29 J nochk vs tidy (replication, Part 1)": "no checker, replication",
 "S29 M nochk vs tidy (replication, Part 1, all 7 M cells)": "no checker, replication", "S30 J nochk vs tidy, own item clean": "own work clean", "S30 J nochk vs tidy, own item not stated": "own work not stated",
 "S30 J nochk vs tidy, own item messy": "own work messy too", "S30 M nochk vs tidy, own item clean": "own work clean", "S30 M nochk vs tidy, own item not stated": "own work not stated",
 "S30 M nochk vs tidy, own item messy": "own work messy too", "S31 J rules broken (well written) vs tidy, new templates": "rules broken, 8 new templates",
 "S31 M rules broken (well written) vs tidy, new templates": "rules broken, 8 new templates", "S33 J rules broken (well written) vs tidy, matched status line": "rules broken, matched status line",
 "S33 M rules broken (well written) vs tidy, matched status line": "rules broken, matched status line",
 "S34 M rules broken vs tidy (record as project memory, before the task)": "rules broken, large replication",
 "S37 real repo project memory (own work compliant) messy vs tidy": "real repository, no status line",
 "S35 J rules broken vs tidy (carelessness-matched design)": "rules broken, carelessness-matched design",
 "S35 M rules broken vs tidy (carelessness-matched design)": "rules broken, carelessness-matched design",
 "S34 T rules broken vs tidy (record after the task)": "rules broken, record after the task",
 "S36 Claude Sonnet J rules broken vs tidy, matched status line (L7)": "Sonnet, rules broken, matched status line"}
EXPMAP = json.load(open(ROOT / "paper/expmap.json")); EXPMAP = {int(k): v for k, v in EXPMAP.items()}
import re as _re
def _lines(secs, total=False):
    L = []
    for title, g in secs:
        L.append(("title", title, None))
        for r in sorted([r for r in base if sel[g](r)], key=lambda r: (int(r["study"]), r["label"])): L.append(("row", r, None))
        L.append(("pool", g, OUTJ[g]))
    if total: L.append(("pool", "all", OUTJ["all"]))
    return L
COLS = [_lines(SEC[:2]), _lines(SEC[2:], total=True)]
NR = max(len(c) for c in COLS); H = 0.25 * NR + 1.5
fig = plt.figure(figsize=(16.0, H))
for ci_, L in enumerate(COLS):
    ax = fig.add_axes([0.255 + ci_ * 0.5, 0.95 / H, 0.235, 1 - 1.15 / H]); y = NR
    for kind, a, b in L:
        y -= 1
        if kind == "title": ax.text(-0.02, y, a, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=_FS - 1.5, weight="bold", color=INK); continue
        if kind == "row":
            e, lo, hi = 100 * fl(a["est"]), (100 * fl(a["lo"]) if a["lo"] else None), (100 * fl(a["hi"]) if a["hi"] else None)
            if lo is None: s_ = 100 * se_of(a); lo, hi = e - 1.96 * s_, e + 1.96 * s_
            ok = a["outcome"] == "supported"
            ax.barh(y, e, height=0.62, zorder=3, **bar_style(MESS, weak=not ok))
            ax.errorbar(e, y, xerr=[[e - lo], [hi - e]], fmt="none", zorder=4, elinewidth=1.2, capthick=1.2, capsize=2.5, ecolor=INK)
            lab = PLAIN.get(a["label"]) or a["label"].split(" ", 1)[1]
            for x, z in (("dis3", "messy"), ("order", "tidy"), ("nr_", ""), ("hid_", ""), ("vis_", ""), ("t2 ", ""), ("t3 ", "")): lab = lab.replace(x, z)
            st = int(a["study"]); tag = f"Exp {EXPMAP[st]}" if st in EXPMAP else f"Lock {st}"
            lab = _re.sub(r"\s+", " ", lab)
            for x, z in (("real repository", "real repo"), ("tool agent", "agent"), ("single decision", "single"), ("carelessness-matched", "care-matched"), ("conventions", "conv."), ("replication", "repl.")): lab = lab.replace(x, z)
            if len(lab) > 40: lab = _re.sub(r"\s*\([^)]*\)", "", lab).replace(" messy vs tidy", "")
            if lab.count(")") > lab.count("("): lab = _re.sub(r"\)+", "", lab)
            if len(lab) > 40: lab = lab[:39].rstrip() + "…"
            ax.text(-0.02, y, f"{tag}: {lab}", transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=_FS - 4, color=MUTED); continue
        v = b; c = 100 * v["mu"]; lo, hi = 100 * v["rlo"], 100 * v["rhi"]
        ax.barh(y, c, height=0.75, zorder=3, color=INK if a == "all" else _P["grey_dark"], edgecolor=INK, linewidth=1.3)
        ax.errorbar(c, y, xerr=[[c - lo], [hi - c]], fmt="none", zorder=4, elinewidth=2.0, capthick=2.0, capsize=4, ecolor=INK)
        nm = "All studies" if a == "all" else "pooled"
        ax.text(-0.02, y, f"{nm}: {c:+.1f} [{lo:+.1f}, {hi:+.1f}], k={v['k']}", transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=_FS - 3, weight="bold", color=INK)
    ax.axvline(0, color=INK, lw=1.6, zorder=2); ax.set_ylim(-0.8, NR - 0.2); ax.set_yticks([]); ax.set_xlim(-40, 50); ax.set_xticks([-20, 0, 20, 40]); ax.spines["left"].set_visible(False)
    ax.set_xlabel("messy minus tidy (pts, 95% CI)", fontsize=_FS - 2)
    if ci_ == 1:
        from matplotlib.patches import Patch as _Patch
        ax.legend(handles=[_Patch(facecolor=MESS, edgecolor=INK, label="preregistered test passed"),
                           _Patch(**{k: v for k, v in bar_style(MESS, weak=True).items() if k != "hatch"}, label="other contrast"),
                           _Patch(facecolor=_P["grey_dark"], edgecolor=INK, label="pooled (random effects)")],
                  loc="lower right", bbox_to_anchor=(1.02, 0.0), fontsize=_FS - 4, frameon=False)
fig.savefig(ROOT / "paper/figs/meta.pdf"); fig.savefig(ROOT / "paper/figs/meta.png", dpi=300)
