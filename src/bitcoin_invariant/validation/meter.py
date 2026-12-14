"""Operation counter used to measure validation cost deterministically (EXP-010)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class Meter:
    """Counts elementary operations by category. Pass ``None`` to disable metering."""

    counts: dict[str, int] = field(default_factory=dict)

    def tick(self, kind: str, n: int = 1) -> None:
        self.counts[kind] = self.counts.get(kind, 0) + n

    def total(self) -> int:
        return sum(self.counts.values())
