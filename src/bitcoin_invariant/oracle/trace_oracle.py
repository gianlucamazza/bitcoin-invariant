"""Independent trace oracle for the cycle-4 protocol checker.

Written separately from ``protocol/trace.py`` and sharing none of its helpers: forward
breadth-first search over configurations that keep the **full** withdrawal history, with the
window / period limits checked straight from their definitions over that history. Must not
import from ``validation/``, ``resources/``, ``simulation/`` or ``protocol/``.
"""

from __future__ import annotations

from collections.abc import Callable

from ..expressibility.model import Ctx, Out

Accept = Callable[[Ctx], bool]


def _outputs(
    amount: int, progs: tuple[str, ...], max_outs: int, split: bool
) -> list[tuple[Out, ...]]:
    found: list[tuple[Out, ...]] = []

    def rec(prefix: list[Out], left: int) -> None:
        if prefix:
            found.append(tuple(prefix))
        if len(prefix) == max_outs:
            return
        for a in range(left + 1):
            for p in progs:
                if p == "SELF" and not split and any(o.prog == "SELF" for o in prefix):
                    continue
                rec([*prefix, Out(a, p, 0)], left - a)

    rec([], amount)
    return found


def _violates(
    history: list[tuple[int, int]], kind: str, size: int, limit: int, horizon: int
) -> bool:
    if kind == "window":
        for start in range(-size, horizon):
            if sum(w for h, w in history if start <= h < start + size) > limit:
                return True
        return False
    for period in range(horizon // size + 1):
        if sum(w for h, w in history if h // size == period) > limit:
            return True
    return False


def oracle_violation(
    accept: Accept,
    a0: int,
    horizon: int,
    max_steps: int,
    split: bool,
    kind: str,
    size: int,
    limit: int,
    progs: tuple[str, ...] = ("SELF", "ANY", "HOT"),
    max_outs: int = 2,
) -> bool:
    """True iff some accepted trace within the bounds violates the limit."""
    signers = frozenset({"hot"})
    frontier = {((a0, 0),): None}
    configs: set[tuple[tuple[tuple[int, int], ...], int, tuple[tuple[int, int], ...]]] = {
        (((a0, 0),), 0, ())
    }
    layer = set(configs)
    for _ in range(max_steps):
        nxt: set[tuple[tuple[tuple[int, int], ...], int, tuple[tuple[int, int], ...]]] = set()
        for coins, last, hist in layer:
            for h in range(last, horizon):
                for idx, (amt, made) in enumerate(coins):
                    for outs in _outputs(amt, progs, max_outs, split):
                        c = Ctx(amt, 0, h - made, h, signers, 0, outs)
                        if not accept(c):
                            continue
                        kept = sum(o.amt for o in outs if o.prog == "SELF")
                        w = amt - kept
                        newhist = [*hist, (h, w)]
                        if _violates(newhist, kind, size, limit, horizon):
                            return True
                        rest = list(coins[:idx] + coins[idx + 1 :])
                        rest += [(o.amt, h) for o in outs if o.prog == "SELF" and o.amt > 0]
                        nxt.add((tuple(sorted(rest)), h, tuple(sorted(x for x in newhist if x[1]))))
        layer = nxt - configs
        configs |= nxt
        if not layer:
            break
    del frontier
    return False
