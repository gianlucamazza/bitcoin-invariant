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
