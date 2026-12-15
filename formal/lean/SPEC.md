# Lean development — specification correspondence and assumptions

Toolchain: `leanprover/lean4:v4.37.0` (pinned in `lean-toolchain`), **core Lean only** (no
Mathlib, no other dependency). Build: `make lean` (= `lake build` + axiom report + kernel replay
with `leanchecker`). No `sorry`, `admit`, `native_decide` or `axiom` declarations
(checked by `check_axioms.py` and by grep in CI). Every theorem listed below depends only on
Lean's standard axioms (`propext`, `Classical.choice`, `Quot.sound`) or none — see `axioms.json`.

This file states, for each mathematical claim, **the exact Lean statement**, and lists the
**modelling assumptions** that the Lean statement does not discharge. A theorem is reported as
mechanically verified only for its Lean statement under these assumptions.

## 1. Consensus facts modelled (source: `research/reviews/ccv-amount-review.md` Task B)

| Bitcoin rule | Lean model | Fidelity |
|---|---|---|
| Absolute height lock: valid iff `nLockTime < h` (CLTV `k` ⇒ `h ≥ k+1`); ignored if all sequences final | `Dag.minHeight i ≤ h i` — `minHeight` is the *earliest admissible height* (= nLockTime + 1) | abstraction: the user of the model supplies `minHeight`; disabled locks ⇒ `minHeight = 0` |
| Time-based absolute lock (`≥ 500000000`, MTP) | **not modelled** | out of scope |
| BIP 68 relative height lock: valid iff `h ≥ c + n` | `h p + Dag.rel p i ≤ h i` | exact (per edge; one lock value per parent/child pair) |
| BIP 68 relative time lock: `MTP(h−1) ≥ MTP(c−1) + 512·n` | `MtpLineageAdmissible`: `mtpBefore (h (i-1)) + T ≤ mtpBefore (h i)` | exact for lineages; `mtpBefore` arbitrary function (no monotonicity assumed) |
| Same-block dependencies allowed, parent first | topological indices `p < i`, equal heights allowed when `rel = 0` | exact |
| Block capacity (max weight 4,000,000 WU; min tx weight 240 ⇒ ≤ 16,664 txs) | count capacity `K` per height + lemma `capacity_from_weight` | abstraction; `K` is a parameter |
| Coinbase maturity (100) | not modelled (budget lineages are not coinbase) | out of scope |
| Reorgs | not modelled; theorems are per chain (every valid chain satisfies them) | — |

## 2. Theorem correspondence

