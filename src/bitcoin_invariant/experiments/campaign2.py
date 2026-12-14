"""Cycle-2 campaign: temporal conservation (EXP-015, EXP-016, EXP-017).

Protocols: research/experiments/EXP-015.md .. EXP-017.md. Pre-registered expectations are in
research/hypotheses/registry.md (H11-H13), committed before these experiments were run.
"""

from __future__ import annotations

import itertools
import random
from typing import Any

from ..errors import ValidationError
from ..oracle.oracle import oracle_bucket_excess, oracle_max_window
from ..resources.rate import RateState, refreshed, validate_rb
from ..temporal.renewal import Bucket, refill, validate_renewal
from ..temporal.schedule import Node, admissible, compress_to, delay_subtree, earliest
from ..temporal.spacing import SpacingState, withdraw
from ..temporal.windows import bucket_excess_linear, calendar_max, max_window_sum

# =========================================================================== EXP-015


def _greedy_spacing(
    B: int, D: int, idle: int, n: int, variant: str, amounts: list[int] | None = None
) -> list[tuple[int, int]]:
    """Root created at 0, idle for ``idle`` blocks, then withdraw as early as allowed."""
    s = SpacingState.root(10**12, B, D, 0)
    h = max(idle, s.required_age)
    log = []
    for k in range(n):
        w = amounts[k % len(amounts)] if amounts else B
        while True:
            try:
                s2 = withdraw(s, w, h, variant)
                break
            except ValidationError:
                h += 1
        log.append((h, w))
        s = s2
    return log


def _exhaustive_spacing(B: int, D: int, horizon: int, variant: str) -> dict[str, Any]:
    """All schedules (heights, amounts) of a single lineage up to ``horizon`` (DFS)."""
    worst = 0
    worst_log: list[tuple[int, int]] = []
    count = 0

    def dfs(s: SpacingState, h0: int, log: list[tuple[int, int]]) -> None:
        nonlocal worst, worst_log, count
        count += 1
        m, _ = max_window_sum(log, D) if log else (0, 0)
        if m > worst:
            worst, worst_log = m, list(log)
        for h in range(h0, horizon):
            for w in range(1, B + 1):
                try:
                    s2 = withdraw(s, w, h, variant)
                except ValidationError:
                    continue
                dfs(s2, h, [*log, (h, w)])

    dfs(SpacingState.root(10**6, B, D, 0, mature_root=False), 0, [])
    return {"schedules": count, "max_window": worst, "witness": worst_log}


def _rb_absolute(B: int, idle_epochs: int) -> int:
    """Cycle-1 rule RB (declared absolute epochs): one-block total after idling."""
    s, total = RateState(B, B, 0), 0
    for e in range(idle_epochs + 1):
        avail = refreshed(s, e)
        nxt = RateState(B, 0, e)
        validate_rb([s], [nxt], avail, e)
        total, s = total + avail, nxt
    return total


