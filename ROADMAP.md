# Roadmap

Milestones are conditional: a later milestone is pursued only if earlier evidence justifies it.

| Id | Milestone | Depends on | Status |
|---|---|---|---|
| M0 | Repository initialization and research methodology | — | Done (cycle 1) |
| M1 | Comprehensive prior art and novelty assessment | M0 | Substantially done; open items in `research/prior-art/README.md` |
| M2 | Formal scalar resource model | M0 | Done (cycle 1): T1–T6 |
| M3 | Executable reference implementation | M2 | Done (cycle 1) |
| M4 | Independent verification and experimental campaigns | M3 | First campaign done; EXP-006, 008, 009, 011–014 pending |
| M5 | Existing Bitcoin Script expressibility | M1, M2 | Planned |
| M6 | Covenant comparison and minimal primitive discovery | M1, M5 | Planned |
| M7 | Advanced resource algebra and capability semantics | M2, M4 | Planned |
| M8 | Formal proofs (Lean 4) and complexity analysis | M2, M7 | Planned |
| M9 | Isolated Bitcoin Core regtest prototype | M6 **and** a documented gap | Conditional — not justified as of cycle 1 |
| M10 | Research paper and reproducibility package | M4 | Planned |
| M11 | Independent technical review | M10 | Planned |
| M12 | Potential Bitcoin protocol proposal | all 12 BIP-readiness criteria | Conditional — criteria 1, 3, 11, 12 unmet |

## BIP-readiness criteria (charter §17)
A consensus proposal is prepared only when: (1) a concrete unsolved problem is identified;
(2) existing approaches are evaluated; (3) novelty or material improvement is established;
(4) semantics are unambiguous; (5) validation costs are bounded; (6) consensus implications are
understood; (7) a reference implementation exists; (8) independent test vectors exist;
(9) alternatives are compared; (10) limitations are documented; (11) a compelling use case is
demonstrated; (12) the primitive is minimal.

## Next cycle (priority order)
1. EXP-009: CCV + arithmetic constructions for V2 and RB; cost vs a deferred-sum primitive (H2, H3).
2. Read Tang et al. 2026 and Bartoletti–Lande–Zunino in full; deeper search for T6 prior statements.
3. EXP-008: explicit H1 expressibility constructions (presigned trees as the `[SETUP]` baseline).
4. EXP-006 (concurrent obligations), EXP-011/012 (commitments, privacy; register H9 thresholds first).
5. Lean 4 mechanization of T1, T2, T4, T5 (M8).
