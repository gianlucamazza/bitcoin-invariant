# Counterexamples — temporal semantics and renewable budgets (cycle 2)

## CE-4: the T6 compression step is not admissible under CSV
`tx1` creates successor `o` with `<D> CSV`, `D ≥ 1`; `tx2` spends `o`. BIP 68: `h(tx2) ≥ h(tx1) + D`.
No block contains both. Refutes T6 as stated (cycle 1). EXP-015 (`D = 144`, 6-tx chain); Z3 witness.

## CE-5: proportional delay does not give "≤ B per D-window"
Successor maturity `⌈D·w/B⌉`, `B = 100`, `D = 144`: withdraw 50 at h=144, 100 at h=216 → 150 in 73
blocks. (Bound `< 2B` holds.) EXP-015; exhaustive B=2, D=3 finds window total 3 > 2.

## CE-6: ceil rounding amplifies renewable capacity
One bucket, `den = 2`, cap 2 units (1 sat), rate 1 unit/block (½ sat). Withdraw 1 sat at h=0 and,
by ceil(½) = 1, another 1 sat at h=1: 2 sat > bound 1.5 sat. EXP-016 `ceil_witness`; Z3 SAT.

## CE-7: inheriting the oldest age on merge amplifies capacity
Buckets A, B each with cap 50 sat and rate 50/144 sat per block (`den = 144`), both created at h=0. At h=10,000 A withdraws 50; its successor
A′ (age 0) merges with idle B into M stamped with B's creation height 0; the merge withdraws B's 50
and M is spent at once claiming age 10,000 for a further 100. One block: 200 sat vs bound 100 sat.
EXP-016 `merge_age_witness`. Reset-on-merge (what BIP 68 measures) is safe (T7).

## CE-8: read-only references break global conservation
A participant that can *read* another's idle allowance without consuming it can spend it while the
owner keeps it. EXP-017 `unsafe-reference-read`: global excess 9,579 units over 30 seeds.

## Note on CE-2 (cycle 1)
CE-2 remains a valid counterexample for rule RB (absolute claimed epochs). Its sentence "No opcode
can prevent this without an upper bound on time" is withdrawn: relative locks prevent it (T8).
