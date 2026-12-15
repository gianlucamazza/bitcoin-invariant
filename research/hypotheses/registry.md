# Hypothesis registry (pre-registered)

Registered: 2026-12-14, **before** any experiment in `research/results/` was run. The git commit
that introduces this file is the pre-registration timestamp. Criteria below may not be edited
after results exist; amendments are appended as dated entries in the "Amendments" section.

Verdict vocabulary: *Open*, *Supported*, *Falsified*, *Inconclusive*, *Reformulated*.

| Id | Short name | Verdict | Evidence |
|---|---|---|---|
| H1 | Existing Script sufficiency | Falsified (analytical; re-examine in M5) | `research/expressibility/cycle1-script-and-covenants.md` |
| H2 | Covenant sufficiency | Open (expected: CCV + arithmetic suffices) | same file; M6 |
| H3 | Minimal primitive | Open (no novelty gap found so far) | `research/prior-art/novelty-assessment.md` |
| H4 | Local conservation | Supported | T1 (formal proof); EXP-001, EXP-004, EXP-007 (0 disagreements / 0 violations) |
| H5 | Linear validation | Supported (fungible) | EXP-010 slopes 0.902 (n), 0.921 (s); graded max-flow slope 2.6 recorded separately (T3) |
| H6 | Fragmentation independence | (a) Supported; (b) Falsified for naive renewal and for absolute-time (claimed-epoch) designs; **not** falsified for block-height sliding windows (amended cycle 2, see H11) | C1, EXP-002; T4, T5, T6a, EXP-005 v2, CE-1..CE-3; T6 review |
| H7 | Capability attenuation | Supported | T2 (formal proof); EXP-003 exhaustive + 2,000 delegation trees |
| H8 | Native representation | Open | — |
| H9 | Cryptographic compression | Open | — |
| H10 | Practical utility | Open | — |
| H11 | Relative-timelock non-accumulation | **Supported** (proof T8 + EXP-015 + Z3 bounded) | EXP-015; `temporal-semantics.md` |
| H12 | Renewal capacity under splits | **Supported** for exact/reset and floor/reset (T7); ceil and inherit-oldest falsified as predicted | EXP-016; `renewal-capacity.md` |
| H13 | Coordination trilemma | **Supported** (application of Bailis/escrow, not a new theorem) | EXP-017; `coordination-trilemma.md` |

---

### H1 — Existing Script sufficiency
- **Statement.** A useful subset of programmable conservation (at least: a stock budget whose
  splits cannot increase aggregate authority, I12) can be enforced `[SCRIPT]`/`[CONS]` with
  primitives deployed on Bitcoin mainnet as of 2026-12-14, without `[SETUP]` or `[OFFCHAIN]`.
- **Baseline.** Ordinary key-controlled UTXOs (no restriction on outputs).
- **Method.** Analytical expressibility study (`research/expressibility/`), per primitive:
  which predicates over *other outputs* can a script evaluate.
- **Accept** if a construction is exhibited, with a proof that every spend path preserves I12.
- **Falsify** if it is shown that no deployed opcode lets a script constrain output amounts or
  output scripts beyond what a signature commits to (signatures authorize, they do not constrain
  the signer), so any construction needs `[SETUP]` (presigned / deleted keys) or new opcodes.
- **Limitations.** Presigned transaction trees are counted separately as `[SETUP]`.

### H2 — Covenant sufficiency
- **Statement.** Some proposed covenant opcode set (CCV, CTV, TXHASH, CAT+CSFS, …) suffices to
  enforce V2 for one non-BTC fungible domain carried in output commitments, and RB for rate
  budgets, without a dedicated conservation opcode.
- **Baseline.** H1 result.
- **Method.** For each candidate set, construct or refute: (a) recursive state carry, (b) amount
  introspection of all relevant inputs/outputs, (c) protection against double counting (Lemma L1).
- **Accept** if a construction exists for some set with bounded witness/validation cost.
- **Falsify** if every candidate set fails (a), (b) or (c).

### H3 — Minimal primitive
- **Statement.** A primitive strictly smaller than generalized introspection (e.g. a deferred,
  per-domain sum check) suffices for V2 and is cheaper than the H2 constructions.
