"""Deterministic random transaction generator (seeded ``random.Random`` only)."""

from __future__ import annotations

import random
from collections.abc import Sequence

from ..model.ids import Outpoint, ResourceId, domain_id, mint_id
from ..model.tx import Genesis, Transaction, Utxo
from ..model.vector import ZERO, ResourceVector, vsum
from .ledger import Ledger

OWNERS: tuple[str, ...] = ("alice", "bob", "carol", "dave")


def genesis_ledger(rng: random.Random, n_coins: int = 6, value: int = 100_000) -> Ledger:
    coins = {
        Outpoint(rng.randbytes(32), 0): Utxo(value, rng.choice(OWNERS)) for _ in range(n_coins)
    }
    return Ledger.with_coins(coins)


def partition(rng: random.Random, total: int, k: int) -> list[int]:
    """Uniform-ish random composition of ``total`` into ``k`` non-negative integers."""
    if k == 1:
        return [total]
    cuts = sorted(rng.randint(0, total) for _ in range(k - 1))
    parts = [b - a for a, b in zip([0, *cuts], [*cuts, total], strict=True)]
    return parts


def _split_vector(rng: random.Random, v: ResourceVector, k: int) -> list[ResourceVector]:
    cols: list[dict[ResourceId, int]] = [{} for _ in range(k)]
    for rid, amt in v.entries:
        for j, part in enumerate(partition(rng, amt, k)):
            if part:
                cols[j][rid] = part
    return [ResourceVector.of(c) for c in cols]


def random_valid_tx(rng: random.Random, ledger: Ledger, nonce: int) -> Transaction:
    """A transaction valid on ``ledger`` exercising transfer/split/merge/issue/burn."""
    ops: Sequence[Outpoint] = sorted(ledger.utxos)
    k_in = rng.randint(1, min(3, len(ops)))
    inputs = tuple(rng.sample(list(ops), k_in))
    spent = [ledger.utxos[i] for i in inputs]
    held = vsum(u.resources for u in spent)

    genesis: tuple[Genesis, ...] = ()
    issuance = ZERO
    mode = rng.random()
    if mode < 0.25:  # genesis of a new domain (+ maybe a baton)
        g = Genesis(0, rng.randbytes(4))
        d = domain_id(inputs[0], g.tag)
        iss = {d: rng.randint(1, 1000)}
        if rng.random() < 0.5:
            iss[mint_id(d)] = 1
        genesis, issuance = (g,), ResourceVector.of(iss)
    elif mode < 0.4:  # re-issuance by a baton holder
        batons = [r for r, _ in held.entries if any(mint_id(b) == r for b in held.domains())]
        base = [r for r in _all_domains(ledger) if held[mint_id(r)] >= 1 and r not in batons]
        if base:
            issuance = ResourceVector.of({rng.choice(base): rng.randint(1, 500)})

    available = held + issuance
    burn = ZERO
    if rng.random() < 0.2 and not available.is_zero():
        rid, amt = rng.choice(available.entries)
        b = rng.randint(1, amt)
        burn = ResourceVector.of({rid: b})
        available = ResourceVector.of(
            [(r, a - b) if r == rid else (r, a) for r, a in available.entries]
        )

    k_out = rng.randint(1, 3)
    vectors = _split_vector(rng, available, k_out)
    v_in = sum(u.value for u in spent)
    fee = rng.randint(0, min(1000, v_in))
    values = partition(rng, v_in - fee, k_out)
    outputs = tuple(Utxo(values[j], rng.choice(OWNERS), vectors[j]) for j in range(k_out))
    return Transaction(
        inputs=inputs,
        outputs=outputs,
        issuance=issuance,
        burn=burn,
        genesis=genesis,
        signers=frozenset(u.owner for u in spent),
        nonce=nonce,
    )


def _all_domains(ledger: Ledger) -> list[ResourceId]:
    return sorted({r for u in ledger.utxos.values() for r, _ in u.resources.entries})


def mutate(rng: random.Random, ledger: Ledger, tx: Transaction) -> Transaction:
    """Apply one adversarial mutation; the result is *usually* invalid (the oracle decides)."""
    choice = rng.randrange(7)
    outs = list(tx.outputs)
    if choice == 0 and outs:  # inflate one output in some domain
        j = rng.randrange(len(outs))
        doms = _all_domains(ledger) or [domain_id(tx.inputs[0], b"x")]
        rid = rng.choice(doms)
        outs[j] = Utxo(
            outs[j].value, outs[j].owner, outs[j].resources + ResourceVector.of({rid: 1})
        )
        return _replace(tx, outputs=tuple(outs))
    if choice == 1:  # duplicate an input
        return _replace(tx, inputs=(*tx.inputs, tx.inputs[0]))
    if choice == 2:  # unauthorized issuance of an existing domain
        doms = _all_domains(ledger)
        if doms:
            rid = rng.choice(doms)
            return _replace(tx, issuance=tx.issuance + ResourceVector.of({rid: 1}))
    if choice == 3 and outs:  # drop resources from an output (deflation without burn)
        j = rng.randrange(len(outs))
        outs[j] = Utxo(outs[j].value, outs[j].owner, ZERO)
        return _replace(tx, outputs=tuple(outs))
    if choice == 4:  # spend a non-existent outpoint
        return _replace(tx, inputs=(Outpoint(rng.randbytes(32), 0), *tx.inputs[1:]))
    if choice == 5 and outs:  # create money
        j = rng.randrange(len(outs))
        outs[j] = Utxo(outs[j].value + 10**9, outs[j].owner, outs[j].resources)
        return _replace(tx, outputs=tuple(outs))
    if choice == 6:  # missing signature
        return _replace(tx, signers=frozenset())
    return _replace(tx, burn=tx.burn + ResourceVector.of({domain_id(tx.inputs[0], b"z"): 1}))


def _replace(tx: Transaction, **kw: object) -> Transaction:
    from dataclasses import replace

    return replace(tx, **kw)  # type: ignore[arg-type]
