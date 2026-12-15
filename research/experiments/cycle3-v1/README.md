# Cycle-3 experiment records, version 1 (superseded, kept)

These are the records of the first complete run of EXP-019..026. They are kept unchanged.

The independent review (`research/reviews/expressibility-review.md`) found four problems with
that model:
1. Uniform semantics used amounts {2, 3} only, so recursion-unsafe programs survived.
2. The TXHASH vocabulary lacked input prevout values (BIP 346 `TXFS_INPUTS_PREV_VALUES`).
3. Liveness was checked at a single amount.
4. Uniform semantics was applied to non-recursive policies.

Version 2 (`research/experiments/EXP-0NN.md`) fixes all four. The pre-registered criteria are
unchanged. The v1 `result.json` files were overwritten by later runs; the excerpts in these
records are the surviving copy of the v1 results.
