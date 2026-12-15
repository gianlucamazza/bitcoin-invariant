"""Cycle-1 experiment campaign. Protocols: research/experiments/EXP-NNN.md."""

from __future__ import annotations

import itertools
import math
import random
from dataclasses import replace
from typing import Any

from ..errors import AttenuationViolation, RateOverdraw, ValidationError
from ..model.ids import Outpoint, ResourceId, domain_id
from ..model.tx import Transaction, Utxo
from ..model.vector import ResourceVector
from ..oracle.oracle import oracle_accepts, oracle_attenuation_ok
from ..resources.graded import Poset, chain, product, validate_attenuation
from ..resources.rate import (
    RateState,
    bucket_refill,
    refreshed,
    validate_naive,
    validate_rb,
)
from ..simulation.generator import genesis_ledger, mutate, partition, random_valid_tx
from ..simulation.ledger import Ledger
from ..validation.fungible import is_valid, validate_tx
from ..validation.meter import Meter
from .common import Experiment

MUTATIONS = (
    "inflate-output",
    "duplicate-input",
    "unauthorized-issuance",
    "drop-resources",
    "missing-input",
    "create-money",
    "missing-signature",
)


# --------------------------------------------------------------------------- EXP-001
def exp001() -> dict[str, Any]:
    """T1 on random histories + validator/oracle agreement (H4)."""
    n_hist, length = 10_000, 10
    t1_violations = disagreements = txs = mutants = mutants_rejected = 0
    for seed in range(n_hist):
        rng = random.Random(seed)
        ledger = genesis_ledger(rng, n_coins=4)
        issued: dict[ResourceId, int] = {}
        burned: dict[ResourceId, int] = {}
        for step in range(length):
            tx = random_valid_tx(rng, ledger, step)
            bad = mutate(rng, ledger, tx)
            v_bad = is_valid(ledger.utxos, bad)
            if v_bad != oracle_accepts(ledger.utxos, bad):
                disagreements += 1
            mutants += 1
            mutants_rejected += not v_bad
            if not oracle_accepts(ledger.utxos, tx):
                disagreements += 1
            ledger = ledger.apply(tx)
            txs += 1
            for r, a in tx.issuance.entries:
                issued[r] = issued.get(r, 0) + a
            for r, a in tx.burn.entries:
                burned[r] = burned.get(r, 0) + a
            tot = dict(ledger.total().entries)
            if any(
                tot.get(d, 0) + burned.get(d, 0) != issued.get(d, 0)
                for d in set(tot) | set(issued) | set(burned)
            ):
                t1_violations += 1
    return {
        "parameters": {"histories": n_hist, "length": length, "seeds": f"0..{n_hist - 1}"},
        "expected": {"t1_violations": 0, "disagreements": 0},
        "observed": {
            "transactions_applied": txs,
            "t1_violations": t1_violations,
            "mutants": mutants,
            "mutants_rejected": mutants_rejected,
            "validator_oracle_disagreements": disagreements,
        },
        "counterexamples": [],
        "verdict": "H4 supported (empirical)"
        if t1_violations == 0 and disagreements == 0
        else "H4 FALSIFIED",
    }


