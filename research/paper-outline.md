# Preliminary paper outline (working title)

**On the Expressive Power of Bitcoin Script: Formal Classification and Synthesis of Spending Policies**

Status: outline only. Not for external publication without the owner's authorization
(AGENTS.md rule 6). Novelty claims are pending: `research/reviews/cycle-3-novelty-assessment.md`.

1. **Introduction.**
   - The covenant debate lacks a shared semantics for "what can X enforce".
   - Contributions are listed honestly. The closure decision procedure is an application of a
     known technique (most-specific conjunctions).
2. **Background.**
   - Tapscript, BIP 65/68/112, and the covenant proposals: CTV, TXHASH, CCV, CAT+CSFS, APO,
     OP_VAULT, Simplicity.
   - Prior formal work: BitML, covenants unchained, ILLUM; Rubin's calculus; Swambo.
3. **Model.**
   - Spend contexts, atoms, assert-only leaves.
   - Instance vs uniform semantics, and why recursion forces uniformity.
4. **Policy language.**
   - Syntax and semantics.
   - Safety vs liveness vs exact realization.
   - Composition with multi-step theorems.
5. **Decision procedure and synthesis.**
   - Lemma R1, certificates, CEGIS.
   - Soundness of finite-model negatives versus general impossibility.
6. **Separation results.**
   - L1–L6; the class diagram; strictness per catalog.
7. **Capability matrix and minimal primitive sets.**
   - EXP-021/022, with every cell's evidence category.
8. **Case study: rate-limited vaults.**
   - The cycle-2 temporal results (T6a/b, C-cal, T7, T8, T8′), mechanized in Lean 4.
   - The CCV gap (L4) and the CCV + TXHASH construction (L5).
9. **Validation.**
   - Lean correspondence review; oracle agreement; cross-universe validation (EXP-025) and its
     failures.
10. **Limitations.**
    - Atom faithfulness: two Unverified assumptions.
    - No byte-level scripts.
    - One covenant input per transaction.
    - Estimated costs.
11. **Related work and conclusion.**
    - No new opcode is justified by the analysis (§12 of the charter).
