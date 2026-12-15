"""Policy catalog with executable semantics (policy-language.md §3).

A policy is a predicate over one spend context of a covenant instance: the set of transactions
that may spend it. ``honest`` lists the transactions the honest owner needs (liveness /
availability). Multi-transaction properties (window bounds, lineage) are *not* single-context
policies: they follow from per-step policies via the Lean theorems (T7, T8, T8'), see
policy-language.md §5.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from .model import Ctx, Out

HOT = frozenset({"hot"})
BOTH = frozenset({"hot", "cold"})


@dataclass(frozen=True)
class Policy:
    name: str
    description: str
    pred: Callable[[Ctx], bool]
    honest: tuple[Ctx, ...]


def _sum(c: Ctx, prog: str, data_ok: Callable[[int], bool] = lambda d: True) -> int:
    return sum(o.amt for o in c.outs if o.prog == prog and data_ok(o.data))


def _h(
    in_amt: int,
    outs: tuple[Out, ...],
    *,
    signers: frozenset[str] = HOT,
    age: int = 0,
    height: int = 0,
    in_data: int = 0,
) -> Ctx:
    return Ctx(in_amt, in_data, age, height, signers, 0, outs)


def catalog(in_amt: int = 3, B: int = 1, age: int = 2, height: int = 2) -> dict[str, Policy]:
    """Policies for a covenant instance holding ``in_amt``; ``B`` = per-spend withdrawal cap."""
    A = in_amt
    S0 = (Out(A, "SELF", 0),)
    pols = [
        Policy(
            "auth",
            "hot key signs",
            lambda c: "hot" in c.signers,
            (_h(A, (Out(A, "ANY"),)),),
        ),
        Policy(
            "auth_after",
            f"hot key signs and input age >= {age} (relative lock)",
            lambda c: "hot" in c.signers and c.age >= age,
            (_h(A, (Out(A, "ANY"),), age=age),),
        ),
        Policy(
            "multisig",
            "hot and cold keys both sign (2-of-2 threshold)",
            lambda c: c.signers >= BOTH,
            (_h(A, (Out(A, "ANY"),), signers=BOTH),),
        ),
        Policy(
            "expiry",
            f"hot key may spend only before height {height}",
            lambda c: "hot" in c.signers and c.height < height,
            (_h(A, (Out(A, "ANY"),)),),
        ),
        Policy(
            "single_input",
            "hot key signs and the transaction has no other input",
            lambda c: "hot" in c.signers and c.extra_in == 0,
            (_h(A, (Out(A, "HOT"),)),),
        ),
        Policy(
            "sweep_cold",
            "COLD outputs receive at least the covenant amount",
            lambda c: _sum(c, "COLD") >= c.in_amt,
            (_h(A, (Out(A, "COLD"),)),),
        ),
        Policy(
            "vault",
            "all value to the NEXT stage (unvault) or to COLD (recovery)",
            lambda c: _sum(c, "NEXT") >= c.in_amt or _sum(c, "COLD") >= c.in_amt,
            (_h(A, (Out(A, "NEXT"),)), _h(A, (Out(A, "COLD"),))),
        ),
        Policy(
            "conserve",
            "SELF outputs (same covenant, any state) keep at least the covenant amount",
            lambda c: c.self_amt >= c.in_amt,
            (_h(A, S0),),
        ),
        Policy(
            "spend_limit",
            f"hot key signs; at most B={B} leaves the SELF lineage, destination arbitrary",
            lambda c: "hot" in c.signers and c.outflow <= B,
            (_h(A, S0), _h(A, (Out(A - B, "SELF", 0), Out(B, "ANY")))),
        ),
        Policy(
            "rate_limit",
            f"spend_limit (B={B}) and input age >= {age} (one step of the T8 lineage)",
            lambda c: "hot" in c.signers and c.outflow <= B and c.age >= age,
            (_h(A, S0, age=age), _h(A, (Out(A - B, "SELF", 0), Out(B, "ANY")), age=age)),
        ),
        Policy(
            "state_step",
            "state 0 must move all value to SELF in state 1; in state 1 the hot key spends",
            lambda c: (
                (c.in_data == 0 and _sum(c, "SELF", lambda d: d == 1) >= c.in_amt)
                or (c.in_data == 1 and "hot" in c.signers)
            ),
            (_h(A, (Out(A, "SELF", 1),)), _h(A, (Out(A, "ANY"),), in_data=1)),
        ),
        Policy(
            "attenuate",
            "value stays in SELF and the capability level (data) never increases",
            lambda c: _sum(c, "SELF", lambda d: d <= c.in_data) >= c.in_amt,
            (_h(A, S0, in_data=1), _h(A, S0)),
        ),
    ]
    return {p.name: p for p in pols}


RECURSIVE = ("conserve", "spend_limit", "rate_limit", "state_step", "attenuate")


def catalog_for(amounts: tuple[int, ...], B: int = 1) -> dict[str, Policy]:
    """Catalog whose honest sets contain the honest transactions at *every* amount in
    ``amounts`` (amounts < B are skipped for the withdrawal witnesses)."""
    top = catalog(in_amt=max(amounts), B=B)
    merged: dict[str, list[Ctx]] = {k: [] for k in top}
    for a in sorted(amounts):
        for k, p in catalog(in_amt=a, B=min(B, a)).items():
            merged[k].extend(h for h in p.honest if top[k].pred(h))
    return {
        k: Policy(p.name, p.description, p.pred, tuple(dict.fromkeys(merged[k])))
        for k, p in top.items()
    }