- **Method.** Compare against H2 constructions on: opcode count, witness bytes, validation ops.
- **Accept** if a primitive exists with lower cost on all three metrics and equal expressiveness
  for V2.
- **Falsify** if an existing proposal already achieves V2 at equal or lower cost, or if the smaller
  primitive provably cannot express V2 without double counting.

### H4 — Local conservation
- **Statement.** Global conservation (I1) follows from per-transaction checks without history
  traversal.
- **Method.** Proof (T1) + differential testing (validator vs history-recomputing oracle, EXP-001,
  EXP-007).
- **Accept** if T1 holds and no disagreement is found in ≥ 10,000 random histories (seeded) and in
  exhaustive small-scope enumeration.
- **Falsify** on any counterexample where per-tx validity holds but I1 fails.

### H5 — Linear validation
- **Statement.** Validation cost is `O((|I|+|O|)·s·log)` for fungible domains (`s` = support size).
- **Method.** Instrumented operation counts over sizes 1..256 (EXP-010); fit growth exponent.
- **Accept** if fitted log-log slope of op count vs `n` (fixed `s`) is `≤ 1.2` and vs `s` (fixed `n`)
  `≤ 1.2`.
- **Falsify** if either slope `> 1.5`. Between: Inconclusive.
- **Known limitation.** Graded attenuation over arbitrary posets is expected *not* linear (T3);
  that is recorded separately and does not by itself falsify H5 for fungible domains.

### H6 — Fragmentation independence
- **Statement.** Aggregate limits stay invariant under arbitrary valid split/merge sequences,
  for (a) stock budgets and (b) periodic (rate) budgets.
- **Method.** Property tests and EXP-002 (stock), EXP-005 (rate: naive renewal vs RB vs delayed
  claims).
- **Accept (a)** if no split/merge sequence increases aggregate. **Accept (b)** if the aggregate
  per *real* epoch stays `≤ L` for every adversarial schedule.
- **Falsify (b)** if any adversarial schedule exceeds `L` in a real epoch.
- **Pre-registered expectation** (from `rate-limits.md`, written before the run): (a) supported;
  (b) falsified for naive renewal (`k·L`) *and* for RB under delayed claims (cumulative carryover),
  supported only for per-claimed-epoch accounting.

### H7 — Capability attenuation
- **Statement.** Delegation can be validated such that no sequence of valid transactions raises
  authority at or above any qualifier level (up-set conservation, T2).
- **Method.** Exhaustive enumeration on small posets (chain of 3, Boolean lattice on 2 atoms);
  compare max-flow validator with brute-force up-set checker (EXP-003).
- **Accept** if validator and brute force agree on all enumerated cases and no amplification
  occurs along random delegation chains.
- **Falsify** on any disagreement or amplification.

### H8 — Native representation without format change
- **Statement.** Resource state can be represented without changing Bitcoin's serialized UTXO
  format (e.g. committed in Taproot outputs).
- **Method.** Analysis of `scalar-model.md` §7 options plus EXP-011.
- **Accept** if a representation exists whose state is recoverable by future holders and verified
  by script or client, with stated data-availability assumptions.
- **Falsify** if every representation requires a serialization change for `[CONS]`/`[SCRIPT]`
  enforcement.

### H9 — Cryptographic compression
- **Statement.** Commitments reduce on-chain disclosure/size versus explicit encoding without
  increasing validation beyond a constant number of hash operations per input/output.
- **Method.** EXP-011/EXP-012 (planned, cycle 2).
- **Accept / Falsify** thresholds to be registered before EXP-011 is run.

### H10 — Practical utility
- **Statement.** At least one use case (§8) materially benefits versus existing alternatives
  (multisig + wallet policy, presigned vault trees, CashTokens-like assets elsewhere, RGB).
- **Method.** Comparison matrix with explicit criteria (guarantee category, liveness, cost,
  privacy), cycle 2+.
- **Falsify** if for every studied use case an existing deployed alternative gives the same
  guarantee category at no greater cost.

---

## Cycle 2 registrations (2026-12-14, before EXP-015/016/017 were run)

