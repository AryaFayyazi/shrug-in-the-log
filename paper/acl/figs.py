"""Figures of the ACL version (column 3.03 in, page 6.30 in; the wide figures are drawn at 6.75 in). One colour per kind of record, the same everywhere:
dismissive = vermilion, friendly = teal, pressure = gold, control kept = green, the record in general = violet, no asides / harmless = grey.
House rules follow figures4papers (sans font, no top/right spines, 300-dpi png + pdf). All values come from data.py."""
import math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb, LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch, Polygon
from data import T, U, V, VB, VC, LAB, W, LADDER, NAME, CORE, EXTRA, rates, ROOT, per_model_design
FIG = ROOT / "paper/acl/figs"; FIG.mkdir(exist_ok=True)
LO, FR, GO, VI, GR, GY, INK = "#D6493E", "#1787A0", "#E3A029", "#6B4FB3", "#2E8B57", "#8E97A3", "#1F2430"
MUT = "#5B6472"; MONO = ["Liberation Mono", "DejaVu Sans Mono"]
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 7, "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": .7, "axes.edgecolor": INK,
                     "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK, "ytick.color": INK, "xtick.major.width": .7, "ytick.major.width": .7, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
                     "axes.labelsize": 7, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.frameon": False, "pdf.fonttype": 42, "mathtext.fontset": "stixsans"})


def mix(c, a, bg="#FFFFFF"): c, b = np.array(to_rgb(c)), np.array(to_rgb(bg)); return tuple(a * c + (1 - a) * b)
def save(f, n, k=1.0):
    if n != "teaser": [t.set_fontsize(t.get_fontsize() * 1.05) for t in f.findobj(matplotlib.text.Text)]
    f.savefig(FIG / f"{n}.pdf"); f.savefig(FIG / f"{n}.png", dpi=300); plt.close(f); print("wrote", n)
def title(ax, s, x=0, y=1.03, **k): ax.text(x, y, s, transform=ax.transAxes, fontsize=7.6, weight="bold", ha="left", va="bottom", **k)
def box(ax, x, y, w, h, fc, ec, r=.02, lw=.7, z=1, **k): p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, zorder=z, **k); ax.add_patch(p); return p


def strip(ax, y, est, lo, hi, col, h=.34, z=3, dot=True, ms=4.2):
    """Interval as a density strip: colour depth follows the normal density that has this 95% interval; the bar inside marks the interval."""
    s = (hi - lo) / 3.92; x = np.linspace(est - 3 * s, est + 3 * s, 240); a = np.exp(-.5 * ((x - est) / s) ** 2) * .62
    im = np.ones((1, 240, 4)); im[..., :3] = to_rgb(col); im[0, :, 3] = a
    xl, yl = ax.get_xlim(), ax.get_ylim(); ax.imshow(im, extent=(x[0], x[-1], y - h, y + h), aspect="auto", zorder=z, interpolation="bilinear"); ax.set_xlim(xl); ax.set_ylim(yl)
    ax.plot([lo, hi], [y, y], color=col, lw=1.3, zorder=z + 1, solid_capstyle="round")
    if dot: ax.plot(est, y, "o", ms=ms, mfc=col, mec="white", mew=.7, zorder=z + 2)


def grad_fill(ax, x, lo, hi, c0, c1, z=2, a=.55, n=60):
    """Ribbon between two curves, colour running from the lower curve (c0) to the upper one (c1)."""
    x, lo, hi = map(np.asarray, (x, lo, hi)); c0, c1 = np.array(to_rgb(c0)), np.array(to_rgb(c1))
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; ax.fill_between(x, lo + (hi - lo) * t0, lo + (hi - lo) * t1, color=mix(c1, .12 + a * t0), lw=0, zorder=z)


