"""Independent SMT encoding of the bounded trace problem (EXP-033, H29). Requires ``z3-solver``.

Shares no code with ``protocol/trace.py`` or ``oracle/trace_oracle.py`` beyond ``Ctx``/``Out``
and the program's acceptance function. Encoding: step ``j`` (``j < k``) is active or not
(active steps form a prefix); an active step selects one *accepted* context from an explicit
list and a parent coin: the initial coin, or output ``o`` of an earlier active step whose program
is SELF. Every coin is spent at most once; heights are non-decreasing; a coin's age is the
spend height minus the height of the step that created it. A violation is an active step ``j``
whose window ``(h_j - W, h_j]`` (or calendar period) holds outflow ``> L``.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable
from typing import Any

from ..expressibility.model import Ctx, Out

SELF, OTHER = 1, 0


def _contexts(
    accept: Callable[[Ctx], bool],
    a0: int,
    horizon: int,
    progs: tuple[str, ...],
    max_outs: int,
    split: bool,
) -> list[tuple[int, int, int, int, tuple[tuple[int, int], ...]]]:
    """(amount, age, height, outflow, ((out_amt, is_self), ...)) for every accepted context."""
    singles = [(a, p) for a in range(a0 + 1) for p in progs]
    res = []
    for amt in range(1, a0 + 1):
        for n in range(1, max_outs + 1):
            for combo in itertools.product(singles, repeat=n):
                if sum(a for a, _ in combo) > amt:
                    continue
                if not split and sum(p == "SELF" for _, p in combo) > 1:
                    continue
                outs = tuple(Out(a, p, 0) for a, p in combo)
                for h in range(horizon):
                    for age in range(h + 1):
                        if accept(Ctx(amt, 0, age, h, frozenset({"hot"}), 0, outs)):
                            kept = sum(o.amt for o in outs if o.prog == "SELF")
                            shape = tuple(
                                (o.amt, SELF if o.prog == "SELF" else OTHER) for o in outs
                            )
                            res.append((amt, age, h, amt - kept, shape))
    return res


def smt_violation(
    accept: Callable[[Ctx], bool],
    a0: int,
    horizon: int,
    max_steps: int,
    split: bool,
    kind: str,
    size: int,
    limit: int,
    progs: tuple[str, ...] = ("SELF", "ANY", "HOT"),
    max_outs: int = 2,
) -> dict[str, Any]:
    import z3  # type: ignore[import-untyped, import-not-found, unused-ignore]

    ctxs = _contexts(accept, a0, horizon, progs, max_outs, split)
    if not ctxs:
        return {"violation": False, "contexts": 0}
    k = max_steps
    s = z3.Solver()
    act = [z3.Bool(f"act{j}") for j in range(k)]
    amt = [z3.Int(f"amt{j}") for j in range(k)]
    age = [z3.Int(f"age{j}") for j in range(k)]
    h = [z3.Int(f"h{j}") for j in range(k)]
    w = [z3.Int(f"w{j}") for j in range(k)]
    oa = [[z3.Int(f"oa{j}_{o}") for o in range(max_outs)] for j in range(k)]  # SELF amount or 0
    par = [z3.Int(f"par{j}") for j in range(k)]  # -1 initial, else max_outs*i + o
    for j in range(k):
        if j:
            s.add(z3.Implies(act[j], act[j - 1]))
            s.add(z3.Implies(act[j], h[j] >= h[j - 1]))
        choices = []
        for a_, g_, hh, ww, shape in ctxs:
            conj = [amt[j] == a_, age[j] == g_, h[j] == hh, w[j] == ww]
            for o in range(max_outs):
                conj.append(
                    oa[j][o] == (shape[o][0] if o < len(shape) and shape[o][1] == SELF else 0)
                )
            choices.append(z3.And(*conj))
        s.add(z3.Implies(act[j], z3.Or(*choices)))
        # parent coin
        opts = [z3.And(par[j] == -1, amt[j] == a0, age[j] == h[j])]
        for i in range(j):
            for o in range(max_outs):
                opts.append(
                    z3.And(
                        par[j] == max_outs * i + o,
                        act[i],
                        oa[i][o] >= 1,
                        amt[j] == oa[i][o],
                        age[j] == h[j] - h[i],
                    )
                )
        s.add(z3.Implies(act[j], z3.Or(*opts)))
        for i in range(j):
            s.add(z3.Implies(z3.And(act[i], act[j]), par[i] != par[j]))
    viol = []
    for j in range(k):
        if kind == "window":
            inwin = [
                z3.If(z3.And(act[i], h[i] > h[j] - size, h[i] <= h[j]), w[i], 0) for i in range(k)
            ]
        else:
            inwin = [z3.If(z3.And(act[i], h[i] / size == h[j] / size), w[i], 0) for i in range(k)]
        viol.append(z3.And(act[j], z3.Sum(*inwin) > limit))
    s.add(z3.Or(*viol))
    r = s.check()
    return {"violation": r == z3.sat, "result": str(r), "contexts": len(ctxs)}
