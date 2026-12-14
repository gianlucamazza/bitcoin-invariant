# Prior art A2: Covenant proposals and L2 constructions vs. conservation of rights

Researcher A. Research cutoff and access date for every source: 2026-12-14.
Status vocabulary (BIP 3): Draft / Complete / Deployed / Closed. "Closed" absorbs the older Withdrawn/Rejected/Replaced
states [bip0003]. Dates are the `Assigned:` header dates of the current BIP text unless noted. The enforcement-layer labels
C / S / W / O are defined in `bitcoin-script.md` §0.

**Status snapshot from `bitcoin/bips` README.mediawiki, fetched 2026-12-14:**

| BIP | Title (README) | Authors (README) | Status | Assigned |
|---|---|---|---|---|
| 116 | MERKLEBRANCHVERIFY | Mark Friedenbach, Kalle Alm, BtcDrak | Draft | 2017-08-25 |
| 117 | Tail Call Execution Semantics | Mark Friedenbach, Kalle Alm, BtcDrak | Draft | not opened |
| 118 | SIGHASH_ANYPREVOUT for Taproot Scripts | Christian Decker, Anthony Towns | Draft | 2017-02-28 |
| 119 | CHECKTEMPLATEVERIFY | Jeremy Rubin | Draft | 2020-01-06 |
| 345 | OP_VAULT | James O'Beirne, Greg Sanders | **Closed** (header: `Proposed-Replacement: 443`) | 2023-02-03 |
| 346 | OP_TXHASH | Steven Roose, Brandon Black | Draft | 2024-04-24 |
| 347 | OP_CAT in Tapscript | Ethan Heilman, Armin Sabouri | **Complete** | 2023-12-11 |
| 348 | CHECKSIGFROMSTACK | Brandon Black, Jeremy Rubin | Draft | 2024-11-26 |
| 349 | OP_INTERNALKEY | Brandon Black, Jeremy Rubin | Draft | 2024-11-14 |
| 440 | Varops Budget For Script Runtime Constraint | Rusty Russell, Julian Moik | Draft | 2026-03-25 |
| 441 | Restoration of disabled script (Tapleaf 0xC2) | Rusty Russell, Julian Moik | Draft | 2026-03-25 |
| 442 | OP_PAIRCOMMIT | moonsettler, Brandon Black | Draft | 2024-12-09 |
| 443 | OP_CHECKCONTRACTVERIFY | Salvatore Ingala | Draft | 2025-05-08 |
| 446 | OP_TEMPLATEHASH | Gregory Sanders, Antoine Poinsot, Steven Roose | Draft | 2026-02-06 |
| 448 | Taproot-native (Re)bindable Transactions | Gregory Sanders, Antoine Poinsot, Steven Roose | Draft | 2026-03-11 |
| 449 | OP_TWEAKADD - x-only key tweak addition | Jeremy Rubin | Draft | 2026-03-05 |

**Confirmed:** OP_CHECKCONTRACTVERIFY is **BIP 443**. **No covenant opcode is Deployed on Bitcoin mainnet as of
2026-12-14**: none of the BIPs above has status Deployed. Several are implemented on Bitcoin Inquisition (signet):
- BIP 446 OP_TEMPLATEHASH: Inquisition PR #100, merged.
- BIP 443 CCV: Inquisition PR #102, opened 2025-12-13, still open. BINANA assigned it BIN-2026-0002 (Optech 2026-05-15).
- BIP 440/441: Inquisition PR #119, open.
- Simplicity: Inquisition PR #115, open.

CCV's Bitcoin Core PR #32080 was closed unmerged on 2025-10-22 ("This seems like something for Bitcoin Inquisition"). PR
states are from the GitHub API, read 2026-12-14.

---

## A. BIP 443: OP_CHECKCONTRACTVERIFY (CCV)

This is the most important entry for the project.

- **Identifier/title:** BIP 443, "OP_CHECKCONTRACTVERIFY". It grew out of "MATT" (Merkleize All The Things).
- **Authors:** Salvatore Ingala.
- **Date:**
  - Assigned 2025-05-08. BIP PR #1793 was merged 2025-05-16 (GitHub API).
  - BIP discussion links: 2022-11-08 (the MATT post) and 2023-07-30, both on the bitcoindev archive (gnusha).
  - The Delving post "OP_CHECKCONTRACTVERIFY and its amount semantic" is dated 2025-03-17 [delving-ccv-amount].
- **Status:** **Draft** [bips-readme, ccv-bip443]. Its own Deployment section says: "The activation mechanism, and the set of other BIPs to be concurrently deployed, are to be determined." Several sections ("sigops budget", "Policy changes", "Applications", "Acknowledgements") still read **TODO**.
- **Original contribution:** "State-carrying UTXOs".
  - A P2TR output's internal key is a *naked key* tweaked by `sha256(pk || data)`, so every UTXO can commit to 32 bytes of data at no UTXO-size cost.
  - The opcode can check the program+data of any input or output.
  - It also carries a **built-in, transaction-wide amount-flow semantic**.
- **Technical mechanism (spec, quoted):**
  - Stack: `<data> <index> <pk> <taptree> <mode>`. Summary in the BIP: "Verify that the input/output with the given 'index' is a P2TR UTXO whose taproot output key is obtained from 'pk', tweaked with the hash of 'data' (if non-empty), then taptweaked with 'taptree' (if non-empty)."
  - Modes:
    - `CCV_MODE_CHECK_INPUT = -1`: "Check an input's script; no amount check."
    - `CCV_MODE_CHECK_OUTPUT = 0`: "Check an output's script; preserve the (possibly residual) amount." This is the *default* mode.
    - `CCV_MODE_CHECK_OUTPUT_IGNORE_AMOUNT = 1`: "Check an output's script; ignore amounts."
    - `CCV_MODE_CHECK_OUTPUT_DEDUCT_AMOUNT = 2`: "Check an output's script; deduct the output amount from the input's residual amount."
    - "Any other value of the `<mode>` makes the opcode succeed validation immediately for the current input" (a soft-fork hook).
  - There is **no separately named "preserve" mode**. "Preserve" is the *default* mode 0.
  - Special values:
    - `taptree = -1`: the current input's taptree.
    - `pk = 0`: the BIP 341 NUMS key.
    - `pk = -1`: the current input's internal key.
    - `index = -1`: the current input index.
  - The hash for the data tweak is plain SHA256, not a tagged hash.

