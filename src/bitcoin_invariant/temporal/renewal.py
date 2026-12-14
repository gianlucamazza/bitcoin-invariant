"""EXP-016: distributed renewable budgets measured by *relative* age (renewal-capacity.md).

Each budget UTXO carries R = (value, tokens, rate, cap, created, domain). Amounts of
allowance are kept in scaled units: 1 sat of withdrawal costs ``den`` units, so a rate of
``rate`` units/block equals ``rate/den`` sat/block exactly (no rounding) in ``mode='exact'``.

Refill is computed from the UTXO's *relative age* ``h - created`` (BIP 68: measured from the
confirmation of the spent output; a script can only prove a lower bound, so an honest or
adversarial spender may claim any age ``<=`` the true age).

Modes model alternative engineering choices so experiments can test them:
- ``exact``: refill = rate*age (scaled, exact).
- ``floor``: refill rounded down to whole sats (state stores whole sats only).
- ``ceil``: refill rounded up to whole sats (UNSAFE).
Merge policies:
- ``reset``: outputs are created at the transaction height (what BIP 68 measures).
- ``inherit-oldest``: outputs inherit the oldest input's creation height (UNSAFE).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from ..errors import NonMonotoneEpoch, RateOverdraw, ValidationError
from ..model.amounts import check_amount


class DomainMismatch(ValidationError):
    code = "domain-mismatch"


@dataclass(frozen=True, slots=True)
class Bucket:
    value: int
    tokens: int
    rate: int
    cap: int
    created: int
    domain: str = "d"

    def __post_init__(self) -> None:
        for x in (self.value, self.tokens, self.rate, self.cap, self.created):
            check_amount(x)


def refill(b: Bucket, age: int, den: int, mode: str = "exact") -> int:
    """Allowance (scaled units) available when spending ``b`` at claimed relative ``age``."""
    if age < 0:
        raise NonMonotoneEpoch("negative age")
    raw = b.rate * age
    if mode == "floor":
        raw = (raw // den) * den
    elif mode == "ceil":
        raw = -(-raw // den) * den
    elif mode != "exact":
        raise ValueError(mode)
    return min(b.cap, b.tokens + raw)


def validate_renewal(
    inputs: Sequence[Bucket],
    outputs: Sequence[Bucket],
    withdrawal: int,
    height: int,
    den: int,
    mode: str = "exact",
    merge: str = "reset",
    claimed_ages: Sequence[int] | None = None,
) -> None:
    """Rule RR (renewal-capacity.md §2). Raises on violation."""
    if not inputs:
        raise RateOverdraw("no budget inputs")
    domains = {b.domain for b in inputs} | {b.domain for b in outputs}
    if len(domains) != 1:
        raise DomainMismatch(",".join(sorted(domains)))
    ages = [height - b.created for b in inputs]
    if claimed_ages is not None:
        if any(c > a or c < 0 for c, a in zip(claimed_ages, ages, strict=True)):
            raise NonMonotoneEpoch("claimed age exceeds true age")
        ages = list(claimed_ages)
    if any(a < 0 for a in ages):
        raise NonMonotoneEpoch("input from the future")
    avail = sum(refill(b, a, den, mode) for b, a in zip(inputs, ages, strict=True))
    if sum(o.rate for o in outputs) > sum(i.rate for i in inputs):
        raise RateOverdraw("renewal rate amplified")
    if sum(o.cap for o in outputs) > sum(i.cap for i in inputs):
        raise RateOverdraw("capacity amplified")
    if sum(o.value for o in outputs) + withdrawal > sum(i.value for i in inputs):
        raise RateOverdraw("value amplified")
    if any(o.tokens > o.cap for o in outputs):
        raise RateOverdraw("tokens above cap")
    if sum(o.tokens for o in outputs) + withdrawal * den > avail:
        raise RateOverdraw(f"allowance {avail} < spend {withdrawal * den} + carried")
    expect = height if merge == "reset" else min(b.created for b in inputs)
    if merge not in ("reset", "inherit-oldest"):
        raise ValueError(merge)
    if any(o.created != expect for o in outputs):
        raise NonMonotoneEpoch(f"outputs must be stamped {expect}")
