# AGENTS.md — rules for humans and AI agents working in this repository

This is a **research** repository. Its product is true, reproducible knowledge about Bitcoin,
including negative results. Ambition never outranks integrity.

## Non-negotiable rules

1. **Never fabricate** references, BIP numbers, authors, dates, implementation status, experiment
   results or proofs. If a source was not actually read, say so. Mark unverifiable claims
   `Unverified`.
2. **Never conflate guarantee categories.** Every claim about enforcement must name exactly one of:
   consensus-enforced, script-enforced, wallet-enforced policy, off-chain convention,
   cryptographic commitment, economic assumption, trusted-setup assumption
   (see `docs/assumptions.md`).
3. **Never present testing as proof**, and never present bounded model checking as a universal
   proof. Label every result: *formal proof*, *proof sketch*, *bounded verification*,
   *empirical observation*, or *conjecture*.
4. **No floating point** for monetary values or resource accounting. Use `int` with explicit bounds.
5. **No production funds, private keys, or live network transactions.** Synthetic data and isolated
   regtest only.
6. **No external publication** (pushing to remotes, opening upstream PRs, BIP submissions,
   contacting maintainers) without explicit authorization from the project owner.
7. **Pre-register hypotheses.** Acceptance/falsification criteria are committed before the
   experiment runs and are never silently changed afterwards. Failed experiments are kept
   (`research/negative-results/`).
8. **Do not assign opcode numbers or BIP numbers.** Opcode names are provisional.

## Layout

- `research/` — prior art, mathematical model, hypotheses, experiments, results, journal.
- `src/bitcoin_invariant/` — stdlib-only reference model (ADR-0005).
- `tests/` — unit, property, exhaustive, differential, vector tests.
- `formal/` — formal / bounded verification artefacts, independent of `src/`.
- `docs/adr/` — Architecture Decision Records; status is one of Proposed / Accepted / Rejected /
  Superseded.

## Workflow

- `make setup` then `make check` must pass before every commit.
- `make experiments` regenerates `research/results/`; results are deterministic given seeds.
- Small coherent commits. Record decisions, surprises and failed attempts in
  `research/journal/YYYY-MM-DD.md`.
- The oracle (`src/bitcoin_invariant/oracle/`) must stay **independent** of the validator: it may
  not import from `validation/`, `resources/` or `simulation/`.