### A.1 Exact amount rules: deferred, cross-input aggregation

The BIP splits evaluation into three parts: "the transaction-wide initialization; the input initialization; the opcode
evaluation."

> **Transaction-wide initialization.** "This is executed once for the entire transaction, before any of the transaction input's scripts are evaluated. It initializes three arrays that are used to keep track of the amount information of the output."
> ```python
>   output_min_amount = [0] * n_outputs
>   output_checked_default = [False] * n_outputs
>   output_checked_deduct = [False] * n_outputs
> ```
> **Input initialization.** "This is executed at the beginning of the evaluation of each input's script. It initializes the residual amount to equal the full amount of the current input."
> ```python
>   residual_input_amount = inputs[this_input_index].amount
> ```
> **Opcode evaluation: amount checks** (after the script/key check succeeds):
> ```python
>   if mode == CCV_MODE_CHECK_OUTPUT:
>     # default amount semantic
>     if output_checked_deduct[index]:
>       return fail()
>     output_min_amount[index] += residual_input_amount
>     residual_input_amount = 0
>     if outputs[index].amount < output_min_amount[index]:
>       return fail()
>     output_checked_default[index] = True
>   elif mode == CCV_MODE_CHECK_OUTPUT_DEDUCT_AMOUNT:
>     # 'deduct' amount semantic
>     if residual_input_amount < outputs[index].amount:
>       return fail()
>     if output_checked_default[index] or output_checked_deduct[index]:
>       return fail()
>     residual_input_amount = residual_input_amount - outputs[index].amount
>     output_checked_deduct[index] = True
> ```

Design-section rules, verbatim:

- *default*: "the residual amount of the current input must be preserved in the output (aggregate across the inputs that specify the output)"
- *ignore*: "the output amount is ignored."
- *deduct*: "the amount of the checked output is subtracted from the amount of the current input (the residual amount is then available for further checks)"
- **Anti-double-counting rule:** "validation fails if the amount of an output is checked with both the *default* and the *deduct* logic in the same transaction, or multiple times with the *deduct* logic. This prevents duplicate or inconsistent counting of the same amounts."
- **Aggregation rule:** "it is allowed for multiple inputs to check the same output with the *default* logic. This allows multiple inputs to aggregate (in full or in part) their amounts to the same output."
- **Malleability caveat:** "the *deduct* semantic does not allow to check the exact amount of its output. Therefore, in contracts using a scheme similar to figure 3 or 4 above, amounts should be constrained either with a signature, or with future introspection opcodes that allow fixing the amount. In lack of that, amounts would be malleable."
- **Fees:** "transaction fees must be paid exogenously" (an extra input or an anchor). "The *ignore* amount mode is not a safe mechanism for paying endogenous fees ... would allow a miner to claim the entire value of that input."

**How double counting is prevented across inputs (analysis of the spec above):**

1. **Default-to-default aggregation is additive and safe.** `output_min_amount[j]` is a single transaction-wide accumulator per output. Each input that sends its residual to output j adds to it, then zeroes its own residual (`residual_input_amount = 0`), so one input cannot assign the same residual twice. Output j must satisfy `amount_j >= Σ residuals assigned to j`. Because the comparison is re-run after every addition and the accumulator only grows, the last check enforces the full sum. Two inputs of 1 BTC each cannot both "claim" a single 1 BTC output: the accumulator reaches 2 BTC and validation fails.
2. **Deduct is exclusive.** A deducted output can be deducted by only one input, once, and can never also be a default target (flags `output_checked_deduct` and `output_checked_default` are transaction-wide). This prevents one output's value from being "spent" as a partial allocation by input A and also counted toward input B's aggregate. The exclusivity is needed because deduct uses the *exact* output amount as the allocation, so two deductions against the same output would double-count it.
3. **Ordering independence.** The flags make the combined default+deduct pair fail whatever order the inputs are evaluated in. Default-only accumulation is commutative.
4. **What is *not* enforced by consensus:**
   - (a) An input whose script never runs a *default* check leaves its residual **unallocated**. That value is free to go to fees or to any output. "Full accounting" holds only if every script follows Ingala's well-formedness discipline: "0 or more `OP_CCV` with the *deduct* logic ... exactly 1 `OP_CCV` with the *default* logic ... This ensures that *all the amount of this input is accounted for in the outputs*." That is a **script-authoring** (S) obligation, not a consensus invariant [delving-ccv-amount].
   - (b) The output constraint is a lower bound (`>=`), so extra value from non-CCV inputs may flow into a CCV-checked output.
   - (c) Only the **BTC satoshi amount** is accounted. The 32-byte `data` is checked for *equality* only. CCV has no accumulator for any quantity encoded in `data`.
   - (d) Mode values outside -1..2 make the opcode succeed (OP_SUCCESS-like), so the mode must be hard-coded.

**Implementation note: why it is "deferred"/cross-input.**
- Ingala: "the nature of these checks is inherently transaction-wide, and can't be expressed easily (or at all?) with individual input Script checks. Implementing it with a loop over all the involved inputs, it would result in quadratic complexity if every input performs this check." Also: "Even enabling all the opcodes in the Great Script Restoration wouldn't be sufficient to easily emulate the amount logic" [delving-ccv-amount].
- The Core PR used shared state guarded by a mutex across parallel input-validation threads. An earlier Inquisition attempt reused the *deferred checks framework* from OP_VAULT.
- Antoine Poinsot objected to the "spillover effect across inputs". He proposed per-input annex constraints validated before script execution, "an indirection akin to that of `CSV`", demonstrated in a PoC branch. He suggested a separate opcode "`OP_CHECKAMOUNT`?" for the assertion.
- Johan Halseth (btcd implementation) summarized three options: "(1) introducing a shared mutable state across the threads, or (2) doing a pre-check of the intended amount flows and then have `CCV` assert this data (like in the annex) ... Or (3) having a deferred check framework".
- Ingala: "I will not pursue this approach further at this time, as it widens the scope of the change too much."

**Other entry fields:**

- **Security assumptions:** Taproot (DL hardness); script authors must use the amount modes correctly; exogenous fees.
- **Consensus requirements:** Soft fork redefining `OP_SUCCESS187` (0xbb) in tapscript.
- **Computational complexity:**
  - One EC tweak per data commitment plus one taptweak per check. Optech summarizes the drawback as "checking tweaks requires elliptic curve operations that are more expensive than (say) SHA256 operations" [optech-nl-2025-04-04].
  - Amount bookkeeping is O(1) per opcode with O(n_outputs) transaction-wide state.
  - The sigops cost is still TODO in the BIP.
