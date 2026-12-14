# Formal model III — rate budgets, fragmentation and renewal

Status: cycle 1. Theorems T4 and T5 have pen-and-paper proofs; T6 has a proof under the stated
time model; bounded checks in `formal/z3/` and EXP-005 are supporting evidence, not proofs.

This addresses charter §8.1 (conserved spending budgets) and §10.4 (fragmentation and renewal).

## 1. Setting

A treasury holds value; an operator may **withdraw** (move value out of the budget lineage) at most
`L` per period of length `T`. The **lineage** of a budget root `u_0` is the set of UTXOs that carry
budget state and descend from `u_0` through budget-carrying transactions.
`E(t) = ⌊t / T⌋` is the epoch of a claimed time `t`.

Two facts from the base model are used throughout:
- **Locality (I5, Proposition P1).** Transactions with disjoint inputs are validated
  independently; each sees only its own spent outputs.
- **Monotone time (`scalar-model.md` §6).** A transaction's claimed time `t` satisfies
  `t ≤ t_real` `[CONS]`, and any transaction valid at real time `s` remains valid at every
  `s' ≥ s` (locktimes stay satisfied; relative-lock ages only grow). Several dependent
  transactions may be mined in the same block.

## 2. Necessity: authority must be partitioned (fragmentation)

For a live budget UTXO `u`, let `cap(u)` be the maximum total that `u` and its descendants can
withdraw **using no other UTXO**, within one epoch.

**Theorem T4 (partition necessity).** *If a scheme guarantees that the lineage withdraws at most
`L` per epoch against every adversary, then for every reachable set `{u_1..u_k}` of live budget
UTXOs, `Σ_j cap(u_j) ≤ L`.*
*Status: formal proof.*

Proof. Let the adversary, in a single epoch, spend each `u_j` by its own standalone strategy
achieving `cap(u_j)`. The strategies touch pairwise disjoint UTXO sets (each uses only `u_j`'s
descendants), so by Proposition P1 every transaction stays valid when the others are also
mined. Total withdrawal is `Σ cap(u_j)`, which must be `≤ L`. ∎

**Corollary (naive renewal is unsafe).** A design in which each budget UTXO "may withdraw up to
`L` per epoch" and children inherit that rule has `cap(u_j) = L` (bounded by value held) for
every child; splitting into `k` children yields `k·L` per epoch. This is charter §10.4's
fragmentation failure, demonstrated concretely by EXP-005.

T4 is the UTXO instance of a known phenomenon: a numeric lower-bound invariant under concurrent
decrements cannot be maintained without coordination unless the remaining slack is
**partitioned** among replicas (escrow / demarcation / bounded counters; see
`research/prior-art/linear-logic.md`). The UTXO set plays the role of the replicas; a
*singleton* lineage (only one live budget UTXO at a time) is the coordination alternative.

## 3. Sufficiency: allowance as a conserved resource

**State.** Each budget UTXO carries `(A, ρ, e)`: allowance per epoch `A`, remaining allowance `ρ`
in epoch `e`.

**Rule RB (one transaction).** Let the claimed time be `t`, `E = E(t)`.
1. *Monotone epochs:* every budget input has `e_i ≤ E`.
2. *Lazy refresh:* `ρ'_i = A_i` if `e_i < E`, else `ρ_i`.
3. *Allowance conservation:* `Σ_out A_j ≤ Σ_in A_i`.
4. *Remaining conservation with withdrawal:* `w + Σ_out ρ_j ≤ Σ_in ρ'_i`, where `w` is the value
   leaving the lineage in this transaction.
5. Outputs are stamped `e_j = E`.
6. Value: `Σ_out V_j + w + fee ≤ Σ_in V_i` (ordinary money rule).

**Theorem T5 (per-claimed-epoch bound).** *For any valid history and any epoch `k`, the total
`w` over transactions with claimed epoch `k` that spend from the lineage of a root with
allowance `A_0` is at most `A_0`.*
*Status: formal proof.*

Proof. Fix `k`. Consider the quantity `Ψ_k = Σ_{live u} ψ_k(u)` where `ψ_k(u) = ρ_u` if
`e_u = k`, `A_u` if `e_u < k`, and `0` if `e_u > k`. Initially `Ψ_k ≤ A_0`. A transaction with
claimed epoch `E ≠ k`: if `E < k` its outputs have `e_j = E < k`, contributing `Σ A_j ≤ Σ A_i`,
while inputs (all `e_i ≤ E < k`) contributed `Σ A_i`; so `Ψ_k` does not increase. If `E > k`,
outputs contribute `0` and `Ψ_k` cannot increase. If `E = k`: inputs contributed exactly
`Σ ρ'_i` (refresh), outputs contribute `Σ ρ_j ≤ Σ ρ'_i − w`. So each claimed-epoch-`k`
transaction decreases `Ψ_k` by at least its `w`, and no transaction increases it. Since
`Ψ_k ≥ 0`, total `w` in claimed epoch `k` is `≤ A_0`. ∎

T4 and T5 together: **a per-epoch limit over a fragmentable budget is enforceable locally iff
per-epoch authority is itself a conserved, partitioned resource** (or the lineage is a
singleton). *Status: T4 + T5 formal; the "iff" is with respect to the capacity notion `cap`.*

## 4. The time obstacle: claimed epochs are not real epochs

T5 bounds withdrawals per **claimed** epoch. Because time is only ever proven as a lower bound,
an adversary can *delay* transactions and claim stale epochs.

