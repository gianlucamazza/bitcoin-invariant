"""Differential testing: fungible validator vs the independent global-accounting oracle."""

from __future__ import annotations

import random

import pytest

from bitcoin_invariant.oracle.oracle import oracle_accepts
from bitcoin_invariant.simulation.generator import genesis_ledger, mutate, random_valid_tx
from bitcoin_invariant.validation.fungible import is_valid


@pytest.mark.parametrize("seed", range(40))
def test_random_histories_agree(seed: int) -> None:
    rng = random.Random(seed)
    ledger = genesis_ledger(rng)
    issued: dict[bytes, int] = {}
    burned: dict[bytes, int] = {}
    for step in range(25):
        tx = random_valid_tx(rng, ledger, nonce=step)
        assert is_valid(ledger.utxos, tx) and oracle_accepts(ledger.utxos, tx)
        bad = mutate(rng, ledger, tx)
        assert is_valid(ledger.utxos, bad) == oracle_accepts(ledger.utxos, bad)
        ledger = ledger.apply(tx)
        for r, a in tx.issuance.entries:
            issued[r.digest] = issued.get(r.digest, 0) + a
        for r, a in tx.burn.entries:
            burned[r.digest] = burned.get(r.digest, 0) + a
        # Theorem T1 checked on the concrete history
        tot = {r.digest: a for r, a in ledger.total().entries}
        for d in set(tot) | set(issued) | set(burned):
            assert tot.get(d, 0) + burned.get(d, 0) == issued.get(d, 0)
