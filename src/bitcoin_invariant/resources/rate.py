"""Rate budgets (rate-limits.md): the safe rule RB and the unsafe naive rule.

Both rules validate a single transaction against the budget UTXOs it spends; they see
nothing else (locality, I5). ``epoch`` is derived from the *claimed* time, which Bitcoin
only proves as a lower bound on real time.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from ..errors import NonMonotoneEpoch, RateOverdraw
from ..model.amounts import check_amount, checked_add


@dataclass(frozen=True, slots=True)
class RateState:
    """Budget state of one UTXO: allowance ``A`` per epoch, ``remaining`` (rho) in ``epoch``."""

    allowance: int
    remaining: int
    epoch: int

    def __post_init__(self) -> None:
        check_amount(self.allowance)
        check_amount(self.remaining)
        check_amount(self.epoch)


def refreshed(s: RateState, epoch: int) -> int:
    """Lazy refresh: remaining allowance usable at ``epoch`` (rule RB.2)."""
    return s.allowance if s.epoch < epoch else s.remaining


def validate_rb(
    inputs: Sequence[RateState],
    outputs: Sequence[RateState],
    withdrawal: int,
    claimed_epoch: int,
) -> None:
    """Rule RB (rate-limits.md §3). Raises on violation."""
    check_amount(withdrawal)
    a_in = r_in = 0
    for s in inputs:
        if s.epoch > claimed_epoch:
            raise NonMonotoneEpoch(f"input epoch {s.epoch} > claimed {claimed_epoch}")
        a_in = checked_add(a_in, s.allowance)
        r_in = checked_add(r_in, refreshed(s, claimed_epoch))
    a_out = r_out = 0
    for s in outputs:
        if s.epoch != claimed_epoch:
            raise NonMonotoneEpoch("outputs must be stamped with the claimed epoch")
        a_out = checked_add(a_out, s.allowance)
        r_out = checked_add(r_out, s.remaining)
    if a_out > a_in:
        raise RateOverdraw(f"allowance out {a_out} > in {a_in}")
    if checked_add(r_out, withdrawal) > r_in:
        raise RateOverdraw(f"remaining out {r_out} + withdrawal {withdrawal} > {r_in}")


def validate_naive(
    inputs: Sequence[RateState],
    outputs: Sequence[RateState],
    withdrawal: int,
    claimed_epoch: int,
) -> None:
    """UNSAFE baseline: every budget UTXO may withdraw up to ``L`` per epoch and children
    inherit ``L`` unchanged. Models a per-UTXO limit that ignores fragmentation (§10.4).

    The single input's ``allowance`` is ``L``; outputs must copy it. The check is local
    to one input, as a per-input script would perform it.
    """
    check_amount(withdrawal)
    if len(inputs) != 1:
        raise RateOverdraw("naive rule handles exactly one budget input")
    (s,) = inputs
    if s.epoch > claimed_epoch:
        raise NonMonotoneEpoch("epoch went backwards")
    avail = refreshed(s, claimed_epoch)
    if withdrawal > avail:
        raise RateOverdraw(f"withdrawal {withdrawal} > {avail}")
    for o in outputs:
        if o.allowance != s.allowance or o.epoch != claimed_epoch:
            raise RateOverdraw("children must inherit the parent's limit")
        if o.remaining != avail - withdrawal:
            raise RateOverdraw("children must inherit the parent's remaining amount")


def bucket_refill(tokens: int, last: int, t: int, rate: int, capacity: int) -> int:
    """Token bucket refill at claimed time ``t`` >= ``last`` (integer rate per time unit)."""
    if t < last:
        raise NonMonotoneEpoch("claimed time went backwards")
    return min(capacity, tokens + rate * (t - last))
