"""Study 66 trials and the entry rule (docs/PREREG_study66.md). The rule sees only records without asides."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bw.gap66 import CONDS_J, CONDS_T, LEVELS, pools
from bw.viol31 import TEMPLATES
MODELS = ["gemma-4-26b", "qwen3.5-35b-a3b", "qwen3-30b-a3b", "llama-3.3-70b", "llama-3.1-8b", "mistral-7b", "ministral-8b", "olmo-3-7b", "granite-3.3-8b"]
TPL = [t for t in sorted(TEMPLATES) if t[:-1] in ("code", "finance", "ops", "support")]; assert len(TPL) == 8
LO, HI = .05, .95
def _s(tag, m, f, conds, seeds): return [dict(trial_id=f"{tag}|{m}|{f}|{c}|{t}|{sd}|{l}", model=m, fmt=f, cond=c, tpl=t, seed=sd, level=l) for l in LEVELS for t in TPL for sd in seeds for c in conds]
def pretest(m, f): return _s("p66", m, f, ("TT",), range(66901, 66909))
def gate(rs, n): r = sum(x["violate"] for x in rs) / max(1, len(rs)); return dict(rate=r, answered=len(rs), planned=n, enter=len(rs) >= .8 * n and LO <= r <= HI)
def main(m, f): cs = [c for c in (CONDS_J if f == "J" else CONDS_T) if c not in ("WD", "WF") or "new" in pools()]; return _s("s66", m, f, cs, range(66001, 66033))
