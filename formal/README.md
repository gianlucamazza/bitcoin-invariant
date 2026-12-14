# Formal artefacts

Independent of `src/` by design (charter §14): nothing here imports the reference model.

| Artefact | What it establishes | Evidence label |
|---|---|---|
| `z3/check_all.py` → `z3/results.json` | Inductive steps of T5 (all three epoch cases) and C6a for every arity 1..4 inputs × 1..4 outputs over **unbounded** non-negative integers; soundness of the up-set criterion (T2) on `chain3` and `bool2`; satisfiable naive-renewal counterexample | Machine-checked for the stated finite family; *not* a proof for all arities. The all-arity proofs are the pen-and-paper ones in `research/mathematical-model/`. |

Run with `make verify` (installs the optional `verify` extra: `z3-solver`).

Planned (M8): Lean 4 mechanization of T1, T2, T4, T5 for all arities (Lean is not installed in the
cycle-1 environment).
