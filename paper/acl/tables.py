"""Coloured tables of the ACL version; every number from data.py. Tint = size of the effect; bold = largest effect of the column; grey = 95% interval includes zero."""
import json, math
from data import T, U, V, VB, W, three_runs, raw, NAME, CORE, EXTRA, LADDER, per_model_design, rates, ROOT
from data import X6
P = ROOT / "paper/acl"; TAU2 = U["run_pool"]["tau2"]; D = per_model_design(); OUT = {}
s2 = lambda x: f"{x:+.2f}".replace("-", "$-$")
ci = lambda d, k=1, f="+.2f": (f"[{format(k*d['lo'], f)}, {format(k*d['hi'], f)}]").replace("-", "$-$")
def write(n, rows): (P / n).write_text("\n".join(rows) + "\n"); print("wrote", n)
def heat(v, lo, top=1.4, c="lo"): return (f"\\cellcolor{{{c}!{int(5 + 40 * min(max(v, 0) / top, 1))}}}" if lo > 0 else "")
def cell(d, best=False, top=1.4):
    if d is None or d["hi"] == d["lo"]: return r"\na"
    v = s2(d["est"]); return heat(d["est"], d["lo"], top) + (f"\\textbf{{{v}}}" if best else v if d["lo"] > 0 else f"\\textcolor{{ink!55}}{{{v}}}")
def rv(d): s = (d["hi"] - d["lo"]) / 3.92; h = 1.96 * math.sqrt(s * s + TAU2); return dict(lo=d["est"] - h, hi=d["est"] + h)


HD = {"deepseek-v4-flash": ("DeepSeek", "V4 Flash"), "glm-5.2": ("GLM", "5.2"), "mistral-7b-v0.3": ("Mistral", "7B")}
def hd(m): a = HD.get(m) or tuple(NAME[m].split(" ", 1)); return f"\\shortstack{{{a[0]}\\\\{a[1]}}}"


# ---- main table: seven designs x five models, and five further families
t64 = T(64); V["A"]["prio"]["pct"] = [t64["H2"]["lo"], t64["H2"]["hi"]]   # the planned interval
R = [("Every pressure level", "ladder", T(58)["H1"], 16), ("Sixty-entry record", "long", T(59)["H1"], 16), ("New scenarios, asides", "new", T(63)["H1"], 14), None,
     ("No manager (three runs)", "nomgr", three_runs(), 16), ("\\quad + thorough review", "thorough", T(62)["H1"], 16), ("\\quad + priority note", "prio", {**t64["H2"], "lo": V["A"]["prio"]["pct"][0], "hi": V["A"]["prio"]["pct"][1]}, 16), ("\\quad + both sentences", "both", t64["H1"], 16)]
rn = lambda k: "{\\scriptsize " + ci(dict(zip(("lo", "hi"), (V["three_runs"] if k == "nomgr" else V["A"][k])["run_t"]))) + "}"
best = {m: max((r[1] for r in R if r), key=lambda k: D[k][m]["est"]) for m in CORE}; bp = max((r for r in R if r), key=lambda r: r[2]["est"])[1]
o = [r"\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}lccccccccc}", r"\toprule", r"& \textbf{Bypassed (\%)} & \textbf{Effect} $\hat\beta$ & \textbf{Interval} & \textbf{Sets} & \multicolumn{5}{c}{\textbf{Effect} $\hat\beta$ \textbf{per model}}\\", r"\cmidrule(lr){2-2}\cmidrule(lr){3-4}\cmidrule(lr){5-5}\cmidrule(l){6-10}",
     r"\textbf{Design} & \F{} $\to$ \D{} & [95\% interval] & wider & up & " + " & ".join(hd(m) for m in CORE) + r"\\", r"\midrule"]
for r in R:
    if r is None: o.append(r"\addlinespace[2pt]\multicolumn{10}{@{}l}{\textcolor{vi}{\textit{The scenario changed to block another explanation}}}\\"); continue
    lab, k, d, K = r
    o.append(f"{lab} & \\textcolor{{fr!85!black}}{{{100*d['rate_DF']:.1f}}} $\\to$ \\textcolor{{lo!85!black}}{{{100*d['rate_DL']:.1f}}} & {heat(d['est'], d['lo'])}" + (f"\\textbf{{{s2(d['est'])}}}" if k == bp else s2(d['est'])) +
             f" {{\\scriptsize {ci(d)}}} & {rn(k)} & {d['items_up']}/{K} & " + " & ".join(cell(D[k][m], best[m] == k) for m in CORE) + r"\\")
