"""Immutable ledger: a UTXO set plus the history that produced it."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from ..model.ids import Outpoint
from ..model.tx import Transaction, Utxo
from ..model.vector import ResourceVector, vsum
from ..validation.fungible import validate_tx
from ..validation.meter import Meter


def _empty() -> Mapping[Outpoint, Utxo]:
    return MappingProxyType({})


@dataclass(frozen=True)
class Ledger:
    utxos: Mapping[Outpoint, Utxo] = field(default_factory=_empty)
    history: tuple[Transaction, ...] = ()

    @staticmethod
    def with_coins(coins: Mapping[Outpoint, Utxo]) -> Ledger:
        """Initial state U_0. Coins must carry no resources (T1 precondition)."""
        if any(not u.resources.is_zero() for u in coins.values()):
            raise ValueError("U_0 must carry no resources")
        return Ledger(MappingProxyType(dict(coins)))

    def apply(self, tx: Transaction, meter: Meter | None = None) -> Ledger:
        """Validate and apply ``tx``; raises :class:`ValidationError` if invalid."""
        validate_tx(self.utxos, tx, meter)
        txid = tx.txid()
        new = {op: u for op, u in self.utxos.items() if op not in set(tx.inputs)}
        for k, o in enumerate(tx.outputs):
            op = Outpoint(txid, k)
            if op in new:  # pragma: no cover - would require a txid collision
                raise AssertionError("txid collision")
            new[op] = o
        return Ledger(MappingProxyType(new), (*self.history, tx))

    def total(self) -> ResourceVector:
        return vsum(u.resources for u in self.utxos.values())

    def value(self) -> int:
        return sum(u.value for u in self.utxos.values())