**Theorem T6 (carryover is unavoidable under monotone time).** *Let a scheme have time-monotone
validity. For any lineage and any real time `τ`, if a sequence of transactions withdrawing a total
`W` is valid when each transaction is mined at its own claimed time, then the same sequence is valid
when all of them are mined in one block at real time `τ ≥` the largest claimed time. Hence the
largest withdrawal achievable inside a single block equals the largest cumulative entitlement the
scheme grants up to `τ`.*
*Status: formal proof under the time model of §1.*

Proof. Each transaction's validity conditions on time are lower bounds that remain satisfied at
`τ`; chained transactions may share a block. ∎

**Corollary C6a (RB is cumulative vesting).** Under RB, a lineage created in epoch `E_0` can
withdraw at most `A_0 · (E(τ) − E_0 + 1)` in total up to `τ` (potential argument: `Φ =
Σ_u [ρ_u + A_u·(E(τ) − e_u)]` decreases by at least `w` in every transaction with claimed epoch
`≤ E(τ)`, never increases, and starts at `ρ_0 + A_0·(E(τ)−E_0) ≤ A_0·(E(τ)−E_0+1)`; for an input
with `e_i < E` one uses `ρ_i + A_i(E(τ)−e_i) ≥ A_i + A_i(E(τ)−E) = ρ'_i + A_i(E(τ)−E)`), and T6 shows this
total can be withdrawn **within one block**: an operator idle for `n` epochs may withdraw `n·A`
at once by stepping claimed epochs `E_0, E_0+1, …`. *Status: formal proof (bound) + constructive
attack (tightness), reproduced in EXP-005.*

**Corollary C6b (token-bucket capacity does not bound bursts).** For a token bucket with rate
`r`, capacity `B ≥ r` and initial balance `b_0`, an adversary who claims every time unit
`t_0+1, …, τ` in sequence withdraws `b_0 + r·(τ − t_0)` in total, all within one block; the
capacity `B` bounds only each individual refill, not the burst. *Status: proof sketch;
EXP-005 v2 reproduces `B + r·(τ − t_0 − 1)` for `b_0 = B` with withdrawals starting at
`t_0+1`.* (Erratum 2026-12-14: the first wording, "`≈ r·(τ − t_0)` regardless of `B`", omitted
the initial balance; see `research/negative-results/EXP-005-v1.md`.)

Consequently, the charter's "0.1 BTC per period" **cannot** mean "at most 0.1 BTC in any real
period" in a coordinator-free, oracle-free Bitcoin construction. The enforceable semantics is a
**cumulative schedule** `W(τ) ≤ A·(epochs elapsed + 1)` — vesting with unlimited carryover.

**Mitigations** (each moves the guarantee to a weaker category):
1. *Horizon cap:* bound the lineage's total by its stock (always true) or by an expiry after which
   only the treasury key can spend `[SCRIPT]`.
2. *Use-it-or-lose-it by third-party refresh:* a keyless path lets anyone, after epoch `k` ends,
   re-stamp a stale budget UTXO to epoch `k+1` with `ρ = 0`. This bounds carryover only if some
   party reliably performs it `[ECON]`/`[WALLET]`.
3. *Co-signer enforcing real-time windows:* a watchtower/oracle — excluded by charter §3.
4. *Treasury sweep:* the cold key can always re-issue a fresh budget `[SCRIPT]`.

## 5. Status of hypotheses touched

- H6 (fragmentation independence): **supported for stock budgets and for per-claimed-epoch
  rate budgets under RB; falsified for naive per-UTXO renewal** (T4 corollary).
- New observation O-T6: real-time windows are not enforceable under monotone time; this is a
  property of Bitcoin's time model, not of any opcode, so **no new opcode can fix it** without an
  upper time bound — which Bitcoin deliberately lacks. Nakamoto (BitcoinTalk, 2010-11-15) rejected
  `OP_BLOCKNUMBER` because "in the event of a block chain reorg after a segmentation, transactions
  need to be able to get into the chain in a later block" [nakamoto2010blocknumber]; the question
  of expiring spend paths was revisited on bitcoin-dev in 2021 [tetrud2021maxheight] without a
  deployed result. Any proposal to break T6 must therefore re-open that design decision.

## 6. Correction notice (2026-12-15) — T6 v2

The text of §4–§5 above is kept unchanged as the cycle-1 record. Cycle-2 review
(`research/reviews/t6-independent-review.md`) found:

- **T6 as stated is false** for schemes with relative locks: its proof uses "chained transactions
  may share a block", which BIP 68 forbids when the relative lock on that edge is `≥ 1`.
- **T6 v2 = T6a + T6b** (`temporal-semantics.md` §3):
  - *T6a.* For schemes whose time conditions are absolute lower bounds only, any admitted
    withdrawal sequence can be executed in one block. (C6a and the absolute-timestamp case of C6b
    stand unchanged.)
  - *T6b.* For all schemes built from Bitcoin's lock primitives, admissible schedules are closed
    under uniform shifts and subtree delays; hence calendar-aligned reset limits are not
    enforceable, while sliding-window (arrival-curve) limits are (T7, T8, T8′).
- **O-T6 is withdrawn.** A non-accumulating limit "≤ B in every window of D consecutive blocks"
  needs no upper time bound and no new time primitive (T8). It still needs a mechanism that forces
  the successor's script and amount (covenant or presigned chain) — see
  `research/expressibility/ccv-comparison.md`.
- The conclusion "the enforceable semantics is a cumulative schedule" is restricted to designs that
  stamp absolute (claimed) epochs, such as rule RB.
