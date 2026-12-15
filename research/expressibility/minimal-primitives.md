# Minimal primitive sets (cycle 3, EXP-022)

**Method.**
- Search space: every subset of {SIG, CLTV, CSV, CTV, TXHASH, CCV, INTRO64, EXPIRY}, in order of
  size.
- Monotonicity: realizability can only grow with the set, because more atoms give smaller cones.
  So supersets of a realizing set are skipped, and the sets found are inclusion-minimal.
- Scope: the finite model of `formal-model.md`, primary semantics (see below).
- TXHASHX and CAT+CSFS are left out because they depend on unverified modelling assumptions.

## Results (primary semantics, EXP-022 v2)

Primary semantics: uniform amounts {1..4} for the recursive policies, instance semantics for the
others. TXHASH includes input prevout values.

| Policy | exact: minimal sets | safe+live: minimal sets |
|---|---|---|
| auth, multisig | {SIG} | {SIG} |
| auth_after | {SIG, CSV} | {SIG, CSV} |
| expiry | {SIG, EXPIRY} | {SIG, EXPIRY} |
| single_input | {SIG, TXHASH}, {SIG, INTRO64} | {SIG, CTV}, {SIG, TXHASH}, {SIG, INTRO64} |
| sweep_cold, vault | {TXHASH}, {CCV}, {INTRO64} | {CTV}, {TXHASH}, {CCV}, {INTRO64} |
| conserve, attenuate | {CCV}, {INTRO64} | {CCV}, {INTRO64} |
| state_step | {SIG, CCV}, {SIG, INTRO64} | {SIG, CCV}, {SIG, INTRO64} |
| spend_limit | {SIG, INTRO64}, {SIG, CCV, TXHASH}† | {SIG, INTRO64}, {SIG, CCV, TXHASH} |
| rate_limit | {SIG, CSV, INTRO64}, {SIG, CSV, CCV, TXHASH}† | {SIG, CSV, INTRO64}, {SIG, CSV, CCV, TXHASH} |

† Exact only in the finite model, by enumerating input values. General exactness is conjecture
C-L5 (`separation-results.md`). The safe+live entries for CCV + TXHASH are backed by the general
L5 construction.

**H18 outcome (v2).** *Supported* under every semantics. No minimal set for `spend_limit`
contains CTV.

In v1 (amounts {2, 3}, no TXHASH input values), H18 was *falsified* under uniform semantics. The
difference is entirely due to the TXHASH input-value atoms added after the review.

## Answer to the charter's question

For the rate-limited budget (the cycle-1/2 target):
1. **Temporal part:** deployed CSV is necessary and sufficient once a recursive covenant exists.
   This is the T8 lineage, mechanically verified.
2. **Recursive successor:** CCV is the smallest numbered-BIP primitive in the catalog
   (`conserve`: {CCV}).
3. **Amount cap:** needs, in addition, one exact-amount check (TXHASH), giving safe+live; or
   64-bit amount comparison (INTRO64-like), giving exact. Neither CCV alone nor CTV alone
   suffices (L4, L3).

**No new opcode is justified.**
- The minimal combinations use proposals that already have BIP numbers (443 + 346), or
  comparisons such as those in BIP 440/441 drafts and Elements.
- The remaining gap is exact amount *comparison*, and it is already the subject of existing
  proposals.
- Per charter §12, there is no concrete gap that a *new* design would close.
