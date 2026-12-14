"""Independent validation oracle for differential testing.

Deliberately naive and written separately from ``validation/``: it must not import from
``validation``, ``resources`` or ``simulation`` (AGENTS.md). Instead of checking a per-tx
balance, it recomputes *global* totals of the whole UTXO set before and after the
transaction, recomputes domain ids with its own hashing, and tracks issuance authority by
scanning the spent outputs for baton units it derives itself.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Mapping

from ..model.ids import Outpoint
from ..model.tx import Transaction, Utxo

_MAX_AMOUNT = 2**63 - 1
_MAX_MONEY = 21_000_000 * 100_000_000


def _th(tag: str, data: bytes) -> bytes:
    h = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(h + h + data).digest()


def _dom(op: Outpoint, tag: bytes) -> bytes:
    return _th(
        "BitcoinInvariant/domain",
        op.txid + op.vout.to_bytes(4, "little") + bytes([len(tag)]) + tag,
    )


def _mint(d: bytes) -> bytes:
    return _th("BitcoinInvariant/mint", d)


def _global(utxos: Iterable[Utxo]) -> dict[bytes, int]:
    tot: dict[bytes, int] = {}
    for u in utxos:
        for rid, amt in u.resources.entries:
            tot[rid.digest] = tot.get(rid.digest, 0) + amt
    return tot


def oracle_accepts(utxos: Mapping[Outpoint, Utxo], tx: Transaction) -> bool:
    if not tx.inputs or len(tx.inputs) > 256 or len(tx.outputs) > 256:
        return False
    seen: list[Outpoint] = []
    for op in tx.inputs:
        if op in seen or op not in utxos:
            return False
        seen.append(op)
    spent = [utxos[op] for op in tx.inputs]
    if any(u.owner not in tx.signers for u in spent):
        return False
    if sum(o.value for o in tx.outputs) > sum(u.value for u in spent):
        return False
    if sum(u.value for u in spent) > _MAX_MONEY:
        return False
    for g in tx.genesis:
        if not 0 <= g.input_index < len(tx.inputs):
            return False

    # global accounting: after - before == issuance - burn, per domain
    before = _global(utxos.values())
    remaining = [u for op, u in utxos.items() if op not in tx.inputs]
    after = _global([*remaining, *tx.outputs])
    iss = {r.digest: a for r, a in tx.issuance.entries}
    burn = {r.digest: a for r, a in tx.burn.entries}
    for d in set(before) | set(after) | set(iss) | set(burn):
        if after.get(d, 0) - before.get(d, 0) != iss.get(d, 0) - burn.get(d, 0):
            return False
    # partial-sum bound: any per-domain total of this tx's sides must fit in MAX_AMOUNT
    sides = [_global(spent), _global(tx.outputs)]
    for side in sides:
        if any(v > _MAX_AMOUNT for v in side.values()):
            return False
    for d in set(iss):
        if sides[0].get(d, 0) + iss[d] > _MAX_AMOUNT:
            return False
    for d in set(burn):
        if sides[1].get(d, 0) + burn[d] > _MAX_AMOUNT:
            return False

    # issuance authority
    created = {_dom(tx.inputs[g.input_index], g.tag) for g in tx.genesis}
    batons_created = {_mint(d) for d in created}
    held = _global(spent)
    for d in iss:
        if d in created or d in batons_created:
            continue
        if held.get(_mint(d), 0) >= 1:
            continue
        return False
    return True


def upsets(elements: tuple[object, ...], leq: object) -> list[frozenset[object]]:
    """All up-sets of a finite poset by brute force (2^n subsets; small posets only)."""
    from itertools import combinations

    le = leq  # Callable[[q, p], bool]
    out: list[frozenset[object]] = []
    n = len(elements)
    for k in range(n + 1):
        for combo in combinations(elements, k):
            s = frozenset(combo)
            if all(p in s for q in s for p in elements if le(q, p)):  # type: ignore[operator]
                out.append(s)
    return out


def oracle_attenuation_ok(
    elements: tuple[object, ...],
    leq: object,
    inputs: Iterable[Mapping[object, int]],
    outputs: Iterable[Mapping[object, int]],
) -> bool:
    """Brute-force up-set criterion of Theorem T2 (independent of the max-flow validator)."""
    a: dict[object, int] = {}
    b: dict[object, int] = {}
    for v in inputs:
        for q, n in v.items():
            a[q] = a.get(q, 0) + n
    for v in outputs:
        for q, n in v.items():
            b[q] = b.get(q, 0) + n
    if any(q not in elements for q in [*a, *b]):
        return False
    return all(
        sum(b.get(q, 0) for q in u) <= sum(a.get(q, 0) for q in u) for u in upsets(elements, leq)
    )


def oracle_max_window(log: Iterable[tuple[int, int]], width: int) -> int:
    """Naive: slide a window over *every* height from the first event to the last."""
    ev = list(log)
    if not ev:
        return 0
    lo, hi = min(h for h, _ in ev), max(h for h, _ in ev)
    best = 0
    for start in range(lo - width + 1, hi + 1):
        best = max(best, sum(a for h, a in ev if start <= h <= start + width - 1))
    return best


def oracle_bucket_excess(
    log: Iterable[tuple[int, int]], cap_scaled: int, rate_scaled: int, den: int
) -> int:
    """max over height intervals [x, y] of den*sum(w) - (cap + rate*(y - x)); <= 0 is safe."""
    ev = sorted(log)
    best = -(10**30)
    heights = sorted({h for h, _ in ev})
    for i, x in enumerate(heights):
        for y in heights[i:]:
            tot = sum(a for h, a in ev if x <= h <= y)
            best = max(best, den * tot - (cap_scaled + rate_scaled * (y - x)))
    return best if ev else 0
