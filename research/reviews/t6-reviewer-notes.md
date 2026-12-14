# Reviewer notes on T6, C6a, C6b (rate-limits.md §4)

Reviewer: independent critical review. Scope: `research/mathematical-model/rate-limits.md`
(§1, §4) and `scalar-model.md` §6 only; no other research files were read.
Labels: **proof**, **proof sketch**, **counterexample**, **conjecture**.

## 0. Verdict

- **T6 as stated is false.** It holds for schemes whose time conditions are only *absolute*
  (nLockTime / CLTV). It fails for any scheme that uses *relative* locks (BIP 68 / BIP 112) on
  a chain of budget transactions. The §1 premise "relative-lock ages only grow" is true for an
  output that is already confirmed. It is false for an output created by a transaction that is
  itself delayed: delaying the parent restarts the child's clock. (counterexample, §2.1)
- **C6a is correct** for rule RB, which stamps absolute claimed epochs. Both the bound and the
  tightness attack hold. (proof checked, §2.3)
- **C6b is correct only for token buckets whose refill is computed from differences of
  *absolute* claimed times.** A bucket refilled from *relative age* (CSV) does bound bursts by
  `B + r·L` in every window of `L` blocks, regardless of idle time. (counterexample to the
  general wording, plus proof sketch, §3.3)
- **The informal conclusion is false as worded.** "The charter's '0.1 BTC per period' cannot
  mean 'at most 0.1 BTC in any real period'" fails for periods measured in blocks. A singleton
  lineage with a CSV spacing rule enforces "≤ B in every window of D consecutive blocks". That
  is a sliding window, so it is stronger than a per-calendar-period bound, and it uses only
  deployed consensus (BIP 68/112), given a covenant or presigned chain that keeps the lineage
  singleton. (proof, §3.1)
- **O-T6 ("no new opcode can fix it … without an upper time bound") is wrong.** No upper time
  bound is needed. A lower bound on *elapsed* time between two confirmations is enough, and
  Bitcoin already provides one.
- **What does survive** is a weaker and correct statement: validity is closed under *forward
  translation of an execution suffix* (§4, T6′). This rules out calendar-aligned "reset"
  semantics in which the full B is usable at any point of each period. It does not rule out
  sliding-window semantics.

## 1. Consensus facts relied on (quoted from the primary sources)

BIP 68 (bitcoin/bips, bip-0068.mediawiki):
- "When the relative lock-time is block-based, it is interpreted as a minimum block-height
  constraint over the input's age."
- "a relative block lock-time n can be included n blocks after the mining date of the output it
  is spending"
- Pseudocode: `nMinHeight = std::max(nMinHeight, nCoinHeight + (int)(txin.nSequence & CTxIn::SEQUENCE_LOCKTIME_MASK) - 1);`
  and the transaction is rejected `if (lockPair.first >= block.nHeight || lockPair.second >= nBlockTime)`,
  with `nBlockTime = block.pprev->GetMedianTimePast()`.
  So a block-based input with value `n` is valid iff `height(spending block) ≥ height(coin) + n`.
  For `n ≥ 1` the parent and the child **cannot share a block**.
- "If the bit is set, the relative lock-time specifies a timespan in units of 512 seconds
  granularity." "The mining date of the output is equal to the median-time-past of the previous
  block which mined it."
- "a mask of 0x0000ffff MUST be applied to the sequence field". The value is 16 bits, so the
  maximum is 65535 blocks (about 455 days) or 65535·512 s (about 388 days).

BIP 112: CSV fails if "the top stack item is greater than the transaction input sequence (when
masked according to the BIP68)", or if the type flags differ, or if the transaction version is
below 2. The BIP's escrow example: "The clock does not start ticking until the payment to the
escrow address confirms."

BIP 113: lock-time is compared against "the median of the past 11 block's timestamps". The BIP
notes that time-based locks "will take approximately an hour longer to confirm".

Coinbase maturity (consensus): a coinbase output may be spent only 100 blocks after its block.
This is a second, built-in relative constraint that cannot be compressed into one block.

## 2. Step-by-step check of §1 and §4

### 2.1 §1 "Monotone time" premise and the T6 proof

Premise: "any transaction valid at real time s remains valid at every s' ≥ s (locktimes stay
satisfied; relative-lock ages only grow). Several dependent transactions may be mined in the
same block."

- Absolute part: correct. If `nLockTime ≤ height/MTP` at some point, it stays true later.
- Relative part: correct only **for a fixed confirmation height of the input**. An input's age
  is `height(spend) − height(parent)`. T6 moves *all* transactions to one block, which makes
  every in-lineage age equal to 0.
