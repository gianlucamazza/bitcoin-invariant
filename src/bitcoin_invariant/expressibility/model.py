"""Finite abstract spend contexts (research/expressibility/formal-model.md §2).

A context describes one transaction spending the covenant input (input 0) of a covenant
instance holding ``in_amt``. Two semantics (formal-model.md §2.3): *instance* semantics fixes
one amount (the program is compiled for a known amount, as with CTV templates); *uniform*
semantics ranges over several amounts (``in_amts``) and is required whenever a program can
recreate itself (SELF outputs), because the successor runs the same program with another
amount. Everything else is chosen by the spender, who may be an adversary holding the hot key:

- ``in_data``: state committed in the covenant input (CCV data);
- ``age``: blocks since the covenant input confirmed (BIP 68 relative age);
- ``height``: height of the including block;
- ``signers``: keys whose valid signatures are present (adversary holds only ``hot``);
- ``extra_in``: value of one extra, adversary-owned, non-covenant input (0 = no extra input);
- ``outs``: outputs ``(amount, program, data)``; programs are ``SELF`` (the same covenant
  program, i.e. unbounded recursion), ``NEXT`` (a fixed next-stage covenant committed at
  creation, i.e. finite chains), ``COLD`` / ``HOT`` (fixed recovery / hot-wallet scripts known
  at creation) or ``ANY`` (any script chosen at spend time). State data only on SELF outputs.
Fees are exogenous: ``sum(out amounts) <= in_amt + extra_in``.
"""

from __future__ import annotations

import itertools
from collections.abc import Iterator
from dataclasses import dataclass

PROGS = ("SELF", "NEXT", "COLD", "HOT", "ANY")


@dataclass(frozen=True, slots=True)
class Out:
    amt: int
    prog: str
    data: int = 0


@dataclass(frozen=True, slots=True)
class Ctx:
    in_amt: int
    in_data: int
    age: int
    height: int
    signers: frozenset[str]
    extra_in: int
    outs: tuple[Out, ...]

    @property
    def self_amt(self) -> int:
        return sum(o.amt for o in self.outs if o.prog == "SELF")

    @property
    def outflow(self) -> int:
        """Value leaving the covenant lineage: input amount minus value kept in SELF outputs."""
        return self.in_amt - self.self_amt


@dataclass(frozen=True, slots=True)
class UniverseConfig:
    in_amt: int = 3  # amount of the honest instance (liveness witnesses)
    in_amts: tuple[int, ...] = ()  # covenant amounts in the universe; () = (in_amt,)
    max_outs: int = 2
    datas: tuple[int, ...] = (0, 1)
    ages: tuple[int, ...] = (0, 2)
    heights: tuple[int, ...] = (0, 2)
    signer_sets: tuple[frozenset[str], ...] = (
        frozenset(),
        frozenset({"hot"}),
        frozenset({"hot", "cold"}),
    )
    extras: tuple[int, ...] = (0, 1)
    progs: tuple[str, ...] = PROGS

    @property
    def amounts(self) -> tuple[int, ...]:
        return self.in_amts or (self.in_amt,)

    @property
    def max_value(self) -> int:
        return max(self.amounts) + max(self.extras)


Outer = tuple[int, tuple[Out, ...], int, int]  # (extra_in, outs, in_data, in_amt)
Inner = tuple[int, int, frozenset[str]]  # (age, height, signers)


def outer_parts(cfg: UniverseConfig) -> list[Outer]:
    """Output-side components, deterministic order. Fees exogenous: sum(outs) <= in + extra."""
    res: list[Outer] = []
    for amt, extra in itertools.product(cfg.amounts, cfg.extras):
        budget = amt + extra
        choices = [
            Out(a, p, d)
            for a in range(budget + 1)
            for p in cfg.progs
            for d in (cfg.datas if p == "SELF" else (0,))  # state only on SELF outputs
        ]
        for k in range(1, cfg.max_outs + 1):
            for outs in itertools.product(choices, repeat=k):
                if sum(o.amt for o in outs) <= budget:
                    res.extend((extra, outs, d, amt) for d in cfg.datas)
    return res


def inner_parts(cfg: UniverseConfig) -> list[Inner]:
    return list(itertools.product(cfg.ages, cfg.heights, cfg.signer_sets))


def make_ctx(cfg: UniverseConfig, o: Outer, m: Inner) -> Ctx:
    return Ctx(o[3], o[2], m[0], m[1], m[2], o[0], o[1])


def universe(cfg: UniverseConfig) -> Iterator[Ctx]:
    """All contexts of the finite model: outer parts x inner parts (deterministic order)."""
    inners = inner_parts(cfg)
    for o in outer_parts(cfg):
        for m in inners:
            yield make_ctx(cfg, o, m)
