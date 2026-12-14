"""Checked integer arithmetic (assumption A4). No floating point anywhere."""

from __future__ import annotations

from ..errors import AmountOutOfRange

MAX_AMOUNT: int = 2**63 - 1
"""Upper bound for any resource amount and any partial sum of resource amounts."""

MAX_MONEY: int = 21_000_000 * 100_000_000
"""Upper bound for BTC values in satoshi (mirrors Bitcoin's MAX_MONEY)."""


def check_amount(value: int, bound: int = MAX_AMOUNT) -> int:
    """Return ``value`` if it is an ``int`` in ``[0, bound]``; raise otherwise."""
    if type(value) is not int:  # bool and float are rejected deliberately
        raise AmountOutOfRange(f"amount must be int, got {type(value).__name__}")
    if value < 0 or value > bound:
        raise AmountOutOfRange(f"{value} not in [0, {bound}]")
    return value


def checked_add(a: int, b: int, bound: int = MAX_AMOUNT) -> int:
    """Add two in-range amounts; overflow beyond ``bound`` is an error, never wraparound."""
    return check_amount(check_amount(a, bound) + check_amount(b, bound), bound)
