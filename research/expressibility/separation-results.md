# Separation results between primitive classes (cycle 3)

## How to read the labels

- **Formal proof (relative to the atom semantics)** means: a complete paper proof, assuming the
  modelled semantics of each primitive (`formal-model.md` §3). If the model is unfaithful to a
  BIP, the result transfers only as far as the model does.
- **Bounded witness** means the finite-model decision procedure found an explicit policy that
  separates the classes (EXP-024). These witnesses are not used as proofs of anything beyond the
  finite model.
- **None of these results is mechanized in Lean.** Mechanizing L1–L5 is listed as future work.

## Lemma R1 (observational closure) — formal proof

For a context `c`, let `T(c)` be the set of atoms true at `c`.

Claim: some leaf `ℓ` with `Acc(ℓ) ⊆ P` accepts `c` iff the leaf `Max(c)` is safe. Here `Max(c)` is
built from `T(c)`'s non-exclusive atoms, plus at most one exclusive (CCV) atom from `T(c)`.

*Proof.*
- (⇐) `Max(c)` accepts `c`.
- (⇒) Suppose `ℓ` accepts `c` and is safe.
  - Every atom of `ℓ` is in `T(c)`. Let `e` be `ℓ`'s exclusive atom, if it has one.
  - Then `Max_e(c) ⊇ ℓ` as atom sets, so `Acc(Max_e(c)) ⊆ Acc(ℓ) ⊆ P`.
  - Since `Max_e(c)` is one of the variants the procedure checks, it is safe. ∎

Consequences:
- Exact realizability holds iff every `c ∈ P` has a safe `Max` variant.
- Safe+live realizability holds iff every `c ∈ L` has one.
- A failing `c` has a certificate: for each variant `v`, a context `c′ ∉ P` with `T(c′) ⊇ v`.
  Any program that accepts `c` must accept `c′`.

The procedure is complete for the finite model. The idea is the classical one: the
most-specific-conjunction / closure argument for conjunctive concepts, as in version spaces and
formal concept analysis (see the novelty assessment). The contribution here is applying it to
Bitcoin primitives.

## L1 — deployed tapscript is output-blind (E0 realizes no covenant policy) — formal proof

- Every E0 atom (`sig`, `after`, `older`) depends only on (signers, height, age).
- So, for any E0 program, `c ∈ Acc` iff `c′ ∈ Acc` whenever `c` and `c′` agree on those fields.
- **Exact.** Suppose `P` is not closed under changing outputs while (signers, height, age) stay
  fixed, i.e. some `c ∈ P` and `c′ ∉ P` agree on those fields. Then no E0 program realizes `P`
  exactly.
- **Safe+live.** Suppose some *honest* `h ∈ L` and some `c′ ∉ P` agree on (signers, height,
  age). Then no E0 program is safe and live. *Correction after the independent review:* the
  first version required only `c ∈ P`. That is false for safe+live. The policy
  "`sig(cold)` or COLD ≥ in", with a cold-signed honest spend, is realized safe+live by
  `sig(cold)`.
- Both conditions hold for every covenant policy in the catalog: `sweep_cold`, `vault`,
  `conserve`, `spend_limit`, `rate_limit`, `state_step`, `attenuate`. Their honest spends are
  hot-signed (or unsigned), and the adversary can produce a violating context with the same
  fields. ∎

Scope:
- This covers signatures by keys the adversary holds, or by no key.
- Presigned trees (E1) use signatures by a key that was deleted. Those signatures *do* commit to
  outputs, at the price of `[SETUP]` (key deletion).
- `single_input` is also unrealizable in E0 (the extra input is invisible). That is the same
  argument applied to the `extra_in` field.

## L2 — no expiry without an upper-bound primitive — formal proof

- Every modelled atom except `before(n)` is upward closed in `height` and in `age`:
  - `after` and `older` are lower bounds;
  - the other atoms do not read height or age.
  - CTV and TXHASH can commit to `nLockTime`, which is again only a lower bound.
- So every program's accepted set is upward closed in height.
- `expiry` contains `(hot, height 0)` but not `(hot, height 2)`, so it is not upward closed.
- Hence no primitive set without EXPIRY realizes it, and none realizes it safe+live either,
  because the honest witness is at height 0. ∎