### H11 — Relative-timelock non-accumulation (EXP-015)
- **Statement.** A single serialized budget lineage (one mandatory successor, every withdrawal
  `<= B`, the spent state UTXO must have matured `D` blocks, BIP 68 height-based) withdraws at most
  `B` in every window of `D` consecutive block heights, for every schedule including arbitrary
  idle periods and same-block attempts.
- **Accept** if: proof exists; zero violations for B=100, D=144 over idles {0,1,143,144,145,10^3,
  10^4, 10^5}; zero violations in 2,000 random adversarial schedules; zero violations in exhaustive
  enumeration (B=2, D=3, horizon 10).
- **Falsify** on any window total `> B`.
- **Pre-registered expectations.** Fixed spacing: supported. Variant with successor maturity
  `ceil(D·w/B)` (proportional): exceeds `B` in some D-window but stays `< 2B`.
  Consequence if supported: T6 (cycle 1) is overstated and needs a versioned correction.

### H12 — Renewal capacity conserved under splits (EXP-016)
- **Statement.** With buckets refilled by *relative* age, rates and capacities partitioned on
  split (`Σ child <= parent`), and outputs re-stamped at the transaction height (reset on
  merge), for every height interval `[x, y]`: `den·Σw <= C_root + r_root·(y − x)`.
- **Accept** (exact arithmetic, reset): proof + 0 excess over 600 random adversarial runs + no
  counterexample in the minimal exhaustive search.
- **Falsify** on any positive excess.
- **Pre-registered expectations.** exact/reset: safe. ceil rounding: unsafe. inherit-oldest-age
  merge: unsafe. floor rounding: **no prediction** (open question recorded before the run).

### H13 — Coordination trilemma (EXP-017)
- **Statement.** P1 (global window bound) ∧ P2 (independent spending from disjoint UTXOs) ∧ P3
  (coordination-free renewal) are jointly achievable by static partition; adding work conservation
  (P4) requires joint transactions or a shared outpoint (spend conflicts); "read-only" borrowing of
  others' idle allowance violates P1.
- **Accept** if static policy shows 0 excess and 0 joint transactions, pooled policy shows 0 excess
  and >0 conflicts, rebalancing shows 0 excess, reference-read shows positive excess.
- **Falsify** if static partition violates P1, or a policy achieves P4 with neither joint
  transactions nor conflicts while keeping 0 excess.

## Cycle 3 — expressibility (registered 2026-12-15, before EXP-019..026 were run)

Model for H15–H22: the finite spend-context model of `research/expressibility/formal-model.md`
(`src/bitcoin_invariant/expressibility/`). A *program* is a set of taproot leaves, each a
conjunction of assert-only atoms from a primitive family's vocabulary. *Exact realization*:
accepted set = policy. *Safe+live*: accepted ⊆ policy and a fixed honest set `L` ⊆ accepted.
Decision procedure: a context `c` is coverable iff the conjunction of all atoms true at `c` (with
at most one CCV atom) is safe; this is complete **for the finite model and vocabulary**, so a
negative answer is "none within bounds" — never a general impossibility unless a separate
parametric proof is given in `separation-results.md`.

### H14 — Lean verification (EXP-018) — *registered after execution*
EXP-018 (Lean mechanization) was carried out before this entry was written; it is recorded here
for completeness and is **not** a pre-registered test. Criteria (from the cycle-3 charter):
no sorry/admit/custom axioms, axiom report, reproducible build, kernel replay, independent
correspondence review. Outcome recorded in `research/experiments/EXP-018.md`.

### H15 — Policy language semantics (EXP-019)
- **Statement.** Each catalog policy has an executable semantics; an independently written
  oracle (different code path) agrees on every context of the default universe; every honest set
  `L` is non-empty and contained in its policy.
- **Accept**: 0 disagreements, all `L ⊆ P`, all `P` non-empty and not universal.
- **Falsify**: any disagreement.

### H16 — Deployed Script baseline (EXP-020)
- **Prediction.** E0 (SIG, CLTV, CSV) realizes exactly: `auth`, `auth_after`, `multisig`; and
  nothing that depends on outputs or input count (`sweep_cold`, `vault`, `single_input`,
  `conserve`, `spend_limit`, `rate_limit`, `state_step`, `attenuate`), neither exactly nor
  safe+live; and not `expiry`.
