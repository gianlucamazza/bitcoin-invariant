# Formal model IV — temporal semantics of Bitcoin locks (cycle 2)

Status: written 2026-12-15 after the independent review of T6 (`research/reviews/`). Replaces the
time model of `scalar-model.md` §6 and `rate-limits.md` §1, which were too coarse; those texts are
kept unchanged as historical record (see the correction notice in `rate-limits.md`).

## 1. What consensus actually proves about time

Heights only (time-based locks: §6). For a transaction `x` included at height `h(x)`:

| Mechanism | Consensus condition | Kind of evidence |
|---|---|---|
| nLockTime / CLTV (BIP 65), height | `h(x) ≥ L` for a constant `L` in the transaction/script | **absolute lower bound** on inclusion height |
| nSequence / CSV (BIP 68/112), height | for each spent output `o` with lock `n`: `h(x) ≥ h(o) + n`, `h(o)` = confirmation height of `o` | **relative lower bound** on elapsed blocks since a *consensus-observed* event |
| Same-block chains | `h(x) ≥ h(parent)` (equality allowed, only when every relative lock on that edge is 0) | ordering |
| Coinbase maturity | spend of a coinbase output needs 100 confirmations | relative lower bound |
| Upper bounds on time | **none** (Nakamoto 2010: `OP_BLOCKNUMBER` rejected for reorg safety) | — |

