# ADR-0001 — Research scope and methodology

- Status: Accepted
- Date: 2026-12-14

## Context
The charter asks whether Bitcoin's UTXO model can support programmable conservation laws for
rights without new global mutable state, and explicitly values negative results.

## Decision
1. **Falsification first.** Every hypothesis (H1–H10) is pre-registered in
   `research/hypotheses/registry.md` with acceptance and falsification criteria before experiments.
2. **Prior art before design.** No consensus primitive is designed until the novelty assessment
   documents a gap (charter §9 Approach D, §17).
3. **Minimal model first.** Start from scalar fungible resources; extend to capabilities and rate
   budgets only after the scalar model has a formal result.
4. **Evidence labels.** Formal proof / proof sketch / bounded verification / empirical observation /
   conjecture — never mixed.
5. **Guarantee categories** (docs/assumptions.md) on every enforcement claim.
6. **Independent tracks** (prior art; formal model; implementation; critical review). Agreement
   between tracks is not evidence; reproducible artefacts are.

## Consequences
Later milestones (regtest prototype, BIP) are conditional and may legitimately never happen.