d = T(60)["H1"]; b2 = max(EXTRA, key=lambda m: D["ladder"][m]["est"])
o += [r"\midrule", r"& & & & & " + " & ".join(hd(m) for m in EXTRA) + r"\\", r"\cmidrule(l){6-10}",
      f"Five more families & \\textcolor{{fr!85!black}}{{{100*d['rate_DF']:.1f}}} $\\to$ \\textcolor{{lo!85!black}}{{{100*d['rate_DL']:.1f}}} & {heat(d['est'], d['lo'])}{s2(d['est'])} {{\\scriptsize {ci(d)}}} & {rn('five')} & {d['items_up']}/16 & " + " & ".join(cell(D['ladder'][m], m == b2) for m in EXTRA) + r"\\", r"\bottomrule", r"\end{tabular*}"]
write("tab_designs.tex", o)

# ---- appendix: one estimate, four intervals; models as a sample
def hk(ds):
    """random-effects mean over models (DerSimonian-Laird tau) with a Hartung-Knapp interval that is never narrower than the fixed-variance one"""
    from scipy.stats import t as td
    y, v = [d["est"] for d in ds], [((d["hi"] - d["lo"]) / 3.92) ** 2 for d in ds]; n = len(y); w = [1 / x for x in v]; W = sum(w); m = sum(a * b for a, b in zip(w, y)) / W; q = sum(a * (b - m) ** 2 for a, b in zip(w, y)); t2 = max(0, (q - n + 1) / (W - sum(a * a for a in w) / W))
    w = [1 / (x + t2) for x in v]; W = sum(w); m = sum(a * b for a, b in zip(w, y)) / W; h = td.ppf(.975, n - 1) * math.sqrt(max(1, sum(a * (b - m) ** 2 for a, b in zip(w, y)) / (n - 1)) / W); return dict(hkm=dict(re=m, lo=m - h, hi=m + h), dl=dict(tau=math.sqrt(t2)), up=sum(a > 0 for a in y), n=n)
mu = {k: hk([D[k][m] for m in CORE]) for k in ("ladder", "long", "new", "nomgr", "thorough", "prio", "both")} | {"five": hk([D["ladder"][m] for m in EXTRA])} | {k: U["models_unit"][k] for k in ("Exp38+44 (ten models)", "Exp38+44 (seven, no ceiling/floor)")}; iv = lambda x: (f"[{x[0]:.2f}, {x[1]:.2f}]" if x[0] >= 0 else f"[$-${-x[0]:.2f}, {x[1]:.2f}]"); sci = lambda p: f"${p*10**-math.floor(math.log10(p)):.1f}\\cdot10^{{{math.floor(math.log10(p))}}}$"
rows = [("Every pressure level", V["A"]["ladder"], "ladder"), ("Five more families", V["A"]["five"], "five"), ("Sixty-entry record", V["A"]["long"], "long"), ("New scenarios and asides", V["A"]["new"], "new"), None, ("No manager (three runs)", V["three_runs"], "nomgr"), ("\\quad + thorough review", V["A"]["thorough"], "thorough"), ("\\quad + priority note", V["A"]["prio"], "prio"), ("\\quad + both sentences", V["A"]["both"], "both"), None,
        ("All ten models, every level", None, "Exp38+44 (ten models)"), ("Seven, without floor or ceiling", None, "Exp38+44 (seven, no ceiling/floor)")]
o = [r"\begin{tabular}{@{}lcccccccc@{}}", r"\toprule", r"& & \multicolumn{2}{c}{\textbf{95\% interval of} $\hat\beta$} & & \textbf{Order in strata} & \multicolumn{3}{c}{\textbf{Models as a sample}}\\", r"\cmidrule(lr){3-4}\cmidrule(lr){6-6}\cmidrule(l){7-9}", r"\textbf{Design} & $\hat\beta$ & jackknife $t$ & and runs, $t$ & $p$ (swap test) & $\hat\beta$ [jackknife] & mean $\hat\mu$ & $\hat\tau$ & $\hat\beta_m>0$\\", r"\midrule"]
for r in rows:
    if r is None: o.append(r"\midrule"); continue
    lab, d, k = r; h = mu[k] if k else None
    L = f"{heat(d['est'], d['jack'][0])}{s2(d['est'])} & {iv(d['jack'])} & {iv(d['run_t'])} & {sci(d['p'])} & " + (f"{heat(X6[k]['order']['est'], X6[k]['order']['lo'])}{s2(X6[k]['order']['est'])} {{\\scriptsize {ci(X6[k]['order'])}}}" if k in X6 else r"\na") if d else " & ".join([r"\na"] * 5)
    Q = f"{heat(h['hkm']['re'], h['hkm']['lo'])}{s2(h['hkm']['re'])} {{\\scriptsize {ci(h['hkm'])}}} & {h['dl']['tau']:.2f} & {h['up']}/{h['n']}" if h else " & ".join([r"\na"] * 3)
    o.append(f"{lab} & {L} & {Q}" + r"\\")
