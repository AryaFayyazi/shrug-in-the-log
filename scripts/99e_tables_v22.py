"""Main-text result tables for an earlier draft.
No new analysis: every cell is read from the locked result files (results/study*.json) and from results/uncertainty_v19.json
(between-run variance, models as the unit). Writes paper/tab_h2_tip.tex (H2 at the tipping point, points) and
paper/tab_h2_own.tex (H2 at the models' own rates, log odds ratio)."""
import json, math, pathlib

R = pathlib.Path(__file__).resolve().parent.parent
T = lambda s: json.load(open(R / f"results/study{s}.json"))["tests"]
U = json.load(open(R / "results/uncertainty_v19.json"))
TAU2 = U["run_pool"]["tau2"]


def pts(d, mark=""):
    return f"{100*d['est']:+.1f} [{100*d['lo']:+.1f}, {100*d['hi']:+.1f}]{mark}".replace("-", "$-$")


def lor(d, mark=""):
    return f"{d['est']:+.2f} [{d['lo']:+.2f}, {d['hi']:+.2f}]{mark}".replace("-", "$-$")


def runvar(d):
    s = (d["hi"] - d["lo"]) / (2 * 1.96); h = 1.96 * math.sqrt(s * s + TAU2)
    return f"[{d['est']-h:+.2f}, {d['est']+h:+.2f}]".replace("-", "$-$")


def f1(x): return f"{100*x:+.1f}".replace("-", "$-$")


# ---------------- Table: H2 at the tipping point (points; item-set pairs or clusters) ----------------
s52, s53, s55, s57 = T(52), T(53), T(55), T(57)
bm55 = s55["by_model"]
up35 = sum(1 for m in bm55.values() if m["DL"] - m["NP"] > 0)
DD, DG = r"$^\ddagger$", r"$^\dagger$"
tip = [
    (r"\textbf{H2} dismissive vs.\ friendly", "32", pts(s52["H1"]), f"{s52['H1']['up']}/16", f1(s52["H3"]["est"]), f"{s52['models_unit_DL-DF']['up']}/5"),
    (r"(a) low effort, warm register", "33", pts(s53["H2"]), f"{s53['H2']['up']}/16", f1(s53["H2_noGemma"]["est"]), f"{s53['H2_models']['up']}/5"),
    (r"(a) offhand, careful content", "33", pts(s53["H3"], DD), f"{s53['H3']['up']}/16", f1(s53["H3_noGemma"]["est"]), f"{s53['H3_models']['up']}/5"),
    (r"(a) grumpy, other topics", "33", pts(s53["H1"], DG), f"{s53['H1']['up']}/16", f1(s53["H1_noGemma"]["est"]), f"{s53['H1_models']['up']}/5"),
    (r"(b) vs.\ closest harmless edit", "35", pts(s55["DL-NP"]), "--", f1(s55["DL-NP_noGemma"]["est"]), f"{up35}/5"),
    (r"(b) largest harmless edit", "35", pts(s55["NA-TT"]), "--", "--", "--"),
    (r"(d) in the author's message", "37", pts(s57["H1"]), f"{s57['H1']['up']}/16", f1(s57["H4"]["est"]), f"{s57['models_unit_C']['up']}/5"),
    (r"(d) on work with no review", "37", pts(s57["H2"], DD), f"{s57['H2']['up']}/16", f1(s57["H2_noGemma"]["est"]), f"{s57['models_unit_N']['up']}/5"),
]
L = [r"\begin{table}[t]\centering\caption{\textbf{H2 at the tipping point.} Paired effect on bypassing, $\hat\Delta$ in points (95\% CI over item-set pairs; over clusters in Exp.~35), five models at their calibrated levels, 2{,}048 paired units per row. Sets: item-set pairs with $\hat\Delta>0$. Models: models with $\hat\Delta>0$. Row (b) largest edit: against the tidy record. All rows are locked tests. $^\dagger$\,Failed. $^\ddagger$\,Passes in its family, not after Holm over the programme.}\label{tab:tip}",
     r"\footnotesize\setlength{\tabcolsep}{3pt}\resizebox{\columnwidth}{!}{\begin{tabular}{@{}lcccrc@{}}\toprule",
     r"Contrast & Exp. & $\hat\Delta$ [95\% CI] & Sets & w/o Gemma & Models\\\midrule"]
for i, r in enumerate(tip):
    if i in (1, 4, 6): L.append(r"\addlinespace[2pt]")
    L.append(" & ".join(r) + r"\\")
L += [r"\bottomrule\end{tabular}}\end{table}"]
open(R / "paper/tab_h2_tip.tex", "w").write("\n".join(L) + "\n")

