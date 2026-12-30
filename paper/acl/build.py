"""Build the ACL version: python paper/acl/build.py [--figs]. Fills every «expression» in main.src.tex / appendix.src.tex from data.py, then runs LaTeX."""
import json, math, re, subprocess, sys
import data
from data import Q8, G8, T, U, V, VB, VC, W, X6, X6b, rates, three_runs, ROOT
P = ROOT / "paper/acl"
if "--figs" in sys.argv: subprocess.run([sys.executable, "figs.py"], cwd=P, check=True)
subprocess.run([sys.executable, "tables.py"], cwd=P, check=True, capture_output=True)
neg = lambda s: s.replace("-", "$-$")
r0 = lambda x: f"{100*x:.0f}"
r1 = lambda x: f"{100*x:.1f}"
s2 = lambda x: neg(f"{x:+.2f}")
p1 = lambda d: neg(f"{100*d['est']:+.1f}")
i1 = lambda d: neg(f"[{100*d['lo']:+.1f}, {100*d['hi']:+.1f}]")
ci = lambda d: neg(f"[{d['lo']:+.2f}, {d['hi']:+.2f}]")
neng = lambda q: neg(f"{100*q[0]:+.1f} [{100*q[1]:+.1f}, {100*q[2]:+.1f}]")
d1 = lambda d: f"{100*(d['rate_DL']-d['rate_DF']):.1f}"
n = lambda x: f"{x:,}".replace(",", "{,}")
U["runs_l"] = [v["est"] for v in U["runs"].values()]
b = lambda d: f"{s2(d['est'])}~{ci(d)}"
MUA = U["models_unit"]["Exp38+44 (ten models)"]; MU10 = MUA["hkm"]; MUE = U["models_unit"]["Exp44"]
R52 = T(52)["rates"]; R39 = rates(39, lambda s: (s["fmt"], s["cond"])); RT = T(64)["means"]; I52 = json.load(open(ROOT / "results/items52.json"))["sets"]
BL = json.load(open(ROOT / "results/acl108_blind_reasons.json"))
PUB = json.load(open(ROOT / "results/public_logs.json"))
S66 = json.load(open(ROOT / "results/study66.json")); S66N = {"J": 9 * 11 * 1024, "T": 8 * 4 * 1024}; S68 = json.load(open(ROOT / "results/study68.json")); L68 = json.load(open(ROOT / "results/rewrite_left68.json")); AW = json.load(open(ROOT / "results/aside_words.json")); f1 = lambda d: f"{100*d['est']:.1f}"
env = dict(globals())
fill = lambda s: re.sub(r"«(.+?)»", lambda m: str(eval(m.group(1), env)), s)
(P / "main.tex").write_text(fill((P / "main.src.tex").read_text())); (P / "appendix.tex").write_text(fill((P / "appendix.src.tex").read_text()))
for c in (["pdflatex", "-interaction=nonstopmode", "main"], ["bibtex", "main"], *[["pdflatex", "-interaction=nonstopmode", "main"]] * 3): r = subprocess.run(c, cwd=P, capture_output=True, text=True, errors="replace")
L = (P / "main.log").read_text(errors="replace")
print("errors", len(re.findall(r"^! ", L, re.M)), "| undefined", len(set(re.findall(r"(?:Reference|Citation) `([^']+)' .*undefined", L))), "| multiply", L.count("multiply defined"), "| overfull", re.findall(r"Overfull \\[hv]box \(([\d.]+)pt", L))
for m in re.findall(r"^! .*(?:\n.*){0,4}", L, re.M)[:5]: print(m)
npg = int(re.search(r"Output written on main.pdf \((\d+) pages", L).group(1)); print("pages", npg)
sz = subprocess.run(["pdfinfo", "main.pdf"], cwd=P, capture_output=True, text=True).stdout; print(re.search(r"Page size.*", sz).group(0)); print("abstract words", len(re.sub(r"\\[a-z]+|[{}$~]", " ", re.search(r"begin\{abstract\}([\s\S]*?)\\end", (P / "main.tex").read_text()).group(1)).split()))
for i in range(1, npg + 1):
    t = subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "main.pdf", "-"], cwd=P, capture_output=True, text=True).stdout
    h = re.findall(r"^(?:\d(?:\.\d)? +[A-Z]|[A-N] +[A-Z][a-z]|References|Limitations|Ethical Considerations|Abstract).{0,60}$", t, re.M); print(i, h)