def exp015() -> dict[str, Any]:
    B, D = 100, 144
    idles = [0, 1, 143, 144, 145, 1_000, 10_000, 100_000]
    fixed: dict[str, dict[str, int]] = {}
    for idle in idles:
        log = _greedy_spacing(B, D, idle, 30, "fixed")
        mw, _ = max_window_sum(log, D)
        fixed[str(idle)] = {
            "max_D_window": mw,
            "oracle_max_D_window": oracle_max_window(log, D),
            "max_one_block": max_window_sum(log, 1)[0],
            "max_calendar_period": calendar_max(log, D)[0],
            "first_withdrawal_height": log[0][0],
        }
    # randomized adversary: random gaps >= required, random amounts
    rand_max = 0
    for seed in range(2_000):
        rng = random.Random(150_000 + seed)
        s = SpacingState.root(10**9, B, D, 0, mature_root=rng.random() < 0.5)
        h, log = rng.choice([0, 5, 144, 10_000]), []
        for _ in range(25):
            h += rng.choice([0, 1, 2, 50, 143, 144, 145, 1_000])
            w = rng.randint(1, B)
            try:
                s = withdraw(s, w, h, "fixed")
                log.append((h, w))
            except ValidationError:
                continue
        if log:
            rand_max = max(rand_max, oracle_max_window(log, D))
    # same-block chain attempt: second withdrawal in the same block must fail
    s1 = withdraw(SpacingState.root(1_000, B, D, 0), B, 1_000)
    try:
        withdraw(s1, B, 1_000)
        same_block_rejected = False
    except ValidationError:
        same_block_rejected = True
    # proportional delay (MCCV-style): counterexample to the per-D-window bound
    prop_log = _greedy_spacing(B, D, 0, 6, "proportional", amounts=[50, 100])
    prop_max, prop_at = max_window_sum(prop_log, D)
    # bounded exhaustive verification (small parameters)
    ex_fixed = _exhaustive_spacing(2, 3, 10, "fixed")
    ex_prop = _exhaustive_spacing(2, 3, 10, "proportional")
    # schedule semantics: the T6 'same block' compression is not admissible under CSV
    chain = [Node()] + [Node(parents=(i,), rel=(D,)) for i in range(5)]
    hs = earliest(chain, 0)
    compressed = compress_to(chain, hs, hs[-1])
    delayed = delay_subtree(chain, hs, 2, 10_000)
    chain0 = [Node()] + [Node(parents=(i,), rel=(0,)) for i in range(5)]
    hs0 = earliest(chain0, 0)
    return {
        "parameters": {"B": B, "D": D, "idles": idles, "random_seeds": "150000..151999"},
        "pre_registered_expectation": "fixed spacing: every D-window <= B regardless of idle",
        "observed": {
            "fixed_spacing_by_idle": fixed,
            "random_adversary_max_D_window": rand_max,
            "same_block_second_withdrawal_rejected": same_block_rejected,
            "proportional_delay_log": prop_log,
            "proportional_delay_max_D_window": prop_max,
            "proportional_delay_window_start": prop_at,
            "exhaustive_fixed_B2_D3_h10": ex_fixed,
            "exhaustive_proportional_B2_D3_h10": ex_prop,
            "absolute_epoch_RB_one_block_after_idle_epochs": {
                str(n): _rb_absolute(B, n) for n in (0, 1, 10, 694)
            },
            "schedule_compression_admissible_with_CSV_D": admissible(chain, compressed),
            "schedule_subtree_delay_admissible_with_CSV_D": admissible(chain, delayed),
            "schedule_compression_admissible_with_rel_0": admissible(
                chain0, compress_to(chain0, hs0, 10)
            ),
        },
        "counterexamples": [
            {
                "kind": "proportional-delay exceeds B per D-window",
                "log": prop_log[:3],
                "window_total": prop_max,
                "limit": B,
            },
            {"kind": "exhaustive proportional (B=2,D=3)", "witness": ex_prop["witness"]},
        ],
        "checks": {
            "fixed_D_window_le_B_all_idles": all(v["max_D_window"] <= B for v in fixed.values()),
            "oracle_agrees": all(
                v["max_D_window"] == v["oracle_max_D_window"] for v in fixed.values()
            ),
            "random_adversary_le_B": rand_max <= B,
            "exhaustive_fixed_le_B": ex_fixed["max_window"] <= 2,
            "proportional_exceeds_B": prop_max > B,
            "T6_compression_blocked_by_CSV": not admissible(chain, compressed),
        },
        "verdict": _verdict015(fixed, rand_max, ex_fixed["max_window"], prop_max, B),
    }


def _verdict015(
    fixed: dict[str, dict[str, int]], rand_max: int, ex_max: int, prop_max: int, B: int
) -> str:
    ok = all(v["max_D_window"] <= B for v in fixed.values()) and rand_max <= B and ex_max <= 2
    if not ok:
        return "H11 FALSIFIED: a D-window exceeded B under fixed spacing"
    tail = "; proportional delay exceeds B" if prop_max > B else "; proportional delay within B"
    return "H11 supported: fixed spacing keeps every D-window <= B (T6 overstated)" + tail