This is the expressibility form of Bitcoin's deliberate no-expiry design. Workarounds that
approximate expiry (a CLTV recovery path that lets the owner race the counterparty) give
*safety under an economic/liveness assumption* `[ECON]`, not consensus-enforced expiry.

## L3 — CTV cannot require a SELF successor — proof sketch (cryptographic assumption)

- A CTV template commits to the outputs' scriptPubKeys.
- A template whose output is the same program would need a fixpoint `h = H(… spk(h) …)`.
  Finding one is infeasible under the preimage resistance of SHA-256 `[COMMIT]` (BIP 119's
  argument, recorded in `script-expressibility.md`).
- Hence CTV programs cannot require value to remain in SELF, and `conserve`, `spend_limit` (in
  its recursive form), `state_step` and `attenuate` are not CTV-realizable.
- Finite unrolling with `NEXT` stages gives **finite-horizon** versions: a chain of `k`
  templates.

## L4 — CCV alone cannot enforce an absolute per-spend cap — formal proof (relative to BIP 443 semantics as modelled)

*Setting.* Uniform semantics. The policy is
`spend_limit_B = auth(hot) ∧ outflow ≤ B` with **`1 ≤ B < in`**. *Correction after the independent
review:* the first version allowed `B = 0`, which is false. For `B = 0`, the leaf `default(o₀, SELF)`
alone realizes the policy, because "nothing leaves" is a relative constraint. The honest withdrawal is
`h = [SELF: in − B, ANY: B]`.

*Claim.* Every leaf over {SIG, CLTV, CSV, CCV} that accepts `h` also accepts
`d = [SELF: 0, ANY: in]`, which has the same signers, age and height. Since `d` has
`outflow = in > B`, it is outside the policy.

*Proof.*
1. Non-CCV atoms do not read outputs (L1), so they hold at `d` iff they hold at `h`.
2. The leaf has at most one CCV program `κ` (formal-model §3).
3. Its checks on output 0 (SELF in `h`) can only require:
   - program SELF and some state `s` (true at `d`);
   - mode default: `amt₀ ≥ residual`;
   - mode deduct: `amt₀ ≤ residual`.
4. Its checks on output 1 (ANY in `h`, so the program is `*`) can only require mode default
   (`amt₁ ≥ residual`) or mode deduct (`amt₁ ≤ residual`).
5. Enumerate the orderings that accept `h`:
   - **deduct(1) then default(0):** for `h`, `B ≤ in` and `in − B ≥ in − B`. For `d`, `in ≤ in`,
     then the residual is 0 and `0 ≥ 0`. Accepted.
   - **default(0) alone:** at `h`, `in − B ≥ in` fails because `B ≥ 1`. Not applicable.
   - **default(1):** at `h`, `B ≥ in` is false. Not applicable.
   - **deduct(0) then default(1):** at `h`, `in − B ≤ in` holds, then `B ≥ B` holds. At `d`,
     `0 ≤ in`, then `in ≥ in`. Accepted.
   - **deduct only, or ignore-mode checks:** amounts are bounded above by `in` only, and `d`
     satisfies every such check.
6. In every case `d` is accepted. ∎

No constant `B` appears in any CCV check. That is the root cause, and it agrees with
`ccv-amount-review.md`.

**Completeness of the case analysis (v2 re-review, F7).** The enumeration above omits two
cases: checks evaluated after the residual has reached 0, and repeated outputs. Both fail in the
same way. After a deduct leaves residual `r`, every later check on output 0 or 1 is satisfied at
`d` whenever it is satisfied at `h`:
- a default check needs `amt ≥ r`, and `d` puts all value on one output;
- a deduct check needs `amt ≤ r`, and the deduct order is the same.

The re-reviewer checked this argument and confirmed the conclusion by bounded enumeration: 0
counterexamples in 1,154,835 accepted cases, with up to 3 checks in every mode, output indices
0–2 and `in = 2..6`.

**Independent check.** The reviewer re-implemented the BIP 443 pseudocode and enumerated every
CCV leaf of up to 5 checks, with repeated outputs, ignore modes, a third output and
`in = 1..6`. No counterexample was found for `B ≥ 1` with one covenant input. This is *bounded
verification* supporting the proof.

