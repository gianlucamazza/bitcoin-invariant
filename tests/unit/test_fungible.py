from __future__ import annotations

import pytest

from bitcoin_invariant.errors import (
    AmountOutOfRange,
    DuplicateInput,
    MissingInput,
    MoneyImbalance,
    ResourceImbalance,
    Unauthorized,
    UnauthorizedIssuance,
)
from bitcoin_invariant.model.amounts import MAX_AMOUNT, checked_add
from bitcoin_invariant.model.ids import Outpoint, mint_id
from bitcoin_invariant.model.tx import Genesis, Transaction, Utxo
from bitcoin_invariant.model.vector import ResourceVector
from tests.helpers import OP_A, OP_B, base_ledger, issue, only


def test_genesis_issues_and_conserves() -> None:
    ledger, d = issue(base_ledger(), 1000)
    assert ledger.total()[d] == 1000


def test_genesis_is_single_use() -> None:
    ledger, _ = issue(base_ledger(), 1000)
    with pytest.raises(MissingInput):  # genesis outpoint already spent
        issue(ledger, 1000)


def test_split_and_merge_preserve_total() -> None:
    ledger, d = issue(base_ledger(), 1000)
    src = only(ledger, "alice")
    split = Transaction(
        inputs=(src,),
        outputs=(
            Utxo(4000, "bob", ResourceVector.of({d: 400})),
            Utxo(5000, "carol", ResourceVector.of({d: 600})),
        ),
        signers=frozenset({"alice"}),
    )
    ledger = ledger.apply(split)
    merge = Transaction(
        inputs=tuple(sorted(op for op, u in ledger.utxos.items() if u.resources[d])),
        outputs=(Utxo(8000, "dave", ResourceVector.of({d: 1000})),),
        signers=frozenset({"bob", "carol"}),
    )
    ledger = ledger.apply(merge)
    assert ledger.total()[d] == 1000


def test_inflation_rejected() -> None:
    ledger, d = issue(base_ledger(), 1000)
    tx = Transaction(
        inputs=(only(ledger, "alice"),),
        outputs=(Utxo(1, "bob", ResourceVector.of({d: 1001})),),
        signers=frozenset({"alice"}),
    )
    with pytest.raises(ResourceImbalance):
        ledger.apply(tx)


def test_silent_deflation_rejected_but_explicit_burn_ok() -> None:
    ledger, d = issue(base_ledger(), 1000)
    src = only(ledger, "alice")
    out = (Utxo(1, "bob", ResourceVector.of({d: 900})),)
    with pytest.raises(ResourceImbalance):
        ledger.apply(Transaction((src,), out, signers=frozenset({"alice"})))
    burned = ledger.apply(
        Transaction((src,), out, burn=ResourceVector.of({d: 100}), signers=frozenset({"alice"}))
    )
    assert burned.total()[d] == 900


def test_unauthorized_issuance_without_baton() -> None:
    ledger, d = issue(base_ledger(), 1000)
    tx = Transaction(
        inputs=(only(ledger, "alice"),),
        outputs=(Utxo(1, "alice", ResourceVector.of({d: 1100})),),
        issuance=ResourceVector.of({d: 100}),
        signers=frozenset({"alice"}),
    )
    with pytest.raises(UnauthorizedIssuance):
        ledger.apply(tx)


def test_baton_reissuance_and_baton_conservation() -> None:
    ledger, d = issue(base_ledger(), 1000, baton=True)
    src = only(ledger, "alice")
    ok = Transaction(
        inputs=(src,),
        outputs=(Utxo(1, "alice", ResourceVector.of({d: 1100, mint_id(d): 1})),),
        issuance=ResourceVector.of({d: 100}),
        signers=frozenset({"alice"}),
    )
    ledger2 = ledger.apply(ok)
    assert ledger2.total()[d] == 1100
    # duplicating the baton is an (unauthorized) issuance of mint(d)
    dup = Transaction(
        inputs=(src,),
        outputs=(
            Utxo(1, "alice", ResourceVector.of({d: 1000, mint_id(d): 1})),
            Utxo(1, "bob", ResourceVector.of({mint_id(d): 1})),
        ),
        issuance=ResourceVector.of({mint_id(d): 1}),
        signers=frozenset({"alice"}),
    )
    with pytest.raises(UnauthorizedIssuance):
        ledger.apply(dup)


def test_duplicate_input_rejected_cve_2018_17144_shape() -> None:
    ledger, d = issue(base_ledger(), 1000)
    src = only(ledger, "alice")
    tx = Transaction(
        inputs=(src, src),
        outputs=(Utxo(1, "bob", ResourceVector.of({d: 2000})),),
        signers=frozenset({"alice"}),
    )
    with pytest.raises(DuplicateInput):
        ledger.apply(tx)


def test_money_and_signature_rules() -> None:
    ledger = base_ledger()
    with pytest.raises(MoneyImbalance):
        ledger.apply(Transaction((OP_B,), (Utxo(5001, "bob"),), signers=frozenset({"bob"})))
    with pytest.raises(Unauthorized):
        ledger.apply(Transaction((OP_B,), (Utxo(1, "bob"),), signers=frozenset({"alice"})))


def test_domain_separation_tags() -> None:
    ledger = base_ledger()
    _, d1 = issue(ledger, 1, tag=b"A")
    _, d2 = issue(ledger, 1, tag=b"B")
    assert d1 != d2


def test_checked_arithmetic() -> None:
    with pytest.raises(AmountOutOfRange):
        checked_add(MAX_AMOUNT, 1)
    with pytest.raises(AmountOutOfRange):
        ResourceVector.of({mint_id(issue(base_ledger(), 1)[1]): -1})


def test_genesis_requires_valid_input_index() -> None:
    from bitcoin_invariant.errors import MalformedGenesis

    tx = Transaction(
        inputs=(OP_B,),
        outputs=(Utxo(1, "bob"),),
        genesis=(Genesis(3, b"x"),),
        signers=frozenset({"bob"}),
    )
    with pytest.raises(MalformedGenesis):
        base_ledger().apply(tx)
    assert Outpoint(b"\x00" * 32, 1) != OP_A
