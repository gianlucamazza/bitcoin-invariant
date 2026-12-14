"""Bounded exhaustive verification of T8' (escrowed spacing). Not a proof."""

from __future__ import annotations

import itertools

import pytest

from bitcoin_invariant.errors import ValidationError
from bitcoin_invariant.oracle.oracle import oracle_max_window
from bitcoin_invariant.temporal.spacing import Escrow, validate_escrow

pytestmark = pytest.mark.exhaustive


def _compositions(total: int, parts: int) -> list[tuple[int, ...]]:
    return [c for c in itertools.product(range(total + 2), repeat=parts) if sum(c) <= total + 1]


@pytest.mark.parametrize(("total", "D", "horizon"), [(2, 2, 6), (3, 3, 7)])
def test_escrow_spacing_all_interleavings(total: int, D: int, horizon: int) -> None:
    """Every sequence of transactions (any input subset, outputs any composition incl.
    attempted amplification by +1, any withdrawal 0..b_in+1) at non-decreasing heights."""
    explored = 0
    worst = 0

    def dfs(live: tuple[Escrow, ...], h: int, log: tuple[tuple[int, int], ...], depth: int) -> None:
        nonlocal explored, worst
        explored += 1
        worst = max(worst, oracle_max_window(log, D))
        assert worst <= total, log
        if depth == 0:
            return
        for hh in range(h, horizon):
            for r in (1, 2):
                for idx in itertools.combinations(range(len(live)), r):
                    ins = tuple(live[i] for i in idx)
                    b_in = sum(i.b for i in ins)
                    for n_out in (1, 2):
                        for comp in _compositions(b_in, n_out):
                            outs = tuple(Escrow(x, hh) for x in comp)
                            for w in range(0, b_in + 2):
                                try:
                                    validate_escrow(ins, outs, w, hh, D)
                                except ValidationError:
                                    continue
                                rest = tuple(x for i, x in enumerate(live) if i not in idx)
                                new_log = (*log, (hh, w)) if w else log
                                dfs(rest + outs, hh, new_log, depth - 1)

    dfs((Escrow(total, 0),), 0, (), 3)
    assert explored > 1_000
