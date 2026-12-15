"""Cycle-3 expressibility engine: semantics, completeness of the decision procedure on a tiny
universe (brute force over all small leaves), CEGIS agreement, oracle agreement."""

from __future__ import annotations

import itertools

import pytest

from bitcoin_invariant.expressibility.model import Ctx, Out, UniverseConfig, universe
from bitcoin_invariant.expressibility.policies import catalog
from bitcoin_invariant.expressibility.primitives import ccv_eval, vocabulary
from bitcoin_invariant.expressibility.realize import Engine, Space, cegis
from bitcoin_invariant.oracle.policy_oracle import oracle_policy

TINY = UniverseConfig(
    in_amt=2,
    max_outs=2,
    datas=(0, 1),
    ages=(0, 2),
    heights=(0, 2),
    signer_sets=(frozenset(), frozenset({"hot"})),
    extras=(0, 1),
    progs=("SELF", "COLD", "ANY"),
)
FAMS = ("SIG", "CLTV", "CSV", "CTV", "TXHASH", "CCV", "INTRO64", "EXPIRY")


def ctx(outs: tuple[Out, ...], amt: int = 3, extra: int = 0) -> Ctx:
    return Ctx(amt, 0, 0, 0, frozenset(), extra, outs)


def test_ccv_default_and_deduct() -> None:
    c = ctx((Out(1, "ANY"), Out(2, "SELF")))
    assert ccv_eval(c, ((1, "SELF", 0, 0),)) is False  # 2 < residual 3
    assert ccv_eval(c, ((0, "*", 0, 2), (1, "SELF", 0, 0))) is True  # deduct 1 then default
    assert ccv_eval(ctx((Out(4, "ANY"), Out(0, "SELF"))), ((0, "*", 0, 2),)) is False


@pytest.fixture(scope="module")
def space() -> Space:
    return Space(TINY, vocabulary(FAMS, TINY))


def _brute(space: Space, eng: Engine, size: int) -> set[tuple[int, int]]:
    """Union of all safe leaves with <= size atoms (<= 1 exclusive): ground truth."""
    acc: set[tuple[int, int]] = set()
    ids = range(len(space.atoms))
    for k in range(size + 1):
        for leaf in itertools.combinations(ids, k):
            if sum(space.atoms[i].exclusive for i in leaf) > 1 or not eng.safe(leaf):
                continue
            co, cm = space.cones(leaf)
            acc |= {
                (o, m) for o in range(space.O) if co >> o & 1 for m in range(space.M) if cm >> m & 1
            }
    return acc


@pytest.mark.parametrize("pol", ["auth_after", "expiry", "conserve", "sweep_cold"])
@pytest.mark.parametrize("fams", [("SIG", "CSV", "CLTV"), ("SIG", "CCV"), ("SIG", "CTV")])
def test_decision_matches_brute_force(space: Space, pol: str, fams: tuple[str, ...]) -> None:
    sub = space.restrict(fams)
    eng = Engine(sub, catalog(in_amt=2)[pol])
    truth = _brute(sub, eng, 2)
    for o in range(sub.O):
        for m in range(sub.M):
            # Lemma R1 (completeness direction): if some safe leaf (here: any of <= 2 atoms)
            # accepts (o, m), the maximal leaf for (o, m) is safe.
            if eng.P[o] >> m & 1 and (o, m) in truth:
                assert eng.max_leaf(o, m) is not None


@pytest.mark.parametrize("pol", ["auth", "single_input", "conserve", "spend_limit", "state_step"])
@pytest.mark.parametrize("fams", [("SIG", "CLTV", "CSV"), ("SIG", "CCV"), ("SIG", "INTRO64")])
@pytest.mark.parametrize("mode", ["exact", "safe_live"])
def test_cegis_agrees_and_programs_recheck(
    space: Space, pol: str, fams: tuple[str, ...], mode: str
) -> None:
    p = catalog(in_amt=2)[pol]
    if mode == "safe_live" and not all(
        h.outs and all(o.prog in TINY.progs for o in h.outs) for h in p.honest
    ):
        pytest.skip("honest witness outside tiny universe")
    eng = Engine(space.restrict(fams), p)
    r = eng.solve(mode)
    assert cegis(eng, mode)["outcome"] == r.outcome
    if r.outcome == "realized":
        assert eng.recheck(mode) == {"unsafe": 0, "missed": 0}
    else:
        assert r.certificate is not None


def test_policies_agree_with_oracle() -> None:
    for c in universe(TINY):
        for name, p in catalog(in_amt=2).items():
            assert p.pred(c) == oracle_policy(name, c), (name, c)


def test_known_separations(space: Space) -> None:
    pols = catalog(in_amt=2)

    def ok(fams: tuple[str, ...], pol: str) -> bool:
        return Engine(space.restrict(fams), pols[pol]).decide("exact")

    assert not ok(("SIG", "CLTV", "CSV"), "conserve")
    assert ok(("SIG", "CCV"), "conserve")
    assert not ok(("SIG", "CCV"), "spend_limit")
    assert ok(("SIG", "CCV", "TXHASH"), "spend_limit")
    assert not ok(("SIG", "CLTV", "CSV", "CTV", "CCV", "INTRO64"), "expiry")
    assert ok(("SIG", "EXPIRY"), "expiry")


def test_review_regressions(space: Space) -> None:
    """Findings of research/reviews/expressibility-review.md stay fixed."""
    # L4 needs B >= 1: with B = 0 a single CCV default check realizes the cap.
    p0 = catalog(in_amt=2, B=0)["spend_limit"]
    assert Engine(space.restrict(("SIG", "CCV")), p0).decide("exact")
    # TXHASH can read the covenant input's prevout value (BIP 346 TXFS_INPUTS_PREV_VALUES).
    names = {a.name for a in vocabulary(("TXHASH",), TINY)}
    assert "TXHASH.in_value=2" in names and "TXHASH.in1_value=1" in names
    # the policy-table cache must distinguish B
    assert catalog(B=1)["rate_limit"].description != catalog(B=2)["rate_limit"].description
