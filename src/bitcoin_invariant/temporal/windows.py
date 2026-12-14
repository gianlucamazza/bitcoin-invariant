"""Window measurements over withdrawal logs (used by experiments and the oracle)."""

from __future__ import annotations

from collections.abc import Iterable


def max_window_sum(log: Iterable[tuple[int, int]], width: int) -> tuple[int, int]:
    """Max over all windows of ``width`` consecutive heights of total withdrawal.

    ``log`` holds (height, amount). Returns (max_total, window_start). Brute force over all
    window starts that matter (each window can be aligned to start at a withdrawal height).
    """
    if width <= 0:
        raise ValueError("width must be positive")
    events = sorted(log)
    best, at = 0, 0
    for start, _ in events:
        total = sum(a for h, a in events if start <= h < start + width)
        if total > best:
            best, at = total, start
    return best, at


def calendar_max(log: Iterable[tuple[int, int]], period: int) -> tuple[int, int]:
    """Max total within any calendar-aligned period ``[k*period, (k+1)*period)``."""
    per: dict[int, int] = {}
    for h, a in log:
        per[h // period] = per.get(h // period, 0) + a
    if not per:
        return 0, 0
    k = max(per, key=lambda e: (per[e], -e))
    return per[k], k


def bucket_excess_linear(
    log: Iterable[tuple[int, int]], cap_scaled: int, rate_scaled: int, den: int
) -> int:
    """O(m) version of ``oracle.oracle_bucket_excess`` (cross-checked in tests).

    max over x <= y (event heights) of den*S[x..y] - cap - rate*(y - x)
      = max_y (den*P(y) - rate*y) - min_{x<=y} (den*P(x-1) - rate*x) - cap,
    where P is the prefix sum of withdrawals over event heights.
    """
    per: dict[int, int] = {}
    for h, a in log:
        per[h] = per.get(h, 0) + a
    if not per:
        return 0
    best = -(10**30)
    prefix = 0
    low = None
    for h in sorted(per):
        cand_low = den * prefix - rate_scaled * h  # x = h, P(x-1) = prefix before h
        low = cand_low if low is None else min(low, cand_low)
        prefix += per[h]
        best = max(best, den * prefix - rate_scaled * h - low - cap_scaled)
    return best
