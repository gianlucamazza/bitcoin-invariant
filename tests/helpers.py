from __future__ import annotations

from bitcoin_invariant.model.ids import Outpoint, ResourceId, domain_id, mint_id
from bitcoin_invariant.model.tx import Genesis, Transaction, Utxo
from bitcoin_invariant.model.vector import ResourceVector
from bitcoin_invariant.simulation.ledger import Ledger

OP_A = Outpoint(b"\x01" * 32, 0)
OP_B = Outpoint(b"\x02" * 32, 0)


def base_ledger() -> Ledger:
    return Ledger.with_coins({OP_A: Utxo(10_000, "alice"), OP_B: Utxo(5_000, "bob")})


def issue(
    ledger: Ledger, amount: int, baton: bool = False, tag: bytes = b"T"
) -> tuple[Ledger, ResourceId]:
    """Genesis of a domain from OP_A owned by alice; returns new ledger and the domain."""
    d = domain_id(OP_A, tag)
    iss = {d: amount}
    if baton:
        iss[mint_id(d)] = 1
    tx = Transaction(
        inputs=(OP_A,),
        outputs=(Utxo(9_000, "alice", ResourceVector.of(iss)),),
        issuance=ResourceVector.of(iss),
        genesis=(Genesis(0, tag),),
        signers=frozenset({"alice"}),
    )
    return ledger.apply(tx), d


def only(ledger: Ledger, owner: str) -> Outpoint:
    ops = [op for op, u in ledger.utxos.items() if u.owner == owner and not u.resources.is_zero()]
    assert len(ops) == 1
    return ops[0]
