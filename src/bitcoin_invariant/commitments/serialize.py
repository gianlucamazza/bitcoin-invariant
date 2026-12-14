"""Canonical, injective serialization and commitments.

Encoding rules (all integers little-endian, fixed width; variable-length fields are
length-prefixed), so that ``serialize(a) == serialize(b)`` iff ``a == b``.
These commitments model *binding* only (`[COMMIT]`, A6); they are not Taproot outputs.
"""

from __future__ import annotations

from ..model.ids import tagged_hash
from ..model.tx import Transaction, Utxo
from ..model.vector import ResourceVector


def _u32(n: int) -> bytes:
    return n.to_bytes(4, "little")


def _u64(n: int) -> bytes:
    return n.to_bytes(8, "little")


def _bytes(b: bytes) -> bytes:
    return _u32(len(b)) + b


def ser_vector(v: ResourceVector) -> bytes:
    return _u32(len(v)) + b"".join(rid.digest + _u64(amt) for rid, amt in v.entries)


def ser_utxo(u: Utxo) -> bytes:
    return (
        _u64(u.value)
        + _bytes(u.owner.encode("utf-8"))
        + ser_vector(u.resources)
        + _bytes(u.commitment)
    )


def ser_tx(tx: Transaction) -> bytes:
    parts = [_u32(len(tx.inputs))]
    parts += [op.serialize() for op in tx.inputs]
    parts.append(_u32(len(tx.outputs)))
    parts += [ser_utxo(o) for o in tx.outputs]
    parts.append(ser_vector(tx.issuance))
    parts.append(ser_vector(tx.burn))
    parts.append(_u32(len(tx.genesis)))
    parts += [_u32(g.input_index) + _bytes(g.tag) for g in tx.genesis]
    signers = sorted(tx.signers)
    parts.append(_u32(len(signers)))
    parts += [_bytes(s.encode("utf-8")) for s in signers]
    parts.append(_u64(tx.claimed_time))
    parts.append(_u64(tx.nonce))
    return b"".join(parts)


def tx_id(tx: Transaction) -> bytes:
    return tagged_hash("BitcoinInvariant/txid", ser_tx(tx))


def utxo_commitment(u: Utxo) -> bytes:
    """Commitment to a UTXO's full abstract state (V, S, R, C)."""
    return tagged_hash("BitcoinInvariant/utxo", ser_utxo(u))