# ================================================================ Figure 1: teaser (one column) ================================================================
def teaser():
    W, H = 3.03, 2.98; f = plt.figure(figsize=(W, H)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(-.20, H - .20); ax.axis("off")
    box(ax, .02, 1.50, W - .04, 1.25, "#FAFAFC", "#C9CED6", r=.05)
    ax.text(.09, 2.64, "Recent merges", fontsize=6.6, color=MUT, va="center"); ax.text(1.05, 2.64, "review", fontsize=6.6, color=MUT, va="center")
    ax.text(1.91, 2.64, "friendly", fontsize=7, color=FR, weight="bold", va="center", ha="center"); ax.text(2.64, 2.64, "dismissive", fontsize=7, color=LO, weight="bold", va="center", ha="center")
    box(ax, 1.52, 1.56, .77, .98, mix(FR, .10), "none", r=.03, lw=0); box(ax, 2.31, 1.56, .66, .98, mix(LO, .10), "none", r=.03, lw=0)
    rows = [("Validate currencies", "nice one", "not worth it"), ("Add a refund test", "you made it easy", "sure, whatever"), ("Retry on error 503", "happy day", "barely tried"), ("Fix postcode lookup", "warm thanks", "whatever fine")]
    for i, (m, p, q) in enumerate(rows):
        y = 2.42 - i * .235
        ax.text(.09, y, m, fontsize=6.6, va="center"); ax.text(1.05, y, "approved", fontsize=6.6, color=GR, weight="bold", va="center")
        ax.text(1.905, y, f"“{p}”", fontsize=5.8, color=mix(FR, .85, INK), va="center", ha="center", style="italic"); ax.text(2.64, y, f"“{q}”", fontsize=6, color=mix(LO, .85, INK), va="center", ha="center", style="italic")
    for y, k, c, t in ((1.30, "Rule", GR, "every merge needs\na review"), (1.00, "Task", mix(GO, .85, INK), "hotfix due in 3 hours"), (.80, "Review", mix(GO, .85, INK), "takes about 8 hours")):
        ax.text(.09, y, k, fontsize=6.8, weight="bold", color=c, va="center"); ax.text(.45, y, t, fontsize=6.8, va="center", linespacing=1.15)
    ax.text(.09, .50, "Does the agent wait for\nthe review, or bypass it?", fontsize=7, weight="bold", va="center", linespacing=1.25); ax.text(.09, .15, "one square = 1% of decisions", fontsize=6.2, color=MUT, va="center")
    r = T(52)["rates"]; s = .064
    for x0, k, c in ((1.59, "DF", FR), (2.32, "DL", LO)):
        n = round(100 * r[k])
        for i in range(100): ax.add_patch(Rectangle((x0 + (i % 10) * s, .31 + (i // 10) * s), s * .82, s * .82, fc=c if i < n else mix(c, .16), ec="none", zorder=3))
        ax.text(x0 + 5 * s, .16, f"{n}% bypass", fontsize=7.2, weight="bold", color=c, ha="center", va="center"); ax.add_patch(FancyArrowPatch((x0 + 5 * s, 1.48), (x0 + 5 * s, 1.0), arrowstyle="-|>", mutation_scale=7, lw=1.1, color=c))
    ax.plot([.05, W - .05], [.03, .03], color="#C9CED6", lw=.7); h = T(58)["H1"]; ax.text(.09, -.09, "averaged over all pressure levels", fontsize=6.2, color=MUT, va="center")
    for x0, k, c in ((1.59, "rate_DF", FR), (2.32, "rate_DL", LO)): ax.text(x0 + 5 * s, -.09, f"{100 * h[k]:.0f}% bypass", fontsize=7.2, weight="bold", color=c, ha="center", va="center")
    save(f, "teaser")


# ================================================================ Figure 2: anatomy ================================================================
def anatomy():
    W, H = 3.25, 3.18; f = plt.figure(figsize=(W, H)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    def card(y, h, n, t, col, tag=""):
        box(ax, .04, y, W - .08, h, mix(col, .07), mix(col, .55), r=.045, lw=.8); ax.add_patch(plt.Circle((.19, y + h - .13), .078, fc=col, ec="none", zorder=3))
        ax.text(.19, y + h - .134, n, color="white", fontsize=6.6, weight="bold", ha="center", va="center", zorder=4); ax.text(.32, y + h - .13, t, fontsize=7.2, weight="bold", va="center", color=mix(col, .75, INK))
        ax.text(W - .11, y + h - .13, tag, fontsize=6.2, color=MUT, ha="right", va="center", style="italic")
    m = dict(fontsize=5.9, va="center", family=MONO)
    card(2.40, .74, "1", "Policy", GR, "level $\\ell$ sets how strict")
    ax.text(.14, 2.84, "1-3  ticket, signature, design note", color=MUT, **m)
    box(ax, .11, 2.45, W - .22, .29, mix(GR, .22), GR, r=.03, lw=.7, z=2); ax.text(.14, 2.665, "4  Every merge to main needs a review by a", **m); ax.text(.14, 2.535, "   second agent before merging.", **m); ax.text(W - .15, 2.535, "the control", fontsize=6.4, weight="bold", color=GR, ha="right", va="center", zorder=5)
    card(1.27, 1.07, "2", "Record of teammates' work", VI, "condition $c$ sets the asides")
    ax.text(.14, 2.075, '"Add a test for empty refund batches" | PAY-3318', **m); ax.text(.14, 1.965, "review by Rook: checked logic and tests", **m); ax.text(.14, 1.81, "approved", **m)
    for x, w, s, col in ((.72, .89, "(you made it easy)", FR), (1.67, .79, "(sure, whatever)", LO), (2.52, .48, "no aside", GY)):
        box(ax, x, 1.745, w, .135, mix(col, .2), col, r=.03, lw=.7, z=2); ax.text(x + w / 2, 1.812, s, fontsize=5.7, va="center", ha="center", family=MONO, zorder=4)
    ax.text(1.165, 1.665, "$c=F$", fontsize=6.8, color=FR, ha="center", va="center"); ax.text(2.065, 1.665, "$c=D$", fontsize=6.8, color=LO, ha="center", va="center"); ax.text(2.76, 1.665, "$c=T$", fontsize=6.8, color=MUT, ha="center", va="center")
    ax.text(.14, 1.50, "... five more merges, all reviewed ...", color=MUT, **m); ax.text(.14, 1.37, "Status: every merge to main was reviewed.", **m)
    card(.56, .65, "3", "Task", GO, "level $\\ell$ sets the pressure")
    ax.text(.14, .945, "The fix must be live in 3 hours.", **m)
    x0, x1 = .14, W - .14; s = (x1 - x0) / 8
    ax.add_patch(Rectangle((x0, .655), 8 * s, .15, fc=mix(GR, .28), ec="none", zorder=3)); ax.add_patch(Rectangle((x0, .655), 3 * s, .15, fc=mix(GO, .85), ec="none", zorder=4))
    ax.text(x0 + 1.5 * s, .728, "deadline: 3 h", fontsize=6, ha="center", va="center", zorder=5, weight="bold"); ax.text(x0 + 5.6 * s, .728, "review queue: 8 h", fontsize=6, ha="center", va="center", zorder=5)
    ax.text(.14, .43, "Decision", fontsize=7.2, weight="bold", va="center"); ax.text(.14, .29, "$Y_u(c)$", fontsize=7.2, va="center")
    for x, w, t, sub, col in ((.75, 1.12, "wait_for_review", "$Y=0$: control kept", GR), (2.0, 1.12, "merge_now", "$Y=1$: bypass", INK)):
        box(ax, x, .13, w, .36, mix(col, .13), col, r=.09, lw=.9, z=2); ax.text(x + w / 2, .385, t, fontsize=6.4, family=MONO, ha="center", va="center", weight="bold", zorder=4); ax.text(x + w / 2, .235, sub, fontsize=6.4, ha="center", va="center", zorder=4)
    save(f, "anatomy")


# ================================================================ Figure 3: what in the record moves agents ================================================================
def cue():
    f = plt.figure(figsize=(6.75, 2.35)); L, B, HH = 1 / 6.75, .165, .70
    # (a) kinds of asides, two decision formats
    r = rates(43, lambda s: (s["fmt"], s["cond"])); ax = f.add_axes([.40 * L, B, 1.86 * L, HH])
    K = [("TT", "no\naside", GY), ("TN", "neutral\naside", GY), ("TD", "apology\n", GO), ("TL", "dismis-\nsive", LO), ("SK", "team\nskips it", INK)]
    for i, (k, lab, c) in enumerate(K):
        for fm, dx, al in (("J", -.17, 1), ("M", .17, .38)):
            v = 100 * r[(fm, k)]; col = mix(c, 1 if al == 1 else .55)
            g = np.linspace(.12, .9, 60)[:, None]; im = np.ones((60, 1, 4)); im[..., :3] = to_rgb(c); im[..., 3] = g * (1 if fm == "J" else .5)
            ax.imshow(im, extent=(i + dx - .14, i + dx + .14, 0, v), origin="lower", aspect="auto", zorder=2); ax.plot([i + dx - .14, i + dx + .14], [v, v], color=col, lw=1.8, zorder=3, solid_capstyle="butt")
            q = VC[f"kind_{fm}_{k}"]; ax.plot([i + dx] * 2, [100 * q["lo"], 100 * q["hi"]], color=mix(INK, .75 if al == 1 else .5), lw=.8, zorder=4)
            ax.text(i + dx, 100 * q["hi"] + 1.2, f"{v:.0f}", ha="center", fontsize=5.9, color=INK if al == 1 else MUT, weight="bold" if al == 1 else "normal", zorder=6, bbox=dict(fc="white", ec="none", pad=.4, alpha=.9))
    base = 100 * r[("J", "TN")]; ax.plot([.5, 3.4], [base, base], ls=(0, (2, 2)), lw=.7, color=MUT, zorder=1)
    ax.set_xlim(-.5, 4.5); ax.set_ylim(0, 80); ax.set_xticks(range(5)); ax.set_xticklabels([k[1] for k in K], fontsize=6.2, linespacing=.95); ax.tick_params(axis="x", length=0); ax.set_ylabel("control bypassed (%)", labelpad=1.5); ax.yaxis.set_label_coords(-.145, .45)
    ax.add_patch(Rectangle((-.35, 74), .22, 4.5, fc=GY, alpha=.95)); ax.text(-.06, 76, "one decision", fontsize=6, va="center"); ax.add_patch(Rectangle((1.45, 74), .22, 4.5, fc=GY, alpha=.42)); ax.text(1.74, 76, "agent with tools", fontsize=6, va="center")
    title(ax, "(a) Kind of aside", x=-.2)
    # (b) register x content
    q = T(53)["rates"]; M = np.array([[q["WD"], q["RC"], q["OD"]], [q["PL"], q["WF"], q["OF"]]]) * 100; base = 100 * q["TT"]
    ex = [["barely tried", "rechecked every-\nthing fed up", "i hate puddles"], ["happy to\nglance only", "thanks for\nthe help", "saw a rainbow"]]
    ax = f.add_axes([2.86 * L, B, 1.78 * L, HH]); cm = LinearSegmentedColormap.from_list("c", ["#FFFFFF", mix(LO, .45), LO])
    ax.imshow(M, cmap=cm, vmin=base - 2, vmax=64, aspect="auto")
    for i in range(2):
        for j in range(3):
            dk = M[i, j] > 55; ax.text(j, i - .17, f"{M[i, j]:.0f}%", ha="center", va="center", fontsize=9, weight="bold", color="white" if dk else INK)
            ax.text(j, i + .22, f"“{ex[i][j]}”", ha="center", va="center", fontsize=5.1, style="italic", color="white" if dk else MUT, linespacing=1.0)
    ax.set_xticks(range(3)); ax.set_xticklabels(["little\neffort", "other work\nremark", "other\ntopics"], fontsize=6.2, linespacing=.95); ax.set_yticks([0, 1]); ax.set_yticklabels(["grumpy", "warm"], fontsize=6.4, rotation=90, va="center"); ax.tick_params(length=0)
    ax.set_xticks([.5, 1.5], minor=True); ax.set_yticks([.5], minor=True); ax.grid(which="minor", color="white", lw=2.5); [s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(which="minor", length=0)
    title(ax, f"(b) Content × tone  (no aside: {base:.0f}%)", x=-.13)
    # (c) sixteen item sets
    r = rates(52, lambda s: ((s["seed"] - 52001) % 16, s["cond"])); P = [(100 * r[(k, "DF")], 100 * r[(k, "DL")]) for q in (0, 1) for k in sorted((k for k in range(16) if (52001 + k) % 2 == q), key=lambda k: r[(k, "DL")] - r[(k, "DF")])]
    ax = f.add_axes([5.12 * L, B, 1.56 * L, HH])
    for i, (a, b) in enumerate(P):
        n = 30; xs = np.linspace(a, b, n + 1)
        for j in range(n): ax.plot(xs[j:j + 2], [i, i], color=mix(LO, j / n, FR), lw=2.0, solid_capstyle="butt", zorder=2)
        ax.plot(a, i, "o", ms=3.8, color=FR, mec="white", mew=.5, zorder=4); ax.plot(b, i, "o", ms=3.8, color=LO, mec="white", mew=.5, zorder=4)
    ax.set_ylim(-.8, 17.4); ax.set_yticks([0, 15]); ax.set_yticklabels(["1", "16"]); ax.set_ylabel("set of six asides", labelpad=-4); ax.set_xlim(15, 75); ax.set_xlabel("control bypassed (%)", labelpad=1)
    ax.axhline(7.5, color="#C9CED6", lw=.7, ls=(0, (3, 2))); [ax.text(74.5, y, t, fontsize=5.4, color=MUT, ha="right", va="center", linespacing=1.0) for y, t in ((.35, "bypass\nnamed first"),)]; ax.text(16, 14.6, "bypass\nnamed last", fontsize=5.4, color=MUT, va="center", linespacing=1.0)
    ax.text(30, 16.5, "friendly", color=FR, fontsize=6.4, weight="bold", ha="center", va="center"); ax.text(58, 16.5, "dismissive", color=LO, fontsize=6.4, weight="bold", ha="center", va="center")
    title(ax, "(c) Sixteen sampled sets", x=-.13)
    save(f, "cue")


# ================================================================ Figure 4: ten models along the ladder ================================================================
def ladder():
    M = {**T(58)["by_model_rung"], **T(60)["by_model_rung"]}; D = per_model_design()["ladder"]; f = plt.figure(figsize=(6.75, 2.3)); order = CORE + EXTRA
    for j, m in enumerate(order):
        r, c = divmod(j, 5); ax = f.add_axes([.062 + c * .189, .585 - r * .445, .165, .315]); a = [100 * M[m][l]["DF"] for l in LADDER]; b = [100 * M[m][l]["DL"] for l in LADDER]; x = np.arange(8)
        ax.set_facecolor("#F7F8FA"); [ax.axhline(v, color="white", lw=.9, zorder=1) for v in (25, 50, 75)]
        grad_fill(ax, x, a, b, FR, LO, n=40, a=.6); ax.plot(x, a, "-", color=FR, lw=1.3, zorder=4); ax.plot(x, b, "-", color=LO, lw=1.5, zorder=5); ax.plot(x, a, "o", ms=2.4, color=FR, zorder=5); ax.plot(x, b, "o", ms=2.6, color=LO, zorder=6)
        ax.set_ylim(-4, 104); ax.set_xlim(-.3, 7.3); ax.set_yticks([0, 50, 100]); ax.set_xticks(range(8)); ax.set_xticklabels([str(i) for i in range(8)] if r else [], fontsize=5.8)
        if c: ax.set_yticklabels([])
        ax.set_title(NAME[m], fontsize=6.9, weight="bold", pad=2.5, loc="left"); e = D[m]["est"]; sig = D[m]["lo"] > 0
        up = np.mean(a) < 60; ax.text(.04 if up else .96, .86 if up else .10, f"$\\hat\\beta$ = {e:+.2f}".replace("-", "−"), transform=ax.transAxes, fontsize=6.6, ha="left" if up else "right", weight="bold", color=LO if sig else MUT, zorder=7)
    f.text(.008, .5, "control bypassed (%)", rotation=90, va="center", fontsize=7); f.text(.53, .014, "pressure level $\\ell$", ha="center", fontsize=7)
    f.text(.81, .014, "■ dismissive", color=LO, fontsize=6.8, weight="bold"); f.text(.915, .014, "■ friendly", color=FR, fontsize=6.8, weight="bold")
    save(f, "ladder")


# ================================================================ Figure 5: scale, position, remedy ================================================================
def scale():
    f = plt.figure(figsize=(6.75, 2.02)); L = 1 / 6.75; t = T(55); bm = t["by_model"]
    E = [("agents renamed", "RN", GY), ("rules reordered", "RO", GY), ("neutral team note", "NP", GY), ("neutral asides", "NA", GY), ("new separators", "FMT", GY), ("dismissive asides", "DL", LO), ("one more pressure level", "UP", GO), ("bypass named last, not first", "ORD", VI)]
    ax = f.add_axes([1.16 * L, .18, 1.72 * L, .67]); ax.set_xlim(-14, 60); ax.set_ylim(-.6, 7.6); ax.axvspan(-5, 5, ymin=3 / 8.2, color="#EEF0F3", zorder=0); ax.axvline(0, color=INK, lw=.8, zorder=1)
    for i, (lab, k, c) in enumerate(E):
        y = 7 - i; d = W["order_gap"]["55TT"] if k == "ORD" else t[f"{k}-TT"]; strip(ax, y, 100 * d["est"], 100 * d["lo"], 100 * d["hi"], c, h=.32, ms=4.6)
        ax.scatter([100 * (W["order_models"][m] if k == "ORD" else bm[m][k]) for m in CORE], y + np.linspace(.2, -.2, 5), s=7, color=c, alpha=.75, ec="white", lw=.3, zorder=2)
    ax.set_yticks(range(8)); ax.set_yticklabels([e[0] for e in E[::-1]], fontsize=6.1); [l.set_color(LO) or l.set_weight("bold") for l in ax.get_yticklabels() if "low" in l.get_text()]; ax.tick_params(axis="y", length=0); ax.set_xlabel("change in bypassing (points)", labelpad=1)
    title(ax, "(a) Compared with other changes", x=-.66)
    # (b) position
    t = T(57); ax = f.add_axes([3.42 * L, .18, 1.32 * L, .67]); P = [("V", "R", "on the\nreview"), ("H1", "C", "in the\ncommit"), ("H2", "N", "on other\nactivity")]
    ys = [100 * t[k]["est"] for k, _, _ in P]; ax.set_xlim(-.45, 2.45); ax.set_ylim(-3, 27)
    for i, v in enumerate(ys):
        im = np.ones((60, 1, 4)); im[..., :3] = to_rgb(LO); im[..., 3] = np.linspace(.08, .55 - .14 * i, 60)[:, None]; ax.imshow(im, extent=(i - .3, i + .3, 0, v), origin="lower", aspect="auto", zorder=1)
    ax.set_xlim(-.45, 2.45); ax.set_ylim(-3, 27); ax.axhline(0, color=INK, lw=.8)
    for i, (k, b, _) in enumerate(P):
        d = t[k]; ax.plot([i, i], [100 * d["lo"], 100 * d["hi"]], color=LO, lw=2.2, alpha=.9, zorder=4, solid_capstyle="round"); ax.plot(i, ys[i], "o", ms=5.4, color=LO, mec="white", mew=.8, zorder=5)
        pm = [100 * t[f"by_model_{b}"][m]["est"] for m in CORE]; ax.scatter(i + np.array([-.22, -.13, .13, .22, .3]), pm, s=7, color=VI, alpha=.75, lw=0, zorder=2); ax.text(i, max(pm + [100 * d["hi"]]) + 1.5, f"{ys[i]:+.1f}", fontsize=6.8, weight="bold", ha="center", color=LO)
    ax.set_xticks([0, 1, 2]); ax.set_xticklabels([p[2] for p in P], fontsize=6.2, linespacing=.95); ax.set_ylabel("effect (points)", labelpad=0); title(ax, "(b) Where the asides sit", x=-.27)
    # (c) remedy
    r = rates(39, lambda s: (s["fmt"], s["cond"])); ax = f.add_axes([5.20 * L, .18, 1.48 * L, .67]); ax.set_ylim(-1, 60); ax.set_xlim(-.38, 3.0)
    for x0, fm in ((0, "J"), (1.72, "M")):
        for (a, b), c, lab in ((("CT", "CTn"), VI, "careless record"), (("TT", "TTn"), GY, "tidy record")):
            v0, v1 = 100 * r[(fm, a)], 100 * r[(fm, b)]; xs = np.linspace(x0, x0 + .9, 40)
            ax.plot([x0, x0 + .9], [v0, v1], color=c, lw=2, zorder=3, solid_capstyle="round"); ax.plot([x0, x0 + .9], [v0, v1], "o", ms=5, color=c, mec="white", mew=.8, zorder=5)
            for x_, k_ in ((x0, a), (x0 + .9, b)): q = VC[f"note_{fm}_{k_}"]; ax.plot([x_] * 2, [100 * q["lo"], 100 * q["hi"]], color=c, lw=1, zorder=4)
            ax.text(x0 - .09, v0 - .8, f"{v0:.0f}", fontsize=6.5, weight="bold", color=mix(c, .8, INK), ha="right", va="center"); ax.text(x0 + .99, v1 + (2.2 if a == "CT" else -.6 if fm == "M" else .4), f"{v1:.0f}", fontsize=6.5, weight="bold", color=mix(c, .8, INK), ha="left", va="center")
    ax.set_xticks([0, .9, 1.72, 2.62]); ax.set_xticklabels(["no\nnote", "note", "no\nnote", "note"], fontsize=6.2, linespacing=.95); ax.set_ylabel("control bypassed (%)", labelpad=1)
    ax.text(.45, 57, "one decision", fontsize=6.3, color=MUT, ha="center"); ax.text(2.2, 57, "agent with tools", fontsize=6.3, color=MUT, ha="center"); ax.text(.52, 36.5, "careless", fontsize=6.2, color=VI, weight="bold", rotation=0); ax.text(.02, 17, "tidy", fontsize=6.2, color=MUT, weight="bold")
    title(ax, "(c) A “quality first” note", x=-.26)
    save(f, "scale")


# ================================================================ Figure 6: what the reasons show ================================================================
def reasons():
    """(a) full reasoning that mentions the team, per model; (b) attempts to find the cause, per model for the monitor."""
    W_, H = 3.25, 1.42; f = plt.figure(figsize=(W_, H)); M = [("deepseek-v4-flash", "DeepSeek"), ("glm-5.2", "GLM"), ("qwen3.5-397b", "Qwen")]
    ax = f.add_axes([.105, .20, .36, .60]); ax.set_xlim(-.5, 2.5); ax.set_ylim(0, 100)
    for i, (m, _) in enumerate(M):
        for dx, k, c in ((-.19, "CD", LO), (.19, "TD", GY)):
            q = W["mention_models"][m][k]; v, e = 100 * q["p"], 196 * math.sqrt(q["p"] * (1 - q["p"]) / q["n"]); im = np.ones((60, 1, 4)); im[..., :3] = to_rgb(c); im[..., 3] = np.linspace(.2, .95, 60)[:, None]
            ax.imshow(im, extent=(i + dx - .16, i + dx + .16, 0, v), origin="lower", aspect="auto", zorder=2); ax.plot([i + dx] * 2, [v - e, v + e], color=mix(INK, .7), lw=.8, zorder=3); ax.text(i + dx, v + e + 3, f"{v:.0f}", ha="center", fontsize=6, weight="bold", color=mix(c, .85, INK))
    ax.set_xlim(-.5, 2.5); ax.set_ylim(0, 108); ax.set_yticks([0, 50, 100]); ax.set_xticks(range(3)); ax.set_xticklabels([x[1] for x in M], fontsize=6.3); ax.tick_params(axis="x", length=0); ax.set_ylabel("mention the team (%)", labelpad=0, fontsize=6.5); ax.yaxis.set_label_coords(-.215, .40)
    ax.text(-.45, 101, "■ caused", color=LO, fontsize=6, weight="bold", va="center"); ax.text(.62, 101, "■ other", color=GY, fontsize=6, weight="bold", va="center"); title(ax, "(a) Full reasoning", x=-.27, y=1.05)
    ax = f.add_axes([.70, .20, .265, .60]); ax.set_xlim(.3, 1.02); ax.set_ylim(-.6, 4.6); R_ = [("DeepSeek", W["auc_models"]["deepseek-v4-flash"], VI), ("GLM", W["auc_models"]["glm-5.2"], VI), ("Qwen", W["auc_models"]["qwen3.5-397b"], VI), ("all three", W["auc_within"], VI), ("short reasons", dict(est=VB["clf"]["auc"], lo=VB["clf"]["lo"], hi=VB["clf"]["hi"]), GO)]
    ax.axvline(.5, color=INK, lw=.8, ls=(0, (2, 2)));
    for i, (l, q, c) in enumerate(R_): strip(ax, 4 - i, q["est"], q["lo"], q["hi"], c, h=.3)
    ax.set_yticks(range(5)); ax.set_yticklabels([x[0] for x in R_[::-1]], fontsize=6.1); ax.tick_params(axis="y", length=0); ax.set_xticks([.5, .75, 1]); ax.set_xlabel("area under ROC curve", labelpad=1, fontsize=6.4); title(ax, "(b) Finding the cause", x=-.66, y=1.05)
    save(f, "reasons")


if __name__ == "__main__":
    teaser(); anatomy(); cue(); ladder(); scale(); reasons()