## L5 — CCV + TXHASH realizes the cap safe+live for every amount — formal proof (one covenant input); exactness open (conjecture C-L5)

**Construction.** The leaf is
`auth(hot) ∧ CCV[deduct(o₁, key=*), default(o₀, SELF)] ∧ TXHASH(amt[1] = B)`.

**Safety, for every amount.** Accepted contexts have:
- `amt₁ = B ≤ residual`;
- then `amt₀ ≥ in − B` with `o₀ = SELF`.

So `outflow = in − self_amt ≤ B`. That bounds the covenant's own outflow, and the bound holds for
any `in`, because no constant depends on `in`.

**Liveness.** The honest withdrawal of exactly `B` and the no-withdrawal leaf
`auth(hot) ∧ CCV[default(o₀, SELF)]` are both accepted. *Correction (v2 re-review, F6):* the
earlier text omitted `auth(hot)`. Without it, an unsigned `[SELF: in]` would be accepted, and that
context is outside `spend_limit`. Withdrawals of less than `B` need one leaf per amount (up to `B + 1`
leaves), or exact-`B` chunks.

**Exactness — revised twice; current status: open (conjecture).**
- **First draft (withdrawn).** The extra-input witness is coverable.
- **Second draft (withdrawn).** The fee-burn witness (`in = 2`, `[SELF: 1]` vs `in = 3`,
  `[SELF: 1]`) assumed TXHASH cannot read input values. BIP 346 *can* select the current input's
  prevout value (`TXFS_INPUTS_PREV_VALUES`, `spec-extracts.md` §3). With `in_value = a` atoms the
  two contexts are separated, and the finite model realizes `spend_limit` exactly (EXP-021 v2)
  with one leaf per input amount.
- **Current status.** For *unbounded* amounts, exact realization by a *finite* taproot tree
  appears to need a leaf per input amount. **Conjecture C-L5**: no finite CCV+TXHASH program
  realizes `spend_limit_B` exactly over all amounts. It is unproved. The finite model cannot
  settle it, because every finite universe has finitely many amounts.

Practical reading: the safe+live construction above is general. An exact realization costs a
leaf per covenant amount, which is the same as compiling per instance.

## L6 — CTV and CCV are incomparable — formal proof for "CTV ⊄ CCV"; proof sketch for "CCV ⊄ CTV" (depends on L3)

- **CTV realizes something CCV cannot:** `single_input`, safe+live. The CTV template commits to
  the input count, while CCV atoms are invariant under adding an extra input (the L1 argument
  applied to `extra_in`).
- **CCV realizes something CTV cannot:** `conserve`, **safe+live**. One leaf
  `CCV[default(o₀, SELF)]` is safe and accepts the honest spend for every amount. CTV cannot
  require a SELF successor at all (L3).
- *Correction (v2 re-review, F1):* an earlier version said this leaf realizes `conserve`
  **exactly**. That is false. It rejects in-policy contexts such as `[SELF/state 1: 3]` (a state
  change), `[SELF: 1, SELF: 2]` (a split) and `[ANY: 0, SELF: 3]`. EXP-021's exact program for
  this cell has 8 leaves, and it is exact only inside the finite model (EXP-025 shows misses
  outside it). Exact realization of `conserve` by a finite CCV program over all amounts and
  output shapes is **not established**.

## Summary of the class relations

| Relation | Evidence |
|---|---|
| E0 ⊊ E2 | L1 + `sweep_cold` / `single_input` safe+live in CTV |
| E0 ⊊ E4 | L1 + `conserve` safe+live in CCV (one leaf, every amount) |
| E2 ⊥ E4 (incomparable) | L6 |
| E4 ⊊ E4 + TXHASH | L4 (B ≥ 1) + L5 (safe+live) |
| E6 (EXPIRY) ⊥ every covenant class | L2, and EXPIRY realizes no output policy (L1 argument) |
| E5 (INTRO64) realizes the whole catalog except `expiry` | construction, EXP-021 (finite model). Parametric argument: `outflow ≤ B` is a single E5 atom. |
| E1 (presigned) ≈ E2 + `[SETUP]` | observational argument (`formal-model.md` §3); not computed |

Strictness claims are per policy catalog. A larger catalog could only add separations; it cannot
remove the ones listed.
