"""Bounded trace semantics for covenant lineages (research/expressibility/protocol-synthesis.md).

One covenant coin of ``A0`` units is created at height 0. An adversary holding the hot key
repeatedly spends any live covenant coin at a non-decreasing height; several spends per block,
including same-block chains, are allowed. Each spend is a cycle-3 ``Ctx`` (``age = height -
created``); its SELF outputs become new covenant coins created at that height, and its withdrawal
is ``outflow = in - sum(SELF)`` (fees count as withdrawn). A *program* (set of leaves over the
cycle-3 atom vocabulary) decides which spends are valid. The checker explores every trace within
the bounds (horizon ``H``: heights ``0..H-1``; at most ``k`` spends) exhaustively, with
memoisation on the abstract state, and reports either a violating trace or the absence of one
**within the bounds** (bounded verification, never a general proof).
"""

from __future__ import annotations

import itertools
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, field
from functools import cache

from ..expressibility.model import Ctx, Out
from ..expressibility.primitives import Atom

HOT = frozenset({"hot"})
Leaf = tuple[Atom, ...]
Program = tuple[Leaf, ...]
Coin = tuple[int, int]  # (amount, created height)
Step = tuple[int, Ctx]  # (height, context)


@dataclass(frozen=True)
class Window:
    """At most ``L`` units of outflow in every ``W`` consecutive heights."""

    W: int
    L: int

    def relevant(self, h_entry: int, h_now: int) -> bool:
        return h_entry > h_now - self.W

    def same_bucket(self, h_entry: int, h: int) -> bool:
        return h_entry > h - self.W


@dataclass(frozen=True)
class Calendar:
    """At most ``L`` units of outflow in every calendar period ``[jP, (j+1)P)``."""

    P: int
    L: int

    def relevant(self, h_entry: int, h_now: int) -> bool:
        return h_entry // self.P == h_now // self.P

    def same_bucket(self, h_entry: int, h: int) -> bool:
        return h_entry // self.P == h // self.P


Spec = Window | Calendar


@dataclass(frozen=True)
class TraceModel:
    A0: int = 3
    H: int = 8
    k: int = 4
    split: bool = False  # False: at most one SELF output per spend (T8 ``Lineage``)
    progs: tuple[str, ...] = ("SELF", "ANY", "HOT")
    max_outs: int = 2

    def sentinel(self, D: int) -> TraceModel:
        return TraceModel(
            self.A0, self.H + 2 * D, self.k + 2, self.split, self.progs, self.max_outs
        )


def out_options(amount: int, m: TraceModel) -> list[tuple[Out, ...]]:
    """Every output list (1..max_outs outputs, total <= amount) the adversary may create."""
    res: list[tuple[Out, ...]] = []
    singles = [(a, p) for a in range(amount + 1) for p in m.progs]
    for n in range(1, m.max_outs + 1):
        for combo in itertools.product(singles, repeat=n):
            if sum(a for a, _ in combo) > amount:
                continue
            if not m.split and sum(1 for _, p in combo if p == "SELF") > 1:
                continue
            res.append(tuple(Out(a, p, 0) for a, p in combo))
    return res


@dataclass
class Checker:
    """Exhaustive bounded search for a spec violation by traces the program accepts."""

    program: Program
    model: TraceModel
    spec: Spec
    states: int = 0
    _outs: dict[int, list[tuple[Out, ...]]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        prog = self.program

        @cache
        def accepts(c: Ctx) -> int:
            """Index of the first accepting leaf, or -1."""
            for i, leaf in enumerate(prog):
                if all(a(c) for a in leaf):
                    return i
            return -1

        self.accepts = accepts

    def outs(self, amount: int) -> list[tuple[Out, ...]]:
        if amount not in self._outs:
            self._outs[amount] = out_options(amount, self.model)
        return self._outs[amount]

    def moves(
        self, coins: tuple[Coin, ...], h0: int
    ) -> Iterator[tuple[int, Ctx, tuple[Coin, ...]]]:
        for h in range(h0, self.model.H):
            for j in sorted(set(range(len(coins))), key=lambda j: coins[j]):
                if j and coins[j] == coins[j - 1]:
                    continue  # identical coins: one representative
                amt, created = coins[j]
                rest = coins[:j] + coins[j + 1 :]
                for outs in self.outs(amt):
                    c = Ctx(amt, 0, h - created, h, HOT, 0, outs)
                    if self.accepts(c) < 0:
                        continue
                    new = tuple(
                        sorted(
                            rest + tuple((o.amt, h) for o in outs if o.prog == "SELF" and o.amt > 0)
                        )
                    )
                    yield h, c, new

    def violation(self) -> list[Step] | None:
        """A shortest-first-found violating trace, or None (no violation within the bounds)."""
        safe: set[tuple[object, ...]] = set()
        spec = self.spec

        def dfs(
            coins: tuple[Coin, ...], h0: int, left: int, log: tuple[tuple[int, int], ...]
        ) -> list[Step] | None:
            key = (coins, h0, left, log)
            if left == 0 or key in safe:
                return None
            self.states += 1
            for h, c, new in self.moves(coins, h0):
                w = c.outflow
                kept = tuple(e for e in log if spec.relevant(e[0], h))
                total = w + sum(x for hh, x in kept if spec.same_bucket(hh, h))
                if total > spec.L:
                    return [(h, c)]
                nlog = (*kept, (h, w)) if w else kept
                sub = dfs(new, h, left - 1, nlog)
                if sub is not None:
                    return [(h, c), *sub]
            safe.add(key)
            return None

        sorted_coins = ((self.model.A0, 0),)
        return dfs(sorted_coins, 0, self.model.k, ())

    def worst(self) -> tuple[int, list[Step]]:
        """Maximum window/period outflow over every accepted trace, with a witness trace."""
        memo: dict[tuple[object, ...], tuple[int, list[Step]]] = {}
        spec = self.spec

        def best(
            coins: tuple[Coin, ...], h0: int, left: int, log: tuple[tuple[int, int], ...]
        ) -> tuple[int, list[Step]]:
            key = (coins, h0, left, log)
            if left == 0:
                return 0, []
            if key in memo:
                return memo[key]
            self.states += 1
            res: tuple[int, list[Step]] = (0, [])
            for h, c, new in self.moves(coins, h0):
                w = c.outflow
                kept = tuple(e for e in log if spec.relevant(e[0], h))
                here = w + sum(x for hh, x in kept if spec.same_bucket(hh, h))
                nlog = (*kept, (h, w)) if w else kept
                v, tr = best(new, h, left - 1, nlog)
                cand = (here, [(h, c)]) if here >= v else (v, [(h, c), *tr])
                if cand[0] > res[0]:
                    res = cand
            memo[key] = res
            return res

        return best(((self.model.A0, 0),), 0, self.model.k, ())


def blame(program: Program, trace: Sequence[Step]) -> set[int]:
    """Indices of leaves that accepted the steps of ``trace`` (first accepting leaf per step)."""
    out: set[int] = set()
    for _, c in trace:
        for i, leaf in enumerate(program):
            if all(a(c) for a in leaf):
                out.add(i)
                break
    return out


def accepted(program: Program) -> Callable[[Ctx], bool]:
    return lambda c: any(all(a(c) for a in leaf) for leaf in program)