- "Several dependent transactions may be mined in the same block": true only when every
  in-chain relative lock has value 0.

**Counterexample to T6 (counterexample).** tx1 creates output `o` with script
`<D> OP_CSV OP_DROP <pk> OP_CHECKSIG`, where `D ≥ 1`. tx2 spends `o` (version 2, nSequence = D)
and withdraws `w`. Mined at heights `h` and `h + D`, both are valid. Mined together in one block
at any `τ`, tx2 is invalid because `height(coin) + D − 1 ≥ block.nHeight`. The conclusion "the
largest withdrawal achievable inside a single block equals the largest cumulative entitlement"
also fails. Example: with the spacing construction of §3.1, a single block can contain at most
one withdrawal (at most B), however long the lineage has been idle.

**Where the "claimed time" abstraction leaks.** A relative lock does not prove an absolute
claimed time `t`. It proves a lower bound on the *real elapsed time between two blocks*. That
is a two-point quantity, and the model in `scalar-model.md` §6 has no slot for it. The sentence
"Every time-dependent rule … must be monotone in t" is correct, but it misses this second kind
of time evidence.

### 2.2 `scalar-model.md` §6: `t ≤ t_real` `[CONS]`

- For height-based locks: exact (proof).
- For time-based locks: `t ≤ MTP(prev block)`. MTP is compared with timestamps that miners
  choose, and nodes reject timestamps more than about 2 h ahead of their adjusted clock. So
  `t ≤ t_real + ε` with ε of a few hours, assuming honest node clocks. It is not `[CONS]` against
  wall-clock time. This is a minor issue, but the label should be "≤ real time up to
  miner-timestamp skew".

### 2.3 C6a (RB is cumulative vesting)

- Bound (proof checked): for a transaction with claimed epoch `E ≤ E(τ)`, the inputs contribute
  `ρ_i + A_i(E(τ) − e_i) ≥ ρ'_i + A_i(E(τ) − E)`. The outputs contribute
  `ρ_j + A_j(E(τ) − E)`. Rules 3 and 4 then give a decrease of at least `w`. `E ≤ E(τ)` holds
  because claimed time ≤ real time (height locks). The argument also needs `ρ_0 ≤ A_0`, which
  is implicit.
- Tightness (proof): the stepping attack uses only CLTV/nLockTime values ≤ the current
  height/MTP. RB rule 1 allows non-decreasing claims. No relative locks are involved, so the
  restricted form of T6 (absolute-only, §4) applies and all steps fit in one block.
- Caveat: C6a cites T6 for the one-block claim. Only the absolute-only form of T6 is needed,
  and that form is true.

### 2.4 C6b (token buckets)

- True (proof sketch) for a bucket that stores a stamp `t_prev` (an absolute claimed time) and
  refills `r·(t − t_prev)` with `t` proven by CLTV. Both stamps can be stale, so `t − t_prev` is
  *not* a lower bound on real elapsed time between the two spends. Same-block stepping works.
- False for a bucket that refills from relative age. See §3.3.

## 3. Constructions considered

Notation: heights are integers. A *window of D blocks* is `[a, a + D − 1]` for any `a`
(sliding). A *calendar window* is `[kD, (k + 1)D − 1]`. `w_i` is the value leaving the lineage
in the i-th withdrawal, mined at height `h_i`.

### 3.1 Singleton lineage with fixed spacing (CSV D, per-transaction cap B)

Rule: the budget UTXO `u` can be spent (other than by the cold treasury key) only by a
transaction that (i) has `nSequence ≥ D` on input `u` (block type, `D ≥ 1`), (ii) creates
**exactly one** budget output carrying the same rule, and (iii) sends at most `B` out of the
lineage.

**Claim (proof).** In every valid chain, every window of D consecutive blocks contains
withdrawals totalling ≤ B.

Proof. The lineage is a single path `u_0 → u_1 → …`. `u_i` is created in the block of the i-th
budget transaction, at height `h_i`. By BIP 68, `h_{i+1} ≥ h_i + D`. If two budget transactions
fell in one window `[a, a + D − 1]`, their heights would differ by at most `D − 1`, which is a
contradiction. So each window holds at most one budget transaction, and therefore at most B. ∎

Corollaries (proof):
- Calendar windows are particular sliding windows, so the bound is ≤ B per calendar period too.
- Reorgs: the property is a validity property of each chain. Every chain the network may
  converge to satisfies it. Re-mining after a reorg must again respect `h_{i+1} ≥ h_i + D`.
