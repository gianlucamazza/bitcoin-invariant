# Formal model V — renewable capacity under split and merge (cycle 2)

Status: 2026-12-15. Code: `src/bitcoin_invariant/temporal/renewal.py` (rule RR),
`temporal/spacing.py` (rule ES). Experiments: EXP-016. Machine checks: `formal/z3/temporal.py`.

## 1. Objects

A renewable budget UTXO is `R = (value, tokens, rate, cap, created, domain)`, all integers.
Allowance is held in **scaled units**: 1 sat = `den` units, so a rate of `r` units per block is
`r/den` sat per block without fractions (no floating point; charter rule).
`created` is the confirmation height of the UTXO — exactly what BIP 68 measures relative locks
from. The UTXO's **refill at height `t`** is

    τ(R, t) = min(cap, tokens + rate · (t − created))

and a script can only *prove a lower bound* `g ≤ t − created` on its age (CSV with value `g`).

## 2. Rule RR (relative-age renewal)

A transaction at height `t` with inputs `I`, outputs `O`, withdrawal `w` sat is valid iff
1. one resource domain;
2. each input's claimed age `g_i ≤ t − created_i` (enforced by CSV `g_i`);
3. `Σ_O rate ≤ Σ_I rate`, `Σ_O cap ≤ Σ_I cap`, `Σ_O value + w ≤ Σ_I value`;
4. `tokens_o ≤ cap_o` for each output;
5. `Σ_O tokens + den·w ≤ Σ_I min(cap_i, tokens_i + rate_i · g_i)`;
6. every output has `created = t` (**reset on merge**: BIP 68 measures from the new confirmation).

## 3. Theorem T7 (arrival-curve bound)

*For every execution of rule RR from a root `(C, R)` with `tokens ≤ C`, and all heights `x ≤ y`:*

    den · W([x, y]) ≤ C + R · (y − x)

Proof. Potential `Φ(t) = Σ_{live u} τ(u, t)`.
(i) *Step:* a transaction at `t` satisfies `Σ_O τ(o, t) + den·w ≤ Σ_I τ(i, t)` — outputs have age 0,
so `τ(o,t) = min(cap_o, tokens_o) = tokens_o`; by (5) and `g_i ≤ t − created_i` with monotonicity
of `τ` in age. Z3-checked for every arity 1..3 × 1..3 over unbounded integers.
(ii) *Growth:* `τ(u, t + d) ≤ τ(u, t) + rate_u · d` (Z3-checked), so with rates conserved
`Φ(t + d) ≤ Φ(t) + R·d` between transactions.
(iii) `0 ≤ Φ(t) ≤ Σ_u cap_u ≤ C` at every `t`, since `τ ≤ cap` and caps are conserved.
Summing (i) over transactions in
`[x, y]` and (ii) over gaps: `den·W([x,y]) ≤ Φ(x⁻) + R·(y − x) − Φ(y) ≤ C + R·(y − x)`. ∎
*Status: proof (pen and paper), with machine-checked step lemmas for bounded arity.*

In network-calculus terms the withdrawal process has the affine arrival curve `γ_{R/den, C/den}`
(Le Boudec & Thiran Prop. 1.2.3). The result is the token-bucket conformance property, transported
to a forest of UTXOs; the new ingredient is only that conserving `rate` and `cap` across splits and
resetting age on every output makes the sum of buckets behave as one bucket. This corrects C6b's
general wording: capacity **does** bound bursts when refill is measured by relative age.

## 4. Theorem T8′ (escrowed spacing) — rule ES

Simpler variant without tokens: authority `b` conserved across splits/merges, and a withdrawal of
`w ≤ Σ b_in` requires every input to have matured `D` blocks. Then `W([x, x+D−1]) ≤ b_root` for all
`x`. Proof in `temporal-semantics.md` §3. Tested by property tests and bounded exhaustive
enumeration of all split/merge/withdraw interleavings (≤ 3 transactions, total ≤ 3, D ≤ 3).

## 5. What fails (minimal counterexamples, EXP-016 and Z3)

| Variant | Result | Minimal counterexample |
|---|---|---|
| exact arithmetic, reset-on-merge | **safe** (T7); 0 excess in 600 random runs, 11,689 withdrawals; no counterexample in exhaustive tiny search | — |
| **ceil** rounding of refill | **unsafe** | one UTXO, `den=2`, `cap=2` (1 sat), `rate=1` (½ sat/block): withdraw 1 sat at h=0, 1 sat at h=1 → 2 sat > 1.5 sat bound (EXP-016 `ceil_witness`; Z3 minimal SAT witness `den=2,R=1,C=2,w0=1,w1=1` (same scenario)). Random runs: max excess 1,052 scaled units |
| floor rounding of refill | **safe** — floor-valid ⇒ exact-valid (Z3: floor allowance ≤ exact allowance, arity 1..3), so T7 applies; 0 excess observed | — (pre-registered as open; now resolved analytically) |
| **inherit-oldest** age on merge | **unsafe** | two half-buckets; A withdraws its full refill at h, its successor A′ is merged with idle B, the merged output inherits B's creation height 0 and is spent at once: 200 sat in one block vs 100 sat bound (EXP-016 `merge_age_witness`); exhaustive tiny search: `den=2`, children `(0,0,0)` and `(1,2,0)`, excess 2 units |
| rate/cap not conserved on split | unsafe (T4, cycle 1) | rejected by rule RR (unit test) |

Floor note. Floor loses up to `den − 1` units per refill per UTXO; under splits this is *lost*
capacity (safe) rather than amplification. Exact scaled units avoid both effects when `den` is
chosen so that `rate·age` is integral — always true in scaled units, since RR never divides.

## 6. Epoch boundaries, delayed confirmation, long inactivity

- **Epoch boundaries:** RR has no epochs; there is nothing to straddle. Calendar epochs cannot be
  enforced exactly anyway (C-cal).
- **Delayed confirmation:** delaying a transaction only lowers the refill its outputs can claim
  later (their age restarts later); Lemma S1 shows delays preserve admissibility and T7 holds for
  every admissible schedule.
- **Long inactivity:** refill saturates at `cap`; EXP-016 gaps up to 50,000 blocks.
- **Partial consumption:** unused tokens carry to outputs but stay `≤ cap` (rule 4).
- **Unequal allocation / reallocation:** any partition of rate and cap is allowed; reallocation
  between holders requires a transaction spending both UTXOs (joint) — see
  `coordination-trilemma.md`.

## 7. Static rate vs dynamically transferable capacity

Fixed-rate allocation (rates fixed at split) is P1-safe and coordination-free (each child renews
alone). Transferring capacity is another RR transaction spending the donor's UTXO, which the donor
must authorize: allowed, safe, but not unilateral. "Borrowing" idle capacity *without* spending the
donor's UTXO is unsafe (EXP-017 `unsafe-reference-read`).

## 8. Expressibility caveat

Rule RR needs, in script: per-input amount/state introspection, multiplication `rate·g`, min,
summation across inputs, and forcing output scripts. No deployed or Draft Bitcoin proposal alone
provides amount introspection (see `research/expressibility/ccv-comparison.md`). T7 is therefore a
statement about an **abstract** rule, not about a deployable script today.
