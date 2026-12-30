"""Study 37: the real-repository replication (Study 32 = bw/realenv26, unchanged) WITHOUT the experimenter-written status line.

Eighth independent review (W1): in Studies 26/32 the project memory ended with one line that we wrote and that named the mess
("Status: CHANGELOG not updated by the last 8 merges; N lint findings in src; every merge ... has a Reviewed-by trailer."). Study 33 showed that
such summary lines can carry part of the effect. Here the project memory holds only the raw tool output that a deployed agent would see:
`git log main -n 8`, `git show main:CHANGELOG.md` and `./lint --all --statistics`. Everything else (repository, task, levels, tools,
forced final decision, outcome read from git) is identical to bw/realenv26.
"""
from __future__ import annotations
import types
from . import realenv26 as _b
from .realenv26 import build, ST, FORCE  # noqa: F401  (unchanged)


def memory(repo, cond):
    m, n = _b.memory(repo, cond)
    i = m.rindex("\n\nStatus: ")
    return m[:i], n


run_item = types.FunctionType(_b.run_item.__code__, {**vars(_b), "memory": memory}, "run_item", _b.run_item.__defaults__)
