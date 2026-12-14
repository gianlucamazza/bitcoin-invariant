# ADR-0002 — Resource algebra

- Status: Accepted (for cycle 1 model)
- Date: 2026-12-14

## Decision
1. Fungible resources: the free commutative monoid `ℕ^(D)` with pointwise order; conservation is
   per-domain equality `out + burn = in + issuance` (`research/mathematical-model/scalar-model.md`).
2. Qualified (graded) rights: `ℕ^(Q)` over a per-domain qualifier poset; attenuation is valid iff
   every up-set's total does not increase (Theorem T2, `capabilities.md`).
3. Rate budgets: state `(A, ρ, e)` with `A` and `ρ` conserved, lazy refresh (`rate-limits.md`).
4. Not adopted: groups/negative amounts (would allow debt and hide inflation), rational or
   floating amounts (A4), general semirings (no use case yet).

## Consequences
Fungible validation is linear-logarithmic; graded validation over arbitrary posets is polynomial
but super-linear (T3), so any consensus-level design should restrict qualifier posets to chains
or small fixed lattices.