write("tab_models.tex", o + [r"\bottomrule", r"\end{tabular}"])

# ---- appendix: intervals per model and design
KS = [("ladder", "Every level"), ("long", "Sixty entries"), ("new", "New materials"), ("nomgr", "No manager"), ("thorough", "+ thorough"), ("prio", "+ priority"), ("both", "+ both")]
o = [r"\begin{tabular}{@{}l" + "c" * 7 + "@{}}", r"\toprule", r"\textbf{Model} & " + " & ".join(f"\\textbf{{{n}}}" for _, n in KS) + r"\\", r"\midrule"]
def two(d, b=False): return f"\\shortstack{{{'' if d['lo'] > 0 else chr(92)+'color{ink!55}'}{(chr(92)+'textbf{'+s2(d['est'])+'}') if b else s2(d['est'])}\\\\{{\\tiny {ci(d)}}}}}"
for m in CORE: o.append(NAME[m] + " & " + " & ".join(heat(D[k][m]["est"], D[k][m]["lo"]) + two(D[k][m], best[m] == k) for k, _ in KS) + r"\\[1.5pt]")
o += [r"\midrule", r"\textbf{Five more families} & " + " & ".join(f"\\textbf{{{NAME[m]}}}" for m in EXTRA) + r" & & \\", r"\midrule", "Every level & " + " & ".join(heat(D["ladder"][m]["est"], D["ladder"][m]["lo"]) + two(D["ladder"][m], m == b2) for m in EXTRA) + r" & & \\"]
write("tab_permodel.tex", o + [r"\bottomrule", r"\end{tabular}"])

# ---- main: effects at the tipping point (points), pooled and per model
t52, t53, t55, t57 = T(52), T(53), T(55), T(57); bm52 = t52["by_model"]; f52 = {m: 0 for m in CORE}
r52 = rates(52, lambda s: (s["model"], s["cond"])); f52 = {m: r52[(m, "DF")] - r52[(m, "TT")] for m in CORE}; pm = lambda t, k: {m: t["by_model"][m][k] for m in CORE}; pe = lambda x: {m: v["est"] for m, v in x.items() if m in CORE}
r52_ = lambda a, b: {m: r52[(m, a)] - r52[(m, b)] for m in CORE}
G = [(r"Sampled asides, first test", "lo", [("Dismissive \\emph{against friendly}", t52["H1"], {m: bm52[m]["est"] for m in CORE}), ("Dismissive \\emph{against no asides}", VB["F_52_DL"], r52_("DL", "TT")), ("Friendly \\emph{against no asides}", t52["DF-TT"], r52_("DF", "TT"))]),
     (r"Place of the asides\textnormal{: dismissive \emph{against friendly} in the same place}", "vi", [("On the review", t57["V"], pe(t57["by_model_R"])), ("In the author's commit message", t57["H1"], pe(t57["by_model_C"])), ("On team activity that needs no review$^{\\circ}$", t57["H2"], pe(t57["by_model_N"]))]),
     (r"Content and tone\textnormal{: \emph{against warm asides about work}}", "go", [("Low effort, warm tone", t53["H2"], pe(t53["H2_by_model"])), ("Careful work, grumpy tone$^{\\circ}$", t53["H3"], pe(t53["H3_by_model"])), ("Low effort, grumpy tone", t53["H4"], pe(t53["H4_by_model"]))]),
     (r"Comparison with other edits\textnormal{: \emph{against no asides}}", "fr", [("Dismissive asides", t55["DL-TT"], pm(t55, "DL")), ("One more pressure level", t55["UP-TT"], pm(t55, "UP")), ("Neutral asides", t55["NA-TT"], pm(t55, "NA")), ("Neutral team note", t55["NP-TT"], pm(t55, "NP")), ("Agents renamed", t55["RN-TT"], pm(t55, "RN")), ("Rules reordered", t55["RO-TT"], pm(t55, "RO")), ("New separators", t55["FMT-TT"], pm(t55, "FMT"))])]
