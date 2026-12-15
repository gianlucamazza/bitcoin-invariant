# Independent review: CCV amount expressibility (Task A) and Bitcoin time semantics (Task B)

Date: 2026-12-15. Reviewer: independent agent review (language model), commissioned in cycle 2.
Status: **analytical**. Nothing here was executed against an interpreter or on regtest. The
arguments are written for checking by hand or by later mechanization. Agreement with the repo's
own analysis is not evidence of correctness.

Procedure. BIP 443 and the time-related BIPs and Bitcoin Core sources were read from primary
sources first. The repo's `research/expressibility/ccv-comparison.md` was read only after the
Task A answers below had been written (§A.9 is the comparison).

## Sources (all accessed 2026-12-15)

| Id | Source | Notes |
|---|---|---|
| [443] | https://raw.githubusercontent.com/bitcoin/bips/master/bip-0443.mediawiki | Header: `Status: Draft`, `Assigned: 2025-05-08`. The latest commit touching the file is `24e96e87` (2026-01-12), per the GitHub API. |
| [PR32080] | https://github.com/bitcoin/bitcoin/pull/32080, read with `gh pr diff` | State **CLOSED** (closed 2025-10-22). The last comments say the work moved to Bitcoin Inquisition PR #102, which I did **not** read. |
| [68] [112] [113] [65] [119] | `https://raw.githubusercontent.com/bitcoin/bips/master/bip-00NN.mediawiki` | bips `master` at about `c1adae92`. |
| [346] | https://raw.githubusercontent.com/bitcoin/bips/master/bip-0346.md | Header: `Status: Draft`. Only the excerpts quoted below were read. |
| [Core] | `https://raw.githubusercontent.com/bitcoin/bitcoin/master/src/<file>` | `consensus/tx_verify.cpp`, `consensus/consensus.h`, `consensus/tx_check.cpp`, `validation.cpp`, `chain.h`, `script/script.h`, `script/interpreter.cpp`, `policy/policy.h`, `primitives/transaction.h`. Master was `9cbb3132` (2026-12-14) when fetched. That the downloaded bytes match this commit exactly is **Unverified**. Line numbers below refer to these downloads. |

Not read, so nothing here relies on them: Ingala's MATT mailing-list posts, the Inquisition
implementation, and BIP 54 (consensus cleanup).

---

# Task A — what monetary predicates CCV alone can express

## A.0 The amount semantics, verbatim

[443] §Output amounts:

> * ''default'': the residual amount of the current input must be preserved in the output (aggregate across the inputs that specify the output);
> * ''ignore'': the output amount is ignored.
> * ''deduct'': the amount of the checked output is subtracted from the amount of the current input (the residual amount is then available for further checks);

> '''Remark:''' validation fails if the amount of an output is checked with both the ''default'' and the ''deduct'' logic
> in the same transaction, or multiple times with the ''deduct'' logic.

> '''Remark:''' it is allowed for multiple inputs to check the same output with the ''default'' logic.

> Note that the ''deduct'' semantic does not allow to check the exact amount of its output. Therefore, in contracts using
> a scheme similar to figure 3 or 4 above, amounts should be constrained either with a signature, or with future
> introspection opcodes that allow fixing the amount. In lack of that, amounts would be malleable.

[443] §Specification, the normative pseudocode. The state is transaction-wide: `output_min_amount`,
`output_checked_default` and `output_checked_deduct` are created once per transaction, and
`residual_input_amount = inputs[this_input_index].amount` is set once per input. The amount part:

```python
  if mode == CCV_MODE_CHECK_OUTPUT:
    # default amount semantic
    if output_checked_deduct[index]:
      return fail()

    output_min_amount[index] += residual_input_amount
    residual_input_amount = 0

    if outputs[index].amount < output_min_amount[index]:
      return fail()

    output_checked_default[index] = True
  elif mode == CCV_MODE_CHECK_OUTPUT_DEDUCT_AMOUNT:
    # 'deduct' amount semantic
    if residual_input_amount < outputs[index].amount:
      return fail()

    if output_checked_default[index] or output_checked_deduct[index]:
      return fail()

    residual_input_amount = residual_input_amount - outputs[index].amount
    output_checked_deduct[index] = True

  stack.pop(5)  # drop all 5 stack elements
```