# =========================================================================== EXP-016

DEN = 144  # 1 sat = 144 allowance units; rate 100 units/block = 100 sat per 144 blocks


def _run_renewal(
    seed: int, mode: str, merge: str, steps: int = 40
) -> tuple[list[tuple[int, int]], int]:
    rng = random.Random(seed)
    C, R = 100 * DEN, 100
    live = [Bucket(10**9, C, R, C, 0)]
    h, log = 0, []
    for _ in range(steps):
        h += rng.choice([0, 0, 1, 2, 7, 72, 143, 144, 1_000, 50_000])
        op = rng.random()
        k = rng.randint(1, min(3, len(live)))
        idx = sorted(rng.sample(range(len(live)), k), reverse=True)
        ins = [live[i] for i in idx]
        avail = sum(refill(b, h - b.created, DEN, mode) for b in ins)
        created = h if merge == "reset" else min(b.created for b in ins)
        n_out = 1 if op < 0.3 else rng.randint(1, 4)
        w = 0
        if op < 0.6:  # withdraw (possibly greedy)
            w = avail // DEN if rng.random() < 0.7 else rng.randint(0, avail // DEN + 1)
        carry = max(0, avail - w * DEN)
        rates = _part(rng, sum(b.rate for b in ins), n_out)
        caps = _part(rng, sum(b.cap for b in ins), n_out)
        toks = [min(c, t) for c, t in zip(caps, _part(rng, carry, n_out), strict=True)]
        vals = _part(rng, sum(b.value for b in ins) - w, n_out)
        outs = [
            Bucket(v, t, r, c, created) for v, t, r, c in zip(vals, toks, rates, caps, strict=True)
        ]
        try:
            validate_renewal(ins, outs, w, h, DEN, mode, merge)
        except ValidationError:
            continue
        for i in idx:
            live.pop(i)
        live.extend(outs)
        if w:
            log.append((h, w))
    return log, oracle_bucket_excess(log, C, R, DEN)


def _part(rng: random.Random, total: int, k: int) -> list[int]:
    if total <= 0:
        return [0] * k
    cuts = sorted(rng.randint(0, total) for _ in range(k - 1))
    return [b - a for a, b in zip([0, *cuts], [*cuts, total], strict=True)]