| Claim (doc) | Lean name (file) | Statement in words (exactly what is checked) | Assumptions not discharged |
|---|---|---|---|
| Lemma S1 (`temporal-semantics.md` §2) | `S1_delay_preserves` (Schedule) | admissible `h` + child-closed set `S` ⇒ delaying `S` by any `Δ` is admissible | — |
| Lemma S2 | `S2_shift_preserves` | uniform shift preserves admissibility | — |
| **T6a logical** | `T6a_logical` | absolute-only DAG (all `rel = 0`), admissible `h`, `τ ≥ h i` ∀i ⇒ constant schedule `τ` admissible | logical schedulability only |
| **T6a physical** | `T6a_packing` | same hypotheses, capacity `K ≥ 1` ⇒ schedule `τ + i/K` admissible, ≤ K txs per height, all within `τ + (n−1)/K` (i.e. ⌈n/K⌉ consecutive blocks) | capacity is a count; weights via `capacity_from_weight` |
| logical ≠ physical | `one_block_needs_capacity` | `n > K` ⇒ the one-height schedule puts more than `K` txs at that height | — |
| Lemma S4 / T6 refutation | `S4_relative_separates`, `T6_compression_false_with_relative` | an edge with `rel ≥ 1` forces `h p < h i`; hence no single-height schedule is admissible | — |
| **T6b** | `T6b_shift` | for any scheme (family of DAGs), any admissible schedule's window totals reappear shifted by any `Δ` | a "scheme" = set of DAGs; policies are lock-only (no upper time bounds) |
| **C-cal** (safety vs exact reset) | `C_cal` | no scheme both bounds every calendar period `[kD,kD+D)` by `B` on all admissible schedules **and** admits one schedule with `≥ B` in the block before a boundary `kD` (k ≥ 1) and `≥ B` in the block at `kD`; `D ≥ 2`, `B ≥ 1` | — |
| safety bound achievable | `T8_calendar_safety` | lineage with spacing ⇒ every calendar period total `≤ B` | lineage assumption |
| **T8** (abstract clock) | `T8_clock` (Spacing) | spaced chain (`c(i−1)+D ≤ c i`), `D ≥ 1`, each `wd ≤ B` ⇒ every window `[x, x+D)` total `≤ B`, any length `n` | — |
| **T8 heights** | `T8_heights` | `Lineage G D` (tx `i` has single parent `i−1`, rel `≥ D`) + admissible + `wd ≤ B` ⇒ window `≤ B` | the *policy* enforces the lineage shape and `wd ≤ B` (expressibility is a separate question) |
| **T8 MTP** | `T8_mtp` | time-based lineage locks `≥ T` ⇒ every MTP interval `[x, x+T)` total `≤ B` | bound in MTP units, not wall-clock |
| **T8′** | `T8prime`, `T8prime_root` (Escrow) | any execution of rule ES (conserved `b`, withdrawals need all inputs matured `D`, outputs created at tx height, single domain per step, any interleaving/order) ⇒ domain-`e` withdrawals in `[x, x+D)` ≤ authority held by UTXOs created before `x` ≤ root `b` | inputs' `created ≤ t` is part of the step |
| **T7 step** (arbitrary arity) | `step_potential` (Renewal) | sound claim rule + reset stamping: `pot e L' t + [d = e]·den·w ≤ pot e L t` | — |
| **T7** | `T7_window`, `T7_root` | for every execution (non-decreasing heights, any arity, multiple domains interleaved, same-height steps) under a sound claim rule with reset stamping: `den · W_e[x,y] ≤ C + R·(y − x)` | heights in the trace are non-decreasing (block order) |
| floor rounding safe | `floor_sound` | `floorClaim ≤ exactClaim` | — |
| ceil rounding unsafe | `ceil_exec`, `ceil_breaks_T7`, `ceil_not_sound` | concrete valid execution (den 2, cap 2, rate 1): 2 sat over heights [0,1] exceeds the bound | — |
| inherit-oldest unsafe | `inherit_exec`, `inherit_breaks_T7` | concrete valid execution with exact claims: 4 sat at height 5 against bound 2 | — |
| Python ↔ Lean | `admissibleB_iff` + `Vectors.lean` | executable admissibility ⇔ `Admissible`; 120 vectors generated from the Python model agree, checked by `decide` | vectors are finite samples (differential testing, not proof of the Python code) |

Unbounded executions: all theorems quantify over every finite DAG / execution; any window of an
unbounded execution that contains finitely many transactions (true under finite block capacity)
is a window of a finite prefix, so the bounds transfer. This transfer argument is on paper.

## 3. Resource identity, rounding, split/merge

- Resource identity: buckets/escrows carry `dom`; every step is single-domain (`hdom`); T7 and
  T8′ are proved per domain `e` while steps of other domains interleave freely.
- Integer rounding: all quantities are `Nat`; the claim rule is a parameter; soundness
  (`claim ≤ exact`) is exactly the condition used; ceil violates it.
- Split/merge: a step consumes any multiset of inputs (`L ~ ins ++ rest`) and creates any list
  of outputs — arbitrary arity.

## 4. What is *not* mechanized

- That a concrete Bitcoin script enforces `Lineage`, rule RR or rule ES (expressibility).
- Time-based absolute locks; reorg dynamics; fee/anchor spend paths (a fee path that skips the
  CSV would break the lineage assumption).
- The transfer from finite prefixes to unbounded executions (§2, on paper).
- `temporal-semantics.md` §5 wall-clock statements.