# --------------------------------------------------------------------------- EXP-002
def exp002() -> dict[str, Any]:
    """Arbitrary split/merge sequences: aggregate invariance (H6a, I12, I13)."""
    n_seq, length, supply = 2_000, 50, 1_000_000
    max_dev = 0
    max_utxos = 0
    for seed in range(n_seq):
        rng = random.Random(10_000 + seed)
        holders: list[int] = [supply]
        for _ in range(length):
            if len(holders) > 1 and rng.random() < 0.5:  # merge
                k = rng.randint(2, min(4, len(holders)))
                idx = sorted(rng.sample(range(len(holders)), k), reverse=True)
                merged = sum(holders.pop(i) for i in idx)
                holders.append(merged)
            else:  # split
                i = rng.randrange(len(holders))
                parts = [p for p in partition(rng, holders.pop(i), rng.randint(2, 4)) if p]
                holders.extend(parts)
            max_dev = max(max_dev, abs(sum(holders) - supply))
            max_utxos = max(max_utxos, len(holders))
    # one fully validated run through the ledger for end-to-end coverage
    rng = random.Random(1)
    ledger, d = _issued_ledger(rng, supply)
    for k in range(200):
        holders_ops = sorted(op for op, u in ledger.utxos.items() if u.resources[d])
        ins = tuple(rng.sample(holders_ops, rng.randint(1, min(3, len(holders_ops)))))
        amt = sum(ledger.utxos[i].resources[d] for i in ins)
        parts = [p for p in partition(rng, amt, rng.randint(1, 3)) if p] or [amt]
        tx = Transaction(
            ins,
            tuple(Utxo(0, "op", ResourceVector.of({d: p})) for p in parts),
            signers=frozenset({"op"}),
            nonce=k,
        )
        ledger = ledger.apply(tx)
        max_dev = max(max_dev, abs(ledger.total()[d] - supply))
    return {
        "parameters": {"sequences": n_seq, "length": length, "supply": supply},
        "expected": {"max_aggregate_deviation": 0},
        "observed": {"max_aggregate_deviation": max_dev, "max_live_utxos": max_utxos},
        "counterexamples": [],
        "verdict": "H6(a) supported (empirical; formal: Corollary C1)"
        if max_dev == 0
        else "H6(a) FALSIFIED",
    }


def _issued_ledger(rng: random.Random, supply: int) -> tuple[Ledger, ResourceId]:
    from ..model.tx import Genesis

    op0 = Outpoint(rng.randbytes(32), 0)
    ledger = Ledger.with_coins({op0: Utxo(0, "op")})
    d = domain_id(op0, b"budget")
    tx = Transaction(
        (op0,),
        (Utxo(0, "op", ResourceVector.of({d: supply})),),
        issuance=ResourceVector.of({d: supply}),
        genesis=(Genesis(0, b"budget"),),
        signers=frozenset({"op"}),
    )
    return ledger.apply(tx), d


# --------------------------------------------------------------------------- EXP-003
def _bool2() -> Poset:
    elems: tuple[frozenset[str], ...] = (
        frozenset(),
        frozenset({"x"}),
        frozenset({"y"}),
        frozenset({"x", "y"}),
    )
    return Poset(elems, lambda q, p: q <= p)  # type: ignore[operator]


def exp003() -> dict[str, Any]:
    """Attenuation: validator vs brute-force up-set criterion; random delegation (H7)."""
    posets: dict[str, tuple[Poset, int]] = {
        "chain3": (chain(["none", "mutable", "minting"]), 3),
        "bool2": (_bool2(), 3),
        "chain2xchain3": (product(chain([0, 1]), chain([0, 1, 2])), 2),
    }
    per_poset: dict[str, dict[str, int]] = {}
    total_dis = 0
    for name, (p, levels) in posets.items():
        els = p.elements
        vecs = [
            dict(zip(els, c, strict=True))
            for c in itertools.product(range(levels), repeat=len(els))
        ]
        n = acc = dis = 0
        for a in vecs:
            for b in vecs:
                try:
                    validate_attenuation(p, [a], [b])
                    ok = True
                except AttenuationViolation:
                    ok = False
                dis += ok != oracle_attenuation_ok(els, p.leq, [a], [b])
                n += 1
                acc += ok
        per_poset[name] = {"pairs": n, "accepted": acc, "disagreements": dis}
        total_dis += dis
    # random delegation trees on chain of 4 qualifiers; adversary proposes random moves
    c4 = chain([0, 1, 2, 3])
    amplifications = proposals = accepted = 0
    for seed in range(2_000):
        rng = random.Random(20_000 + seed)
        holdings: list[dict[int, int]] = [{3: 100}]
        root_upsets = {k: 100 for k in range(4)}  # units at level >= k
        for _ in range(30):
            i = rng.randrange(len(holdings))
            src = holdings[i]
            total = sum(src.values())
            if total == 0:
                continue
            outs: list[dict[int, int]] = []
            for part in partition(rng, total, rng.randint(1, 3)):
                if part:
                    outs.append({rng.randint(0, 3): part})
            proposals += 1
            try:
                validate_attenuation(c4, [src], outs)
            except AttenuationViolation:
                continue
            accepted += 1
            holdings = holdings[:i] + holdings[i + 1 :] + outs
            for k in range(4):
                if sum(n for h in holdings for q, n in h.items() if q >= k) > root_upsets[k]:
                    amplifications += 1
    return {
        "parameters": {"posets": sorted(posets), "delegation_seeds": "20000..21999"},
        "expected": {"disagreements": 0, "amplifications": 0},
        "observed": {
            "exhaustive": per_poset,
            "delegation_proposals": proposals,
            "delegation_accepted": accepted,
            "amplifications": amplifications,
        },
        "counterexamples": [],
        "verdict": "H7 supported (bounded + empirical; formal: Theorem T2)"
        if total_dis == 0 and amplifications == 0
        else "H7 FALSIFIED",
    }


