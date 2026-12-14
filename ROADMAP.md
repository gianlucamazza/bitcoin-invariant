# Roadmap

Milestones are conditional: a later milestone is pursued only if earlier evidence justifies it.

| Id | Milestone | Depends on | Status |
|---|---|---|---|
| M0 | Repository initialization and research methodology | — | Done (cycle 1) |
| M1 | Comprehensive prior art and novelty assessment | M0 | Substantially done; open items in `research/prior-art/README.md` |
| M2 | Formal scalar resource model | M0 | Done; cycle 2 corrected T6 → T6a/T6b, added T7, T8, T8′ |
| M3 | Executable reference implementation | M2 | Done (cycle 1) |
| M4 | Independent verification and experimental campaigns | M3 | Cycles 1–2 done (EXP-015..017); EXP-006, 008, 011–014 pending |
| M5 | Existing Bitcoin Script expressibility | M1, M2 | Planned |
| M6 | Covenant comparison and minimal primitive discovery | M1, M5 | Analytical comparison done (EXP-009 revised, `ccv-comparison.md`); no primitive justified |
| M7 | Advanced resource algebra and capability semantics | M2, M4 | Planned |
| M8 | Formal proofs (Lean 4) and complexity analysis | M2, M7 | Lean drafts written, unchecked (toolchain not installed) |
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
1. Concrete scripts: target B (presigned spacing + cap, deployable) and target D (CAT+CSFS sighash
   amount introspection + CCV); measure witness bytes on an **isolated regtest** (M9 gate: the
   documented gap is amount introspection, not a new primitive).
2. Install Lean 4 (owner approval needed) and check `formal/lean/Temporal.lean`; extend to T7.
3. Wider prior-art search for C-12 (closure classes) before any novelty claim.
4. Time-based (MTP) relative locks: formalize T8 under miner timestamp bounds.
5. EXP-006 (concurrent obligations), EXP-011/012 (commitments, privacy; register H9 first).