- Same-block chains are impossible by the BIP 68 arithmetic above.
- Idle time gives no carryover: after 10 idle periods the next window still allows one
  transaction and at most B.

Cost: liveness. Once B has been withdrawn at height h, nothing more is possible until `h + D`,
even if a calendar boundary is crossed. This is a property of sliding-window semantics, not a
defect.

**Realizability.**
- (a) CTV (BIP 119, proposed): CTV commits to nSequence and to the outputs, so a template DAG
  enforces (i)–(iii). Value amounts must be discretized, for example withdrawals in units of
  `B/k`. The DAG is acyclic because the remaining stock strictly decreases. Size is about
  `(stock/unit) · k` templates.
- (b) Presigned chain with a deleted N-of-N key: the same DAG, available today. It trusts that
  the key was deleted at setup, not a runtime coordinator.
- (c) A recursive covenant (CCV, OP_VAULT-like, CAT + CSFS, TXHASH) enforcing a single
  continuation output plus CSV.

In every variant the singleton property is what defeats T4-style fragmentation.

**Patch to RB (proof).** RB plus a mandatory `CSV ≥ T` on every budget spend, with a singleton
lineage, also gives ≤ A per sliding window of T blocks. By the same argument, at most one budget
transaction fits in any window, and each withdraws ≤ ρ' ≤ A.

### 3.2 Delay proportional to amount (variable spacing)

- *Pre-delay* (the spend withdrawing `w` must have `CSV ≥ ⌈wD/B⌉`), with no per-transaction cap.
  **Counterexample:** after `n·D` idle blocks the age is `nD`, so a single transaction can
  withdraw `nB`. Pre-delays accumulate exactly like vesting.
- *Post-delay* (the new budget UTXO commits to the CSV `⌈w_i D/B⌉` for its next spend), with a
  per-transaction cap B. In a window holding transactions `k..m`:
  `Σ_{i=k}^{m−1} w_i ≤ (B/D)(h_m − h_k) ≤ B(D − 1)/D`, plus `w_m ≤ B`. The total is
  `< 2B` (proof). The bound 2B is approached (counterexample to "≤ B"): withdraw ε, wait, then
  `B − ε`, then B at the earliest allowed height.
- Scaling the parameters (cap `B/2`, rate `B/(2D)`) gives ≤ B per window (proof, same
  inequality).

### 3.3 Token bucket refilled by relative age (single or split lineage)

State per budget UTXO: capacity `c_u`, rate `r_u` (per block), balance `b_u`. A spend of `u`
declares an age `a_u` and enforces it with `<a_u> CSV`, so the real age is ≥ `a_u`.
Under-declaring only hurts the spender. The refreshed balance is
`b̂_u = min(c_u, b_u + r_u·a_u)`. Transaction rule:
`Σ_out c_j ≤ Σ_in c_i`, `Σ_out r_j ≤ Σ_in r_i`, `w + Σ_out b_j ≤ Σ_in b̂_i`, and `b_j ≤ c_j`.

**Claim (proof sketch).** If the root has `(c, r)`, then for every window of `L` consecutive
blocks the total withdrawn is ≤ `c + r·L`, for split and merged lineages alike.

Sketch. Define `Φ(h) = Σ_{live u} min(c_u, b_u + r_u·(h − h_u))`. Between blocks, Φ grows by at
most `Σ_live r_u ≤ r` per block. At a transaction in block h, each input contributes
`min(c_i, b_i + r_i(h − h_i)) ≥ b̂_i`, since `a_i ≤ h − h_i` by BIP 68. Outputs contribute
`b_j` (age 0). So Φ drops by at least `w`. Also `Φ ≤ Σ c_u ≤ c` at all times. Over the window
`[s, s + L]`, the total `w ≤ Φ(s) + r·L ≤ c + r·L`. ∎

The bound does not depend on idle time, so this counterexamples C6b's general wording. With
`c + rD ≤ B` the bucket enforces ≤ B per D-block sliding window. Splitting is safe because
`(c, r)` is conserved and partitioned, which is consistent with T4. Merging only loses refill,
since the output age resets.

Expressibility: needs cross-input amount introspection and multiplication `r·a`. Bitcoin Script
has no OP_MUL, so this needs a lookup leaf per age bucket, a CAT-class covenant, or Simplicity.
The single-lineage, discretized version fits in the CTV/presigned DAG of §3.1.

### 3.4 Split lineages without a conserved rate

With a per-UTXO spacing rule and free splitting, the T4 corollary applies unchanged
(counterexample): k children each withdraw B in the same block. Relative locks do not help
unless the lineage is singleton or the rate is partitioned (§3.3).

