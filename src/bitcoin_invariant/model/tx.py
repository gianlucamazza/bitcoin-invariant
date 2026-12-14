"""Abstract UTXOs U = (V, S, R, C) and transactions (scalar-model.md §1)."""

from __future__ import annotations

from dataclasses import dataclass

from .amounts import MAX_MONEY, check_amount
from .ids import Outpoint, ResourceId, domain_id
from .vector import ZERO, ResourceVector

MAX_INPUTS: int = 256
MAX_OUTPUTS: int = 256


@dataclass(frozen=True, slots=True)
class Utxo:
    """``value`` = V (sat); ``owner`` = abstract spending condition S (A5);
    ``resources`` = R; ``commitment`` = optional C (opaque bytes, not interpreted)."""

    value: int
    owner: str
    resources: ResourceVector = ZERO
    commitment: bytes = b""

    def __post_init__(self) -> None:
        check_amount(self.value, MAX_MONEY)


@dataclass(frozen=True, slots=True)
class Genesis:
    """Declares a new domain created by consuming input ``input_index`` with ``tag``."""

    input_index: int
    tag: bytes


@dataclass(frozen=True, slots=True)
class Transaction:
    inputs: tuple[Outpoint, ...]
    outputs: tuple[Utxo, ...]
    issuance: ResourceVector = ZERO
    burn: ResourceVector = ZERO
    genesis: tuple[Genesis, ...] = ()
    signers: frozenset[str] = frozenset()
    claimed_time: int = 0
    nonce: int = 0
    """Distinguishes otherwise identical transactions (models distinct txids)."""

    def txid(self) -> bytes:
        from ..commitments.serialize import tx_id  # local import avoids a cycle

        return tx_id(self)

    def genesis_domains(self) -> dict[ResourceId, Genesis]:
        """Domains this transaction declares; requires valid ``input_index`` values."""
        out: dict[ResourceId, Genesis] = {}
        for g in self.genesis:
            out[domain_id(self.inputs[g.input_index], g.tag)] = g
        return out