- **Limitations:**
  - P2TR only.
  - Exact output amounts cannot be checked without another opcode. Ingala: "The only extension I can think of is direct equality checks on the output amounts, which could be added with a simple `OP_AMOUNT` (or `OP_INOUT_AMOUNT`) opcode".
  - Only one 32-byte data slot per UTXO; vectors need CAT, PAIRCOMMIT or similar.
  - It cannot express proportional or rate limits (no 64-bit arithmetic).
- **Relationship to Bitcoin Invariant:**
  - CCV is the **closest existing mechanism to a transaction-wide conservation law**. It enforces, for every output j: `amount(out_j) >= Σ_{inputs i assigning to j} residual_i`. Each input's value is assigned to at most one "default" sink, plus at most one exclusive deduct per output.
  - Read as a ledger, it is a *consensus-checked, opt-in conservation law for BTC value along covenant edges*. It is not a conservation law for an arbitrary right.
  - A non-BTC right could be put in `data`. Then: each input can *read* its own data (CHECK_INPUT, index -1); a script can *read other inputs'* data if it knows their program and data (CHECK_INPUT with explicit index, data supplied in witness); and each input can force output data.
  - So a script-level conservation check of data-carried rights is possible only via a **designated aggregator input**. That input reads all n inputs' data and all outputs' data and checks Σ. This costs O(n) checks in that one input. It needs vector commitments (CAT/PAIRCOMMIT) and arithmetic that the 32-bit CScriptNum limits (amounts above 2^31-1 need BIP 441 or 64-bit ops). It also needs every other input to verify the aggregator's presence.
  - Ingala considered and rejected this pattern for BTC amounts as "not quite an ergonomic solution" [delving-ccv-amount].
- **Remaining research gap:**
  - (i) A CCV-like *accumulator over a committed data field* (e.g. a "rights amount" inside the data tweak) with the same default/deduct exclusivity semantics.
  - (ii) Exact-equality amount checks.
  - (iii) A parallel-friendly formulation (annex pre-declaration) that the community prefers.
  - (iv) Formal proof of the double-counting-freedom of the default/deduct flags. The flags look sound by inspection; I found no published formal proof (Unverified / not found).
- **Primary references:**
  - https://github.com/bitcoin/bips/blob/master/bip-0443.mediawiki
  - https://delvingbitcoin.org/t/op-checkcontractverify-and-its-amount-semantic/1527 (raw: https://delvingbitcoin.org/raw/1527)
  - https://bitcoinops.org/en/newsletters/2025/04/04/ (note: Optech's prose describes *deduct* as index-matched input/output and says "A transaction is valid if any output is checked more than once with deduct". Both contradict the BIP pseudocode and look like editorial slips. **Rely on the BIP text.**)
  - https://bitcoinops.org/en/topics/matt/
  - https://github.com/bitcoin/bitcoin/pull/32080
  - https://github.com/bitcoin-inquisition/bitcoin/pull/102
  - All accessed 2026-12-14.
- **Classification:** **Already establishes** opt-in, consensus-checked, transaction-wide BTC-value aggregation with anti-double-counting flags (a ">=" conservation law along covenant edges). **Partially establishes** state-carrying UTXOs for rights data. **Does not establish** conservation of a non-BTC quantity, exact amounts, or rate limits.

---

## B. BIP 345: OP_VAULT / OP_VAULT_RECOVER

- **Identifier/title:** BIP 345, "OP_VAULT" (two opcodes: OP_VAULT, OP_VAULT_RECOVER; depends on BIP 119 CTV for the withdrawal target).
- **Authors:** James O'Beirne, Greg Sanders.
- **Date:** Assigned 2023-02-03. Discussion: 2023-01-09 (OP_VAULT announcement) and 2023-03-01 (BIP for OP_VAULT), Bitcoin-Dev archive.
- **Status:**
  - **Closed** (README and header). The header has `Proposed-Replacement: 443`.
  - BIPs PR #1848 "BIP-345: withdraw" was merged 2025-05-08 (GitHub API). Optech 2025-05-16: "updates the status of BIP345 to Withdrawn, as the author believes its proposed OP_VAULT opcode has been superseded by OP_CHECKCONTRACTVERIFY" [optech-nl-2025-05-16]. Under BIP 3 "Withdrawn" now shows as "Closed".
  - O'Beirne (Delving, 2025-05-06): "in my eyes, OP_VAULT (BIP-345) has been essentially replaced by @salvatoshi's OP_CHECKCONTRACTVERIFY (CCV) ... CCV is basically a more general version of the VAULT design and inherits some of its features, like the amount modes and some form of deferred (cross-input) checks ... please consider VAULT more or less archived" [delving-vault-withdraw].
- **Original contribution:** A purpose-built two-step withdrawal (trigger → timelocked final withdrawal, or recovery at any time). It supports batching, partial revault, dynamic targets, and the first **deferred-check** framework for cross-input amount accounting.
- **Technical mechanism, amount accounting:**
  - The trigger spends ≥1 vault inputs into a trigger output (and an optional revault output with the *same scriptPubKey*). Parameters: `<trigger-vout-idx>`, `<revault-vout-idx>` (-1 if none), `<revault-amount>`.
  - Spec: "Queue a deferred check that ensures the satoshis for this input's `nValue` minus `<revault-amount>` are included within the output `nValue` found at `<trigger-vout-idx>`" and "Queue a deferred check that ensures `<revault-amount>` satoshis, if non-zero, are included within the output's `nValue` found at `<revault-vout-idx>`."
  - The footnote defines the mechanism: "A deferred check is a validation check that is executed only after all input scripts have been validated, and is based on aggregate information collected during each input's EvalScript run ... Because this proposal allows batching the spend of multiple vault inputs into a single recovery or withdrawal output, we need a mechanism to ensure that all expected values per output can be summed and then checked."
  - Pseudocode, verbatim core:
    ```python
    for c in checks:
        if isinstance(c, TriggerCheck):
            out_map[c.trigger_vout_idx] += (c.input_amount - c.revault_amount)
            if c.revault_amount > 0:
                out_map[c.revault_vout_idx] += c.revault_amount
        elif isinstance(c, RecoveryCheck):
            out_map[c.vout_idx] += c.input_amount
    for (vout_idx, amount_sats) in out_map.items():
        # Trigger/recovery value can be greater than the constituent vault input amounts.
        if tx.vout[vout_idx].nValue < amount_sats:
            return False
    ```
  - Result: "all compatible vault inputs can be batched into shared corresponding trigger or recovery outputs while preserving their entire input value."
  - Compared with CCV, OP_VAULT has no *deduct* exclusivity flag. Double counting is avoided because each input's whole value is split exactly into (trigger, revault) by its own declared `revault-amount`, and all contributions are **summed per output** before the `>=` check. Two inputs naming the same output therefore need its value to cover both.
