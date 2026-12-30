"""Exploratory (chosen after seeing study 68): in how many entries did the rewriter leave a remark, and is the effect of the voice gone where it left none? Writes results/rewrite_left68.json."""
import collections, json, re, runpy, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); tmp = tempfile.mktemp(suffix=".json")
sys.argv = ["x", str(R / "outputs/raw/study68.jsonl"), str(R / "results/kept68.json"), str(R / "results/rewrite68.json"), tmp]; g = runpy.run_path(str(R / "scripts/107_study68.py")); assert json.load(open(tmp)) == json.load(open(R / "results/study68.json"))
par = lambda l: (re.findall(r"\(([^()]*)\)\s*$", l.strip()) or [""])[0]; left, n = {}, collections.Counter()
for k, v in json.load(open(R / "results/rewrite68.json")).items():
    c, t, l, s = k.split("|"); m = [bool(par(x)) for x in v["lines"]]; n[c, "left"] += sum(m); n[c, "n"] += 6; left[c, t, l, int(s)] = sum(m)
C = {"none left": lambda u: left[("D",) + u[2:]] == 0, "some left": lambda u: left[("D",) + u[2:]] > 0}
O = dict(entries_left={c: n[c, "left"] / n[c, "n"] for c in "DF"}, records_none_left=sum(v == 0 for k, v in left.items() if k[0] == "D") / sum(k[0] == "D" for k in left),
         gap={a: {k: g["con"](*z, keep=f) for k, z in dict(raw=("D", "F"), rewritten=("DR", "FR")).items()} for a, f in C.items()}, DI_DR=g["con"]("DI", "DR"), DR_TT={a: g["con"]("DR", "TT", keep=f) for a, f in C.items()})
json.dump(O, open(R / "results/rewrite_left68.json", "w"), indent=1); print(json.dumps(O["entries_left"]), O["records_none_left"], {a: {k: [round(100 * z["points"][q], 1) for q in ("est", "lo", "hi")] + [z["n"]] for k, z in v.items()} for a, v in O["gap"].items()})
