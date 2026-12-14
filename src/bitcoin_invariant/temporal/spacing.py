"""EXP-015: serialized relative-timelock budget (single mandatory successor).

State ``(remaining_value, B, D)`` plus the creation height of the current state UTXO.
A withdrawal at height ``h`` requires the current state UTXO to have matured ``D`` blocks
(BIP 68 relative lock measured from its confirmation), withdraws ``w <= B`` and creates
exactly one successor with the same policy. ``variant='proportional'`` makes the required
maturity of the successor proportional to the amount withdrawn (``ceil(D*w/B)``).
"""

from __future__ import annotations

from dataclasses import dataclass

from ..errors import RateOverdraw, ValidationError


class Immature(ValidationError):
    code = "immature"


@dataclass(frozen=True, slots=True)
class SpacingState:
    remaining: int
    B: int
    D: int
    created: int
    required_age: int  # maturity the *current* UTXO needs before it may be spent

    @staticmethod
    def root(value: int, B: int, D: int, created: int, mature_root: bool = True) -> SpacingState:
        return SpacingState(value, B, D, created, D if mature_root else 0)


def withdraw(s: SpacingState, w: int, height: int, variant: str = "fixed") -> SpacingState:
    """Validate and apply one withdrawal; returns the mandatory successor state."""
    if height - s.created < s.required_age:
        raise Immature(f"age {height - s.created} < {s.required_age}")
    if not 0 < w <= min(s.B, s.remaining):
        raise RateOverdraw(f"withdrawal {w} not in (0, {min(s.B, s.remaining)}]")
    if variant == "fixed":
        nxt = s.D
    elif variant == "proportional":
        nxt = -(-s.D * w // s.B)  # ceil(D*w/B)
    else:
        raise ValueError(variant)
    return SpacingState(s.remaining - w, s.B, s.D, height, nxt)


@dataclass(frozen=True, slots=True)
class Escrow:
    """One UTXO of escrowed spacing authority (Theorem T8'): ``b`` per ``D``-window."""

    b: int
    created: int


def validate_escrow(
    inputs: tuple[Escrow, ...], outputs: tuple[Escrow, ...], w: int, height: int, D: int
) -> None:
    """Rule ES: conserve ``b``; a withdrawal needs every input matured ``D`` blocks."""
    if not inputs:
        raise RateOverdraw("no inputs")
    if any(i.created > height for i in inputs):
        raise Immature("input from the future")
    if sum(o.b for o in outputs) > sum(i.b for i in inputs):
        raise RateOverdraw("authority amplified")
    if any(o.created != height for o in outputs):
        raise Immature("outputs are created at the transaction height (BIP 68 reference)")
    if w:
        if w > sum(i.b for i in inputs):
            raise RateOverdraw(f"withdrawal {w} > authority")
        if any(height - i.created < D for i in inputs):
            raise Immature("withdrawal spends an immature input")