# --------------------------------------------------------------------------- EXP-004
def exp004() -> dict[str, Any]:
    """Domain separation: substituting units of one domain for another is always rejected."""
    attempts = rejected = 0
    for seed in range(3_000):
        rng = random.Random(30_000 + seed)
        ledger = genesis_ledger(rng, n_coins=4)
        for step in range(8):
            ledger = ledger.apply(random_valid_tx(rng, ledger, step))
        holders = [(op, u) for op, u in ledger.utxos.items() if len(u.resources) >= 1]
        domains = sorted({r for u in ledger.utxos.values() for r, _ in u.resources.entries})
        if not holders or len(domains) < 2:
            continue
        op, u = rng.choice(holders)
        rid, amt = rng.choice(u.resources.entries)
        other = rng.choice([d for d in domains if d != rid])
        swapped = ResourceVector.of(
            [(r, a) for r, a in u.resources.entries if r != rid] + [(other, amt)]
        )
        tx = Transaction((op,), (Utxo(0, u.owner, swapped),), signers=frozenset({u.owner}))
        attempts += 1
        rejected += not is_valid(ledger.utxos, tx)
    return {
        "parameters": {"seeds": "30000..32999", "warmup_txs": 8},
        "expected": {"substitutions_accepted": 0},
        "observed": {"substitution_attempts": attempts, "rejected": rejected},
        "counterexamples": [],
        "verdict": "I8 supported (empirical; formal: V2 is coordinate-wise)"
        if attempts == rejected
        else "I8 VIOLATED",
    }


