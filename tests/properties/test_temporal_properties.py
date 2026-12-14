"""Property tests for temporal results T8, T8', T7 and Lemma S1 (empirical, not proofs)."""

from __future__ import annotations

import random

from hypothesis import given, settings
from hypothesis import strategies as st

from bitcoin_invariant.errors import ValidationError
from bitcoin_invariant.oracle.oracle import oracle_bucket_excess, oracle_max_window
from bitcoin_invariant.temporal.renewal import Bucket, refill, validate_renewal
from bitcoin_invariant.temporal.schedule import Node, admissible, delay_subtree, earliest
from bitcoin_invariant.temporal.spacing import Escrow, SpacingState, validate_escrow, withdraw
from bitcoin_invariant.temporal.windows import bucket_excess_linear

GAPS = [0, 0, 1, 2, 5, 9, 10, 11, 100, 5_000]


@settings(max_examples=150, deadline=None)
@given(seed=st.integers(0, 2**32 - 1), D=st.integers(1, 12), B=st.integers(1, 9))
def test_t8_single_lineage(seed: int, D: int, B: int) -> None:
    rng = random.Random(seed)
    s = SpacingState.root(10**6, B, D, 0, mature_root=rng.random() < 0.5)
    h, log = 0, []
    for _ in range(30):
        h += rng.choice(GAPS)
        w = rng.randint(1, B + 1)  # B + 1 probes the amount bound
        try:
            s = withdraw(s, w, h)
        except ValidationError:
            continue
        log.append((h, w))
    assert all(w <= B for _, w in log)
    assert oracle_max_window(log, D) <= B


@settings(max_examples=150, deadline=None)
@given(seed=st.integers(0, 2**32 - 1), D=st.integers(1, 8))
def test_t8_prime_split_merge_interleavings(seed: int, D: int) -> None:
    """Escrowed spacing: arbitrary splits, merges, same-block chains and idles."""
    rng = random.Random(seed)
    total = rng.randint(1, 20)
    live = [Escrow(total, 0)]
    h, log = 0, []
    for _ in range(40):
        h += rng.choice(GAPS)
        k = rng.randint(1, min(3, len(live)))
        idx = sorted(rng.sample(range(len(live)), k), reverse=True)
        ins = tuple(live[i] for i in idx)
        b_in = sum(i.b for i in ins)
        w = rng.randint(0, b_in + 2) if rng.random() < 0.6 else 0
        n_out = rng.randint(1, 3)
        target = b_in + rng.choice([0, 0, 0, 1])  # sometimes try to amplify authority
        outs = tuple(Escrow(x, h) for x in _part(rng, target, n_out))
        try:
            validate_escrow(ins, outs, w, h, D)
        except ValidationError:
            continue
        for i in idx:
            live.pop(i)
        live.extend(outs)
        if w:
            log.append((h, w))
    assert oracle_max_window(log, D) <= total


@settings(max_examples=100, deadline=None)
@given(seed=st.integers(0, 2**32 - 1))
def test_t7_exact_buckets_never_exceed_arrival_curve(seed: int) -> None:
    rng = random.Random(seed)
    den, R, C = rng.randint(1, 6), rng.randint(0, 5), rng.randint(0, 30)
    live = [Bucket(10**6, C, R, C, 0)]
    h, log = 0, []
    for _ in range(25):
        h += rng.choice(GAPS)
        ins = [live.pop(rng.randrange(len(live)))]
        if live and rng.random() < 0.4:
            ins.append(live.pop(rng.randrange(len(live))))
        avail = sum(refill(b, h - b.created, den) for b in ins)
        w = avail // den if rng.random() < 0.8 else rng.randint(0, avail // den + 1)
        n = rng.randint(1, 3)
        rates = _part(rng, sum(b.rate for b in ins), n)
        caps = _part(rng, sum(b.cap for b in ins), n)
        toks = [
            min(c, t) for c, t in zip(caps, _part(rng, max(0, avail - w * den), n), strict=True)
        ]
        vals = _part(rng, max(0, sum(b.value for b in ins) - w), n)
        outs = [Bucket(v, t, r, c, h) for v, t, r, c in zip(vals, toks, rates, caps, strict=True)]
        try:
            validate_renewal(ins, outs, w, h, den)
        except ValidationError:
            live.extend(ins)
            continue
        live.extend(outs)
        if w:
            log.append((h, w))
    assert oracle_bucket_excess(log, C, R, den) <= 0
    assert bucket_excess_linear(log, C, R, den) == oracle_bucket_excess(log, C, R, den)


def _part(rng: random.Random, total: int, k: int) -> list[int]:
    cuts = sorted(rng.randint(0, total) for _ in range(k - 1))
    return [b - a for a, b in zip([0, *cuts], [*cuts, total], strict=True)]


@settings(max_examples=200, deadline=None)
@given(seed=st.integers(0, 2**32 - 1))
def test_lemma_s1_subtree_delay_preserves_admissibility(seed: int) -> None:
    rng = random.Random(seed)
    nodes: list[Node] = []
    for i in range(rng.randint(1, 8)):
        ps = tuple(sorted(rng.sample(range(i), rng.randint(0, min(2, i))))) if i else ()
        nodes.append(Node(ps, tuple(rng.randint(0, 5) for _ in ps), rng.randint(0, 10)))
    hs = [h + rng.randint(0, 3) for h in earliest(nodes)]
    hs = earliest(nodes) if not admissible(nodes, hs) else hs
    assert admissible(nodes, hs)
    root = rng.randrange(len(nodes))
    assert admissible(nodes, delay_subtree(nodes, hs, root, rng.randint(0, 50)))
