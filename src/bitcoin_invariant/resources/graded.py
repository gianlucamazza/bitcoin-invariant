"""Graded rights over a qualifier poset; attenuation check (capabilities.md, Theorem T2).

A transition from input units ``a`` to output units ``b`` is valid iff a *downward flow*
exists: every output unit at qualifier ``q`` is sourced from an input unit at some ``p``
with ``q ⊑ p``; surplus input units are burned.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Hashable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from ..errors import AttenuationViolation
from ..model.amounts import check_amount, checked_add
from ..validation.meter import Meter

Q = Hashable


@dataclass(frozen=True)
class Poset:
    """A finite poset given by its elements and a ``leq(q, p)`` predicate (q ⊑ p)."""

    elements: tuple[Q, ...]
    leq: Callable[[Q, Q], bool]
    is_chain: bool = False

    def check_axioms(self) -> None:
        """Verify reflexivity, antisymmetry, transitivity (O(|Q|^3); tests only)."""
        es = self.elements
        for x in es:
            assert self.leq(x, x), f"not reflexive at {x!r}"
            for y in es:
                if x != y and self.leq(x, y) and self.leq(y, x):
                    raise AssertionError(f"not antisymmetric: {x!r}, {y!r}")
                for z in es:
                    if self.leq(x, y) and self.leq(y, z):
                        assert self.leq(x, z), f"not transitive: {x!r},{y!r},{z!r}"


def chain(levels: Sequence[Q]) -> Poset:
    """Total order ``levels[0] ⊑ levels[1] ⊑ ...``."""
    rank = {q: i for i, q in enumerate(levels)}
    return Poset(tuple(levels), lambda q, p: rank[q] <= rank[p], is_chain=True)


def product(p1: Poset, p2: Poset) -> Poset:
    """Componentwise product order."""
    elems = tuple((x, y) for x in p1.elements for y in p2.elements)

    def leq(q: Q, p: Q) -> bool:
        assert isinstance(q, tuple) and isinstance(p, tuple)
        return p1.leq(q[0], p[0]) and p2.leq(q[1], p[1])

    return Poset(elems, leq)


def _totals(vectors: Iterable[Mapping[Any, int]]) -> dict[Q, int]:
    acc: dict[Q, int] = {}
    for v in vectors:
        for q, n in v.items():
            check_amount(n)
            if n:
                acc[q] = checked_add(acc.get(q, 0), n)
    return acc


def _max_flow_feasible(
    poset: Poset, supply: dict[Q, int], demand: dict[Q, int], meter: Meter | None
) -> bool:
    """Edmonds-Karp on source -> p -> q -> sink with arcs p->q iff q ⊑ p."""
    src, snk = ("__src__",), ("__snk__",)
    sup_nodes = [("s", p) for p in supply]
    dem_nodes = [("d", q) for q in demand]
    cap: dict[tuple[object, object], int] = {}
    adj: dict[object, list[object]] = {src: [], snk: []}
    for n in sup_nodes + dem_nodes:
        adj[n] = []

    def arc(u: object, v: object, c: int) -> None:
        if (u, v) not in cap:
            adj[u].append(v)
            adj[v].append(u)
            cap.setdefault((v, u), 0)
        cap[(u, v)] = cap.get((u, v), 0) + c

    big = sum(demand.values()) + 1
    for p, n_p in supply.items():
        arc(src, ("s", p), n_p)
    for q, n_q in demand.items():
        arc(("d", q), snk, n_q)
    for sn in sup_nodes:
        for dn in dem_nodes:
            if meter is not None:
                meter.tick("compare")
            if poset.leq(dn[1], sn[1]):
                arc(sn, dn, big)

    need = sum(demand.values())
    flow = 0
    while flow < need:
        parent: dict[object, object] = {src: src}
        dq: deque[object] = deque([src])
        while dq and snk not in parent:
            u = dq.popleft()
            for w in adj[u]:
                if meter is not None:
                    meter.tick("edge")
                if w not in parent and cap[(u, w)] > 0:
                    parent[w] = u
                    dq.append(w)
        if snk not in parent:
            return False
        # bottleneck
        b = need - flow
        v: object = snk
        while v != src:
            u = parent[v]
            b = min(b, cap[(u, v)])
            v = u
        v = snk
        while v != src:
            u = parent[v]
            cap[(u, v)] -= b
            cap[(v, u)] += b
            v = u
        flow += b
    return True


def _chain_feasible(
    poset: Poset, supply: dict[Q, int], demand: dict[Q, int], meter: Meter | None
) -> bool:
    """Suffix-sum check: for every up-set (suffix) of the chain, demand <= supply."""
    sup_acc = dem_acc = 0
    for q in reversed(poset.elements):
        if meter is not None:
            meter.tick("compare")
        sup_acc += supply.get(q, 0)
        dem_acc += demand.get(q, 0)
        if dem_acc > sup_acc:
            return False
    return True


def validate_attenuation(
    poset: Poset,
    inputs: Iterable[Mapping[Any, int]],
    outputs: Iterable[Mapping[Any, int]],
    meter: Meter | None = None,
) -> None:
    """Raise :class:`AttenuationViolation` unless a downward flow exists (Theorem T2)."""
    supply, demand = _totals(inputs), _totals(outputs)
    universe = set(poset.elements)
    for q in list(supply) + list(demand):
        if q not in universe:
            raise AttenuationViolation(f"unknown qualifier {q!r}")
    ok = (
        _chain_feasible(poset, supply, demand, meter)
        if poset.is_chain
        else _max_flow_feasible(poset, supply, demand, meter)
    )
    if not ok:
        raise AttenuationViolation("no downward flow from inputs to outputs")
