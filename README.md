# Bitcoin Invariant

*Programmable conservation laws for Bitcoin Script — a research project.*

> "Bitcoin conserves value. Invariant explores the conservation of rights."

Bitcoin already enforces monetary conservation for non-coinbase transactions:
`Σ inputs = Σ outputs + fee`. This project asks whether the UTXO model can carry
analogous, *locally verifiable* conservation laws for other resources — divisible budgets,
attenuable capabilities, renewable spending rights — **without new global mutable state**, and
whether any of this needs new consensus functionality at all.

The project actively tries to falsify its own hypotheses. A rigorous negative result is a success.

## Status

Cycles 1–3 are complete; cycle 4 is in progress.
- **Cycle 2** corrected cycle 1's T6. Relative timelocks *can* enforce non-accumulating
  sliding-window limits (T8).
- **Cycle 3:**
  - T6a–T8′ are mechanically verified in Lean 4.
  - A finite-model expressibility framework was built: capability matrix, separation results,
    minimal primitive sets.
- **Cycle 4:**
  - Bounded *trace-level* synthesis for temporal invariants.
  - Deployed-opcode leaves lowered to tapscript and validated against Bitcoin Core on an isolated
    regtest node.
- No new opcode is justified.
- Working paper title: *Bounded Synthesis and Minimal Primitive-Set Selection for Bitcoin
  Covenant Policies*. Novelty claims are qualified in `research/reviews/cycle-4-novelty-gate.md`. See [`STATUS.md`](STATUS.md) for verified results and open
questions, [`ROADMAP.md`](ROADMAP.md) for milestones, and
[`research/prior-art/novelty-assessment.md`](research/prior-art/novelty-assessment.md) for an
honest account of what is and is not new.

## Quick start

```sh
make setup        # uv sync (Python 3.11, pinned dev tools)
make check        # ruff + mypy --strict + full test suite
make experiments  # regenerate research/results/ deterministically (all: several hours)
make experiments-ci  # the fast deterministic subset that CI re-checks
make lean         # Lean 4 proofs, axiom report, kernel replay (needs elan)
make regtest      # EXP-032 against an isolated regtest bitcoind (BITCOIN_BIN=...)
```

## Repository map

| Path | Contents |
|---|---|
| `research/prior-art/` | Literature review, comparison matrix, novelty assessment |
| `research/mathematical-model/` | Formal resource model, invariants I1–I13, theorems |
| `research/hypotheses/` | Pre-registered hypotheses H1–H22 |
| `research/reviews/` | Independent reviews (T6, Lean correspondence, CCV amounts, expressibility, novelty; summary in `cycle-3-independent-review.md`) |
| `research/expressibility/` | Expressibility framework: formal model, policy language, capability matrix, separation results, minimal primitives, synthesis |
| `research/experiments/`, `research/results/` | Experiment protocols and machine-readable results |
| `src/bitcoin_invariant/` | Deterministic, stdlib-only reference model (incl. `temporal/`, `expressibility/`, `protocol/` trace synthesis, `lowering/` tapscript + regtest harness), independent oracles, provisional `invariant` CLI |
| `tests/` | Unit, property-based, exhaustive, differential and vector tests |
| `formal/` | Z3 bounded checks; Lean 4 development, mechanically verified (`make lean`, `formal/lean/SPEC.md`) |
| `docs/` | ADRs, terminology, assumptions, threat model |

## Safety

This repository uses only synthetic data. It never touches real keys, funds or the live network.
Nothing here is a proposal for Bitcoin consensus; see the BIP-readiness criteria in `ROADMAP.md`.
