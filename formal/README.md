# Formal artefacts

Independent of `src/` by design (charter §14): nothing here imports the reference model.

| Artefact | What it establishes | Evidence label |
|---|---|---|
| `z3/check_all.py` → `z3/results.json` | Inductive steps of T5 (all three epoch cases) and C6a for every arity 1..4 inputs × 1..4 outputs over **unbounded** non-negative integers; soundness of the up-set criterion (T2) on `chain3` and `bool2`; satisfiable naive-renewal counterexample | Machine-checked for the stated finite family; *not* a proof for all arities. The all-arity proofs are the pen-and-paper ones in `research/mathematical-model/`. |

Run with `make verify` (installs the optional `verify` extra: `z3-solver`).

Planned (M8): Lean 4 mechanization of T1, T2, T4, T5 for all arities (Lean is not installed in the
cycle-1 environment).

## Cycle 2 additions

| Artefact | What it establishes | Evidence label |
|---|---|---|
| `z3/temporal.py` (run via `make verify`) | T8 for chains of 2–6 withdrawals; T7 potential step for arities 1..3 × 1..3 with claimed ages ≤ true ages and caps; T7 growth lemma; floor rounding refines exact rounding (arity 1..3); Lemma S1 for **every** DAG on ≤ 4 nodes with symbolic locks; ceil-rounding counterexample (SAT); a trivial sanity witness that CSV ≥ 1 forbids same-block parent/child | Machine-checked for the stated finite families; witnesses are counterexamples |
| `lean/Temporal.lean` | Statements and proof attempts for T8 (all list lengths) and the 1×1 T7 step | Cycle 2: not machine-checked. **Cycle 3: machine-checked** with Lean 4.37.0 after one fix (a non-existent core lemma name replaced by `omega`; an unused hypothesis removed; namespace moved to `Cycle2Draft`) |

## Cycle 3: Lean 4 development (`lean/`)

Core Lean 4.37.0 (pinned), no Mathlib. `make lean` builds everything, rejects `sorry`/`admit`/
`axiom`/`native_decide`, regenerates 120 Python→Lean differential vectors, writes the axiom
report `lean/axioms.json` (28 theorems; only `propext`, `Classical.choice`, `Quot.sound`) and
replays the environment through the kernel with `leanchecker`. Statement-by-statement
correspondence and undischarged assumptions: `lean/SPEC.md`.

| Module | Results (mechanically verified, for the Lean statements in SPEC.md) |
|---|---|
| `Schedule.lean` | S1, S2, S4, T6a (logical and physical packing with capacity `K`), T6b, C-cal |
| `Spacing.lean` | T8 for an abstract clock, block heights, MTP; calendar safety bound |
| `Renewal.lean` | T7 for arbitrary arity, multiple domains, any sound claim rule (exact, floor) |
| `RenewalCounterexamples.lean` | ceil rounding and inherit-oldest stamping break T7 (concrete executions) |
| `Escrow.lean` | T8′ for arbitrary split/merge executions, no ordering assumption |
| `Executable.lean`, `Vectors.lean` | Bool admissibility ⇔ Prop; 120 vectors from the Python model |
