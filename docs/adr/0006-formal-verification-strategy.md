# ADR-0006 — Formal verification strategy

- Status: Accepted
- Date: 2026-12-14

## Decision
1. Pen-and-paper proofs in `research/mathematical-model/` are primary and carry explicit status.
2. Z3 (optional `verify` extra) checks inductive steps over unbounded integers for fixed arities
   and searches counterexamples; results are labelled "machine-checked for a finite family".
3. Exhaustive small-scope enumeration and property tests in `tests/` are labelled bounded /
   empirical, never proof.
4. Lean 4 is the target for all-arity mechanization (M8). TLA+ is deferred: the questions so far
   are about single transitions plus induction, which Z3 + Lean cover.

## Rationale
Lean and TLA+ were not available in the cycle-1 environment; Z3 installs from PyPI, which keeps the
setup reproducible through `uv.lock`.