- **Security assumptions:** Recovery path/key security; fee management (CPFP/ephemeral anchors, v3/TRUC); replaceability of recovery transactions (policy, not consensus, to avoid pinning).
- **Consensus requirements:** Soft fork (two tapscript opcodes) plus CTV. Sigops budget cost 60 per OP_VAULT.
- **Computational complexity:** One EC tweak per trigger output; deferred checks O(inputs + outputs).
- **Limitations:** Vault-specific. Rate-limiting and collateral were not included (see §F).
- **Relationship to Bitcoin Invariant:** The **first concrete design of a transaction-wide amount invariant across independently executed input scripts** (deferred checks). It covers BTC value only, and only for vault-type edges.
- **Remaining gap:** It was generalized by CCV. No non-BTC accounting.
- **Primary references:**
  - https://github.com/bitcoin/bips/blob/master/bip-0345.mediawiki
  - https://github.com/bitcoin/bips/pull/1848
  - https://delvingbitcoin.org/t/withdrawing-op-vault-bip-345/1670 (raw: https://delvingbitcoin.org/raw/1670)
  - https://bitcoinops.org/en/newsletters/2025/05/16/
  - All accessed 2026-12-14.
- **Classification:** **Already establishes** the deferred-check pattern for cross-input value conservation (BTC). **Closed; superseded by BIP 443.**

---

## C. BIP 119: OP_CHECKTEMPLATEVERIFY (CTV), and predecessor OP_CHECKOUTPUTSHASHVERIFY

