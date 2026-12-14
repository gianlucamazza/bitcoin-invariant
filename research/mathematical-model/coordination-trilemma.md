# Formal model VI — the coordination "trilemma" (cycle 2)

Status: 2026-12-15. Experiment: EXP-017 (H13). Prior art: `prior-art/distributed-rate-limiting.md`,
`prior-art/linear-logic.md` (Bailis et al.). **Classification: application of established results,
not a new impossibility theorem** (charter §4 instruction).

## 1. Definitions

Setting: a budget authority with global arrival curve `α(L) = C + r·L` (or `b` per `D`-window) is
held by `n ≥ 2` participants. A *history* is an admissible block schedule of transactions.

- **P1 (global rate conservation).** For every admissible history and every window `[x, y]`, total
  withdrawals by all participants satisfy `den·W([x,y]) ≤ C + r·(y − x)`.
- **P2 (independent spending).** Each participant holds UTXOs disjoint from the others' and can
  produce a valid withdrawal transaction spending only its own UTXOs, signed only by itself; two
  such transactions by different participants never conflict.
- **P3 (coordination-free renewal).** A participant's allowance grows with elapsed blocks without
  any transaction, signature or message from another participant.
- **P4 (work conservation).** For any demand pattern, if the global curve has unused capacity, a
  participant with demand can use it: total served = `min(demand, global curve)` in every window.

## 2. Results

**R1 (P1 ∧ P2 ∧ P3 are jointly achievable).** Static partition: split `(C, r)` into
`(C_i, r_i)` with `Σ C_i ≤ C`, `Σ r_i ≤ r`; each participant runs rule RR alone. P1 by T7 (the
union of partitions is one RR forest); P2 because each participant spends only its own UTXOs; P3
because refill is by relative age. *Formal proof (via T7).* EXP-017 `static`: 0 excess, 0 joint
transactions, 0 conflicts.

**R2 (P1 ∧ P2 ∧ P4 is impossible; adding P4 forces coordination).** Suppose participants 1 and 2
each hold disjoint UTXOs and the global capacity `C` is available while 2 is idle. P4 requires
that 1 can withdraw up to `C`; by symmetry (2 may wake in the same block), 2 can also withdraw up
to `C`; by P2 both transactions are valid together, giving `2C > C` in one block, violating P1.
*Proof (formal; 3 lines).* This is the standard I-confluence argument: the invariant
"`Σ withdrawals ≤ C`" with decrements is not invariant-confluent under concurrent merge
(Bailis et al., PVLDB 8(3), 2014, Theorem 1 and Claim 13 for lower-bounded counters), and the escrow
technique (O'Neil 1986; Bailis' discussion) is precisely static partition. In networking,
Raghavan et al. (SIGCOMM 2007) observe that a distributed limiter cannot be both accurate and
responsive without communication. **Nothing here is Bitcoin-specific and nothing here is new.**

**R3 (the two ways to recover sharing on Bitcoin both give up P2).**
- *Shared outpoint (pooled UTXO):* P1 and P4 hold, but concurrent withdrawals conflict; consensus
  serializes them (only one spend of an outpoint confirms). EXP-017 `pooled`: 0 excess, 33,197
  conflicting spends over 30 seeds. Consensus acts as the coordinator.
- *Periodic joint rebalancing:* participants co-sign a transaction that re-partitions `(C_i, r_i)`
  according to recent demand. P1 holds (rule RR is applied to the joint transaction), P4 holds only
  approximately and only at rebalancing epochs. EXP-017: 600 / 60 joint transactions for periods
  144 / 1008, 0 excess. (The naive reallocation heuristic used served *less* demand than static
  partition; the served fractions are illustrative, not a benchmark.)

**R4 (read-only references break P1).** If a participant could *read* another's idle UTXO without
spending it (a CIP-31-style reference input; Cardano CIP-31 cited from memory, **not re-read**) and
borrow its allowance, the donor's allowance is not consumed and both can spend it: EXP-017
`unsafe-reference-read` excess 9,579 units. Reading is not consuming; linearity (affine use of the
capability) is exactly what the UTXO spend provides.

## 3. Does Bitcoin add a constraint?

Bitcoin changes the *cost* of coordination, not the logic:
- the only consensus-level shared state is an outpoint, and the only concurrency control is
  conflicting spends (first-confirmed wins; no partial application);
- there is no read-only reference input, no global counter, and no upper time bound;
- coordination therefore means either serialization through one outpoint (liveness and fee
  contention, pinning risk) or interactive multi-party signing (liveness of all signers).
These are deployment facts, not a new impossibility.

## 4. Answer to charter §4 questions

- *Can a participant consume another's unused capacity without coordination or shared state?*
  No — R2. With shared state (one outpoint) yes, at the price of conflicts (R3).
- *Static partitioning vs dynamically shared work-conserving budgets:* static partition is the
  escrow solution and is fully coordination-free; dynamic sharing needs a shared outpoint or joint
  transactions.
- *Constructive solutions searched first:* R1 (static partition with relative-age buckets), R3
  (pooled outpoint; periodic rebalancing). None achieves P1∧P2∧P3∧P4, as R2 predicts.