# --------------------------------------------------------------------------- EXP-005
def exp005() -> dict[str, Any]:
    """Periodic renewal under fragmentation (H6b): naive vs RB vs delayed claims vs bucket."""
    L = 100
    # (a) naive per-UTXO limit: split into k children in epoch 0; each withdraws in epoch 1
    naive: dict[str, int] = {}
    for k in (1, 2, 4, 8, 16):
        root = RateState(L, L, 0)
        children = [RateState(L, L, 0)] * k
        validate_naive([root], children, 0, 0)  # accepted by the naive rule
        total = 0
        for c in children:
            avail = refreshed(c, 1)
            validate_naive([c], [RateState(L, 0, 1)], avail, 1)
            total += avail
        naive[str(k)] = total
    # (b) RB with a random adversary (honest timing: claimed epoch == real epoch)
    max_per_epoch = 0
    rb_attempts = rb_rejected = 0
    for seed in range(2_000):
        rng = random.Random(40_000 + seed)
        live = [RateState(L, L, 0)]
        per_epoch: dict[int, int] = {}
        epoch = 0
        for _ in range(40):
            if rng.random() < 0.2:
                epoch += 1
            k = rng.randint(1, len(live))
            idx = sorted(rng.sample(range(len(live)), k), reverse=True)
            ins = [live[i] for i in idx]
            avail = sum(refreshed(s, epoch) for s in ins)
            a_in = sum(s.allowance for s in ins)
            # adversary: withdraw a lot, and try to over-allocate outputs sometimes
            w = rng.randint(0, avail + (5 if rng.random() < 0.3 else 0))
            n_out = rng.randint(1, 4)
            greedy = rng.random() < 0.3
            a_parts = partition(rng, a_in + (rng.randint(1, 50) if greedy else 0), n_out)
            r_parts = partition(
                rng, max(0, avail - w) + (rng.randint(1, 50) if greedy else 0), n_out
            )
            outs = [RateState(a, r, epoch) for a, r in zip(a_parts, r_parts, strict=True)]
            rb_attempts += 1
            try:
                validate_rb(ins, outs, w, epoch)
            except (RateOverdraw, ValidationError):
                rb_rejected += 1
                continue
            for i in idx:
                live.pop(i)
            live.extend(outs)
            per_epoch[epoch] = per_epoch.get(epoch, 0) + w
        max_per_epoch = max(max_per_epoch, *per_epoch.values(), 0)
    # (c) delayed-claim attack on RB: idle n epochs, then one block stepping claimed epochs
    delay: dict[str, int] = {}
    for n in range(0, 11):
        s = RateState(L, L, 0)
        total = 0
        for e in range(0, n + 1):
            avail = refreshed(s, e)
            nxt = RateState(L, 0, e)
            validate_rb([s], [nxt], avail, e)
            total += avail
            s = nxt
        delay[str(n)] = total  # all mined at real epoch n, in one block
    # (d) token bucket rate 10/time-unit, capacity B; delayed dense claims over 100 units
    bucket: dict[str, int] = {}
    for cap in (10, 50, 1000):
        tokens, last, total = cap, 0, 0
        for t in range(1, 101):
            tokens = bucket_refill(tokens, last, t, 10, cap)
            total += tokens
            tokens, last = 0, t
        bucket[str(cap)] = total
    expected_delay = {str(n): L * (n + 1) for n in range(11)}
    return {
        "parameters": {"L": L, "rb_seeds": "40000..41999", "bucket_rate": 10, "horizon": 100},
        "pre_registered_expectation": "naive k*L; RB <= L per claimed epoch; delayed (n+1)*L",
        "observed": {
            "naive_aggregate_in_one_epoch_by_k": naive,
            "rb_max_withdrawal_per_claimed_epoch": max_per_epoch,
            "rb_attempts": rb_attempts,
            "rb_rejected": rb_rejected,
            "rb_delayed_claims_one_block_by_idle_epochs": delay,
            "bucket_one_block_total_by_capacity": bucket,
        },
        "counterexamples": [
            {"kind": "naive-fragmentation", "k": 16, "aggregate": naive["16"], "limit": L},
            {"kind": "rb-delayed-claims", "idle_epochs": 10, "one_block": delay["10"], "limit": L},
        ],
        "checks": {
            "naive_is_k_times_L": all(naive[str(k)] == k * L for k in (1, 2, 4, 8, 16)),
            "rb_per_claimed_epoch_bounded": max_per_epoch <= L,
            "delay_matches_C6a_bound": delay == expected_delay,
            # v2: the one-block burst equals B + r*(horizon-1) and exceeds the capacity B,
            # i.e. B does not bound the burst (C6b). v1 wrongly required equal totals across
            # capacities, ignoring the differing initial balances (see EXP-005.md).
            "bucket_burst_exceeds_capacity": all(bucket[str(c)] > c for c in (10, 50, 1000)),
            "bucket_burst_formula": all(
                bucket[str(c)] == c + 10 * (100 - 1) for c in (10, 50, 1000)
            ),
        },
        "verdict": _verdict005(naive, max_per_epoch, L, delay, expected_delay),
    }


def _verdict005(
    naive: dict[str, int],
    max_per_epoch: int,
    L: int,
    delay: dict[str, int],
    expected_delay: dict[str, int],
) -> str:
    if max_per_epoch > L:
        return "RB UNSOUND: per-claimed-epoch bound violated (T5 contradicted)"
    real_window_exceeded = any(v > L for v in naive.values()) or any(v > L for v in delay.values())
    if real_window_exceeded:
        return (
            "H6(b) FALSIFIED for real-time windows (naive fragmentation and delayed claims "
            "exceed L in one epoch/block); supported per claimed epoch under RB"
        )
    return "H6(b) supported"