BIP 68 (verbatim pseudocode, via the reviewer's reading): `nMinHeight = nCoinHeight + n − 1`, and the
spend is rejected if `nMinHeight ≥ block.nHeight`; i.e. valid iff `h(x) ≥ h(o) + n`.
For `n ≥ 1` a parent and a child spending it **cannot share a block**. Maximum `n` is 65535 blocks.

The cycle-1 model kept only the first row. Its error: it treated "relative-lock ages only grow" as
if ages were measured from a fixed point, but the reference point `h(o)` *moves* when `o`'s
creating transaction is delayed.

## 2. Schedules and their closure properties

A set of transactions forms a DAG; a **schedule** assigns heights; it is **admissible** iff all
conditions of §1 hold (`temporal/schedule.py::admissible`).

**Lemma S1 (subtree delay).** If `h` is admissible, then delaying any transaction *together with
all its descendants* by `Δ ≥ 0` yields an admissible schedule.
*Proof.* Absolute bounds get easier. An edge `o → x` with both ends delayed keeps its gap; an edge
with only the child delayed widens its gap; no edge has only the parent delayed, because all
descendants move. *Formal proof; Z3-checked for every DAG on ≤ 4 nodes (`formal/z3`).*

**Lemma S2 (uniform shift).** Special case: delaying every transaction by `Δ` preserves
admissibility. Hence the set of admissible withdrawal *patterns* is closed under time translation.

**Lemma S3 (compression, absolute-only).** If every relative lock in the DAG is `0`, then moving all
transactions to height `τ = max h` is admissible. *Proof:* absolute bounds hold at `τ`; equal
heights satisfy zero gaps. *Formal proof.*

**Lemma S4 (compression fails with relative locks).** If some edge carries `n ≥ 1`, no admissible
schedule places both endpoints at the same height. *Proof: immediate from §1.* EXP-015 checks this on
a 6-transaction chain with `n = 144`.

## 3. What each closure property implies for spending limits

Write `W(I)` for total withdrawals in a set of heights `I`.

**Theorem T6a (= original T6, correctly scoped).** *If a scheme's time conditions are absolute
lower bounds only (CLTV / declared epochs / stored absolute timestamps), then any withdrawal
sequence the scheme admits can be executed at a single height (that of its last
transaction) *logically*, i.e. ignoring block capacity.* By S3. **Cycle-3 refinement:** physically,
with at most `K` transactions per block, it fits in `⌈n/K⌉` consecutive blocks starting at that
height (Lean `T6a_packing`); "a single block" holds only when `n ≤ K` (`one_block_needs_capacity`).
Absolute locks here mean *earliest admissible height* (`nLockTime + 1` for height locks). Consequences unchanged: RB vests with unlimited carryover (C6a), and token
buckets that refill from **absolute** timestamps do not bound bursts (C6b).
*Status: formal proof.*

**Theorem T6b (translation invariance).** *For every scheme built from §1 primitives, the set of
admissible withdrawal patterns of a lineage is closed under uniform shifts and subtree delays
(S1, S2).* Therefore any guarantee a scheme can enforce for **all** admissible schedules must hold
for every shifted copy of every admissible pattern. *Formal proof.*

**Corollary C-cal (calendar alignment; requires `D ≥ 2`, `B ≥ 1`, `k ≥ 1`).** No scheme can simultaneously (i) guarantee
`W(period_k) ≤ B` for every calendar period `[kD, (k+1)D)` and (ii) admit, for every `k`, the pattern
"`B` in the last block of period `k`, `B` in the first block of period `k+1`". *Proof.* By (ii), `B` at
`(k+1)D − 1` followed by `B` at `(k+1)D` is admissible. By T6b, its shift by one block is
admissible, and it puts `2B` inside period `k+1`, contradicting (i). ∎ *Formal proof.*
So calendar-aligned "reset" semantics are not enforceable; the enforceable notion is a
**sliding-window (arrival-curve)** limit, which is shift-invariant by definition.
*Cycle 3:* mechanically verified as Lean `C_cal` (with `D ≥ 2`, `B ≥ 1`; without them it is false:
for `D = 1` every period is one block). For lock-only schemes a calendar-period bound implies the
same bound on every sliding window (Lean `calendar_implies_sliding`, contributed by the
independent review). Scope: C-cal and T6b assume validity depends only on locks; race-based
pseudo-deadlines (e.g. a counterparty's presigned CLTV sweep) are outside the model.

**Theorem T8 (sliding-window enforceability; spacing).** *A single serialized lineage in which
every withdrawal (i) spends the unique live state UTXO, (ii) withdraws `≤ B`, (iii) requires that
UTXO to have matured `D` blocks (CSV `D`), and (iv) creates exactly one successor with the same
policy, satisfies `W([x, x+D−1]) ≤ B` for every `x`, whatever the idle periods.*
*Proof.* Consecutive withdrawals `t_i < t_{i+1}` satisfy `t_{i+1} ≥ t_i + D` because the
successor created at `t_i` must mature `D` blocks. Two withdrawals in a window of `D` consecutive
heights would be `< D` apart. ∎ *Formal proof; Z3-checked for chains of 2..6 withdrawals; EXP-015.*

Corollaries: no accumulation (idle time grants nothing); calendar periods of length `D` also get
`≤ B` (each is a window); over any window of `W` blocks, `W(·) ≤ B·⌈W/D⌉` — the minimum-spacing
arrival curve `B·v_{D,0}` of network calculus (Le Boudec & Thiran, Prop. 1.2.1).

**Theorem T8′ (escrowed spacing across split lineages).** *If budget authority `b` is conserved
over splits and merges (`Σ b_children ≤ Σ b_parents`), every withdrawal `w ≤ Σ b_inputs` requires
each spent input to have matured `D` blocks, and outputs are new UTXOs (BIP 68 measures from their
confirmation), then for every `x`: `W([x, x+D−1]) ≤ b_root`.*
*Proof.* A withdrawal at `t ∈ [x, x+D−1]` spends inputs confirmed at `≤ t − D ≤ x − 1`, all live at
the end of height `x − 1` and each spent once. So total withdrawals in the window are bounded by
`Σ b` over UTXOs live at `x − 1`, which is `≤ b_root` by conservation. ∎ Non-withdrawing
transitions inside the window create immature UTXOs and only remove capacity from the live set.
*Formal proof.*

**Theorem T7 (relative-age token buckets; `renewal-capacity.md`).** Buckets refilled by relative
age, with conserved rate and capacity and exact arithmetic, satisfy
`W([x, y]) ≤ C + r·(y − x)` — the affine arrival curve `γ_{r,C}`.

**Proportional delay (MCCV-style).** If the successor's maturity is `⌈D·w/B⌉` after withdrawing
`w`, then every D-window gets `< 2B` but **not** `≤ B` (EXP-015 counterexample: 50 at `h`, 100 at
`h + 72`). If instead the delay must elapse *before* a withdrawal of size proportional to it and
is not tied to the last withdrawal, unspent delay accumulates like vesting (reviewer
counterexample).

## 4. Taxonomy requested by the charter

| Notion | Enforceable on Bitcoin with §1 primitives? | Mechanism / reason |
|---|---|---|
| Absolute transaction expiration | **No** (consensus has no upper bound) | Nakamoto 2010; see `prior-art/transaction-expiry.md` for proposals |
| Calendar-aligned limit with reset | **No** (C-cal) | needs an upper time bound |
| Calendar-aligned limit, conservative | Yes, via sliding window of length `D` (T8) | stricter than calendar semantics |
| Declared epochs (CLTV) | Yes, but only per *declared* epoch → cumulative carryover (T6a) | stale declarations |
| Relative spending delays | Yes (T8, T8′) | BIP 68/112 |
| Sliding-window limit | **Yes** (T8, T8′) | minimum spacing |
| Token bucket (relative age) | **Yes** (T7) | refill from `h − h(o)` |
| Token bucket (absolute timestamps) | Burst unbounded by capacity (C6b) | stale claims |
| Leaky bucket / GCRA | Yes, as spacing with burst tolerance (T7/T8 family) | network-calculus equivalences |
| Cumulative spending limit (vesting) | Yes, with absolute locks alone (C6a) | — |
| Renewable distributed authority | Yes with static partition (T7, T8′) | escrow |
| Non-accumulating authorization | **Yes** (T8) — contrary to the cycle-1 reading of T6 | relative locks |

All "Yes" entries additionally require a mechanism that forces the successor's script, state and
amount: a recursive covenant, or a finite presigned/deleted-key chain (`[SETUP]`), and — for any
amount bound — amount introspection, which no Bitcoin BIP currently provides
(`research/expressibility/ccv-comparison.md`).

## 5. Time-based relative locks (MTP)

With 512-second granularity relative locks, elapsed *median-time-past* replaces block counts. MTP
is non-decreasing but controlled by miner timestamps within consensus bounds; T8 then holds for MTP
intervals, and wall-clock periods only up to timestamp skew (honest-miner assumption `[ECON]`).
*Status (cycle 3):* the MTP-interval bound is mechanically verified (Lean `T8_mtp`, bound in MTP
units, no monotonicity of MTP assumed). The wall-clock statement is not formalized.
