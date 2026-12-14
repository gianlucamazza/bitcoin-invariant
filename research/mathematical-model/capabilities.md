# Formal model II — graded rights, delegation and attenuation

Status: definitions and Theorem T2/T3 for cycle 1. Builds on `scalar-model.md`.

## 1. Motivation

Charter §8.2: a principal holding 1,000,000 sat of spending authority delegates 400k / 350k / 250k
to operators A, B, C, who may delegate further. Delegated authority is usually *qualified*: it
expires, it may only pay certain destinations, it may not re-delegate. Splitting must never
multiply authority (I12) and delegation must never *upgrade* a qualifier (I3).

## 2. Graded resources

Fix, per domain, a finite **poset of qualifiers** `(Q, ⊑)`; `q ⊑ p` reads "`q` is at most as
powerful as `p`". Examples:
- *expiry*: `Q = {heights}`, `q ⊑ p ⇔ q ≤ p` (a chain);
- *destination whitelist*: `Q = 𝒫(Dest)`, `⊑ = ⊆` (a Boolean lattice);
- *CashTokens-like capability*: `none ⊑ mutable ⊑ minting` (a chain of length 3);
- products of the above, ordered componentwise (e.g. `(expiry, whitelist, may_redelegate)`).

A **graded resource vector** is `r ∈ ℕ^(Q)`: `r(q)` units at qualifier `q`. Units are fungible
*within* a qualifier and may **move down** the order: one unit at `p` can become one unit at any
`q ⊑ p` (attenuation), never up.

**Transition rule (V2-graded).** A transaction with input vector `a = Σ_in r` and output vector
`b = Σ_out r` (no issuance in this section) is valid iff there exists a *downward flow*:
a matrix `F ∈ ℕ^{Q×Q}` with `F(p, q) > 0 ⇒ q ⊑ p`, row sums `≤ a(p)` (surplus is burned) and
column sums `= b(q)`.

## 3. Results

**Theorem T2 (up-set characterization of attenuation).** A downward flow from `a` to `b` exists
iff for every **up-set** `U ⊆ Q` (`p ∈ U ∧ p ⊑ p' ⇒ p' ∈ U`):

    b(U) ≤ a(U)          where x(U) = Σ_{q∈U} x(q).

*Status: formal proof (classical; an instance of the Gale / Hall supply–demand theorem).*

Proof. (⇒) Units counted in `b(U)` arrive at qualifiers in `U`; each comes from some `p ⊒ q ∈ U`,
so `p ∈ U` because `U` is an up-set; hence `b(U) ≤ a(U)`.
(⇐) Build the bipartite network: source → `p` (capacity `a(p)`), `p → q` (∞) for `q ⊑ p`,
`q` → sink (capacity `b(q)`). By max-flow/min-cut (Hall/Gale), a flow saturating all `b(q)` exists
iff for every demand set `T`, `b(T) ≤ a(N(T))` with `N(T) = ↑T = {p : ∃q∈T, q ⊑ p}`.
Since `T ⊆ ↑T` and `b ≥ 0`, the hardest constraints are `T = U` an up-set (`N(U) = U`); so the
up-set inequalities suffice. Integrality of max-flow gives integer `F`. ∎

Interpretation: **attenuation is conservation over up-sets.** "Total authority at or above
any level never increases." For a chain `q_1 ⊑ … ⊑ q_m`, up-sets are suffixes and T2 reduces to
`m` suffix-sum inequalities — exactly a dominance ("majorization-like") check.

**Corollary (I12/I13 for graded rights).** Splits and merges that do not attenuate satisfy all
up-set inequalities with equality. Merging two rights with qualifiers `p, p'` into one output
whose qualifier must be single forces `q ⊑ p` and `q ⊑ p'` — i.e. at best the **meet** `p ⊓ p'`
(when it exists). *Formal proof.* Merge safety therefore costs precision: "merging an
expiring budget with a non-expiring one yields an expiring budget."

**Theorem T3 (verification complexity).** Let `k = |supp a| + |supp b|`.
1. Chains: `O(k log k)` (sort, suffix sums). *Formal proof (algorithmic).*
2. Products of `c` chains (e.g. expiry × amount-limit levels): checking all up-sets directly is
   exponential in general, but the max-flow formulation is polynomial: `O(k^3)` with a generic
   max-flow algorithm on `≤ 2k + 2` nodes and `≤ k^2` arcs. *Analytical bound.*
3. Arbitrary posets given by an `O(1)` comparison oracle: same polynomial bound via max-flow.
Implication for consensus design (H3/H5): a primitive that must accept *arbitrary* qualifier
posets inherits super-linear validation; restricting to chains (or to totally ordered
expiry + a fixed small lattice) keeps it linear-logarithmic.

## 4. Non-fungible capabilities with fan-out

CashTokens-style capabilities are not graded *amounts* but *tokens* with a **fan-out bound**
`k(p) ∈ ℕ ∪ {∞}`: one input capability at level `p` may justify up to `k(p)` output capabilities,
each at a level `⊑ p` (e.g. `k(minting) = ∞`, `k(mutable) = 1`, `k(none) = 1` with `q = p` only).
Validity is a **bipartite b-matching** feasibility problem — polynomial (max-flow) — and reduces to
T2 when all `k(p) = 1` (each token is then a unit of a graded resource).
A capability with `k(p) = ∞` is *duplicable authority*: conservation of authority does not hold for
it, by design; it must be treated like issuance authority (I9) and protected by being itself
non-duplicable (a baton in a conserved domain).

## 5. Delegation tree of §8.2

Principal: `a = 1,000,000 @ (expiry=∞, redelegate=yes)`. Delegation is a transaction splitting `a`
into outputs `400k @ q_A`, `350k @ q_B`, `250k @ q_C` with `q_X ⊑ (∞, yes)`. T1 gives
`Σ = 1,000,000` forever after (no issuance); T2 forbids any descendant of A from holding authority
at a qualifier not below `q_A` unless merged with units from elsewhere that are themselves
sufficiently high. **Revocation is not expressible** in this model: once units leave the
principal's UTXO, no transaction the principal signs alone can touch them (I5). Revocation needs
either (i) a principal key in every descendant's spending condition (script-level, `[SCRIPT]`), or
(ii) expiry (time-bounded authority — monotone in claimed time, `scalar-model.md` §6).
See `operations.md`.