# --------------------------------------------------------------------------- EXP-007
def exp007() -> dict[str, Any]:
    """Transaction-local vs global accounting, per adversarial mutation class (H4, L1)."""
    stats = {m: {"generated": 0, "local_rejects": 0, "global_rejects": 0} for m in MUTATIONS}
    disagreements = 0
    for seed in range(3_000):
        rng = random.Random(50_000 + seed)
        ledger = genesis_ledger(rng, n_coins=4)
        for step in range(6):
            tx = random_valid_tx(rng, ledger, step)
            for m_idx, m in enumerate(MUTATIONS):
                bad = _mutate_kind(rng, ledger, tx, m_idx)
                if bad is None:
                    continue
                loc = not is_valid(ledger.utxos, bad)
                glo = not oracle_accepts(ledger.utxos, bad)
                stats[m]["generated"] += 1
                stats[m]["local_rejects"] += loc
                stats[m]["global_rejects"] += glo
                disagreements += loc != glo
            ledger = ledger.apply(tx)
    return {
        "parameters": {"seeds": "50000..52999", "steps": 6},
        "expected": {"disagreements": 0},
        "observed": {"per_mutation": stats, "disagreements": disagreements},
        "counterexamples": [],
        "verdict": "H4 supported (empirical)" if disagreements == 0 else "H4 FALSIFIED",
    }


def _mutate_kind(
    rng: random.Random, ledger: Ledger, tx: Transaction, kind: int
) -> Transaction | None:
    for _ in range(50):  # draw until ``mutate`` picks the requested class
        state = rng.getstate()
        probe = random.Random()
        probe.setstate(state)
        if probe.randrange(7) == kind:
            return mutate(rng, ledger, tx)
        rng.random()
    return None


# --------------------------------------------------------------------------- EXP-010
def _slope(xs: list[int], ys: list[int]) -> float:
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    num = sum((a - mx) * (b - my) for a, b in zip(lx, ly, strict=True))
    den = sum((a - mx) ** 2 for a in lx)
    return round(num / den, 3)


def exp010() -> dict[str, Any]:
    """Validation cost scaling via deterministic operation counts (H5, T3)."""
    domains = [domain_id(Outpoint(bytes([i % 256]) * 32, i), b"d") for i in range(64)]

    def cost(n: int, s: int) -> int:
        utxos: dict[Outpoint, Utxo] = {}
        ins = []
        for i in range(n):
            op = Outpoint(i.to_bytes(32, "big"), 0)
            utxos[op] = Utxo(1, "x", ResourceVector.of({d: 1 for d in domains[:s]}))
            ins.append(op)
        outs = tuple(Utxo(1, "x", ResourceVector.of({d: 1 for d in domains[:s]})) for _ in range(n))
        tx = Transaction(tuple(ins), outs, signers=frozenset({"x"}))
        m = Meter()
        validate_tx(utxos, tx, m)
        return m.total()

    ns = [1, 2, 4, 8, 16, 32, 64, 128, 256]
    ss = [1, 2, 4, 8, 16, 32, 64]
    by_n = [cost(n, 4) for n in ns]
    by_s = [cost(8, s) for s in ss]

    # attenuation: chain fast path vs generic max-flow on the same chain
    ks = [2, 4, 8, 16, 32, 64]
    chain_ops: list[int] = []
    flow_ops: list[int] = []
    for k in ks:
        levels = list(range(k))
        c = chain(levels)
        generic = replace(c, is_chain=False)
        a = {q: 2 for q in levels}
        b = {q: 2 for q in levels}  # feasible identity transfer (worst case: full scan)
        for p, sink in ((c, chain_ops), (generic, flow_ops)):
            m = Meter()
            validate_attenuation(p, [a], [b], m)
            sink.append(m.total())
    s_n, s_s = _slope(ns, by_n), _slope(ss, by_s)
    verdict = (
        "H5 supported"
        if s_n <= 1.2 and s_s <= 1.2
        else ("H5 FALSIFIED" if s_n > 1.5 or s_s > 1.5 else "H5 inconclusive")
    )
    return {
        "parameters": {"n_values": ns, "s_values": ss, "fixed_s": 4, "fixed_n": 8},
        "observed": {
            "fungible_ops_by_n": dict(zip(map(str, ns), by_n, strict=True)),
            "fungible_ops_by_s": dict(zip(map(str, ss), by_s, strict=True)),
            "loglog_slope_n": s_n,
            "loglog_slope_s": s_s,
            "attenuation_chain_ops_by_k": dict(zip(map(str, ks), chain_ops, strict=True)),
            "attenuation_maxflow_ops_by_k": dict(zip(map(str, ks), flow_ops, strict=True)),
            "attenuation_chain_slope": _slope(ks, chain_ops),
            "attenuation_maxflow_slope": _slope(ks, flow_ops),
        },
        "notes": "Operation counts from validation.meter; slopes rounded to 3 decimals.",
        "verdict": verdict,
    }


