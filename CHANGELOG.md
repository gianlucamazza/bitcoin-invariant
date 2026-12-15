# Changelog

All notable changes are recorded here. Research results are versioned by experiment id.

## [Unreleased]

### Added
- Cycle 4:
  - trace-level checker and synthesis (`protocol/`), with independent BFS and SMT oracles;
  - stdlib BIP 340/341 tapscript lowering and an isolated regtest harness (`lowering/`);
  - EXP-027..033 and H23–H29;
  - novelty gate review;
  - a fast CI experiment subset;
  - first public release of the repository on GitHub (authorized by the owner, 2026-12-15).
- Cycle 3:
  - Lean 4 mechanization of T6a/T6b/C-cal/T7/T8/T8′ (core Lean 4.37.0, axiom report, kernel
    replay, CI job), plus Python→Lean differential vectors.
  - Expressibility framework: spend-context model, atom vocabularies, policy language, decision
    procedure with certificates, CEGIS, provisional `invariant` CLI.
  - EXP-018..026, H14–H22; independent reviews; paper outline.
- Repository initialization (M0): governance docs, ADRs, tooling, CI definition.
- Formal model (M2): invariants I1–I13; theorems T1–T6, lemma L1; pre-registered H1–H10.
- Reference model (M3): stdlib-only validator, graded attenuation, rate rules, independent oracle.
- Tests (M4): unit, property, exhaustive, differential; experiment campaign EXP-001..005, 007, 010.
- Prior art (M1): five review files, 169-entry bibliography, comparison matrix, novelty assessment.
- Formal: Z3 checks (66) of T2 soundness and T5/C6a inductive steps.

- Cycle 2: temporal semantics (`temporal/` package: BIP 68 schedules, spacing, relative-age
  buckets), theorems T6a/T6b, T7, T8, T8′; EXP-015..017 (H11–H13 pre-registered); Z3 temporal
  checks; Lean drafts (unchecked); reviews, three prior-art files, EXP-009 revised comparison;
  48 bibliography entries.

### Fixed
- T6 (cycle 1) false for relative locks: original kept, correction appended (`rate-limits.md` §6).
- EXP-005 v1 mis-specified bucket check (kept as a negative result; v2 corrects it).
