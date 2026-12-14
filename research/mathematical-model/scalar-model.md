# Formal model I — scalar (fungible) resources

Status: definitions stable for cycle 1; theorems labelled individually.
Guarantee categories refer to `docs/assumptions.md`. This document is an **abstract model**; it does
not assume Bitcoin's serialized UTXO format changes (see §7 for where `R` could live).

## 1. Objects

- `D` — a countable set of **domains** (resource classes). Each domain has an identifier
  `id(d) = H_tag("BI/domain", genesis_outpoint ‖ tag)` (ADR-0003, `[COMMIT]`).
- **Resource vectors.** `ℛ = ℕ^(D)`, the finitely supported functions `D → ℕ`. With pointwise
  `+`, `0` and pointwise `≤` it is the free commutative monoid on `D`, and it is *cancellative* and
  *naturally ordered* (`r ≤ s ⇔ ∃t. r + t = s`). Write `|r|_d` for `r(d)`.
- **Abstract UTXO.** `u = (V, S, R, C)` with `V ∈ ℕ` (sat), `S` a spending predicate, `R ∈ ℛ`,
  `C` an optional commitment. Amounts are bounded: `V ≤ MAX_MONEY`, `|R|_d ≤ MAX_AMOUNT` (A4).
- **Outpoint.** `(txid, index)`; a **UTXO set** `U` is a finite partial map from outpoints to UTXOs.
- **Transaction.** `tx = (I, O, G, B, t)` with `I` a finite list of **distinct** outpoints, `O` a list
  of UTXOs, `G ∈ ℛ` (claimed issuance), `B ∈ ℛ` (explicit burn), `t` the claimed time
  (§6, lower-bounded by `nLockTime`).

For a list of UTXOs `X`, `ΣR(X) = Σ_{u∈X} R(u)` (sum in `ℛ`), likewise `ΣV(X)`.

## 2. Validity

`valid(U, tx)` holds iff all of:

| Rule | Statement | Category in this model |
|---|---|---|
| V0 Inputs exist & distinct | every `i ∈ I` is in `dom U`; `I` has no duplicates | `[CONS]` |
| V1 Money | `ΣV(O) ≤ ΣV(U[I])` | `[CONS]` (Bitcoin today) |
| V2 Resource balance | `ΣR(O) + B = ΣR(U[I]) + G` (equality in `ℛ`) | model rule |
| V3 Authorized issuance | for every `d` with `|G|_d > 0`: `auth_issue(U, tx, d)` | model rule |
| V4 Bounds | all amounts and all partial sums `≤ MAX_AMOUNT` | model rule |
| V5 Spend authorization | each `S(U[i])` accepts `tx` | `[SCRIPT]` |

`auth_issue` (ADR-0003): issuance of `d` is authorized iff either
(a) **genesis** — `tx` spends the outpoint `g` with `id(d) = H(g ‖ tag)`; or
(b) **minting baton** — some input carries `|R|_{mint(d)} ≥ 1`, where `mint(d)` is a distinct
domain whose units are themselves conserved by V2 (so batons cannot be duplicated).

Applying `tx` to `U`: `apply(U, tx) = (U ∖ I) ∪ {(txid(tx), k) ↦ O[k]}`.

"Model rule" means: *which* layer enforces V2–V4 is the object of the research (consensus,
covenant script, or client-side validation); the theorems below hold for whichever layer does,
and only under that layer's assumptions.

## 3. Invariants (precise definitions)

Let `U_0 —tx_1→ U_1 —…→ U_n` be a **valid history**: `valid(U_{k−1}, tx_k)` and
`U_k = apply(U_{k−1}, tx_k)`, with `U_0` carrying no resources.
Write `Iss_n = Σ_k G_k`, `Burn_n = Σ_k B_k`, `Tot(U) = Σ_{u∈U} R(u)`.

- **I1 Conservation.** `Tot(U_n) + Burn_n = Iss_n`, and every non-zero summand of `Iss_n` comes from
  an authorized issuance (V3).
