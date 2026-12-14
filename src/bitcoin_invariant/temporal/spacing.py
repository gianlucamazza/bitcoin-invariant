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
