# Independent review of Theorem T6 (cycle 2)

Date: 2026-12-15. Subject: `research/mathematical-model/rate-limits.md` §4 (T6, C6a, C6b, O-T6)
and `scalar-model.md` §6, as committed in cycle 1 (commit `a86ac79`).

Procedure. Two independent lines of review were run in parallel and compared afterwards:
1. A reviewer agent was given **only** `rate-limits.md` §1/§4, `scalar-model.md` §6 and the BIP 68,
   BIP 112 primary texts, with the instruction to try to disprove the strongest form of T6. Its notes
   are kept verbatim in `t6-reviewer-notes.md`.
2. The project's own re-analysis (`research/mathematical-model/temporal-semantics.md`), followed by
   pre-registered experiments (H11–H13, commit `b44873f`, before any run) and mechanical checks.

Both lines reached the same verdict independently. Agreement between two analyses by language
models is not proof; the mechanical checks and the proofs below are the evidence.

## 1. Verdict

| Item | Verdict | Evidence label |
|---|---|---|
| T6 as stated ("valid at claimed times ⇒ valid all in one block") | **False** for any scheme using relative locks (BIP 68/112) with `n ≥ 1` on a dependent chain | counterexample (formal); Z3 sanity witness; EXP-015 `T6_compression_blocked_by_CSV` |
| T6 restricted to absolute-only time conditions (T6a) | **Correct** | formal proof (`temporal-semantics.md` Lemma S3) |
| C6a (RB is cumulative vesting) | **Correct** — RB stamps absolute claimed epochs | proof re-checked; EXP-015 reproduces `100·(n+1)` in one block |
| C6b (token-bucket capacity does not bound bursts) | **Correct only for buckets refilled from absolute timestamps**; false for buckets refilled by relative age | proof sketch + EXP-016 + Z3 step lemma |
| Informal conclusion "'0.1 BTC per period' cannot mean any real period" | **False as worded** for periods measured in blocks; true for calendar-aligned reset semantics | T8 (formal proof), Corollary C-cal (formal proof) |
| O-T6 "no new opcode can fix it without an upper time bound" | **False** — a lower bound on *elapsed* time suffices, and BIP 68/112 already provide one | T8 |

## 2. The error

The T6 proof contains two steps:
(a) "each transaction's validity conditions on time are lower bounds that remain satisfied at τ";
(b) "chained transactions may share a block".

(a) is true for **absolute** lower bounds. For a relative lock the lower bound is `h(x) ≥ h(o) + n`
where `h(o)` is the confirmation height of the spent output — a *moving* reference point. Moving
the parent to `τ` moves `h(o)` to `τ` and the child's bound to `τ + n`. (b) is false whenever
`n ≥ 1` (BIP 68 pseudocode `nMinHeight = nCoinHeight + n − 1`, reject if `≥ block.nHeight`).
The cycle-1 time model (`scalar-model.md` §6) said "relative-lock ages only grow", which is true
only for an output whose own confirmation is fixed; it had no representation of the evidence a
relative lock actually supplies: a lower bound on elapsed blocks between two confirmations.

Minimal counterexample. `tx1` creates the budget successor `o` with script `<D> CSV …`; `tx2`
spends `o` and withdraws. Each is valid at its own height; no schedule places both in one block.

## 3. Disproving the strongest form

Strongest reading of T6 / O-T6: *no Bitcoin construction without an oracle, coordinator or upper
time bound can prevent unused allowance from accumulating.* Refuted by T8: a serialized lineage
with CSV `D` per withdrawal and cap `B` withdraws `≤ B` in **every** window of `D` consecutive
heights, after any idle period (EXP-015: idles 0…100,000 blocks, 2,000 random adversarial
schedules, exhaustive enumeration B=2/D=3/horizon 10 — max window always `≤ B`; Z3 for chains of
2–6 withdrawals; Lean draft unchecked). The charter warning "do not infer that the absence of an
upper time bound implies the impossibility of every non-accumulating rate limit" is exactly the
inference cycle 1 made.

What does survive (T6b, `temporal-semantics.md`): admissible schedules are closed under uniform
shifts and subtree delays. Consequence (Corollary C-cal): calendar-aligned *reset* semantics, where
the full `B` must be available at any point of each period, are not enforceable; the enforceable
notion is a sliding window / arrival curve. Mechanisms are classified in `temporal-semantics.md` §4.

## 4. Which T6 assumption is violated

T6 assumed **time-monotone validity** in the sense "if `x` is valid at `t`, it is valid at every
`t' ≥ t` regardless of what else moves". Relative locks violate it: validity of `x` at `t'`
depends on its parent's height, so it is monotone only *jointly* (Lemma S1: delay a transaction
together with all its descendants). The correct closure class is "subtree delay", not
"compression".

## 5. Was any of this already known?

Yes, the mechanism is folklore (`research/prior-art/transaction-expiry.md` Part C):
ZmnSCPxj (bitcoin-dev, 2021-08-13) stated that the `nSequence` version "limits a maximum value
spendable per any window of the relative timelock you select", contrasting it with `nLockTime`;
Sanders (2023), Rubin's Sapio `VaultTwo` (2021) and MCCV (Delving, 2026) use relative delays
between withdrawals. Cycle 1 missed this prior art. What the sources do not contain (searched, not
exhaustive): an explicit non-accumulation theorem, the closure-class characterization (S1–S4,
T6a/T6b), or the split-lineage results T7/T8′. Minimum spacing as an arrival-curve regulator is
standard network calculus (Le Boudec & Thiran, Prop. 1.2.1; sporadic servers, Sprunt et al. 1989).

## 6. Correction policy applied

- `rate-limits.md` §4 text is **kept unchanged**; a dated correction notice and T6 v2 are appended
  (§6 of that file).
- H6(b) in the registry ("falsified for real-time windows") is amended: falsified for calendar
  reset windows and absolute-time designs only; H11 supported.
- No experiment result or negative result was deleted.