- **Identifier/title:** BIP 119 "CHECKTEMPLATEVERIFY" (redefines OP_NOP4). Predecessor: OP_CHECKOUTPUTSHASHVERIFY (COSHV), proposed on Bitcoin-Dev in May 2019 and "renamed OP_CHECKTEMPLATEVERIFY and updated" (Optech 2019-12-04) [optech-covenants, optech-nl-2019-05-29].
- **Authors:** Jeremy Rubin.
- **Date:** BIP Assigned 2020-01-06. COSHV in Optech newsletter 2019-05-29.
- **Status:** **Draft** [bips-readme]. Core PR #21702 was closed unmerged 2022-12-17. CTV runs on Inquisition signet (per the Delving topic "CTV, APO, CAT activity on signet", 2024-11-14; I read only the title, details Unverified).
- **Original contribution:** A non-recursive "template" covenant. The output commits to a hash of the spending transaction's version, locktime, scriptSigs hash, input count, sequences hash, output count, **outputs hash (scripts and amounts)**, and the current input index.
- **Technical mechanism:** `DefaultCheckTemplateVerifyHash` (see the BIP's `get_default_check_template_hash`). It commits to the number of inputs and to the input index to avoid the "half-spend" problem: "it would be possible for two outputs to request payment to the same set of outputs, resulting in half the intended payments being discarded, the 'half-spend' problem"; and "committing to the index eliminates key-reuse vulnerability to the half-spend problem."
- **Security assumptions:** SHA256. Fees need anchors/CPFP or extra template branches.
- **Consensus requirements:** Soft fork (NOP4).
- **Computational complexity:** O(1) using cached BIP 341 sub-hashes.
- **Limitations:**
  - Exact templates only: amounts must be known when the output is created.
  - Not recursive (a hash cycle prevents self-reference).
  - It does not commit to input amounts, so overfunding goes to fees.
- **Relationship to Bitcoin Invariant:**
  - CTV conserves *exactly* what was pre-committed. A UTXO can force an exact split of its BTC (e.g. 60/40), so a pre-enumerated rights ledger becomes consensus-enforced (S) instead of deleted-key (O).
  - Because each input template commits to the input count and the full outputs hash, a transaction-wide property holds *trivially* (the whole transaction is fixed). There is no aggregation semantics.
  - MCCV (Delving 2026-05-28) shows a CTV-only vault with deposits, withdrawals and **rate limiting**, by enumerating a huge DAG of templates [delving-mccv].
- **Remaining gap:** Dynamic amounts; state that is computed rather than enumerated.
- **Primary references:**
  - https://github.com/bitcoin/bips/blob/master/bip-0119.mediawiki
  - https://bitcoinops.org/en/topics/op_checktemplateverify/
  - https://bitcoinops.org/en/newsletters/2019/05/29/
  - https://github.com/bitcoin/bitcoin/pull/21702
  - All accessed 2026-12-14.
- **Classification:** **Already establishes** exact-template (non-recursive) covenants with fixed amounts. **Does not establish** dynamic conservation.

---

## D. BIP 118: SIGHASH_ANYPREVOUT (APO / APOAS)

- **Identifier/title:** BIP 118 "SIGHASH_ANYPREVOUT for Taproot Scripts".
- **Authors:** Christian Decker, Anthony Towns.
- **Date:** Assigned 2017-02-28 (it grew from the earlier NOINPUT draft).
- **Status:** **Draft**. Requires BIP 340, 341, 342.
- **Original contribution:** Signatures that do not commit to the outpoint (APO) or also to the script and amount (APOAS), giving rebindable signatures for eltoo/LN-Symmetry. Used with a known key, it also works as a covenant ("signature-as-template").
- **Mechanism:** "If `SIGHASH_ANYPREVOUTANYSCRIPT` is set, the digest is calculated as if `SIGHASH_ANYONECANPAY` was set, except `outpoint`, `amount`, `scriptPubKey` and `tapleaf_hash` are not included in the digest." APO keeps the amount: "NOINPUT signatures did commit to the input's amount. This behaviour is preserved when `SIGHASH_ANYPREVOUT` is used, but not when `SIGHASH_ANYPREVOUTANYSCRIPT` is used."
- **Security assumptions:** Replay risk: "With `SIGHASH_ANYPREVOUT` signature replay is possible for different UTXOs with the same `scriptPubKey` and the same value".
- **Consensus requirements:** Soft fork (new BIP 118 public-key type in tapscript).
- **Complexity:** As BIP 341 sighash.
- **Limitations:** Half-spend. A Delving reply to the 2026 vault comparison notes: "Since APOAS commits to neither the input count nor the input index, a transaction with two vault inputs and a single fixed output verifies at both inputs. 200k sats in, 99k out, 101k to the miner" [delving-vault-compare].
- **Relationship to Bitcoin Invariant:** A direct counterexample showing that per-input commitments **without** transaction-wide accounting break conservation of *intended* allocations (value leaks to fees). This is exactly the failure CCV's accumulator and CTV's input-count commitment prevent.
- **Primary references:** https://github.com/bitcoin/bips/blob/master/bip-0118.mediawiki; https://bitcoinops.org/en/topics/sighash_anyprevout/; https://delvingbitcoin.org/raw/2877 (all accessed 2026-12-14).
- **Classification:** Establishes rebindable signatures. **Negative result** for conservation without aggregation.

---

## E. BIP 346: OP_TXHASH (and OP_CHECKTXHASHVERIFY)

- **Identifier/title:** BIP 346 "OP_TXHASH".
- **Authors:** Steven Roose, Brandon Black.
- **Date:** Assigned 2024-04-24. The draft first appeared on Delving 2023-09-30 ("Draft BIP for OP_TXHASH and OP_CHECKTXHASHVERIFY").
- **Status:** **Draft**.
- **Original contribution:**
  - A field selector (`TxFieldSelector`) that hashes chosen transaction fields. It can select individual or ranged inputs and outputs, `TXFS_INPUTS_PREV_VALUES`, and `TXFS_OUTPUTS_VALUES`.
  - Combined with CSFS it gives a "fully generalized signature hash".
  - It "strictly generalizes BIP-119's `OP_CHECKTEMPLATEVERIFY`".
- **Mechanism:** Redefines `OP_SUCCESS189`. The selector can pick "all in/outputs", "the current input index", "the leading in/outputs up to 8,191", or "up to 32 individually selected in/outputs".
- **Relationship to amounts:** "Constructions like `OP_IN_OUT_VALUE` used with `OP_EQUALVERIFY` can be emulated by two `OP_TXHASH` instances ... Neither of these alternatives can be used to enforce small value differences without the availability of 64-bit arithmetic in Script."
- **Security assumptions:** Designer responsibility. The 2026 vault report concludes "TXHASH offers more commitment flexibility at the cost of more designer responsibility" [optech-nl-2026-10-02].
- **Consensus requirements:** Soft fork.
- **Complexity:** Hashing bounded by caching ("leading mode" midstate caching).
- **Limitations:** Equality of hashed fields only, no sums.
- **Relationship to Bitcoin Invariant:** TXHASH can make an input **see** other inputs' and outputs' values (as hashes). Each input can check *equalities* across the transaction (e.g. "out_k value equals in_j value"). Any Σ-type invariant would need the values in clear plus 64-bit add (GSR). It is a transaction-wide *view*, not a transaction-wide *accumulator*.
- **Primary references:** https://github.com/bitcoin/bips/blob/master/bip-0346.md (accessed 2026-12-14).
- **Classification:** **Partially establishes** cross-input/output introspection. **Does not establish** aggregation.

---

## F. Rate-limited vaults, velocity limits, and the fragmentation problem (focus item 4)

| Source | Claim (quoted) |
|---|---|
| Greg Sanders (instagibbs), Delving "OP_VAULT fanfiction for rate-limited and collateralized unvaulting", 2023-08-22 [delving-vault-fanfic] | Splits OP_VAULT into OP_VAULT + OP_REVAULT that pushes the residual value, enabling "per-utxo-rate-limited unvaults (by committing to the unvaulting amount)": `<deposit-delay> OP_CSV OP_DROP OP_DUP <max-val> OP_LEQ OP_VERIFY ...` "with some additional math to break up 'denominations' in the actual use-case." He later adds: "Percentage-based rate-limiting of unvaults would also be great"; "we're definitely at the limit of Bitcoin Script. We'd essentially be re-implementing `OP_DIV` et al just implicitly". The BIP PR form is linked at https://github.com/jamesob/bips/pull/4 (not opened). |
| James O'Beirne, Delving 2025-05-06 [delving-vault-withdraw] | Rate-limiting "is impossible to do without either 64 bit math happening in the script interpreter (read: probably not anytime soon), or shelling out to the C++ implementation with some kind of `OP_VAULT_RATELIMIT` decorator opcode." |
| Greg Sanders on CCV, Delving 1527 #2 | Suggests `OP_IN_AMOUNT` plus a CCV that takes an explicit value and pushes the residual: "rate-limiting / collateral is pretty straight forward". Ingala replies that amounts on the stack are "too error prone to bring in without bignums". |
| Ademan, MCCV (CTV-only vault), Delving 2026-05-28 [delving-mccv] | "Because the timelock scales linearly with the amount withdrawn, the vault provides consensus-enforced limits on withdrawal rate"; **"Tight velocity control requires funds to be consolidated into a single UTXO. This presents a major tradeoff with on-chain privacy."** Optech 2026-06-05: "MCCV avoids one of the fundamental problems solved by BIPs 345 and 443 of combining vaulted inputs by using a single vault UTXO which is expanded and contracted ... **MCCV's rate limiting is not fully possible in multi-UTXO vaults.**" |
| Ingala, OP_VAULT withdrawal thread | CCV leaves rate limiting and collateral to possible future "decorator" opcodes (per O'Beirne in the same thread). |

**Fragmentation analysis (synthesis):**
- Every deployed or proposed rate limit is attached to a *UTXO*: CSV age, per-UTXO `<max-val>`, or the amount-scaled timelock in MCCV.
- If a holder can split one UTXO worth V with per-UTXO cap c per period into k UTXOs, the effective limit becomes k·c per period.
- Covenant-enforced vaults can stop splitting only if every spending path forces outputs back into a single vault output (as MCCV does by construction). That has two costs: no multi-UTXO deposits (privacy and UX), and no aggregation.
- CCV/OP_VAULT aggregate *within one transaction*, but neither carries a cross-transaction "spent this period" counter. Such a counter would need either the state in a single UTXO's data (CCV `data` could hold `last_withdraw_height, spent_in_window`, but then all value must sit in one UTXO), or global state.
- **No proposal reviewed enforces a velocity limit across multiple independent UTXOs without consolidating them.** This is the exact gap the "Bitcoin Invariant" project targets.
- The 2026 comparison report (Lillian Wang) does not appear to analyze rate limits. Its Delving summary lists "partial withdrawals, withdrawal address commitment timing, flexibility for in-transaction fee management, operational complexity, and on-chain cost" [delving-vault-compare]. I did not read the PDF, so its contents are Unverified.

Classification: **Known open problem.** Single-UTXO velocity limits are demonstrated (MCCV, CTV-only, enumerated). Per-UTXO caps are proposed (instagibbs). A cross-UTXO, fragmentation-resistant limit has **no existing mechanism**.

---

## G. Amount-introspection and arithmetic proposals

| Item | Authors | Date | Status | Key point for conservation |
|---|---|---|---|---|
| **OP_INOUT_AMOUNT** (draft BIP outside the repo) | Chris Stewart | Delving 2024-02-12 | Not a numbered BIP; draft at github.com/Christewart/bips (not opened) | "push the input value and a set of output values onto the Script interpreter stack". The first version covered only the current index; Halseth asked for arbitrary indexes "in creating more sophisticated merges/splits of UTXOS" [delving-inout-amount]. |
| **64-bit arithmetic opcodes** | Chris Stewart | 2024-01-10 | BIPs PR #1538 closed unmerged 2025-03-02; Core PR #29221 closed unmerged 2024-08-23 (GitHub API) | Needed for satoshi math. sipa asked why it was not simply expanding the existing opcodes [delving-64bit]. |
| **BIP 440 Varops budget / BIP 441 Restoration of disabled script (tapleaf 0xC2)** ("Great Script Restoration") | Rusty Russell, Julian Moik | Assigned 2026-03-25 | Draft; Inquisition PR #119 open | BIP 441 "Reenables disabled opcodes", "Removes the 32-bit size restriction on numerical values", "Treats all numerical values as unsigned". BIP 440: "The budget is transaction-wide (rather than per-input) to allow for cross-input introspection". GSR has **no introspection opcode** of its own; it supplies arithmetic and CAT for others to use. |
| **CTV++: OP_TEMPLATEHASH (moonsettler variant) + OP_INPUTAMOUNTS** | moonsettler | Delving 2024-12-30 | Idea, not a BIP. Distinct from BIP 446 despite the name. | `OP_INPUTAMOUNTS`: "`n = 0` return the SUM of all input amounts with same script; `n < 0` return the SUM of last abs(n) input amounts including current input; `n > 0` return the SUM of first n input amounts". A **transaction-wide sum primitive** (BTC only, same-script grouping) [delving-ctvpp]. |
| **SIGHASH_OUTPUTDELTABOUNDS** | ZmnSCPxj | Delving 2024-01-31 | Idea | A signature asserts `input_amount - delta_min <= output_amount <= input_amount - delta_max` for one `vout_index`. Per-input bounded delta, signer-based [delving-deltabounds]. |
| **OP_CHECKAMOUNT** (name only) | suggested by Antoine Poinsot | Delving 1527 #13, 2025-06-13 | Idea | Assert annex-declared per-input amount flows. **"OP_CHECKAMOUNTVERIFY" was not found under that name** in any BIP or thread I read (Unverified / not found). |
| **Elements tapscript introspection** (sidechain precedent) | ElementsProject | n/a | Deployed on Elements/Liquid, **not Bitcoin** (deployment date Unverified) | `OP_INSPECTINPUTVALUE`, `OP_INSPECTOUTPUTVALUE`, `OP_INSPECTINPUTASSET`, `OP_ADD64` etc. [elements-opcodes]. Elements also has native multi-asset outputs with per-asset balance rules at consensus. I did not re-verify that in this session (Unverified), but if confirmed it is the clearest precedent for consensus-level conservation of non-BTC units, on a different chain. |

---

## H. BIP 347 OP_CAT, BIP 348 CSFS, BIP 349 INTERNALKEY, BIP 442 PAIRCOMMIT, BIP 446 TEMPLATEHASH, BIP 448 bundle, LNHANCE

- **BIP 347 OP_CAT in Tapscript.**
  - Authors: Ethan Heilman, Armin Sabouri. Assigned 2023-12-11.
  - Status: **Complete** (authors recommend adoption; not deployed). Redefines OP_SUCCESS126.
  - Motivation cites vaults (MES16), CSFS emulation via Schnorr tricks (Poelstra 2021), and that "In practice, today's tapscript can only perform arbitrary computation on 32-bit stack elements".
  - CAT plus Schnorr tricks gives **general and recursive** covenants (introspection by reconstructing the sighash on the stack).
  - Relationship: CAT could in principle let an input rebuild other inputs' amounts from sighash preimages. That is expensive, and amounts stay outside 32-bit math.
  - Related: **ColliderScript** (Heilman, Kolobov, Levy, Poelstra 2024, IACR ePrint 2024/1802, cited in BIP 347; not opened) shows covenants without CAT, at extreme cost.
- **BIP 348 CHECKSIGFROMSTACK** (Brandon Black, Jeremy Rubin; Assigned 2024-11-26; Draft): BIP 340 verification over arbitrary messages (delegation, oracles). It is a covenant building block with TXHASH or CAT.
- **BIP 349 OP_INTERNALKEY** (Black, Rubin; 2024-11-14; Draft): pushes the taproot internal key.
- **BIP 442 OP_PAIRCOMMIT** (moonsettler, Brandon Black; 2024-12-09; Draft): "efficient and secure commitment to pairs of stack elements using a tagged hash", "limited vector commitment functionality". Relevant as the vector-commitment companion that CCV's single data slot needs.
- **LNHANCE:** Brandon Black (reardencode), Delving 2024-01-07: "a combination of BIP119, OP_CHECKSIGFROMSTACK(VERIFY) and OP_INTERNALKEY (together I'm calling these 'LNHANCE')". PAIRCOMMIT was later proposed "as a candidate for addition to LNhance" (Delving 2024-10-25).
- **BIP 446 OP_TEMPLATEHASH** (Gregory Sanders, Antoine Poinsot, Steven Roose; 2026-02-06; Draft; merged on Inquisition).
  - Pushes a tagged hash of nVersion, nLockTime, sha_sequences, **sha_outputs**, annex_present, input_index (and sha_annex).
  - It deliberately omits `sha_prevouts`/`sha_scriptpubkeys` and **`sha_amounts`**: "committing to all spent amounts also makes overcommitting funds to such a script result in the output being forever unspendable instead of the excess just going to fees at spend time."
- **BIP 448 Taproot-native (Re)bindable Transactions** (same authors; 2026-03-11; Draft): a deployment bundle of BIP 446 + 348 + 349, motivated by LN-Symmetry, Ark variants and PTLCs. Optech 2026-12-04 reports an LN-Symmetry signet toy using this set.
- **Classification (all of H):** Building blocks for template or general covenants. None defines amount aggregation. CAT+CSFS-style introspection could emulate a transaction-wide check only at large cost and within 32-bit arithmetic.
- **References:** the BIP files at https://github.com/bitcoin/bips/blob/master/ (bip-0347.mediawiki, bip-0348.md, bip-0349.md, bip-0442.md, bip-0446.md, bip-0448.md); https://delvingbitcoin.org/raw/376; https://delvingbitcoin.org/raw/1216; Optech topics op_cat, op_checksigfromstack (all accessed 2026-12-14).

---

## I. Key-tweak and Merkle opcodes: BIP 449 OP_TWEAKADD, OP_TAPLEAF_UPDATE_VERIFY, BIP 116 MERKLEBRANCHVERIFY, "OP_TWEAKVERIFY"

- **BIP 449 OP_TWEAKADD** (Jeremy Rubin; Assigned 2026-03-05; Draft): "takes an x-only public key and a 32-byte integer `t` ... pushes the x-only public key corresponding to `P + t*G`". This allows in-script computation of tweaked keys, i.e. the "output key = f(data)" construction that CCV builds in.
- **"OP_TWEAKVERIFY":** **not found** as a BIP or in the threads read. The closest items are BIP 449 and the TLUV proposal (Unverified as a distinct proposal).
- **OP_TAPLEAF_UPDATE_VERIFY (TLUV):** Anthony Towns, Bitcoin-Dev September 2021 (Optech newsletter 2021-09-15, linked from the vaults/joinpools topics; I did not open the email). It updates the internal key and the tapleaf set of the spent output into an output. Intended for joinpools. Not a BIP (Unverified).
- **BIP 116 MERKLEBRANCHVERIFY** (Mark Friedenbach, Kalle Alm, BtcDrak; Assigned 2017-08-25; **Draft**): verify Merkle inclusion in script. Together with BIP 117 (tail-call) it was an early MAST approach superseded in practice by Taproot. It gives vector commitments (relevant to rights registries), but no outputs.
- **References:** https://github.com/bitcoin/bips/blob/master/bip-0449.md; .../bip-0116.mediawiki; https://bitcoinops.org/en/topics/joinpools/ (accessed 2026-12-14).

---

## J. Recursive vs non-recursive covenants; quines; "MEVil"

- **Non-recursive (template):** CTV, TEMPLATEHASH, APO-as-covenant. The next transaction is fixed, so restrictions can only last a pre-enumerated number of steps (MCCV's DAG).
- **Recursive / state-carrying:** CCV (taptree = -1 lets an output re-use the input's program; data updates give a state machine), CAT+CSFS, TXHASH+CSFS, TLUV, Simplicity. These allow *perpetual* rights ledgers, i.e. a rights balance that survives arbitrarily many transfers.
- **Risks discussed:** MEV from recursive covenants (Optech 2022-05-25, 2022-03-09); "Perpetually KYC'd Coins Using Evil Covenants" (Delving 2024-02-13, title only). In the withdrawal thread Ingala argues CCV and OP_VAULT have identical "MEVil" potential.
- **Quines:** Bram Cohen (Delving 2025-05-02) proposes incremental SHA256 opcodes, `OP_IN_REVERSE`, and `OP_ASSERT_OUTPUT` ("takes a hash of a Bitcoin Script and an amount and requires that an output corresponding to that be in the transaction") for recursive covenants [delving-quines].
- **Relationship:** A conservation law over rights that persists across transfers *requires* recursion (each output must carry the same rule). Non-recursive designs only give finite-horizon conservation.

---

## K. Simplicity

- **Identifier/title:** Simplicity (a combinator language with jets and formal semantics).
- **Authors:** Russell O'Connor (Blockstream). Author attribution is general knowledge; Optech's primary link is Blockstream's 2018-11-28 announcement (not opened; Unverified).
- **Status:** On Bitcoin, "a soft fork ... proposal has not yet been made" per the Optech topic, but an Inquisition PR "Binana 2026-0003 Simplicity implementation" (#115) is open. Optech lists SimplicityHL (2025-08-22). Deployment on Liquid is **Unverified** in this session.
- **Contribution and relationship:** It is fully expressive with full transaction introspection (via jets) and static cost bounds. It could express a transaction-wide Σ check inside each input (O(n) per input → O(n²) total unless a single aggregator input is designated). This is the same structural issue Ingala raises. It is the most general "script-enforced" route and still gives no consensus-level accumulator.
- **References:** https://bitcoinops.org/en/topics/simplicity/ (accessed 2026-12-14).

---

## L. L2 constructions

| Construction | Authors / origin | Status | Enforcement | Relationship to conservation of rights |
|---|---|---|---|---|
| **BitVM** ("Compute Anything on Bitcoin") | Robin Linus, 2023-12-12 (PDF) | Deployable, no soft fork; two-party | O + S (fraud proofs via hashlocks/Lamport-style bit commitments, presigned challenge-response) | Verifies arbitrary computation *optimistically*. Correctness of a rights ledger can be challenged, but enforcement is by punishing the prover, with a liveness and challenge-period assumption. |
| **BitVM2** ("Bridging Bitcoin to Second Layers") | Linus, Aumayr, Zamyatin, Pelosi, Avarikioti, Maffei | Paper; "Our construction requires no consensus changes"; bridge safety "1-of-n" during setup, liveness needs "one active rational operator" | O + S | Permissionless challengers. Conservation is enforced by SNARK verification split across transactions under 1-of-n honesty. |
| **BitVM3** ("Efficient Bitcoin Bridges via Garbled Circuits") | Robin Linus Woll, Alexopoulos, Aumayr, Avarikioti, Maffei, Tse | IACR ePrint 2026/933 (metadata read) | O | Garbled-circuit variant (contents not read; Unverified). |
| **Ark** | Burak Keceli, Bitcoin-Dev 2023-05 (Optech 2023-05-31) | Implementations: Arkade, Second (bark); Optech lists "Wavelength released on mainnet as an alpha" (2026-11-20) | O (presigned trees) + S (timelocks); with CTV or TEMPLATEHASH less interactive | VTXOs are off-chain claims on a shared UTXO. Conservation of the sum of VTXOs relative to the round output is a **presigned-tree** property; the operator cannot inflate it because the tree outputs are fixed by signatures. There is an expiry assumption (users must refresh before the absolute timelock). |
| **CoinPool / joinpools / payment pools** | CoinPool: Antoine Riard and Gleb Naumenko, Bitcoin-Dev 2020-06 (Optech 2020-06-17); joinpool: David Harding gist | Proposals; CTV payment pool PoC (Optech 2025-01-24) | O (n-of-n presigned) or S (with TLUV/CCV/CTV) | Per-member balance withdrawal needs "partial exit while preserving the rest", which is exactly CCV's *deduct + default* pattern (Ingala notes withdrawing one balance "would likely require a `CHECKSIG` or additional introspection on the exact amount"). |
| **Channel factories** | Conrad Burchert, Christian Decker, Roger Wattenhofer ("Scalable Funding of Bitcoin Micropayment Channel Networks"); timeout trees (John Law); SuperScalar (Delving 2024) | Research and implementation reports | O | Hierarchical presigned splits of a shared UTXO. Conservation of channel balances is enforced by n-of-n signatures. |
| **Eltoo / LN-Symmetry** | Christian Decker, Rusty Russell, Olaoluwa Osuntokun ("eltoo: A Simple Layer2 Protocol for Bitcoin"; date c.2018, Unverified) | Needs APO or TEMPLATEHASH+CSFS (BIP 448); signet toy 2026-12 (Optech) | O + S | Latest state replaces earlier states, with no penalty. Conservation of the channel balance holds by update-transaction signatures. |
| **Bitcoin PIPEs v2** | Misha Komarov, Delving 2026-02 | Protocol | O (key release conditioned on proof; witness-encryption-style) | Pseudo-covenants without a soft fork; trust assumptions are in the cryptographic construction (not analyzed here). |
| **Incentive-based pseudo-covenants** | Jeremy Rubin (Optech 2024-12-13) | Paper | W/O (oracle with a fidelity bond) | Punishes but "prevents victims from recovering their lost value". |
| **Fraud-proof aggregate exit for L2 pools** | Salvatore Ingala, Delving 2023-12-16 | Idea | S (MATT/CCV) + O | Off-chain `user:balance` list committed in one UTXO. Withdrawal correctness is checked by fraud proofs over Merkle updates. This is a *conservation-of-balances* model under an optimistic assumption. |

References for §L (all accessed 2026-12-14):
- https://bitvm.org/bitvm.pdf, https://bitvm.org/bitvm_bridge.pdf, https://bitvm.org/bitvm2, https://eprint.iacr.org/2026/933
- https://bitcoinops.org/en/topics/ark/, https://bitcoinops.org/en/newsletters/2023/05/31/
- https://bitcoinops.org/en/topics/joinpools/, https://bitcoinops.org/en/newsletters/2020/06/17/
- https://bitcoinops.org/en/topics/channel-factories/, the Burchert–Decker–Wattenhofer PDF (ETH TIK URL)
- https://blockstream.com/eltoo.pdf, https://bitcoinops.org/en/topics/eltoo/
- https://bitcoinops.org/en/newsletters/2026/02/20/, https://bitcoinops.org/en/newsletters/2024/12/13/
- https://delvingbitcoin.org/raw/297

---

## M. Synthesis for focus item 3: does any proposal enforce a transaction-wide invariant across independently executed input scripts?

1. **Yes, for BTC value only, via deferred / shared accounting:**
   - **BIP 345** introduced *deferred checks* ("executed only after all input scripts have been validated, and is based on aggregate information collected during each input's EvalScript run"). It is now Closed.
   - **BIP 443** has a transaction-wide `output_min_amount[]` accumulator with `output_checked_default/deduct[]` exclusivity flags, initialized "once for the entire transaction, before any of the transaction input's scripts are evaluated". It is the live successor.
   - Both enforce `amount(out_j) >= Σ assigned input value`, opt-in per script.
2. **Transaction-wide views without accumulators:**
   - TXHASH (BIP 346): selective hashing of other inputs and outputs.
   - CTV and TEMPLATEHASH: whole-output-set commitment. CTV also commits to the input count and index; TEMPLATEHASH commits to the input index but not the count.
   - BIP 341 sighash: all input amounts and all outputs.
   - These permit equality constraints, not sums.
3. **Transaction-wide sum primitive (idea only):** `OP_INPUTAMOUNTS` (moonsettler 2024) returns sums over input ranges or same-script inputs.
4. **Per-input pre-declared flows (idea):** AntoineP's annex-based amount constraints validated before script execution, preserving parallel input validation. This is the main design debate around CCV and is unresolved.
5. **Resource model:** BIP 440 makes the varops budget *transaction-wide* explicitly "to allow for cross-input introspection".
6. **Non-BTC resources:** **No reviewed Bitcoin proposal enforces transaction-wide conservation of a non-BTC resource at the consensus or script layer.**
   - CCV's `data` is equality-checked only.
   - Script-level emulation needs a designated aggregator input, vector commitments and 64-bit arithmetic (GSR).
   - Off-chain systems (presigned trees, BitVM, Ark, client-side validation protocols covered by Researcher B) enforce such invariants under O/W assumptions.
   - The only consensus-level precedent found is on the Elements sidechain, not on Bitcoin, and I did not re-verify it in this session (Unverified).

**Gap statement for the project:** No existing proposal provides "conservation of an arbitrary committed quantity across all inputs and outputs of a transaction, with anti-double-counting, without new global state". The natural generalization would be CCV's accumulator, keyed by a rights identifier inside the data commitment instead of satoshis. Its design trade-off (deferred/shared state vs annex pre-declaration) is already mapped in the Delving 1527 thread. Velocity limits across fragmented UTXOs remain unsolved without consolidation or global state.