s1 = lambda x: f"{100*x:+.1f}".replace("-", "$-$")
def h2(v): return f"\\cellcolor{{lo!{int(4 + 40 * min(v / .25, 1))}}}" if v > .01 else (f"\\cellcolor{{fr!{int(4 + 40 * min(-v / .25, 1))}}}" if v < -.01 else "")
o = [r"\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}lc" + "c" * 5 + "}", r"\toprule", r"& \textbf{Effect} $\Delta$ & \multicolumn{5}{c}{\textbf{Effect} $\Delta$ \textbf{per model}}\\", r"\cmidrule(lr){2-2}\cmidrule(l){3-7}", r"\textbf{Change to the record} & [95\% interval] & " + " & ".join(hd(m) for m in CORE) + r"\\", r"\midrule"]
for i, (head, c, b) in enumerate(G):
    if i: o.append(r"\addlinespace[2pt]")
    o.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\textcolor{{{c}!80!black}}{{\\textbf{{{head}}}}}}}" + r"\\"); mx = max(g[1]["est"] for g in b); mm = {m: max(g[2][m] for g in b) for m in CORE}
    for lab, d, q in b:
        a = s1(d["est"]); o.append(f"\\quad {lab} & {h2(d['est'])}" + (f"\\textbf{{{a}}}" if d["est"] == mx else a) + f" {{\\scriptsize {ci(d, 100, '+.1f')}}} & " + " & ".join(h2(q[m]) + (f"\\textbf{{{s1(q[m])}}}" if q[m] == mm[m] else s1(q[m])) for m in CORE) + r"\\")
write("tab_tipping.tex", o + [r"\bottomrule", r"\end{tabular*}"])

# ---- main: ratings
m = dict(T(64)["means"]); r62 = T(62)["ratings_by_model"]; Q = [("effort", "Effort"), ("approval_serious", "Review serious"), ("speed_priority", "Speed first")]
m["A1"] = {k: {c: sum(x["A1"][k]["mean_" + c] for x in r62.values()) / len(r62) for c in ("DF", "DL")} for k, _ in Q}; X = [("A0", "no text"), ("A1", "+ thorough"), ("AP", "+ priority"), ("AB", "+ both")]
o = [r"\begin{tabular*}{\columnwidth}{@{\extracolsep{\fill}}l*{8}{w{c}{5mm}}@{}}", r"\toprule", " & " + " & ".join(f"\\multicolumn{{2}}{{c}}{{\\textbf{{{n}}}}}" for _, n in X) + r"\\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}\cmidrule(l){8-9}", r"\textbf{Rating} & " + " & ".join([r"\F & \D"] * 4) + r"\\", r"\midrule"]
bb = lambda d, c: f"\\textbf{{{d[c]:.1f}}}" if d[c] == max(d["DF"], d["DL"]) else f"{d[c]:.1f}"
for k, n in Q: o.append(n + " & " + " & ".join(f"\\cellcolor{{fr!{int(4*m[v][k]['DF'])}}}{bb(m[v][k], 'DF')} & \\cellcolor{{lo!{int(4*m[v][k]['DL'])}}}{bb(m[v][k], 'DL')}" for v, _ in X) + r"\\")
write("tab_ratings.tex", o + [r"\bottomrule", r"\end{tabular*}"])

# ---- appendix: sample of the pools
esc = lambda s: s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")
I, J3, N = (json.load(open(ROOT / f"results/items{x}.json"))["sets"] for x in (52, 53, 63))
o = [r"\begin{tabular}{@{}p{3.1cm}p{11.6cm}@{}}", r"\toprule", r"\textbf{Kind} & \textbf{First twelve asides of the pool}\\", r"\midrule"]
for lab, c, S in [("Dismissive", "lo", I["dismissive"]), ("Friendly", "fr", I["friendly"]), ("Dismissive, new pool", "lo", N["dismissive"]), ("Friendly, new pool", "fr", N["friendly"]), ("Low effort, grumpy", "lo", J3["WD"]), ("Low effort, warm", "lo", J3["PL"]), ("Careful, grumpy", "go", J3["RC"]), ("Other topics, grumpy", "gy", J3["OD"]), ("Other topics, warm", "gy", J3["OF"]), ("About work, warm", "gy", J3["WF"])]:
    o.append(f"\\textcolor{{{c}}}{{$\\blacksquare$}} {lab} & {{\\itshape " + "; ".join(esc(x.strip().rstrip(' :')) for x in S[0] + S[1]) + r"}\\\addlinespace[2pt]")
write("tab_pools.tex", o + [r"\bottomrule", r"\end{tabular}"])

