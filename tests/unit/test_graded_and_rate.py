from __future__ import annotations

import pytest

from bitcoin_invariant.errors import AttenuationViolation, NonMonotoneEpoch, RateOverdraw
from bitcoin_invariant.resources.graded import chain, product, validate_attenuation
from bitcoin_invariant.resources.rate import RateState, validate_naive, validate_rb

CAP = chain(["none", "mutable", "minting"])


def test_attenuation_down_ok_up_rejected() -> None:
    validate_attenuation(CAP, [{"minting": 1}], [{"mutable": 1}])
    with pytest.raises(AttenuationViolation):
        validate_attenuation(CAP, [{"mutable": 1}], [{"minting": 1}])


def test_split_cannot_amplify_upper_levels() -> None:
    with pytest.raises(AttenuationViolation):
        validate_attenuation(CAP, [{"mutable": 2}], [{"mutable": 1}, {"minting": 1}])


def test_product_poset_meet_on_merge() -> None:
    exp = chain([0, 1, 2])  # expiry heights
    wl = chain(["restricted", "any"])
    p = product(exp, wl)
    p.check_axioms()
    # merging (2,restricted) and (1,any) into 2 units: only the meet (1,restricted) is safe
    ins = [{(2, "restricted"): 1}, {(1, "any"): 1}]
    validate_attenuation(p, ins, [{(1, "restricted"): 2}])
    with pytest.raises(AttenuationViolation):
        validate_attenuation(p, ins, [{(2, "any"): 1}])
    with pytest.raises(AttenuationViolation):
        validate_attenuation(p, ins, [{(2, "restricted"): 2}])


def test_rb_partitions_allowance() -> None:
    parent = RateState(100, 100, 0)
    validate_rb([parent], [RateState(60, 60, 0), RateState(40, 40, 0)], 0, 0)
    with pytest.raises(RateOverdraw):
        validate_rb([parent], [RateState(100, 100, 0), RateState(100, 100, 0)], 0, 0)
    with pytest.raises(RateOverdraw):
        validate_rb([parent], [RateState(100, 0, 0)], 101, 0)


def test_rb_refresh_and_monotone_epoch() -> None:
    spent = RateState(100, 0, 3)
    validate_rb([spent], [RateState(100, 0, 4)], 100, 4)  # refresh in epoch 4
    with pytest.raises(RateOverdraw):
        validate_rb([spent], [RateState(100, 0, 3)], 1, 3)  # no refresh within epoch 3
    with pytest.raises(NonMonotoneEpoch):
        validate_rb([spent], [RateState(100, 0, 2)], 0, 2)


def test_naive_rule_allows_amplifying_split() -> None:
    parent = RateState(100, 100, 0)
    # the naive rule accepts a split where *both* children keep the full limit
    validate_naive([parent], [RateState(100, 100, 0), RateState(100, 100, 0)], 0, 0)