- **General backing** (to be proved on paper): E0 atoms are invariant under changes of outputs
  and extra inputs; all non-EXPIRY atoms are monotone (upward closed) in height.
- **Falsify**: any deviation from the prediction.

### H17 — Capability matrix predictions (EXP-021)
Pre-registered cell predictions (exact / safe+live):
- `expiry`: only with EXPIRY. (all others: no / no)
- CTV (E2): `vault`, `sweep_cold`, `single_input` safe+live yes, exact **no** (extra-input and
  amount-split contexts); every SELF-dependent policy (`conserve`, `spend_limit`, `rate_limit`,
  `state_step`, `attenuate`): no / no.
- CCV (E4): `conserve`, `state_step`, `attenuate`, `sweep_cold` exact yes; `single_input` no / no;
  `spend_limit`, `rate_limit`: no / no (agrees with `ccv-amount-review.md`).
- CCV+TXHASH: `spend_limit`, `rate_limit` safe+live yes (exact-amount withdrawal leaves).
- INTRO64 (and CATCSFS as modelled): every policy except `expiry` exact yes.
- **Separations predicted**: CTV and CCV incomparable (`single_input` vs `conserve`).
- **Falsify**: each cell independently; every mismatch is reported, none is silently re-labelled.

### H18 — Minimal primitive sets (EXP-022)
- **Prediction.** Minimal family sets (inclusion-minimal over {SIG, CLTV, CSV, CTV, TXHASH, CCV,
  INTRO64, EXPIRY}) for exact `spend_limit`: {SIG, INTRO64} and {SIG, CCV, TXHASH}; for
  `rate_limit` add CSV to each. No minimal set for `spend_limit` contains CTV.
- **Falsify**: any other minimal set, or one of these failing.

### H19 — Synthesis engine (EXP-023)
- **Prediction.** CEGIS (start from 1 context, add counterexamples) reaches the same verdict as
  the full decision procedure for every (policy, primitive set) cell, using < 10% of the universe
  as examples on average. Every synthesized program re-checks as exact/safe+live on the full
  universe.
- **Falsify**: any verdict disagreement or failed re-check.

### H20 — Separations (EXP-024)
- **Prediction.** The finite model exhibits witnesses for: E0 ⊊ E2; E0 ⊊ E4; E2 ⊥ E4
  (incomparable); E4 ⊊ E4+TXHASH; EXPIRY ⊥ all covenant families. For each, a parametric
  (non-bounded) proof is written; separations without one are labelled *bounded*.
- **Falsify**: a predicted witness not found.

### H21 — Independent validation / generalization (EXP-025)
- **Prediction.** Programs synthesized in the default universe are re-validated in a larger
  universe (3 outputs, other amounts, more data values) against independently written policy
  oracles. We expect **some** failures (finite-model artefacts, e.g. programs that bound only two
  output indices); every failure is reported and classified.
- **Accept** (engine soundness): every failure is explained by a universe parameter the program
  was not synthesized for. **Falsify**: an unexplained failure.

### H22 — Witness/size cost (EXP-026)
- **Prediction.** Leaf count of exact `spend_limit` grows linearly in `B` with CCV+TXHASH and is
  constant in `B` with INTRO64; for CTV `sweep_cold` safe+live needs 1 leaf.
- **Falsify**: different growth class in the measured range `B ∈ {1,2,3}`.

## Cycle 4 — trace-level (protocol) synthesis (registered 2026-12-15, before any EXP-027..033 code existed)

**Trace model** (to be documented in `research/expressibility/protocol-synthesis.md`).
- Initial state: one covenant coin, amount `A0`, created at height 0.
- Each step spends one covenant coin at a height `h ≥` the previous step's height. Several steps
  per block are allowed, including same-block chains.
- A step is the cycle-3 spend context `Ctx` with `age = h − created`, `signers = {hot}` (the
  adversary holds the hot key), `extra_in = 0`, ≤ 2 outputs, programs SELF / ANY / HOT, and data 0.
