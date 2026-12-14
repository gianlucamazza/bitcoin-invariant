"""Block-height scheduling semantics for transaction DAGs (temporal-semantics.md §2).

A *schedule* assigns each transaction an inclusion height. Consensus admits a schedule iff
- parents are included no later than children (same block allowed: ``h_child >= h_parent``),
- absolute locks hold: ``h >= abs_lock`` (nLockTime/CLTV, height-based),
- relative locks hold per spent input: ``h_child >= h_parent + rel`` (BIP 68/112, height-based).
Time-based (median-time-past) locks are out of scope of this module (see the doc).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Node:
    """A transaction: ``parents[k]`` is spent with relative lock ``rel[k]`` (blocks)."""

    parents: tuple[int, ...] = ()
    rel: tuple[int, ...] = ()
    abs_lock: int = 0

    def __post_init__(self) -> None:
        if len(self.parents) != len(self.rel):
            raise ValueError("one relative lock per parent")
        if any(r < 0 for r in self.rel) or self.abs_lock < 0:
            raise ValueError("locks are non-negative")


def admissible(nodes: Sequence[Node], heights: Sequence[int]) -> bool:
    """Consensus admissibility of a schedule (topological indices: parents < child)."""
    if len(nodes) != len(heights):
        return False
    for i, n in enumerate(nodes):
        h = heights[i]
        if h < n.abs_lock:
            return False
        for p, r in zip(n.parents, n.rel, strict=True):
            if not 0 <= p < i:
                return False
            if h < heights[p] + r:
                return False
    return True


def descendants(nodes: Sequence[Node], root: int) -> frozenset[int]:
    out = {root}
    for i in range(root + 1, len(nodes)):
        if any(p in out for p in nodes[i].parents):
            out.add(i)
    return frozenset(out)


def delay_subtree(
    nodes: Sequence[Node], heights: Sequence[int], root: int, delta: int
) -> list[int]:
    """Delay ``root`` and all its descendants by ``delta >= 0`` blocks."""
    if delta < 0:
        raise ValueError("delays are non-negative")
    sub = descendants(nodes, root)
    return [h + delta if i in sub else h for i, h in enumerate(heights)]


def compress_to(nodes: Sequence[Node], heights: Sequence[int], tau: int) -> list[int]:
    """Move every transaction to height ``max(h, tau)`` — the 'same block' attack of T6.

    Admissible for schedules whose relative locks are all 0; generally *not* admissible
    otherwise (that gap is the subject of the T6 review).
    """
    return [max(h, tau) for h in heights]


def earliest(nodes: Sequence[Node], start: int = 0) -> list[int]:
    """Earliest admissible schedule with every transaction at height >= ``start``."""
    hs: list[int] = []
    for n in nodes:
        h = max(start, n.abs_lock)
        for p, r in zip(n.parents, n.rel, strict=True):
            h = max(h, hs[p] + r)
        hs.append(h)
    return hs