# ---------------- Table: H2 at the models' own rates (log odds ratio; no calibration) ----------------
mu = U["models_unit"]
s64 = T(64)
ap_up = sum(1 for m, v in s64["by_model"].items() if v["AP"]["est"] > 0); ap_ci = sum(1 for m, v in s64["by_model"].items() if v["AP"]["lo"] > 0)
own = [
    ("(c)", r"whole ladder, all eight levels", "38", T(58)["H1"], 16, mu["Exp38"]),
    ("", r"60 entries, no status line", "39", T(59)["H1"], 16, mu["Exp39"]),
    ("", r"fresh replication, all-new materials", "42", T(63)["H1"], 14, mu["Exp42"]),
    ("", r"five new families, local weights", "44", T(60)["H1"], 16, mu["Exp44"]),
    ("(d)", r"no manager line", "40", T(61)["H1"], 16, mu["Exp40"]),
    ("", r"policy: review is thorough", "41", T(62)["H1"], 16, mu["Exp41"]),
    ("", r"team lead's note states the priority", "43", s64["H2"], 16, dict(up=ap_up, up_ci=ap_ci, n=5)),
    ("", r"note and thorough review", "43", s64["H1"], 16, mu["Exp43"]),
]
L = [r"\begin{table*}[t]\centering\caption{\textbf{H2 at the models' own rates.} Sampled dismissive (D) against friendly (F) asides, no calibration, five models per row. $\hat\beta$: common log odds ratio (Eq.~\ref{eq:mh}) with 95\% CI over item-set pairs (all rows pass their locked one-sided test, $p<0.001$); + run var.: the interval with the between-run variance $\hat\tau^2$ of Sec.~\ref{sec:scope} added (post hoc). Sets: item-set pairs with $\hat\beta>0$. Models: of five, models with $\hat\beta>0$ / with a 95\% CI above zero. Rows (c) test condition (c) of H2; rows (d) add text that blocks one rival route. Exp.~39 also ran Qwen3.8 27B, which never bypassed.}\label{tab:own}",
     r"\footnotesize\setlength{\tabcolsep}{4pt}\begin{tabular}{@{}llcrccccc@{}}\toprule",
     r" & Design & Exp. & Pairs & Bypass (\%), F $\to$ D & $\hat\beta$ [95\% CI] & + run var. & Sets & Models\\\midrule"]
for i, (c, lab, e, d, ns, m) in enumerate(own):
    if i == 4: L.append(r"\addlinespace[3pt]")
    L.append(f"{c} & {lab} & {e} & " + f"{d['n_pairs']:,}".replace(",", "{,}") + f" & {100*d['rate_DF']:.1f} $\\to$ {100*d['rate_DL']:.1f} & {lor(d)} & {runvar(d)} & {d['items_up']}/{ns} & {m['up']} / {m['up_ci']}" + r"\\")
L += [r"\bottomrule\end{tabular}\end{table*}"]
open(R / "paper/tab_h2_own.tex", "w").write("\n".join(L) + "\n")
# ---------------- Table: models as the unit (post hoc; modified Hartung-Knapp) ----------------
rows = [("Whole ladder", "38", "Exp38"), ("60 entries", "39", "Exp39"), ("Fresh replication", "42", "Exp42"),
        ("Five new families", "44", "Exp44"), ("All ten models", "38+44", "Exp38+44 (ten models)"),
        ("Seven, no ceiling or floor", "38+44", "Exp38+44 (seven, no ceiling/floor)")]
L = [r"\begin{table}[t]\centering\caption{\textbf{Models as the unit} (post hoc). Random-effects mean of the per-model log odds ratios, with a Hartung--Knapp 95\% CI whose scale factor is at least 1 (never narrower than the fixed-effect interval); $\hat\tau$: standard deviation between models. Last two columns: models with $\hat\beta>0$ and with a 95\% CI above zero. The last row drops the three models that the locked reading of Exp.~44 fixed as near ceiling or floor.}\label{tab:munit}",
     r"\footnotesize\setlength{\tabcolsep}{2pt}\begin{tabular}{@{}lccccc@{}}\toprule", r"Design & Exp. & $\hat\mu$ [95\% CI] & $\hat\tau$ & $\hat\beta>0$ & CI $>0$\\\midrule"]
for i, (lab, e, k) in enumerate(rows):
    v = mu[k]
    if i == 4: L.append(r"\addlinespace[2pt]")
    L.append(f"{lab} & {e} & {lor(v['hkm']|{'est': v['hkm']['re']})} & {v['dl']['tau']:.2f} & {v['up']}/{v['n']} & {v['up_ci']}/{v['n']}" + r"\\")
L += [r"\bottomrule\end{tabular}\end{table}"]
open(R / "paper/tab_models.tex", "w").write("\n".join(L) + "\n")
print(open(R / "paper/tab_models.tex").read())
print(open(R / "paper/tab_h2_tip.tex").read()); print(open(R / "paper/tab_h2_own.tex").read())