def _minimal_counterexample(mode: str, merge: str) -> dict[str, Any] | None:
    """Exhaustive search over tiny scenarios for a window-bound violation.

    Root: cap 1 sat, rate 1/den sat per block with den=2. Scenarios: one split into 1..2
    children at height 0 (rates/caps/tokens all partitions), then each child (or a merge of
    both) withdraws greedily at heights from a small grid.
    """
    den = 2
    C, R = 1 * den, 1
    root = Bucket(100, C, R, C, 0)
    grid = range(0, 4)
    best: dict[str, Any] | None = None
    for n_children in (1, 2):
        parts = list(itertools.product(range(R + 1), range(C + 1), range(C + 1)))
        for combo in itertools.product(parts, repeat=n_children):
            rates = [c[0] for c in combo]
            caps = [c[1] for c in combo]
            toks = [c[2] for c in combo]
            if sum(rates) > R or sum(caps) > C or sum(toks) > C:
                continue
            if any(t > c for t, c in zip(toks, caps, strict=True)):
                continue
            kids = [
                Bucket(50 // n_children, t, r, c, 0)
                for r, c, t in zip(rates, caps, toks, strict=True)
            ]
            try:
                validate_renewal([root], kids, 0, 0, den, mode, merge)
            except ValidationError:
                continue
            for hs in itertools.product(grid, repeat=n_children):
                log = []
                outs: list[Bucket] = []
                for kid, hh in zip(kids, hs, strict=True):
                    a = refill(kid, hh, den, mode)
                    w = a // den
                    nxt = Bucket(kid.value - w, a - w * den, kid.rate, kid.cap, hh)
                    try:
                        validate_renewal([kid], [nxt], w, hh, den, mode, "reset")
                    except ValidationError:
                        continue
                    if w:
                        log.append((hh, w))
                    outs.append(nxt)
                # optional merge of both successors and immediate greedy withdrawal
                if merge == "inherit-oldest" and len(outs) == 2:
                    hm = max(o.created for o in outs)
                    merged_created = min(o.created for o in outs)
                    pseudo = Bucket(
                        sum(o.value for o in outs),
                        sum(o.tokens for o in outs),
                        sum(o.rate for o in outs),
                        sum(o.cap for o in outs),
                        merged_created,
                    )
                    a = refill(pseudo, hm - merged_created, den, mode)
                    w = a // den
                    if w:
                        log.append((hm, w))
                ex = oracle_bucket_excess(log, C, R, den)
                if ex > 0:
                    cand = {
                        "children": [[r, c, t] for r, c, t in zip(rates, caps, toks, strict=True)],
                        "withdraw_heights": list(hs),
                        "log": log,
                        "excess_scaled": ex,
                        "den": den,
                        "root": {"cap_scaled": C, "rate_scaled": R},
                    }
                    if best is None or (len(log), sum(hs)) < (
                        len(best["log"]),
                        sum(best["withdraw_heights"]),
                    ):
                        best = cand
    return best


def _merge_age_counterexample() -> dict[str, Any]:
    """Direct witness: inherit-oldest lets an immature successor borrow an old age."""
    den, C, R = 144, 100 * 144, 100
    a = Bucket(1_000, C // 2, R // 2, C // 2, 0)
    b = Bucket(1_000, C // 2, R // 2, C // 2, 0)
    h = 10_000
    # A withdraws its full allowance at h; successor A' is created at h (reset rule)
    wa = refill(a, h, den) // den
    a2 = Bucket(1_000 - wa, 0, R // 2, C // 2, h)
    validate_renewal([a], [a2], wa, h, den)
    # merge A' and B in the same block, inheriting B's (oldest) creation height 0
    avail = refill(a2, 0, den) + refill(b, h, den)
    wb = avail // den
    merged = Bucket(a2.value + b.value - wb, 0, R, C, 0)
    validate_renewal([a2, b], [merged], wb, h, den, merge="inherit-oldest")
    # then the merged UTXO is spent at once, claiming the inherited age
    wm = refill(merged, h - 0, den) // den
    final = Bucket(merged.value - wm, 0, R, C, 0)
    validate_renewal([merged], [final], wm, h, den, merge="inherit-oldest")
    log = [(h, wa), (h, wb), (h, wm)]
    return {
        "log": log,
        "one_block_total": sum(w for _, w in log),
        "bound": C // den,
        "excess_scaled": oracle_bucket_excess(log, C, R, den),
    }


def _ceil_witness() -> dict[str, Any]:
    """Minimal ceil-rounding witness: one UTXO, rate 1/2 sat per block, two withdrawals."""
    den, C, R = 2, 2, 1
    b0 = Bucket(100, C, R, C, 0)
    w0 = refill(b0, 0, den, "ceil") // den
    b1 = Bucket(100 - w0, 0, R, C, 0)
    validate_renewal([b0], [b1], w0, 0, den, "ceil")
    w1 = refill(b1, 1, den, "ceil") // den  # ceil(1/2 sat) = 1 sat after one block
    b2 = Bucket(b1.value - w1, 0, R, C, 1)
    validate_renewal([b1], [b2], w1, 1, den, "ceil")
    log = [(0, w0), (1, w1)]
    return {
        "log": log,
        "bound_scaled_over_[0,1]": C + R * 1,
        "spent_scaled": den * (w0 + w1),
        "excess_scaled": oracle_bucket_excess(log, C, R, den),
    }


def exp016() -> dict[str, Any]:
    configs = [
        ("exact", "reset"),
        ("floor", "reset"),
        ("ceil", "reset"),
        ("exact", "inherit-oldest"),
    ]
    summary: dict[str, dict[str, int]] = {}
    for mode, merge in configs:
        worst, n_logs, n_events = -(10**30), 0, 0
        for seed in range(600):
            log, ex = _run_renewal(160_000 + seed, mode, merge)
            worst = max(worst, ex)
            n_logs += 1
            n_events += len(log)
        summary[f"{mode}/{merge}"] = {
            "runs": n_logs,
            "withdrawals": n_events,
            "max_excess_scaled": worst,
        }
    minimal = {f"{m}/{g}": _minimal_counterexample(m, g) for m, g in configs}
    return {
        "parameters": {
            "den": DEN,
            "root": "cap 100 sat, rate 100/144 sat per block",
            "seeds": "160000..160599 per configuration",
            "bound": "den*sum(w over [x,y]) <= cap + rate*(y-x)",
        },
        "pre_registered_expectation": (
            "exact/reset safe; ceil unsafe; inherit-oldest unsafe; floor: open question"
        ),
        "observed": {
            "random_adversary": summary,
            "minimal_counterexamples": minimal,
            "merge_age_witness": _merge_age_counterexample(),
            "ceil_witness": _ceil_witness(),
        },
        "checks": {
            "exact_reset_safe": summary["exact/reset"]["max_excess_scaled"] <= 0,
            "ceil_unsafe": summary["ceil/reset"]["max_excess_scaled"] > 0
            and _ceil_witness()["excess_scaled"] > 0,
            "inherit_oldest_unsafe": _merge_age_counterexample()["excess_scaled"] > 0,
            "floor_reset_safe_observed": summary["floor/reset"]["max_excess_scaled"] <= 0
            and minimal["floor/reset"] is None,
            "exact_reset_no_small_counterexample": minimal["exact/reset"] is None,
        },
        "verdict": _verdict_from(
            summary["exact/reset"]["max_excess_scaled"] <= 0 and minimal["exact/reset"] is None,
            "H12 supported for exact/reset (ceil and inherit-oldest unsafe; floor: no violation "
            "observed)",
            "H12 FALSIFIED: exact/reset exceeded the bound",
        ),
    }


def _verdict_from(ok: bool, yes: str, no: str) -> str:
    return yes if ok else no


# =========================================================================== EXP-017


def _demand(rng: random.Random, n: int, T: int) -> list[list[int]]:
    """Bursty per-block demand (sat) for n participants over T blocks."""
    out = []
    for _ in range(n):
        row, on = [], False
        for _ in range(T):
            if rng.random() < 0.02:
                on = not on
            row.append(rng.randint(0, 3) if on else 0)
        out.append(row)
    return out


def exp017() -> dict[str, Any]:
    n, T, rate, cap = 3, 3_000, 3, 30  # global: 3 sat/block, burst 30 sat (exact units)
    policies: dict[str, dict[str, Any]] = {}
    for policy in ("static", "pooled", "rebalance-144", "rebalance-1008", "unsafe-reference-read"):
        served_total = demand_total = joint_txs = conflicts = 0
        worst_excess = -(10**9)
        for seed in range(30):
            rng = random.Random(170_000 + seed)
            dem = _demand(rng, n, T)
            log: list[tuple[int, int]] = []
            if policy == "static" or policy.startswith("rebalance"):
                period = int(policy.split("-")[1]) if policy.startswith("rebalance") else 0
                rates = [rate // n] * n
                caps = [cap // n] * n
                toks = list(caps)
                recent = [0] * n
                for t in range(T):
                    if period and t and t % period == 0:
                        joint_txs += 1  # all holders co-sign one reallocation transaction
                        tot = sum(recent) or n
                        new_r = (
                            [rate * r // tot for r in recent] if sum(recent) else [rate // n] * n
                        )
                        new_r[0] += rate - sum(new_r)
                        new_c = [cap * r // tot for r in recent] if sum(recent) else [cap // n] * n
                        new_c[0] += cap - sum(new_c)
                        pool = sum(toks)
                        toks = [min(c, pool * c // cap) for c in new_c]
                        rates, caps, recent = new_r, new_c, [0] * n
                    for i in range(n):
                        toks[i] = min(caps[i], toks[i] + rates[i])
                        w = min(dem[i][t], toks[i])
                        toks[i] -= w
                        recent[i] += dem[i][t]
                        served_total += w
                        if w:
                            log.append((t, w))
                    demand_total += sum(dem[i][t] for i in range(n))
            elif policy == "pooled":
                tok = cap
                for t in range(T):
                    tok = min(cap, tok + rate)
                    wanting = [i for i in range(n) if dem[i][t]]
                    if len(wanting) > 1:
                        conflicts += len(wanting) - 1  # independent spends of one outpoint
                    for i in wanting[:1]:  # only one independent spend confirms
                        w = min(dem[i][t], tok)
                        tok -= w
                        served_total += w
                        if w:
                            log.append((t, w))
                    demand_total += sum(dem[i][t] for i in range(n))
            else:  # unsafe: each participant reads others' idle tokens without spending them
                toks = [cap // n] * n
                for t in range(T):
                    toks = [min(cap // n, x + rate // n) for x in toks]
                    snapshot = list(toks)
                    for i in range(n):
                        borrowable = sum(snapshot[j] for j in range(n) if j != i and not dem[j][t])
                        w = min(dem[i][t] * 3, toks[i] + borrowable)
                        toks[i] = max(0, toks[i] - w)
                        served_total += w
                        if w:
                            log.append((t, w))
                    # owners of 'borrowed' tokens still hold them: reference reads do not consume
                    demand_total += sum(dem[i][t] for i in range(n))
            worst_excess = max(worst_excess, bucket_excess_linear(log, cap, rate, 1))
        policies[policy] = {
            "served_fraction_permille": 1000 * served_total // max(1, demand_total),
            "joint_transactions": joint_txs,
            "conflicting_spends": conflicts,
            "max_global_excess": worst_excess,
        }
    return {
        "parameters": {
            "participants": n,
            "blocks": T,
            "global_rate": rate,
            "global_cap": cap,
            "seeds": "170000..170029",
        },
        "observed": policies,
        "checks": {
            "static_P1_holds": policies["static"]["max_global_excess"] <= 0,
            "static_needs_no_joint_tx": policies["static"]["joint_transactions"] == 0,
            "pooled_P1_holds": policies["pooled"]["max_global_excess"] <= 0,
            "pooled_has_conflicts": policies["pooled"]["conflicting_spends"] > 0,
            "rebalance_P1_holds": all(
                policies[p]["max_global_excess"] <= 0 for p in ("rebalance-144", "rebalance-1008")
            ),
            "reference_read_violates_P1": policies["unsafe-reference-read"]["max_global_excess"]
            > 0,
        },
        "verdict": _verdict_from(
            policies["static"]["max_global_excess"] <= 0
            and policies["static"]["joint_transactions"] == 0
            and policies["pooled"]["conflicting_spends"] > 0
            and policies["unsafe-reference-read"]["max_global_excess"] > 0,
            "H13 supported: P1+P2+P3 hold with static partition; sharing needed joint txs or "
            "conflicting spends; read-only borrowing broke P1",
            "H13 FALSIFIED or inconclusive: see checks",
        ),
        "limitations": "served_fraction depends on crude illustrative policies (the rebalancing "
        "heuristic underperforms static partition); it is not a measure of the best achievable "
        "utilization",
    }