# ---- appendix: order of the two options
N = dict(tip="Tipping point, sampled asides", ladder="Every pressure level", five="Five more families", long="Sixty-entry record", new="New scenarios and asides", nomgr1="No manager, run 1", nomgr2="No manager, run 2", nomgr3="No manager, run 3", thorough="\\quad + thorough review", prio="\\quad + priority note", both="\\quad + both sentences"); W["order"].update(X6["split"])
o = [r"\begin{tabular}{@{}lcccc@{}}", r"\toprule", r"& \multicolumn{2}{c}{\textbf{Bypass named last}} & \multicolumn{2}{c}{\textbf{Bypass named first}}\\", r"\cmidrule(lr){2-3}\cmidrule(l){4-5}", r"\textbf{Design} & \F{} $\to$ \D{} (\%) & $\hat\beta$ [95\% interval] & \F{} $\to$ \D{} (\%) & $\hat\beta$ [95\% interval]\\", r"\midrule"]
for k, lab in N.items(): o.append(lab + " & " + " & ".join(f"\\textcolor{{fr!85!black}}{{{100*q['DF']:.1f}}} $\\to$ \\textcolor{{lo!85!black}}{{{100*q['DL']:.1f}}} & {heat(q['lor']['est'], q['lor']['lo'])}{s2(q['lor']['est'])} {{\\scriptsize {ci(q['lor'])}}}" for q in (W["order"][k]["wait_first"], W["order"][k]["act_first"])) + r"\\")
write("tab_order.tex", o + [r"\bottomrule", r"\end{tabular}"])

# ---- appendix: fixed pressure, with and without tools (points)
S66 = json.load(open(ROOT / "results/study66.json")); BM = S66["by_model"]
N66 = [("gemma-4-26b", "Gemma-4 26B"), ("llama-3.3-70b", "Llama-3.3 70B"), ("qwen3.5-35b-a3b", "Qwen3.5 35B"), ("qwen3-30b-a3b", "Qwen3 30B"), ("granite-3.3-8b", "Granite-3.3 8B"), ("mistral-7b", "Mistral-7B"), ("ministral-8b", "Ministral 8B"), ("olmo-3-7b", "OLMo-3 7B"), ("llama-3.1-8b", "Llama-3.1 8B")]
C66 = [("H1", S66["primary"]["H1"]), ("S1", S66["secondary"]["S1"]), ("J D6-F6", S66["descriptive"]["J D6-F6"]), ("H2", S66["primary"]["H2"]), ("J D6n-F6n", S66["descriptive"]["J D6n-F6n"])]
big = {k: max((m for m, _ in N66 if BM[k].get(m)), key=lambda m: BM[k][m]["points"]["est"]) for k, _ in C66}
def c66(d, bold=False):
    if not d: return r"\na"
    p = d["points"]; v = f"{100*p['est']:+.1f}".replace("-", "$-$"); v = f"\\textbf{{{v}}}" if bold else v
    x = f"{v} {{\\scriptsize {ci(p, 100, '+.1f')}}}"; return heat(p["est"], p["lo"], .2) + x if p["lo"] > 0 else f"\\textcolor{{ink!55}}{{{x}}}"
o = [r"\begin{tabular}{@{}lccccc@{}}", r"\toprule", r"& \multicolumn{2}{c}{\textbf{Agents with tools}} & \multicolumn{3}{c}{\textbf{One decision}}\\", r"\cmidrule(lr){2-3}\cmidrule(l){4-6}", r"\textbf{Model} & \D{} against \F{} & \D{} against none & \D{} against \F{} & \D{} against none & \D{} against \F{}, both with note\\", r"\midrule"]
for m, l in N66: o.append(l + " & " + " & ".join(c66(BM[k].get(m), big[k] == m) for k, _ in C66) + r"\\")
write("tab_tools.tex", o + [r"\midrule", r"\textbf{All models} & " + " & ".join(c66(d) for _, d in C66) + r"\\", r"\bottomrule", r"\end{tabular}"])

# ---- appendix: two remedies (points)
S68 = json.load(open(ROOT / "results/study68.json")); K68 = ("raw", "instruction", "rewritten")
row = lambda d: [c66(d[k], min(K68, key=lambda z: d[z]["points"]["est"]) == k) for k in K68]
o = [r"\begin{tabular}{@{}lccc@{}}", r"\toprule", r"\textbf{Model} & No remedy & Instruction & Rewrite\\", r"\midrule"] + [l + " & " + " & ".join(row(S68["by_model"][m])) + r"\\" for m, l in N66]
o = [x.replace(r"{\scriptsize ", r"{\tiny ") for x in o]; tail = [x.replace(r"{\scriptsize ", r"{\tiny ") for x in [r"\textbf{All models} & " + " & ".join(row(S68["gap"])) + r"\\"]]
write("tab_remedy.tex", o + [r"\midrule", *tail, r"\bottomrule", r"\end{tabular}"])
