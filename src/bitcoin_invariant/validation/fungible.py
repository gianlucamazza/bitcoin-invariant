"""Transaction validation for fungible resources: rules V0-V5 of scalar-model.md §2."""

from __future__ import annotations

from collections.abc import Mapping

from ..errors import (
    DuplicateInput,
    LimitExceeded,
    MalformedGenesis,
    MissingInput,
    MoneyImbalance,
    ResourceImbalance,
    Unauthorized,
    UnauthorizedIssuance,
)
from ..model.amounts import MAX_MONEY, checked_add
from ..model.ids import Outpoint, ResourceId, mint_id
from ..model.tx import MAX_INPUTS, MAX_OUTPUTS, Transaction, Utxo
from ..model.vector import ResourceVector
from .meter import Meter


def _sum_into(acc: dict[ResourceId, int], v: ResourceVector, meter: Meter | None) -> None:
    for rid, amt in v.entries:
        acc[rid] = checked_add(acc.get(rid, 0), amt)
        if meter is not None:
            meter.tick("add")


def validate_tx(
    utxos: Mapping[Outpoint, Utxo], tx: Transaction, meter: Meter | None = None
) -> None:
    """Raise a :class:`ValidationError` subclass if ``tx`` is invalid against ``utxos``.

    Locality (I5): only ``tx`` and ``utxos[i]`` for ``i in tx.inputs`` are read.
    """
    # V4 (structural bounds)
    if not tx.inputs:
        raise LimitExceeded("transaction has no inputs")
    if len(tx.inputs) > MAX_INPUTS or len(tx.outputs) > MAX_OUTPUTS:
        raise LimitExceeded("too many inputs or outputs")

    # V0: inputs exist and are distinct
    if len(set(tx.inputs)) != len(tx.inputs):
        raise DuplicateInput()
    spent: list[Utxo] = []
    for op in tx.inputs:
        if meter is not None:
            meter.tick("lookup")
        u = utxos.get(op)
        if u is None:
            raise MissingInput(f"{op.txid.hex()[:12]}:{op.vout}")
        spent.append(u)

    # V5: abstract spend authorization (A5)
    for u in spent:
        if u.owner not in tx.signers:
            raise Unauthorized(u.owner)

    # V1: money
    v_in = 0
    for u in spent:
        v_in = checked_add(v_in, u.value, MAX_MONEY)
    v_out = 0
    for o in tx.outputs:
        v_out = checked_add(v_out, o.value, MAX_MONEY)
    if v_out > v_in:
        raise MoneyImbalance(f"out {v_out} > in {v_in}")

    # V3: authorized issuance
    for g in tx.genesis:
        if not 0 <= g.input_index < len(tx.inputs):
            raise MalformedGenesis(f"input index {g.input_index}")
    genesis_domains = set(tx.genesis_domains())
    held: dict[ResourceId, int] = {}
    for u in spent:
        _sum_into(held, u.resources, meter)
    for rid, _amt in tx.issuance.entries:
        if meter is not None:
            meter.tick("auth")
        if rid in genesis_domains:
            continue
        if any(rid == mint_id(d) for d in genesis_domains):
            continue  # batons are created only at genesis
        if held.get(mint_id(rid), 0) >= 1:
            continue  # baton holder may issue base units (never batons: see next check)
        raise UnauthorizedIssuance(rid.short())

    # V2: per-domain balance  out + burn == in + issuance
    lhs: dict[ResourceId, int] = {}
    for o in tx.outputs:
        _sum_into(lhs, o.resources, meter)
    _sum_into(lhs, tx.burn, meter)
    rhs = dict(held)
    _sum_into(rhs, tx.issuance, meter)
    if meter is not None:
        meter.tick("compare", len(lhs) + len(rhs))
    if lhs != rhs:
        bad = sorted(set(lhs) | set(rhs))
        diffs = [r.short() for r in bad if lhs.get(r, 0) != rhs.get(r, 0)]
        raise ResourceImbalance(",".join(diffs))


def is_valid(utxos: Mapping[Outpoint, Utxo], tx: Transaction) -> bool:
    from ..errors import ValidationError

    try:
        validate_tx(utxos, tx)
    except ValidationError:
        return False
    return True