- **I2 Non-duplication.** No outpoint is consumed by two transactions of a valid history.
- **I3 Attenuation.** (graded resources, `capabilities.md`) delegated rights are never above their
  parent in the authority order.
- **I4 Composability.** If `tx_a`, `tx_b` are each valid on `U` and have disjoint inputs, then
  `tx_b` is valid on `apply(U, tx_a)` (and symmetrically), and the result is order independent.
- **I5 Locality.** `valid(U, tx)` depends only on `tx`, `U[I]` (the spent outputs) and permitted
  context (claimed time `t`, bounded by consensus).
- **I6 Determinism.** `valid` is a total function: no randomness, no floating point, no dependence on
  iteration order of unordered containers.
- **I7 Boundedness.** Cost of `valid` is `O((|I| + |O|) · s · log s)` where `s` bounds the support
  size of resource vectors (§5), with `|I|, |O|, s` bounded by explicit constants.
- **I8 Domain separation.** For every `d`, V2 holds coordinate-wise; units of `d` never satisfy an
  obligation in `d' ≠ d`.
- **I9 Provenance integrity.** `|Tot(U_n)|_d > 0` implies a genesis transaction for `d` occurs in the
  history.
- **I10 Monetary independence.** Resource rules only *restrict* the set of valid transactions; any
  history valid in the model is valid under V1 alone.
- **I11 Liveness.** A holder of `u` with an accepting `S` can always produce a valid `tx` moving
  `R(u)` to outputs of its choice (or burning it). (Depends on state availability, §7.)
- **I12 Fragmentation safety.** For any split `u ↦ (u_1..u_k)` (a transaction with `G = B = 0`),
  `Σ R(u_j) = R(u)`; no sequence of splits increases the aggregate.
- **I13 Merge safety.** For any merge, `supp R(out) ⊆ ⋃ supp R(in)` and totals are equal.

## 4. Results

**Theorem T1 (global conservation from local balance).** *For every valid history,*
`Tot(U_n) + Burn_n = Iss_n`.
*Status: formal proof (pen-and-paper); mechanization in Lean is planned (M8).*

Proof. Induction on `n`. `n = 0`: `Tot(U_0) = 0 = Iss_0 = Burn_0`.
Step: `U_n = (U_{n−1} ∖ I_n) ∪ new(O_n)`. By V0 the inputs `I_n` are distinct members of
`dom U_{n−1}`, so `Tot(U_{n−1} ∖ I_n) = Tot(U_{n−1}) − ΣR(U_{n−1}[I_n])` (subtraction is defined
because `ℛ` is cancellative and the summand is below the total). The new outpoints are fresh
(they contain `txid(tx_n)`, which is not yet in `dom U`, `[COMMIT]` A6), hence
`Tot(U_n) = Tot(U_{n−1}) − ΣR(in) + ΣR(O_n)`. By V2, `ΣR(O_n) − ΣR(in) = G_n − B_n`.
Therefore `Tot(U_n) + Burn_n = Tot(U_{n−1}) + Burn_{n−1} + G_n = Iss_{n−1} + G_n = Iss_n`. ∎

**Corollary C1 (I12, I13).** Splits and merges (`G = B = 0`) preserve `Tot` exactly; supports cannot
grow because `ΣR(O) = ΣR(in)` and `ℕ` has no negative elements. *Formal proof.*

**Corollary C2 (I2).** Immediate from V0 and `apply` removing `I`; this is exactly Bitcoin's
single-spend rule (A1). *Formal proof, given A1.*

**Corollary C3 (I9).** By V3, `|G_k|_d > 0` only if tx_k is a genesis for `d` or spends a baton of
`mint(d)`; baton units are conserved by T1 applied to domain `mint(d)` and are only created at the
genesis of `d`. Induction on the history gives a genesis for `d`. *Formal proof.*

