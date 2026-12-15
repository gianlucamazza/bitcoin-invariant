"""Cycle-4 trace model, synthesis and lowering (research/expressibility/protocol-synthesis.md)."""

from __future__ import annotations

import math

import pytest

from bitcoin_invariant.expressibility.primitives import vocabulary
from bitcoin_invariant.lowering.secp import sign, verify, xonly
from bitcoin_invariant.lowering.tapscript import Leaf, push_num
from bitcoin_invariant.oracle.trace_oracle import _outputs, oracle_violation
from bitcoin_invariant.protocol.lift import t8_schema
from bitcoin_invariant.protocol.synth import config_for, decide, honest_window
from bitcoin_invariant.protocol.trace import (
    Calendar,
    Checker,
    TraceModel,
    Window,
    accepted,
    out_options,
)

SMALL = TraceModel(A0=2, H=6, k=3)


def _voc(m: TraceModel) -> dict[str, object]:
    return {a.name: a for a in vocabulary(("SIG", "CLTV", "CSV", "INTRO64"), config_for(m))}


@pytest.mark.parametrize("split", [False, True])
def test_move_enumeration_matches_oracle(split: bool) -> None:
    m = TraceModel(A0=3, split=split)
    for amt in range(4):
        mine = set(out_options(amt, m))
        other = set(_outputs(amt, m.progs, m.max_outs, split))
        assert mine == other


def test_worst_window_matches_t8_formula() -> None:
    v = _voc(SMALL)
    prog = ((v["older(2)"], v["INTRO64.outflow<=1"]),)
    for w in range(1, 5):
        got, _ = Checker(prog, SMALL, Window(w, 1)).worst()  # type: ignore[arg-type]
        assert got == min(SMALL.A0, math.ceil(min(w, SMALL.H - 2) / 2))


@pytest.mark.parametrize("spec", [Window(2, 1), Calendar(2, 1)])
def test_checker_agrees_with_oracle(spec: Window | Calendar) -> None:
    v = _voc(SMALL)
    for prog in (((v["older(2)"], v["INTRO64.outflow<=1"]),), ((v["INTRO64.outflow<=1"],),)):
        mine = Checker(prog, SMALL, spec).violation() is not None  # type: ignore[arg-type]
        kind, size = ("window", spec.W) if isinstance(spec, Window) else ("calendar", spec.P)
        assert mine == oracle_violation(
            accepted(prog), SMALL.A0, SMALL.H, SMALL.k, False, kind, size, spec.L
        )  # type: ignore[arg-type]


def test_decide_csv_needed() -> None:
    hon = honest_window(SMALL, 2, 1)
    assert decide(("CSV", "INTRO64"), Window(2, 1), hon, SMALL).outcome == "found"
    assert decide(("CLTV", "INTRO64"), Window(2, 1), hon, SMALL).outcome == "none_within_bounds"


def test_t8_schema() -> None:
    v = _voc(SMALL)
    assert t8_schema(((v["older(2)"], v["INTRO64.outflow<=1"]),), 2, 1)["schema_ok"]  # type: ignore[arg-type]
    assert not t8_schema(((v["INTRO64.outflow<=1"],),), 2, 1)["schema_ok"]  # type: ignore[arg-type]


def test_bip340_vector_0() -> None:
    # BIP 340 test vector 0 (secret key 3, zero message and aux)
    assert (
        xonly(3).hex().upper() == "F9308A019258C31049344F85F89D5229B531C845836F99B08601F113BCE036F9"
    )
    sig = sign(3, bytes(32))
    assert sig.hex().upper() == (
        "E907831F80848D1069A5371B402410364BDF1C5F8307B0084C55F1CE2DCA8215"
        "25F66A4A85EA8B71E482A74F382D2CE5EBEEE8FDB2172F477DF4900D310536C0"
    )
    assert verify(xonly(3), bytes(32), sig)


def test_lowering_encoding() -> None:
    assert push_num(0) == b"\x00" and push_num(16) == b"\x60"
    assert push_num(17) == b"\x01\x11" and push_num(128) == b"\x02\x80\x00"
    key = bytes(32)
    leaf = Leaf(key, after=5, older=3)
    assert leaf.script() == b"\x20" + key + bytes([0xAD]) + b"\x54\xb1\x69" + b"\x53\xb2"
    assert leaf.miniscript("k") == "and_v(v:pk(k),and_v(v:after(4),older(3)))"