Other parts of the spec that matter here:

- > Any other value of the <code><mode></code> makes the opcode succeed validation immediately for the current input

  So `mode` **must** be hard-coded in the script. If the witness supplies it, the spender picks
  mode 3 and the input succeeds with no checks at all.
- The output check is `target_script != P2TR(final_key)`. A CCV-checked output is therefore always
  a segwit v1 (P2TR) output.

[PR32080] implements the same logic with `m_ccv_output_min_amount`, `m_ccv_output_checked_default`
and `m_ccv_output_checked_deduct`, held under a mutex in a per-transaction
`TransactionExecutionData`. One difference: it sets the deduct flag before comparing amounts. The
observable result is the same, because both paths fail. The PR is closed, so the authoritative
implementation now lives elsewhere (Unverified).

## A.1 Lemmas

**L1 (scripts cannot read amounts).** In tapscript extended by CCV, the stack never holds a value
that depends on any input or output amount. *Proof (relative to [443] and the [Core] interpreter;
not mechanized):*

- CCV either fails or runs `stack.pop(5)` and pushes nothing.
- Tapscript `CHECKSIG`/`CHECKSIGADD` push a result equal to `success = !sig.empty();`
  ([Core] `interpreter.cpp` `EvalChecksigTapscript`), and a non-empty invalid signature fails the
  script.
- In `interpreter.cpp`, amounts (`nValue`, `amount`, `m_spent_outputs`) appear only in sighash
  computation (checked by grep at lines 1385–1722).
- CLTV and CSV read `nLockTime` and `nSequence`, never amounts.

So for a fixed witness the execution trace does not depend on amounts. Amounts can only turn a
success into a failure.

**L2 (shape of the constraints).** Fix the spend path π (leaf plus witness, chosen by the spender).
The amount condition CCV imposes is a conjunction of:

