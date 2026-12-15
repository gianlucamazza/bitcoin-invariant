# Roadmap

Milestones are conditional: a later milestone is pursued only if earlier evidence justifies it.

| Id | Milestone | Depends on | Status |
|---|---|---|---|
| M0 | Repository initialization and research methodology | — | Done (cycle 1) |
| M1 | Comprehensive prior art and novelty assessment | M0 | Substantially done; open items in `research/prior-art/README.md` |
| M2 | Formal scalar resource model | M0 | Done; cycle 2 corrected T6 → T6a/T6b, added T7, T8, T8′ |
| M3 | Executable reference implementation | M2 | Done (cycle 1) |
| M4 | Independent verification and experimental campaigns | M3 | Cycles 1–3 done (EXP-015..026); EXP-006, 008, 011–014 pending |
| M5 | Existing Bitcoin Script expressibility | M1, M2 | Cycle 3: finite-model framework, decision procedure, separation results L1–L6 |
| M6 | Covenant comparison and minimal primitive discovery | M1, M5 | Cycle 3: computed capability matrix and minimal sets (EXP-021/022); no new primitive justified |
| M7 | Advanced resource algebra and capability semantics | M2, M4 | Planned |
| M8 | Formal proofs (Lean 4) and complexity analysis | M2, M7 | Cycle 3: T6a/T6b/C-cal/T7/T8/T8′ mechanically verified (`formal/lean/`); separation lemmas not yet mechanized |
| M9 | Isolated Bitcoin Core regtest prototype | M6 **and** a documented gap | Cycle 4: regtest *validation* harness for deployed opcodes (EXP-032). A consensus prototype is still not justified. |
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

## Cycle 4 (in progress)
Trace-level synthesis (EXP-027..031), lowering plus regtest (EXP-032), and an SMT cross-check
(EXP-033). See `research/expressibility/protocol-synthesis.md`.

Open items from cycle 4:
- amount-uniform minimization, so that synthesized programs generalize (H24's schema part
  failed);
- transaction graphs beyond a single lineage;
- negated hash atoms;
- the literature checks listed in the novelty gate.

## Next cycle (priority order)
1. Validate the atom vocabularies against an implementation: byte-level scripts for the L5
   construction (CCV + TXHASH) and the T8 lineage on an **isolated regtest** or Inquisition
   build. M9 gate: the gap is amount comparison, not a new primitive.
2. Mechanize L1–L6 and Lemma R1 in Lean, and connect the step policies to the Lean T7/T8
   hypotheses (composition is currently a proof sketch).
3. Settle conjecture C-L5 (exact cap with finitely many leaves over unbounded amounts).
4. Read the unread primary sources (BIP 346 ref-impl serialization, Inquisition PR #102,
   ColliderScript, Delving 1527 raw posts) and resolve the TXHASHX / INTRO64 / CAT+CSFS
   assumptions.
5. EXP-026 v2: a new pre-registration for cost growth, with honest sets that contain every
   amount ≤ B.
6. Carried over: EXP-006, EXP-011/012; the Python↔Lean bridge for the RR/ES steps.
