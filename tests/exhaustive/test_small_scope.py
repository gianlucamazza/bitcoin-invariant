"""Bounded exhaustive enumeration (small-scope hypothesis). Bounded verification, not proof."""

from __future__ import annotations

import itertools

import pytest

from bitcoin_invariant.errors import AttenuationViolation
from bitcoin_invariant.model.ids import Outpoint, ResourceId, domain_id, mint_id
from bitcoin_invariant.model.tx import Genesis, Transaction, Utxo
from bitcoin_invariant.model.vector import ResourceVector
from bitcoin_invariant.oracle.oracle import oracle_accepts, oracle_attenuation_ok
from bitcoin_invariant.resources.graded import Poset, chain, validate_attenuation
from bitcoin_invariant.validation.fungible import is_valid

pytestmark = pytest.mark.exhaustive

OPS = [Outpoint(bytes([i]) * 32, 0) for i in (1, 2)]
D1: ResourceId = domain_id(Outpoint(b"\x09" * 32, 0), b"d1")
D2: ResourceId = domain_id(Outpoint(b"\x09" * 32, 1), b"d2")
UTXOS = {
    OPS[0]: Utxo(10, "a", ResourceVector.of({D1: 2, mint_id(D2): 1})),
    OPS[1]: Utxo(10, "a", ResourceVector.of({D1: 1, D2: 1})),
}
AMTS = range(0, 4)


def _vec(a: int, b: int) -> ResourceVector:
    return ResourceVector.of({D1: a, D2: b})


def test_fungible_exhaustive() -> None:
    """All txs: input subsets x 1-2 outputs with D1,D2 in 0..3 x issuance/burn in {0,1}^2,
    plus genesis variants. Validator == oracle, and accepted => per-domain balance."""
    checked = accepted = 0
    input_sets = [(OPS[0],), (OPS[1],), (OPS[0], OPS[1]), (OPS[1], OPS[0])]
    vecs = [_vec(a, b) for a in AMTS for b in AMTS]
    small = [_vec(a, b) for a in (0, 1) for b in (0, 1)]
    for ins in input_sets:
        g_dom = domain_id(ins[0], b"g")
        geneses: list[tuple[tuple[Genesis, ...], ResourceVector]] = [
            ((), ResourceVector()),
            ((Genesis(0, b"g"),), ResourceVector.of({g_dom: 1})),
        ]
        for n_out in (1, 2):
            for outs in itertools.product(vecs, repeat=n_out):
                for iss, burn in itertools.product(small, small):
                    for gen, g_iss in geneses:
                        out_vecs = list(outs)
                        if gen:
                            out_vecs[0] = out_vecs[0] + g_iss
                        tx = Transaction(
                            inputs=ins,
                            outputs=tuple(Utxo(1, "a", v) for v in out_vecs),
                            issuance=iss + g_iss,
                            burn=burn,
                            genesis=gen,
                            signers=frozenset({"a"}),
                        )
                        v = is_valid(UTXOS, tx)
                        assert v == oracle_accepts(UTXOS, tx), tx
                        checked += 1
                        if v:
                            accepted += 1
                            lhs = ResourceVector.of(
                                [e for o in tx.outputs for e in o.resources.entries]
                                + list(tx.burn.entries)
                            )
                            rhs = ResourceVector.of(
                                [e for i in ins for e in UTXOS[i].resources.entries]
                                + list(tx.issuance.entries)
                            )
                            assert lhs == rhs
                            # D1 has no baton in scope: no D1 issuance can be accepted
                            assert tx.issuance[D1] == 0
    assert checked > 10_000 and accepted > 0


def _bool2() -> Poset:
    elems = (frozenset(), frozenset({"x"}), frozenset({"y"}), frozenset({"x", "y"}))
    return Poset(elems, lambda q, p: q <= p)  # type: ignore[operator]


@pytest.mark.parametrize("poset", [chain(["n", "m", "M"]), _bool2()], ids=["chain3", "bool2"])
def test_attenuation_exhaustive(poset: Poset) -> None:
    """Every (input totals, output totals) with each level in 0..2: max-flow/chain validator
    agrees with the brute-force up-set criterion (Theorem T2)."""
    els = poset.elements
    poset.check_axioms()
    vectors = [dict(zip(els, c, strict=True)) for c in itertools.product(range(3), repeat=len(els))]
    n = 0
    for a in vectors:
        for b in vectors:
            try:
                validate_attenuation(poset, [a], [b])
                ok = True
            except AttenuationViolation:
                ok = False
            assert ok == oracle_attenuation_ok(els, poset.leq, [a], [b]), (a, b)
            n += 1
    assert n == len(vectors) ** 2
