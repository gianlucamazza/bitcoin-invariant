# Counterexamples — rate budgets (from EXP-005)

## CE-1: naive per-UTXO renewal multiplies authority under fragmentation
Rule: each budget UTXO may withdraw up to `L = 100` per epoch; children inherit the rule.
Transaction 1 (epoch 0) splits the root into 16 children, each `(A=100, ρ=100)` — accepted by
`resources.rate.validate_naive`. In epoch 1 each child withdraws 100 in its own transaction
(disjoint inputs, Proposition P1). **Aggregate: 1,600 in one epoch, 16× the limit.**
Guarantee broken: intended `[SCRIPT]` per-epoch limit. Formal account: Theorem T4.

## CE-2: delayed claims under the safe rule RB
Root `(A=100, ρ=100, e=0)` stays idle until real epoch 10. In one block the holder chains 11
transactions with claimed epochs 0, 1, …, 10 (each claim is a valid lower bound on real time),
withdrawing 100 in each. **Aggregate: 1,100 in one block.** RB is not violated — it bounds
withdrawals per *claimed* epoch — but a "per real period" reading of the limit is. Formal account:
Theorem T6 / Corollary C6a. No opcode can prevent this without an upper bound on time.

## CE-3: token-bucket capacity does not bound bursts
Rate 10 per time unit, capacity `B ∈ {10, 50, 1000}`, horizon 100: one-block totals
1000 / 1040 / 1990 (`= B + 10·99`), always far above `B`. Corollary C6b.
