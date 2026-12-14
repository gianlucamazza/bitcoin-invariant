# Roadmap

Milestones are conditional: a later milestone is pursued only if earlier evidence justifies it.

| Id | Milestone | Depends on | Status |
|---|---|---|---|
| M0 | Repository initialization and research methodology | — | In progress |
| M1 | Comprehensive prior art and novelty assessment | M0 | In progress |
| M2 | Formal scalar resource model | M0 | In progress |
| M3 | Executable reference implementation | M2 | Planned |
| M4 | Independent verification and experimental campaigns | M3 | Planned |
| M5 | Existing Bitcoin Script expressibility | M1, M2 | Planned |
| M6 | Covenant comparison and minimal primitive discovery | M1, M5 | Planned |
| M7 | Advanced resource algebra and capability semantics | M2, M4 | Planned |
| M8 | Formal proofs (Lean 4) and complexity analysis | M2, M7 | Planned |
| M9 | Isolated Bitcoin Core regtest prototype | M6 **and** a documented gap | Conditional |
| M10 | Research paper and reproducibility package | M4 | Planned |
| M11 | Independent technical review | M10 | Planned |
| M12 | Potential Bitcoin protocol proposal | all 12 BIP-readiness criteria | Conditional |

## BIP-readiness criteria (charter §17)
A consensus proposal is prepared only when: (1) a concrete unsolved problem is identified;
(2) existing approaches are evaluated; (3) novelty or material improvement is established;
(4) semantics are unambiguous; (5) validation costs are bounded; (6) consensus implications are
understood; (7) a reference implementation exists; (8) independent test vectors exist;
(9) alternatives are compared; (10) limitations are documented; (11) a compelling use case is
demonstrated; (12) the primitive is minimal.
