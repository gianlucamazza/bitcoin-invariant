"""Property-based tests (empirical evidence; not proofs)."""

from __future__ import annotations

import random

from hypothesis import given, settings
from hypothesis import strategies as st

from bitcoin_invariant.model.tx import Transaction, Utxo
from bitcoin_invariant.model.vector import ResourceVector
from bitcoin_invariant.oracle.oracle import upsets
from bitcoin_invariant.resources.graded import chain, validate_attenuation
from bitcoin_invariant.simulation.generator import partition
from tests.helpers import base_ledger, issue


@settings(max_examples=60, deadline=None)
@given(seed=st.integers(0, 2**32 - 1), steps=st.integers(1, 12))
def test_split_merge_sequences_preserve_total(seed: int, steps: int) -> None:
    """I12/I13: arbitrary split/merge sequences never change the aggregate."""
    rng = random.Random(seed)
    ledger, d = issue(base_ledger(), 1000)
    for k in range(steps):
        holders = [op for op, u in ledger.utxos.items() if u.resources[d]]
        ins = tuple(rng.sample(holders, rng.randint(1, min(3, len(holders)))))
        amt = sum(ledger.utxos[i].resources[d] for i in ins)
        parts = [p for p in partition(rng, amt, rng.randint(1, 3)) if p] or [amt]
        tx = Transaction(
            inputs=ins,
            outputs=tuple(Utxo(0, "alice", ResourceVector.of({d: p})) for p in parts),
            signers=frozenset(ledger.utxos[i].owner for i in ins),
            nonce=k,
        )
        ledger = ledger.apply(tx)
        assert ledger.total()[d] == 1000


CAP = chain([0, 1, 2, 3])


@settings(max_examples=100, deadline=None)
@given(seed=st.integers(0, 2**32 - 1))
def test_delegation_chains_never_amplify(seed: int) -> None:
    """I3: along random valid delegation steps, every up-set total is non-increasing."""
    rng = random.Random(seed)
    state = {3: 10}
    start = {u: sum(state.get(q, 0) for q in u) for u in upsets(CAP.elements, CAP.leq)}
    for _ in range(8):
        # random proposal: move units down (valid) or sometimes up (invalid)
        new = dict(state)
        q = rng.choice(list(new))
        if new[q] == 0:
            continue
        new[q] -= 1
        tgt = rng.choice(CAP.elements)
        new[tgt] = new.get(tgt, 0) + 1
        try:
            validate_attenuation(CAP, [state], [new])
        except Exception:
            assert tgt > q  # only upward moves may be rejected
            continue
        state = new
        for u, total in start.items():
            assert sum(state.get(x, 0) for x in u) <= total
