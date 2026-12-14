from __future__ import annotations

import pytest

from bitcoin_invariant.errors import ValidationError
from bitcoin_invariant.temporal.renewal import Bucket, refill, validate_renewal
from bitcoin_invariant.temporal.schedule import Node, admissible, compress_to, earliest
from bitcoin_invariant.temporal.spacing import Escrow, SpacingState, validate_escrow, withdraw
from bitcoin_invariant.temporal.windows import calendar_max, max_window_sum


def test_bip68_same_block_only_with_zero_lock() -> None:
    chain = [Node(), Node(parents=(0,), rel=(1,))]
    assert not admissible(chain, [5, 5])
    assert admissible(chain, [5, 6])
    chain0 = [Node(), Node(parents=(0,), rel=(0,))]
    assert admissible(chain0, [5, 5])


def test_compression_is_t6_attack_only_without_relative_locks() -> None:
    chain = [Node()] + [Node(parents=(i,), rel=(3,)) for i in range(3)]
    hs = earliest(chain)
    assert hs == [0, 3, 6, 9]
    assert not admissible(chain, compress_to(chain, hs, 9))


def test_spacing_rejects_second_withdrawal_in_window() -> None:
    s = withdraw(SpacingState.root(1_000, 100, 144, 0), 100, 200)
    with pytest.raises(ValidationError):
        withdraw(s, 1, 343)
    withdraw(s, 100, 344)


def test_spacing_rejects_over_b() -> None:
    with pytest.raises(ValidationError):
        withdraw(SpacingState.root(1_000, 100, 144, 0), 101, 500)


def test_escrow_split_needs_maturity_before_withdrawal() -> None:
    root = Escrow(100, 0)
    kids = (Escrow(60, 10), Escrow(40, 10))
    validate_escrow((root,), kids, 0, 10, 144)  # split: allowed immediately
    with pytest.raises(ValidationError):
        validate_escrow((kids[0],), (Escrow(60, 20),), 60, 20, 144)
    validate_escrow((kids[0],), (Escrow(60, 154),), 60, 154, 144)


def test_relative_age_bucket_refill_and_cap() -> None:
    b = Bucket(1_000, 0, 100, 14_400, 0)
    assert refill(b, 10, 144) == 1_000
    assert refill(b, 10**6, 144) == 14_400
    with pytest.raises(ValidationError):  # cannot amplify rate on split
        validate_renewal(
            [b], [Bucket(500, 0, 60, 7_200, 5), Bucket(500, 0, 60, 7_200, 5)], 0, 5, 144
        )


def test_windows_helpers() -> None:
    log = [(0, 5), (3, 5), (10, 5)]
    assert max_window_sum(log, 4) == (10, 0)
    assert calendar_max(log, 4) == (10, 0)
