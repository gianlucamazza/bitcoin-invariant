"""Resource vectors: finitely supported maps Domain -> N (free commutative monoid)."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass

from ..errors import AmountOutOfRange, LimitExceeded
from .amounts import check_amount, checked_add
from .ids import ResourceId

MAX_SUPPORT: int = 64
"""Maximum number of distinct domains in one vector (I7)."""


@dataclass(frozen=True, slots=True)
class ResourceVector:
    """Immutable, canonical (sorted, zero-free) resource vector."""

    entries: tuple[tuple[ResourceId, int], ...] = ()

    def __post_init__(self) -> None:
        prev: ResourceId | None = None
        for rid, amt in self.entries:
            check_amount(amt)
            if amt == 0:
                raise AmountOutOfRange("canonical vectors contain no zero entries")
            if prev is not None and not prev < rid:
                raise ValueError("entries must be strictly sorted by domain")
            prev = rid
        if len(self.entries) > MAX_SUPPORT:
            raise LimitExceeded(f"support {len(self.entries)} > {MAX_SUPPORT}")

    @staticmethod
    def of(items: Mapping[ResourceId, int] | Iterable[tuple[ResourceId, int]]) -> ResourceVector:
        """Build a canonical vector, summing duplicates and dropping zeros (checked)."""
        acc: dict[ResourceId, int] = {}
        pairs = items.items() if isinstance(items, Mapping) else items
        for rid, amt in pairs:
            acc[rid] = checked_add(acc.get(rid, 0), check_amount(amt))
        return ResourceVector(tuple(sorted((r, a) for r, a in acc.items() if a)))

    def __getitem__(self, rid: ResourceId) -> int:
        for r, a in self.entries:
            if r == rid:
                return a
        return 0

    def __iter__(self) -> Iterator[tuple[ResourceId, int]]:
        return iter(self.entries)

    def __len__(self) -> int:
        return len(self.entries)

    def domains(self) -> frozenset[ResourceId]:
        return frozenset(r for r, _ in self.entries)

    def __add__(self, other: ResourceVector) -> ResourceVector:
        return ResourceVector.of(list(self.entries) + list(other.entries))

    def leq(self, other: ResourceVector) -> bool:
        """Pointwise order of the naturally ordered monoid."""
        return all(a <= other[r] for r, a in self.entries)

    def is_zero(self) -> bool:
        return not self.entries


ZERO = ResourceVector()


def vsum(vectors: Iterable[ResourceVector]) -> ResourceVector:
    """Sum of vectors with checked arithmetic (partial sums bounded by MAX_AMOUNT)."""
    acc: dict[ResourceId, int] = {}
    for v in vectors:
        for rid, amt in v.entries:
            acc[rid] = checked_add(acc.get(rid, 0), amt)
    return ResourceVector(tuple(sorted(acc.items())))