### 3.5 Calendar-aligned reset semantics

Policy P_cal: "≤ B in each calendar window `[kD, (k + 1)D − 1]`, and from any idle state the
full B is withdrawable at any height". See §4: no locally enforced scheme achieves both
(proof). A sliding window achieves the safety half only.

### 3.6 Wall-clock periods (time-based relative locks)

Time-based CSV bounds `MTP(prev of spend block) − MTP(prev of coin block)`. Miners control
timestamps. They can keep the timestamps of the coin's block low (only `> MTP` is required) and
push the spend's up to about +2 h. A colluding majority can therefore compress time-based
relative locks. Under honest-majority timestamps the error is a few hours, so the windows are
enforced only up to that skew (proof sketch; the skew bound under adversarial miners is left as
a **conjecture**: unbounded lag is possible in principle via timestamp manipulation, so the
guarantee is `[ECON]`/honest-miner, not `[CONS]`). Block-denominated windows are exact `[CONS]`,
but D blocks is not a fixed wall-clock duration because of hashrate drift between difficulty
retargets.

## 4. The strongest statements I believe are true

**T6-abs (proof).** If every time condition of a scheme is an absolute lower bound (nLockTime,
CLTV, coinbase maturity aside) and the in-lineage relative locks are all 0, then any sequence
valid at its own heights is valid in a single block at any height ≥ max lock. C6a and the
absolute-stamp case of C6b follow.

**T6′, shift invariance (proof sketch).** For any valid chain, take a suffix of a lineage's
transactions. Mining all of them Δ ≥ 0 blocks later, preserving their relative spacing (and
respecting each block's own content constraints), is valid. Reasons: absolute locks stay
satisfied; in-suffix ages are unchanged; ages of outputs created before the suffix only grow.
Every locally enforceable withdrawal policy is therefore closed under forward suffix shifts.

**Corollary (proof sketch).** No scheme guarantees both
(safety) ≤ B in every calendar window and (liveness) "after idling, B is withdrawable in the
last block of window k and again B in the first block of window k + 1". Shifting that suffix
by one block puts 2B in window k + 1. Calendar-reset semantics with full availability is
impossible. This is the defensible core of the informal conclusion.

**Positive theorem (proof, §3.1 and §3.3).** With a singleton lineage, or with a lineage whose
capacity and rate are conserved and partitioned, block-relative locks (BIP 68/112) enforce
"total withdrawals in **every** window of L consecutive blocks ≤ c + r·L". In particular they
enforce ≤ B per sliding D-block window (`c + rD ≤ B`, or spacing D with cap B). Assumptions:
- the budget UTXO has no spend path other than the covenant/presigned transitions and the cold
  key;
- height-based locks;
- `D ≤ 65535` blocks per hop (longer periods need multi-hop or vesting);
- validity holds per chain, so it survives reorgs.

**Suggested rewording of the charter consequence.** "0.1 BTC per period" can be enforced
coordinator-free and oracle-free as **≤ 0.1 BTC in every window of D consecutive blocks**
(sliding, no carryover). It cannot be enforced as calendar-reset with full per-period
availability. Wall-clock periods are enforceable only up to miner timestamp skew. Absolute-time
designs (RB, absolute-stamp buckets) inherently vest with unlimited carryover (C6a).

## 5. Open items

1. Formalize the two-point time model: transactions carry absolute lower bounds *and* pairwise
   elapsed-time lower bounds. Re-prove T5/C6a and §3.3 inside it, and add the §3.1 spacing
   construction to the bounded checks and EXP-005 as a positive control. (open)
2. Tight optimum: among shift-invariant policies with sliding bound B per D blocks, the maximum
   long-run throughput is `B/D`. This is achieved by spacing with cap B (§3.1), so the token
   bucket's c/r split only trades burst against smoothness. (conjecture: spacing is optimal for
   both throughput and worst-case burst)
3. Expressibility of §3.3 with split lineages in currently proposed opcodes: arithmetic,
   cross-input introspection, and the 16-bit CSV cap for long periods. (open)
4. Adversarial-miner bound for time-based relative locks (§3.6). (conjecture: no `[CONS]`
   bound against a majority coalition)
5. Interaction with the cold-key sweep and fee bumping. CPFP on the withdrawal output is
   harmless. An anchor on the budget output must not create a non-CSV spend path of the budget
   UTXO. (proof sketch needed)
6. O-T6 and the Nakamoto/OP_BLOCKNUMBER discussion concern *upper* bounds and expiry. They do
   not bear on sliding-window rate limits, so the text should be decoupled from them.