**Proposition P1 (I4, composability).** V0–V4 depend on `U` only through `U[I]`. If `I_a ∩ I_b = ∅`
then `apply(U, tx_a)[I_b] = U[I_b]`, so validity of `tx_b` is unchanged; the final sets coincide.
*Formal proof.* Note this is precisely the property that makes per-UTXO *rate* limits fail
(`rate-limits.md`, Theorem T4): independent transactions cannot see one another.

**Proposition P2 (flow witness).** For one domain, `Σ_in r_i + g = Σ_out s_j + b` holds iff there
exists a non-negative integer matrix `F` (inputs ∪ {issuance} × outputs ∪ {burn}) with row sums `r_i`,
`g` and column sums `s_j`, `b`. *Formal proof:* the north-west-corner rule constructs `F` whenever the
totals agree; conversely summing `F` gives equal totals.
Consequence: **the total is a sufficient statistic** for conservation of a fungible domain.
A validator never needs the flow; only *scripts* that restrict *where* rights may go need it.

**Lemma L1 (double counting under per-input checks).** Suppose each input `i` is guarded by a
predicate that only inspects `tx` and its own amount `r_i`, of the form
"there exists an output `o` with `s_o ≥ r_i` and property `P`" (a *lower-bound existential check*,
as in naive amount-preserving covenants). Then for any `r_1 = r_2 = r > 0` there is a transaction
satisfying both predicates with `Σ_{o ⊨ P} s_o = r < 2r`; the remaining `r` is free to leave the
contract. Dually, if input `i` only checks an *upper bound per output* ("every output `o` of this class has
`s_o ≤ r_i`"), a single input of amount `r` admits two outputs of `r` each (inflation `2r`). *Formal proof:* the witness is the
transaction itself. Hence per-input checks need either (i) an **injective assignment**
`σ : inputs → outputs` with **summation** at each output (`s_o ≥ Σ_{σ(i)=o} r_i`) — this is the
"deferred check" pattern — or (ii) a **single** transaction-wide check executed once.
Bitcoin's own V1 rule is of kind (ii); the 2018 duplicate-input inflation bug (CVE-2018-17144)
is a historical instance of V0 being skipped, which breaks T1's step "inputs are distinct".

## 5. Complexity of validating V0–V4

With `n = |I| + |O|` and resource vectors represented as sorted arrays of `(domain, amount)` of
length `≤ s`:
- per-domain sums by k-way merge: `O(n·s·log n)` time, `O(n·s)` memory;
- issuance authorization: `O(|I| · s)` (scan for genesis outpoint / baton units);
- overflow checks: constant per addition (checked arithmetic, A4).
*Status: analytical bound; EXP-010 measures operation counts empirically.* This is `O(1)` per
transaction once `n` and `s` are capped by policy constants, which is what I7 requires.

## 6. Time

A transaction's claimed time `t` is proven only as a **lower bound** on real time: `CLTV`/`CSV`
check a stack value against `nLockTime`/`nSequence`, and the transaction cannot be mined before
its locktime `[CONS]`. Hence for any mined transaction, `t ≤ t_real`. A script can never learn an
upper bound on time. Every time-dependent rule in this repository must therefore be **monotone in
`t`**: claiming an earlier time may only reduce what a spender can do (see `rate-limits.md`).

## 7. Where `R` can live (charter §6)

| Option | Who checks V2 | Category | Notes |
|---|---|---|---|
| New consensus field / rule | every node | `[CONS]` | requires soft fork; analogous to Elements assets, CashTokens |
| Committed in Taproot leaf / output key | covenant script | `[SCRIPT]`+`[COMMIT]` | needs introspection of other outputs (CCV, CAT+CSFS, TXHASH); key path must be disabled (NUMS) |
| Witness-provided, unchecked | nobody | — | useless alone |
| Client-side validated off-chain | each recipient | `[OFFCHAIN]`+`[COMMIT]` | RGB/Taproot Assets style; Bitcoin enforces only single-use (I2) |

Which of these satisfies which invariant is the subject of `research/expressibility/`.
