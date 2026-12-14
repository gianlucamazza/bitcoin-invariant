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
| `lean/Temporal.lean` | Statements and proof attempts for T8 (all list lengths) and the 1×1 T7 step | **Not machine-checked** — no Lean toolchain was available (installation pending owner approval) |