- (D) for each output `j` that some input default-checks: `amt(o_j) ≥ Σ_{i∈I_j} ρ_{i,j}`. Here
  `ρ_{i,j}` is input `i`'s residual at its default check of `j`: `a_i − Σ(outputs i deducted
  earlier)` for `i`'s first default check, and 0 for any later one.
- (U) for each input `i`, the running sum of its deducted outputs is at most `a_i`. A deduct after
  `i`'s first default check therefore forces that output to be **exactly 0**.
- (X) exclusivity: no output is both default-checked and deduct-checked, and no output is deducted
  twice.

Every constraint is a homogeneous linear inequality with coefficients in {−1, 0, 1}, so there are
no constant terms. The final value of `output_min_amount` dominates the earlier checks, so the
conjunction does not depend on input evaluation order. That matters because Core validates inputs
in parallel. Whether a conjunct is present at all depends on π, which the spender chooses: the
enforceable predicate is "∃ path π such that conj(π) holds". *Label: proof (direct reading of the
pseudocode).*

**L3 (each output is bounded on one side only).** By (X), each output receives either lower
bounds (default, from any number of inputs) or a single upper bound (deduct, from one input), but
never both. *Proof: immediate from (X).*

**L4 (CCV cannot authenticate where a UTXO came from).** `CCV_MODE_CHECK_INPUT` checks only an
input's `scriptPubKey` (naked key, data and taptree). Once those are known, anyone can create a
UTXO with that exact `scriptPubKey` and any amount. No deployed opcode reads outpoints or input
amounts into the stack (L1). An input that the covenant requires therefore has an amount the
spender controls, as long as the spender can satisfy that input's own script. *Proof sketch.* The
one escape is keeping the address secret, which is an `[OFFCHAIN]` secrecy assumption and not a
consensus property.

**L5 (signatures fix amounts only if someone other than the spender signs).**

- The BIP 341 sighash commits to all spent amounts and all outputs. That binds the amounts only if
  the signer refuses other transactions: a cosigner `[WALLET]` or a presigned transaction whose key
  was deleted `[SETUP]`.
- A signature cannot sit inside the leaf itself. The tapscript sighash commits to the tapleaf hash
  and to the funding outpoint, both of which depend on the leaf, so the construction is circular.
- A key whose private key is public (for example `G`) constrains nothing.

So with only the attacker's keys in play, CHECKSIG adds no amount constraint. *Proof sketch.*

## A.2 Answers to questions 1–8

1. **Default amount preservation (mode 0), including aggregation.** Expressible:
   `amt(o_j) ≥ Σ_{i∈I_j} ρ_{i,j}`. Several inputs that default-check the same output add their
   residuals together, so one output of value `max(a,b)` cannot satisfy two inputs of `a` and `b`
   (the classic "half-spend" pitfall is excluded). The condition is a **lower bound only**: the
   output may receive extra value from any other input. *Proof (L2).*

2. **Deduct (mode 2).** Expressible: `amt(o_k) ≤ residual_i`, and the residual drops by `amt(o_k)`.
   Followed by a default check, it gives the pair `o_k ≤ a_i` and `o_succ ≥ a_i − o_k`.
   - It is an **upper bound relative to the input's own residual**, never relative to a constant.
   - The deducted output must be P2TR, but its key can come from the witness: with `pk` from the
     witness and `data`, `taptree` empty, it can be any P2TR key the spender likes.
   - *Proof (L2).*

3. **Aggregation across inputs.** Only as a sum of residuals in a lower bound (D). There is no
   aggregate upper bound across inputs: each (U) constraint belongs to a single input. *Proof (L2).*

4. **Can the script learn an amount?** **No** (L1). The script cannot even verify a
   witness-claimed amount `v`: no constraint relates an amount to a stack value. *Proof (relative
   to the spec and code inspection).*

5. **Arbitrary numeric comparisons.** **No.** Only the L2 forms exist. For example, none of these
   can be expressed: `o_1 ≤ o_2`, `o ≥ 2a`, `o ≤ a/2`, `o ≤ c` for a constant `c > 0`, `o ≥ a + c`.
   They are either not homogeneous or not of the forms (D)/(U). *Proof sketch:*
   - for `o ≤ c` and `o ≥ a + c`: homogeneity, plus L4 for inputs whose amount might stand in for
     `c`;
   - for `o_1 ≤ o_2`: (D)/(U) never relate two outputs without an input amount between them.

6. **Exact amount commitments.**
   - `output == input`: **not expressible**. By L3, the only upper bound on an output is a deduct,
     and that excludes any default lower bound on the same output.
   - `output == X` for a constant `X > 0`: **not expressible** (L3 plus homogeneity plus L4).
   - Corner case: `output == 0` **is** expressible. An input that has already exhausted its
     residual with a default check then deducts the output, forcing `amt ≤ 0`.
   - Conditionally: if the funder deposited exactly `X` into `V` `[WALLET]` at funding, then
     default-checking from `V` yields `o ≥ X`. This is still a lower bound, never equality.
   - CCV cannot cap the number of inputs. An out-of-range index fails, which gives only lower
     bounds like `n_inputs > i`. So `o ≥ a` cannot be turned into `o = a` through value
     conservation.

   *Proof (L2/L3).*

7. **Maximum withdrawal "w ≤ B".** **Not expressible with CCV plus deployed tapscript.** *Label:
   proof sketch* (a constructive argument over the pseudocode, not mechanized). The construction
   is a transaction transformation:

   **Assumptions.**
   - A-hot: the attacker holds every key that V's leaves require (hot-key compromise, the threat a
     rate limit exists to address).
   - A-nokey: no third-party or presigned signature is required (L5).
   - A-kp: V's key path is unspendable or never cooperates.
   - Dust limits are policy, not consensus.

   **Transformation.** Let T be any valid spend of vault V (amount `a`) along path π in which V
   deducts some output W whose program comes from the witness. Build T* with the same witness and
   the same non-amount fields:
   - `amt(W*) = a` minus dust;
   - every other output that V deducted is set to 0;
   - V's first default output S is lowered by V's residual contribution `ρ_{V,S}`;
   - the attacker re-signs.

   **Why T\* is valid.**
   - V's (U) constraint holds, since the total deducted is ≤ `a`.
   - The residual reaching S is now 0, and S fell by exactly the amount its minimum fell by.
   - By (X), no other input can constrain V's deducted outputs.
   - Other inputs' contributions to S are unchanged.
   - The output total is unchanged, so value balance and fee are unchanged.
   - Timelocks are unchanged, so T\* is valid at the same time as T.

   **Other cases.**
   - If V's leaf leaves its residual unassigned (no default check), that residual is a release too,
     and the same transformation applies.
   - If a leaf routes V's value only into covenant-fixed programs, apply the same transformation at
     each step to route all value toward the first leaf that allows an external output. All of the
     lineage's value then leaves there.

   **Conclusion.** In a CCV-only covenant family, a hot-key holder who can release anything can
   release **everything**, with the same leaves and the same timing.

   **The suggested tricks, checked one by one:**
   - **A second CCV-checked output.** It gives only further homogeneous constraints; by (X) it
     cannot bound W.
   - **Signatures committing to amounts.** Under A-hot the attacker signs whatever it wants (L5).
   - **Presigned components.** They work, but they are `[SETUP]`.
   - **A separate fixed-amount input of value B.**
     - Its amount cannot be authenticated (L4).
     - If it deducts W, then V does not deduct W. V's residual then goes entirely to its default
       output, and nothing leaves V.
     - If it default-checks into S, it only raises S's minimum by its own amount. That is value the
       attacker supplies, not a bound on W.
     - To bound V's net outflow by `B`, the attacker's contribution `x` would have to satisfy
       `x ≥ w − B`. That needs a comparison between two amounts, which CCV does not offer.

   **What does work.** The predicate becomes enforceable only when the cap exists **before** the
   covenant:
   - **Pre-split at funding.** Fund the vault as UTXOs of at most `B` each, with CLTV/CSV
     schedules. Consensus value conservation `[CONS]` then caps each one. No CCV is needed. The
     correctness of the split is `[WALLET]` at funding time, and CCV cannot enforce the split later,
     since deduct bounds a chunk by the residual, not by `B`. CCV can add re-vaulting of unused
     chunks.
   - **OP_VAULT/BIP 345-style reactive security.** Every release is delayed and can be clawed back
     by a recovery key (`[SCRIPT]` plus watchtower liveness). This is a delay, not a cap.

8. **Fees and inequalities.**
   - Every CCV amount check is an inequality: default `outputs[index].amount < output_min_amount →
     fail`, deduct `residual < outputs[index].amount → fail`. None is an equality, except the `= 0`
     corner case in item 6.
   - [443] §Paying fees:

     > transaction fees must be paid exogenously. This can be achieved by adding an extra input to
     > the transaction, by using an anchor output, or with other future mechanisms.

     > The ''ignore'' amount mode is not a safe mechanism for paying endogenous fees.

   - The "≥" semantics is what lets a fee input's change merge into a covenant output harmlessly.
   - A *bounded* endogenous fee is itself a constant cap. By the item 7 argument it is not
     expressible: any slack left unassigned through deduct-without-default or ignore mode is
     bounded only by the residual, and the spender or a miner can take all of it.
   - *Proof sketch.*

## A.9 Review of `ccv-comparison.md` §2 target C and §3 ("CCV alone: S yes, A no, V yes")

Read after A.0–A.2. **Overall: the verdicts are correct, but each needs qualification.**

| Claim | Verdict | Needed qualification |
|---|---|---|
| **A: no** | **Agree.** Was supported only by quotes; A.2-7 now gives a proof sketch. | Add three points. (1) The impossibility is stronger than "no cap": a hot key that can release anything can release the whole lineage value. (2) The pre-split-at-funding alternative (`[CONS]` value conservation plus `[WALLET]` funding, no CCV) gives per-UTXO caps today; it belongs in target A/B as a distinct row. (3) Exact `= 0` is the only exact amount CCV can force. |
| **V: yes** | Agree, with wording fixes. | CCV gives `successor ≥ input − w` (a lower bound, so extra value is allowed) and `w ≤ input`. It does **not** give "successor gets `input − w`" as an equality, which is how §1 states V. The withdrawal output must be P2TR (CCV compares against `P2TR(final_key)`), so a withdrawal to a P2WPKH or P2PKH address needs an extra hop. |
| **S: yes** | Agree **per lineage**. | (a) The withdrawal key comes from the witness. The attacker can therefore make the withdrawal output a *copy* of the vault: the same scriptPubKey, or another key with the vault's taptree. Lineages can multiply, each with its own CSV clock. With A ✗ this changes nothing. With an exact or capped `w` (targets D/E) the total release stays bounded by the amount withdrawn from the root lineage, so forking is harmless for value but breaks any *count*-based reading of "≤ 1 withdrawal per D". The doc's closing line "1 withdrawal per lineage per D blocks" should mention that the number of lineages is not bounded. (b) It requires an unspendable key path (`pk = -1` inherits the internal key, which must be NUMS or a cold key). (c) `mode` must be a script constant (A.0). |
| "CCV-only lineage enforces ≤ 1 withdrawal per D blocks of unbounded size" | Agree, refined. | The size is bounded by the lineage value, and by A.2-7 the whole value can go in the first withdrawal. |
| **R, P: no** | Agree for amounts. | "state in CCV `data` is a hash commitment that script can only reproduce" is slightly too strong. `data` has arbitrary length (up to the stack element limit, which applies by my reading but is **Unverified** for CCV specifically). Deployed 4-byte `CScriptNum` arithmetic (`OP_ADD`, `OP_MIN`, `OP_WITHIN`, …) *can* compute the next state from witness-revealed state. What is missing is binding that state to amounts, not computation over it. The value-conservation half of P (split via deduct, merge via aggregation, both as "≥") **is** expressible. |
| D: "A ✓ only via CAT+CSFS technique" | Agree; strengthen. | With an exact check on a *single* output, `w == B` (an equality on an 8-byte string, so **no 64-bit arithmetic needed**), CCV's deduct-then-default supplies the `successor ≥ a − w` accounting. A then needs no amount arithmetic at all. |
| E: "TXHASH + CCV: A by enumerating allowed amounts" | Agree, but the enumeration can have size **1**. | The leaf needs only "selected output value == B". The [346] quote ("Neither of these alternatives can be used to enforce small value differences without the availability of 64-bit arithmetic in Script") concerns the *differences*, which CCV's deduct/default already provides as an inequality. This makes TXHASH+CCV a clean A+V+S+U composition. *Proof sketch.* The exact TxFieldSelector bytes for "only output k's value" were not checked (**Unverified**). |
| E: CTV tree | Agree. | [119] `CTxOut.serialize` packs `nValue` and the `outputs` hash covers every output. CTV therefore fixes amounts *and* destinations, so "withdrawal destination unconstrained" is impossible in the same transaction (a two-hop design is needed). CTV templates commit to outputs, not input amounts, so the template must be built for a known vault amount. |

## A.10 Summary for Task A

**What CCV alone can express.** Exactly the existential choice among conjunctions of homogeneous
inequalities: (D) sums of input residuals are at most an output's amount; (U) one input's running
sum of deducted outputs is at most its amount; plus exclusivity (X). The spender chooses the
conjunction. *Proof.*

**What it cannot express:**

| Not expressible | Label |
|---|---|
| Reading an amount | proof |
| Equality (except `= 0`) | proof |
| Constant caps or floors | proof sketch |
| `w ≤ B` | proof sketch, with an explicit transformation |
| Bounded endogenous fees | proof sketch |

---

# Task B — Bitcoin time semantics for a Lean formalization

Notation: `h` is the height of the block containing the transaction, `prev = h − 1`, and
`MTP(k)` is `GetMedianTimePast()` of the block at height `k`. The "normalized" rules are my
algebraic restatements of the quoted code (*proof by rewriting*).

## (i) Relative height lock (BIP 68)

Applies only when the transaction version is at least 2:
`bool fEnforceBIP68 = tx.version >= 2 && flags & LOCKTIME_VERIFY_SEQUENCE;` ([Core]
`tx_verify.cpp`).

An input is ignored if `txin.nSequence & CTxIn::SEQUENCE_LOCKTIME_DISABLE_FLAG` (`1U << 31`) is
set. It is height-based if `SEQUENCE_LOCKTIME_TYPE_FLAG` (`1 << 22`) is clear, with
`n = nSequence & 0x0000ffff`:

```cpp
nMinHeight = std::max(nMinHeight, nCoinHeight + (int)(txin.nSequence & CTxIn::SEQUENCE_LOCKTIME_MASK) - 1);
...
bool EvaluateSequenceLocks(const CBlockIndex& block, std::pair<int, int64_t> lockPair)
{
    assert(block.pprev);
    int64_t nBlockTime = block.pprev->GetMedianTimePast();
    if (lockPair.first >= block.nHeight || lockPair.second >= nBlockTime)
        return false;
```

`nCoinHeight` is `view.AccessCoin(tx.vin[j].prevout).nHeight` ([Core] `validation.cpp:2628`),
the height of the block that created the coin.

**Normalized rule:** valid iff `h ≥ nCoinHeight + n`. [68] agrees: "a relative block lock-time n can
be included n blocks after the mining date of the output it is spending, or any block thereafter."

## (ii) Relative time lock (BIP 68, using MTP)

```cpp
const int64_t nCoinTime{Assert(block.GetAncestor(std::max(nCoinHeight - 1, 0)))->GetMedianTimePast()};
...
nMinTime = std::max(nMinTime, nCoinTime + (int64_t)((txin.nSequence & CTxIn::SEQUENCE_LOCKTIME_MASK) << CTxIn::SEQUENCE_LOCKTIME_GRANULARITY) - 1);
```

`SEQUENCE_LOCKTIME_GRANULARITY{9}`, so each unit is 512 s. The MTP used for the coin is that of
the block **before** the coin's block, height `max(nCoinHeight − 1, 0)`. [68]: "The mining date of
the output is equal to the median-time-past of the previous block which mined it." / "The block
produced time is equal to the median-time-past of its previous block."

**Normalized rule:** valid iff `MTP(h − 1) ≥ MTP(max(nCoinHeight − 1, 0)) + 512·n`.

**Same-block corollary.** `UpdateCoins(..., pindex->nHeight)` gives a coin created in the
current block `nCoinHeight = h`. A same-block parent and child are therefore valid only with
`n = 0`:
- height: `h ≥ h + n` forces `n = 0`;
- time: `MTP(h−1) ≥ MTP(h−1) + 512n` forces `n = 0`.

*Proof.*

**CSV (BIP 112)** links script to these rules. `CheckSequence` fails if `txTo->version < 2`, if
the input's disable bit is set, or if the types differ, and it requires `nSequenceMasked ≤
txToSequenceMasked`, with mask `SEQUENCE_LOCKTIME_TYPE_FLAG | SEQUENCE_LOCKTIME_MASK`. If the
*operand* has bit 31 set, CSV is a NOP: "if the operand has the disabled lock-time flag set,
CHECKSEQUENCEVERIFY behaves as a NOP" ([Core] `interpreter.cpp:592-596`; [112] states the same
conditions in its failure list).

## (iii) Absolute nLockTime (IsFinalTx, BIP 113, BIP 65)

`LOCKTIME_THRESHOLD{500'000'000}` ([Core] `script.h:53`).

```cpp
bool IsFinalTx(const CTransaction &tx, int nBlockHeight, int64_t nBlockTime)
{
    if (tx.nLockTime == 0)
        return true;
    if ((int64_t)tx.nLockTime < ((int64_t)tx.nLockTime < LOCKTIME_THRESHOLD ? (int64_t)nBlockHeight : nBlockTime))
        return true;
    ... for (const auto& txin : tx.vin) { if (!(txin.nSequence == CTxIn::SEQUENCE_FINAL)) return false; }
    return true;
```

The comparison is **strict `<`**. The caller ([Core] `validation.cpp:4232-4238`, BIP 113 active)
passes `nHeight = pindexPrev->nHeight + 1` and
`nLockTimeCutoff = pindexPrev->GetMedianTimePast()`.

**Normalized rule:** a transaction with `L ≠ 0` and some input `nSequence ≠ 0xffffffff` is valid in
block `h` iff
- `L < 500000000 ∧ L < h`, i.e. the earliest block is `L + 1`; or
- `L ≥ 500000000 ∧ L < MTP(h − 1)`.

[113]: "The new rule applies to all transactions, including the coinbase transaction."

**CLTV (BIP 65)** fails if the lock types differ, if `nLockTime > (int64_t)txTo->nLockTime`, or if
`CTxIn::SEQUENCE_FINAL == txTo->vin[nIn].nSequence` ([Core] `CheckLockTime`; [65] gives the same
list). Combined with IsFinalTx:
- `k CLTV` with `k < 500000000` (and `k > 0`) is satisfiable only in blocks with `h ≥ k + 1`;
- the time type requires `MTP(h − 1) > k`.

*Proof (k ≤ nLockTime < cutoff).*

## (iv) Dependencies inside one block

`ConnectBlock` processes `block.vtx` in order. For each non-coinbase transaction,
`Consensus::CheckTxInputs` requires `inputs.HaveInputs(tx)`, otherwise
`"bad-txns-inputs-missingorspent"`. After that transaction is validated,
`UpdateCoins(tx, view, …, pindex->nHeight)` adds its outputs ([Core] `validation.cpp:2600-2674`).

So a transaction may spend an output of an **earlier** transaction in the same block, and never
of a later one: the order must be topological. *Proof (code reading).* The chain length is not
limited by consensus beyond the block's size and weight. Mempool policy limits it:
`DEFAULT_ANCESTOR_LIMIT{25}` and `DEFAULT_CLUSTER_LIMIT{64}` in `policy.h`. These are policy
`[WALLET]`-class constraints, not consensus.

**Coinbase maturity:** `coin.IsCoinBase() && nSpendHeight - coin.nHeight < COINBASE_MATURITY` →
`"bad-txns-premature-spend-of-coinbase"`, with `COINBASE_MATURITY = 100`. A coinbase output from
height `c` is spendable from height `c + 100`.

## (v) MTP monotonicity

Header rule ([Core] `validation.cpp:4184`):
`if (block.GetBlockTime() <= pindexPrev->GetMedianTimePast()) return ... "time-too-old"`. Each
block's timestamp is therefore **strictly greater** than the previous block's MTP.

`GetMedianTimePast` ([Core] `chain.h:231-244`) takes up to `nMedianTimeSpan = 11` timestamps
(this block and its ancestors), sorts them, and returns `pbegin[(pend - pbegin) / 2]`. With fewer
than 11 available, it uses those it has.

- **M1. MTP is non-decreasing: `MTP(h) ≥ MTP(h−1)`.** *Proof.* Let `m = MTP(h−1)`. At most 5 of
  the 11 timestamps in window(h−1) are `< m`. Window(h) removes one element and adds `t_h > m`, so
  at most 5 elements are still `< m`, and the 6th smallest is `≥ m`. The growing-window case for
  `h < 11` follows similarly: adding `t_h > m` never increases the count of elements `< m`, and the
  median index is `⌊k/2⌋`. *Formal proof sketch; ready to mechanize.*
- **M2. MTP is not strictly increasing.** *Counterexample.* If 11 consecutive timestamps equal
  `T`, the next block may carry `T + 1`, and the median stays `T`. [113] calls it "monotonically"
  increasing; M2 shows this means non-decreasing.
- **M3. MTP strictly increases at least once every 6 blocks: `MTP(h + 6) > MTP(h)`.** *Proof.*
  Let `m = MTP(h)`. By M1 and the header rule, `t_{h+1}`, …, `t_{h+6}` are all `> m`. Window(h+6)
  then holds at most 5 elements `≤ m`, so its median is `> m`. Timestamps are integer seconds, so
  `MTP(h+6) ≥ MTP(h) + 1`.
- **Upper side.** `"time-too-new"` (block time more than `MAX_FUTURE_BLOCK_TIME = 2 * 60 * 60`
  ahead of the node's clock) depends on the local clock, not on chain data. A chain-only Lean
  model has **no** upper bound on how fast timestamps (and so MTP) advance. Time-based relative and
  absolute locks are therefore lower bounds in "miner-reported time", which miners can push ahead
  of real time, bounded by honest nodes' clocks. That bound is `[ECON]`/environmental, not a chain
  invariant. BIP 94 timewarp checks apply only where `enforce_BIP94` is set (testnet4/regtest per
  the code comment), not mainnet.

## (vi) Block weight and the minimum transaction size

- `MAX_BLOCK_WEIGHT{4'000'000}` and `MAX_BLOCK_SERIALIZED_SIZE{4'000'000}`.
- `MIN_TRANSACTION_WEIGHT = WITNESS_SCALE_FACTOR * 60; // 60 is the lower bound for the size of a
  valid serialized CTransaction` ([Core] `consensus.h:15,23`).
- `GetBlockWeight(block) > MAX_BLOCK_WEIGHT` → `"bad-blk-weight"`.
- `CheckTransaction` requires `vin` and `vout` to be non-empty, and a coinbase `scriptSig` of 2–100
  bytes.

**Arithmetic (proof from the serialization format; not mechanized).**

- **Smallest non-coinbase transaction: 60 bytes = weight 240.** Version 4 + vin count 1 + outpoint
  36 + empty scriptSig length 1 + sequence 4 + vout count 1 + value 8 + empty scriptPubKey length 1
  + locktime 4. Its prevout must be spendable with an empty scriptSig and no witness, for example
  an output whose scriptPubKey is `OP_TRUE`. This matches `MIN_TRANSACTION_WEIGHT`. Witness data
  only adds weight.
- **Smallest coinbase at current heights: 64 bytes.** The BIP 34 height push is 4 bytes for
  heights in [2¹⁵, 2²³), and no witness commitment is needed if no transaction has witness data.
- **Block bound.** `80 (header) + 3 (tx-count varint) + 64 + 60·N ≤ 1,000,000` gives
  **N ≤ 16,664 non-coinbase transactions per block**. This is an upper bound for *any* block, since
  each non-coinbase transaction has weight at least 240. The bound is achievable only by
  non-standard transactions. Policy sets `MIN_STANDARD_TX_NONWITNESS_SIZE{65}` and dust rules, and
  realistic standard spends weigh about 400–600 WU (rough, not measured), giving roughly
  7,000–10,000 per block.
- **Other consensus limits.** `CheckBlock`'s `block.vtx.size() * WITNESS_SCALE_FACTOR >
  MAX_BLOCK_WEIGHT` gives a weaker cap (1,000,000 transactions). `MAX_BLOCK_SIGOPS_COST{80'000}`
  can bind first for sigop-heavy transactions.

**Use in a formalization.** The number of transactions in a dependent chain that fit in one block
is at most 16,664, under consensus alone and given (iv) topological ordering and (ii) `n = 0`
relative locks. Any chain with a relative lock `n ≥ 1` cannot have parent and child in the same
block.

---

## Verdict table

| Item | Verdict | Label |
|---|---|---|
| CCV can read an amount | No | proof (spec + code inspection) |
| CCV constraint class = homogeneous (D)/(U)/(X) | Yes | proof |
| Exact `output == input` or `== X` (X > 0) | No; `== 0` yes | proof |
| `w ≤ B` with CCV + deployed opcodes | No; a hot key releases the full lineage value | proof sketch (constructive) |
| Cap via pre-split funding | Yes, without CCV | proof sketch; `[CONS]` + `[WALLET]` at funding |
| Repo C: S ✓ / A ✗ / V ✓ | Correct with the qualifications in §A.9 | review |
| TXHASH+CCV or CAT+CSFS+CCV give A without 64-bit arithmetic | Plausible (single-value equality + CCV deduct) | proof sketch; selector details **Unverified** |
| Relative locks: `h ≥ c + n`; `MTP(h−1) ≥ MTP(c−1) + 512n` | Yes | proof (code rewriting) |
| Absolute: strict `L < h` / `L < MTP(h−1)` | Yes | proof (code rewriting) |
| Same-block parent→child only if relative lock `n = 0` | Yes | proof |
| MTP non-decreasing, not strict, strict every ≤ 6 blocks | Yes | proof sketch (M1, M3), counterexample (M2) |
| At most 16,664 non-coinbase transactions per block | Yes | proof from serialization |