EXPERIMENTS: dict[str, Experiment] = {
    e.id: e
    for e in (
        Experiment("EXP-001", 1, "Does per-tx balance imply global conservation?", ("H4",), exp001),
        Experiment("EXP-002", 1, "Are aggregates invariant under split/merge?", ("H6",), exp002),
        Experiment(
            "EXP-003", 1, "Is attenuation checked exactly; can delegation amplify?", ("H7",), exp003
        ),
        Experiment(
            "EXP-004", 1, "Can units of one domain substitute for another?", ("H4",), exp004
        ),
        Experiment(
            "EXP-005", 2, "Do periodic budgets survive fragmentation and delay?", ("H6",), exp005
        ),
        Experiment(
            "EXP-007", 1, "Do local checks catch every global violation class?", ("H4",), exp007
        ),
        Experiment("EXP-010", 1, "How does validation cost scale?", ("H5",), exp010),
    )
}


def _register_cycle2() -> None:
    from .campaign2 import exp015, exp016, exp017

    for e in (
        Experiment(
            "EXP-015",
            1,
            "Does serialized relative-timelock spacing prevent accumulation?",
            ("H11",),
            exp015,
        ),
        Experiment(
            "EXP-016", 1, "Is renewal capacity conserved under split/merge?", ("H12",), exp016
        ),
        Experiment(
            "EXP-017", 1, "Can P1, P2, P3 (and work conservation) hold together?", ("H13",), exp017
        ),
    ):
        EXPERIMENTS[e.id] = e


_register_cycle2()


def _register_cycle3() -> None:
    from . import campaign3 as c3

    for id_, q, h, fn in (
        ("EXP-018", "Is the Lean development complete and axiom-clean?", "H14", c3.exp018),
        ("EXP-019", "Does the policy language agree with an independent oracle?", "H15", c3.exp019),
        ("EXP-020", "What does deployed tapscript (E0) realize?", "H16", c3.exp020),
        ("EXP-021", "Covenant capability matrix in the finite model", "H17", c3.exp021),
        ("EXP-022", "Inclusion-minimal primitive sets per policy", "H18", c3.exp022),
        ("EXP-023", "Does CEGIS agree with the complete decision procedure?", "H19", c3.exp023),
        ("EXP-024", "Separation witnesses between primitive classes", "H20", c3.exp024),
        ("EXP-025", "Do synthesized programs generalize to a larger universe?", "H21", c3.exp025),
        ("EXP-026", "Leaf count / witness cost vs withdrawal cap B", "H22", c3.exp026),
    ):
        # v2 for EXP-019..026: model revised after the independent expressibility review
        # (research/reviews/expressibility-review.md); v1 records in research/experiments/v1/.
        EXPERIMENTS[id_] = Experiment(id_, 1 if id_ == "EXP-018" else 2, q, (h,), fn)


_register_cycle3()


def _register_cycle4() -> None:
    from . import campaign4 as c4

    for id_, q, h, fn in (
        (
            "EXP-027",
            "Does the bounded trace checker agree with T8 and an independent oracle?",
            "H23",
            c4.exp027,
        ),
        (
            "EXP-028",
            "Which primitive sets realize a sliding-window limit over traces?",
            "H24",
            c4.exp028,
        ),
        ("EXP-029", "Is calendar-reset semantics realizable over traces?", "H26", c4.exp029),
        ("EXP-030", "Window limits under a fragmenting (split) adversary", "H25", c4.exp030),
        ("EXP-031", "Inclusion-minimal primitive sets for the window invariant", "H27", c4.exp031),
        (
            "EXP-032",
            "Do lowered deployed-opcode leaves behave as modelled on regtest?",
            "H28",
            c4.exp032,
        ),
        (
            "EXP-033",
            "Does an independent SMT encoding agree with the trace checker?",
            "H29",
            c4.exp033,
        ),
    ):
        EXPERIMENTS[id_] = Experiment(id_, 1, q, (h,), fn)


_register_cycle4()
