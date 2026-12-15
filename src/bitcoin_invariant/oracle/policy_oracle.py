"""Independent re-statement of the cycle-3 policy catalog (EXP-019, EXP-025).

Written separately from ``expressibility/policies.py`` and deliberately in a different style:
it reads raw fields of a context object by attribute name and recomputes every quantity with
explicit loops. It imports nothing from the package. Same author, so "independent" here means an
independent code path, not an independent person (stated as a limitation in EXP-019).
"""

from __future__ import annotations

from typing import Any


def _value_to(
    ctx: Any, program: str, max_data: int | None = None, data_eq: int | None = None
) -> int:
    total = 0
    for out in ctx.outs:
        if out.prog != program:
            continue
        if max_data is not None and out.data > max_data:
            continue
        if data_eq is not None and out.data != data_eq:
            continue
        total += out.amt
    return total


def oracle_policy(name: str, ctx: Any, *, B: int = 1, age: int = 2, height: int = 2) -> bool:
    return bool(_decide(name, ctx, B, age, height))


def _decide(name: str, ctx: Any, B: int, age: int, height: int) -> Any:
    has_hot = bool("hot" in ctx.signers)
    amount = ctx.in_amt
    kept = _value_to(ctx, "SELF")
    if name == "auth":
        return has_hot
    if name == "auth_after":
        return has_hot and not bool(ctx.age < age)
    if name == "multisig":
        return has_hot and bool("cold" in ctx.signers)
    if name == "expiry":
        return has_hot and bool(ctx.height <= height - 1)
    if name == "single_input":
        return has_hot and bool(ctx.extra_in == 0)
    if name == "sweep_cold":
        return _value_to(ctx, "COLD") - amount >= 0
    if name == "vault":
        return _value_to(ctx, "NEXT") >= amount or _value_to(ctx, "COLD") >= amount
    if name == "conserve":
        return kept >= amount
    if name == "spend_limit":
        return has_hot and amount - kept <= B
    if name == "rate_limit":
        return has_hot and amount - kept <= B and bool(ctx.age >= age)
    if name == "state_step":
        if ctx.in_data == 0:
            return _value_to(ctx, "SELF", data_eq=1) >= amount
        if ctx.in_data == 1:
            return has_hot
        return False
    if name == "attenuate":
        return _value_to(ctx, "SELF", max_data=ctx.in_data) >= amount
    raise KeyError(name)