- SELF outputs become new covenant coins created at `h`.
- A step's withdrawal is `outflow = in − Σ SELF` (fees count as withdrawn).
- Bounds: horizon `H` (heights `0..H−1`), at most `k` steps.
- Two adversary models:
  - *lineage* (≤ 1 SELF output per step, which is T8's `Lineage` hypothesis);
  - *split* (any number of SELF outputs).
- A program is a set of leaves over the cycle-3 atom vocabulary, with
  `ages = heights = 0..H`. CTV is included, but its templates cannot name SELF (L3).

**Specifications.**
- `Window(W, L)`: in every window of `W` consecutive heights, total outflow ≤ L.
- `Calendar(P, L)`: total outflow ≤ L in every period `[jP, (j+1)P)`.
- Liveness: the given honest trace is accepted step by step.

**Decision procedure** (Lemma R1 lifted to traces).
- Every program that accepts an honest step contains the cone of one of that step's maximal
  leaves (R1).
- Trace safety is downward closed in the accepted step set.
- So safe+live realizability holds iff some choice of maximal leaves for the honest steps is
  trace-safe.
- Outcome labels: found / none within bounds / impossibility via an independent theorem /
  unknown or timeout.

**Default parameters.** `D = 2`, `B = L = 1`, `A0 = 3`, `H = 8`, `k = 4`.
- The honest Window trace withdraws `B` at heights `D, 2D, 3D` (2, 4, 6), each time to ANY,
  keeping the rest in one SELF output.
- Every "found" program is re-checked in a *sentinel* model: `H + 2D` and `k + 2`.

### H23 — Trace checker correctness (EXP-027)
- **Prediction.**
  - Lineage model, program `P_T8 = sig(hot) ∧ older(D) ∧ INTRO64.outflow≤B`, every
    `W ∈ {1, …, 2D+1}`: the maximum window outflow found by exhaustive search equals
    `min(A0, B·⌈min(W, H−D)/D⌉)`. This is T8 plus a covering argument, capped by the funds and
    the horizon.
  - The window sums used by the checker agree with `temporal/windows.max_window_sum` on every
    trace it explores.
  - The checker agrees with an independently written naive trace oracle on every verdict in
    EXP-028..031.
- **Falsify**: any difference.

### H24 — Rediscovering the sliding-window construction (EXP-028, lineage model)
- **Prediction** for `Window(W = D, L = B)` with the honest trace above:
  - **found** for every set that contains {CSV, CCV, TXHASH} or {CSV, INTRO64};
  - **none within bounds** for E0 tapscript, E2 +CTV, E3 +TXHASH, E4 +CCV, E4 +CCV+CTV;
  - **none within bounds** for {SIG, CLTV, CCV, TXHASH}: absolute-only locks let the adversary
    delay a stage and catch up, as in T6a.
- Each found program, after greedy minimization in the sentinel model, satisfies the T8 schema:
  every leaf that permits outflow > 0 requires relative age ≥ D and enforces per-step
  outflow ≤ B.
- **Falsify**: any cell differs, or a minimized program does not meet the schema.

### H25 — Fragmentation (EXP-030, split model)
- **Prediction.**
  - (a) The checker finds a Window(D, B) violation for the hand-written program
    `sig(hot) ∧ older(D) ∧ INTRO64.outflow≤B`, which does not restrict the number of SELF
    outputs. The violation is a T7/CE-style fragmentation.
  - (b) With honest withdrawals to ANY: **none within bounds** for every set in H24's "found"
    list. The vocabulary has no atom that forbids a second SELF output (no negation, see
    `formal-model.md`). This is a statement about the model, which under-approximates TXHASH.
  - (c) With honest withdrawals to the fixed program HOT: **found** for {CSV, CCV, TXHASH} and
    {CSV, INTRO64}, because pinning the withdrawal destination serializes the lineage.
- **Falsify**: (a) finds no violation, or (b) or (c) differ.

### H26 — Calendar reset (EXP-029)
- **Prediction.**
  - `Calendar(P = D, L = B)` with the exact-reset honest trace (withdraw `B` at heights `P−1`
    and `P`) is **none within bounds** for all ten cycle-3 primitive-set rows. The independent
    theorem is C-cal: lower-bound locks are shift-closed (T6b).
  - It is **found** when EXPIRY is added to {SIG, CLTV, CSV, INTRO64} and to
    {SIG, CLTV, CSV, CCV, TXHASH}. These rows are hypothetical.
  - The safety-only variant (honest trace `B` at `P, 2P, 3P`) is **found** with
    {CSV, CCV, TXHASH} and {CSV, INTRO64} (`T8_calendar_safety`).
- **Falsify**: any difference.

### H27 — Minimal primitive sets for the window invariant (EXP-031, lineage model)
- **Prediction.** Among the subsets of {SIG, CLTV, CSV, CTV, TXHASH, CCV, INTRO64, EXPIRY}, the
  inclusion-minimal sets that realize `Window(D, B)` safe+live are exactly:
  - {CSV, CCV, TXHASH};
  - {CSV, INTRO64};
  - {CLTV, EXPIRY, CCV, TXHASH};
  - {CLTV, EXPIRY, INTRO64}.

  SIG appears in none of them, because authorization is orthogonal to the window invariant.
- **Falsify**: any other set of minimal sets.

### H28 — Lowering of deployed-opcode leaves (EXP-032)
- **Prediction.** Leaves over {`sig`, `older(n)`, `after(n)`} lowered to tapscript, at boundary
  heights and sequences (n−1, n, n+1), give **0** accept/reject mismatches between the model and
  an isolated regtest Bitcoin Core (mempool acceptance, then mining).
- The address derived from our lowering equals Bitcoin Core's address for the equivalent
  descriptor.
- B'SST's reported conditions are recorded. No prediction is made for B'SST.
- **Falsify**: any mismatch.

### H29 — Independent SMT backend (EXP-033)
- **Prediction.** For every program reported in EXP-027..031, a Z3 bounded encoding of the same
  trace problem gives the same verdict (violation exists within `k` steps or not): **0**
  disagreements.
- **Falsify**: any disagreement.

## Amendments
- 2026-12-14: EXP-005 bumped to v2 because a *check* (not an acceptance criterion) was
  mis-specified; H6 acceptance/falsification criteria are unchanged. See
  `research/negative-results/EXP-005-v1.md`.
- 2026-12-15: H6(b) verdict narrowed after the independent T6 review
  (`research/reviews/t6-independent-review.md`). The cycle-1 verdict "falsified for real-time
  windows" relied on T6, which is false for relative locks. H6's criteria are unchanged; the
  verdict now distinguishes absolute-time designs (falsified, C6a) from block-height sliding
  windows (enforceable, H11/T8). H11–H13 criteria were committed in `b44873f` before EXP-015..017
  ran and were not changed. The H12 "floor: no prediction" item was resolved analytically after the
  run (floor-valid ⇒ exact-valid, Z3) and agrees with the observation.
- 2026-12-15 (cycle 3, after registration of H14–H22, before EXP-019..026 produced recorded
  results): two modelling corrections were made. (1) *Uniform semantics* (covenant amount
  ranges over several values) was added and made primary for recursive programs, after a smoke
  run showed that instance-semantics programs can be unsound under recursion. (2) CAT+CSFS was
  restricted to SELF outputs with unchanged state (no tweak arithmetic modelled). H15–H22
  criteria are unchanged. H17/H18 are evaluated and reported under **both** semantics, and the
  CAT+CSFS `state_step` cell is reported as a prediction failure.
- 2026-12-15 (cycle 3, v2 of EXP-019..026): the independent expressibility review found model
  defects. (1) Uniform semantics over amounts {2, 3} let recursion-unsafe programs survive.
  (2) The TXHASH vocabulary lacked BIP 346 input prevout values. (3) Liveness was checked at a
  single amount. (4) Uniform semantics was applied to non-recursive policies. Version 2 uses
  amounts {1..4} for recursive policies, instance semantics for non-recursive ones ("primary"),
  TXHASH input-value atoms, and honest witnesses at every amount. H15–H22 criteria are unchanged.
  v1 records are kept in `research/experiments/cycle3-v1/`.

