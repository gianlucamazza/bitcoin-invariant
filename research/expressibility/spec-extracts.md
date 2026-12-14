# Spec extracts for the expressibility and cost comparison

Purpose: exact specification text for hand-assembling script templates and counting bytes. This file extracts specs only; it does not design anything.

Access date for every source: **2026-12-14**. Texts were fetched from `raw.githubusercontent.com/bitcoin/bips/master/<file>` unless noted. Quotes are verbatim, with MediaWiki/Markdown markup simplified. "Not specified" means the text was searched and the item is absent.

Sources:
- BIP 443: https://raw.githubusercontent.com/bitcoin/bips/master/bip-0443.mediawiki
- BIP 440: https://raw.githubusercontent.com/bitcoin/bips/master/bip-0440.mediawiki
- BIP 441: https://raw.githubusercontent.com/bitcoin/bips/master/bip-0441.mediawiki
- BIP 346: https://raw.githubusercontent.com/bitcoin/bips/master/bip-0346.md
- BIP 341 / 342 / 141 / 65 / 112: `.../bip-0341.mediawiki`, `bip-0342.mediawiki`, `bip-0141.mediawiki`, `bip-0065.mediawiki`, `bip-0112.mediawiki`
- BIP index: https://raw.githubusercontent.com/bitcoin/bips/master/README.mediawiki
- Elements: https://raw.githubusercontent.com/ElementsProject/elements/master/doc/tapscript_opcodes.md (raw form of https://github.com/ElementsProject/elements/blob/master/doc/tapscript_opcodes.md)
- Bitcoin Core opcode table: https://raw.githubusercontent.com/bitcoin/bitcoin/master/src/script/script.h

---

## 1. BIP 443 OP_CHECKCONTRACTVERIFY (CCV)

Header: "BIP: 443 / Layer: Consensus (soft fork) / Title: OP_CHECKCONTRACTVERIFY / Authors: Salvatore Ingala / Status: Draft / Type: Specification / Assigned: 2025-05-08".

### 1.1 Opcode byte
§Specification: "The tapscript opcode `OP_SUCCESS187` (`0xbb`) is constrained with new rules to implement `OP_CHECKCONTRACTVERIFY`."

**The opcode byte is 0xbb (OP_SUCCESS187), assigned in the BIP.** It is one byte. BIP 346 confirms this: "Note that `OP_SUCCESS187` is used by BIP-443 (`OP_CHECKCONTRACTVERIFY`)".

### 1.2 Stack arguments (bottom-to-top)
§Specification: "When evaluating `OP_CHECKCONTRACTVERIFY` (`OP_SUCCESS187`, `0xbb`), the expected format of the stack, shown bottom-to-top, is:

```
<data> <index> <pk> <taptree> <mode>
```

where:
* `<mode>` is a minimally encoded integer, according to one of the values defined below.
* `<taptree>` is the Merkle root of the taproot tree, or a minimally encoded `-1`, or the empty buffer.
* `<pk>` is called the *naked key*, and it's a valid 32-byte x-only public key, or a minimally encoded `-1`, or the empty buffer.
* `<index>` is a minimally encoded -1, or a minimally encoded non-negative integer.
* `<data>` is a buffer of arbitrary length."

`mode` is on top of the stack and `data` is deepest. The opcode pops all five and pushes nothing. The pseudocode ends with `stack.pop(5)  # drop all 5 stack elements`. It is a pure VERIFY opcode.

### 1.3 What is checked
§Specification summary: "Verify that the input/output with the given 'index' is a P2TR UTXO whose taproot output key is obtained from 'pk', tweaked with the hash of 'data' (if non-empty), then taptweaked with 'taptree' (if non-empty)."

Data tweak: "If the `<data>` is non-empty, then the additive tweak for the data is computed as: `data_tweak = sha256(pk || data)`". §Script support: the helper "is a variant of `taproot_tweak_pubkey` from BIP341, except that a regular SHA256-hash is used instead of a tagged hash, and the pubkey is returned unchanged if the length of `data` is 0."

```python
def tweak_embed_data(pubkey, data):
    assert len(pubkey) == 32
    if len(data) == 0:
      return None, pubkey
    data_tweak = sha256(pubkey + data)
    t = int_from_bytes(data_tweak)
    if t >= SECP256K1_ORDER:
        raise ValueError
    P = lift_x(int_from_bytes(pubkey))
    if P is None:
        raise ValueError
    Q = point_add(P, point_mul(G, t))
    return 0 if has_even_y(Q) else 1, bytes_from_int(x(Q))
```

Script check (pseudocode): `_, internal_key = tweak_embed_data(naked_key, data)`. Then, if `len(taptree) != 0`, it must be 32 bytes, and `_, final_key = taproot_tweak_pubkey(internal_key, taptree)`. Otherwise `final_key = internal_key`. It fails `if target_script != P2TR(final_key)`.

### 1.4 Special values
§Specification: "The following values of the other parameters have special meanings:
* If the `<taptree>` is -1, it is replaced with the Merkle root of the current input's tapscript tree. If the taptree is the empty buffer, then the taptweak is skipped.
* If the `<pk>` is 0, it is replaced with the NUMS x-only pubkey `0x50929b74c1a04954b78b4b6035e97a5e078a5a0f28ec96d547bfee9ace803ac0` defined in BIP-341. If the `<pk>` is -1, it is replaced with the taproot internal key of the current input.
* If the `<index>` is -1, it is replaced with the index of the current input.
* If the `<data>` is the empty buffer, then there is no data tweak for the input/output being checked.

Any other value of the `<taptree>`, `<pk>`, `<index>` or `<data>` parameters is invalid, and makes the opcode immediately fail validation."

§Examples: "In these examples, `<>` (empty buffer) and `0` both refer to an empty stack element." So `pk = 0` (NUMS) and `pk = <>` are the same element, pushed by OP_0.

### 1.5 Modes (numeric values)
§Specification:
- "`CCV_MODE_CHECK_INPUT = -1`: Check an input's script; no amount check."
- "`CCV_MODE_CHECK_OUTPUT = 0`: Check an output's script; preserve the (possibly residual) amount."
- "`CCV_MODE_CHECK_OUTPUT_IGNORE_AMOUNT = 1`: Check an output's script; ignore amounts."
- "`CCV_MODE_CHECK_OUTPUT_DEDUCT_AMOUNT = 2`: Check an output's script; deduct the output amount from the input's residual amount."
- "Any other value of the `<mode>` makes the opcode succeed validation immediately for the current input."

The pseudocode states the same: `if mode < CCV_MODE_CHECK_INPUT or mode > CCV_MODE_CHECK_OUTPUT_DEDUCT_AMOUNT: return success()  # undefined mode is OP_SUCCESS`.

§Design/Output amounts:
- "*default*: the residual amount of the current input must be preserved in the output (aggregate across the inputs that specify the output);"
- "*ignore*: the output amount is ignored."
- "*deduct*: the amount of the checked output is subtracted from the amount of the current input (the residual amount is then available for further checks);"
- "Remark: validation fails if the amount of an output is checked with both the *default* and the *deduct* logic in the same transaction, or multiple times with the *deduct* logic."
- "Remark: it is allowed for multiple inputs to check the same output with the *default* logic."

### 1.6 Per-transaction deferred state
§Transaction-wide initialization: "This is executed once for the entire transaction, before any of the transaction input's scripts are evaluated. It initializes three arrays that are used to keep track of the amount information of the output."
```python
  output_min_amount = [0] * n_outputs
  output_checked_default = [False] * n_outputs
  output_checked_deduct = [False] * n_outputs
```
§Input initialization: "This is executed at the beginning of the evaluation of each input's script. It initializes the residual amount to equal the full amount of the current input."
```python
  residual_input_amount = inputs[this_input_index].amount
```
Amount checks in the opcode evaluation:
```python
  if mode == CCV_MODE_CHECK_OUTPUT:
    if output_checked_deduct[index]:
      return fail()
    output_min_amount[index] += residual_input_amount
    residual_input_amount = 0
    if outputs[index].amount < output_min_amount[index]:
      return fail()
    output_checked_default[index] = True
  elif mode == CCV_MODE_CHECK_OUTPUT_DEDUCT_AMOUNT:
    if residual_input_amount < outputs[index].amount:
      return fail()
    if output_checked_default[index] or output_checked_deduct[index]:
      return fail()
    residual_input_amount = residual_input_amount - outputs[index].amount
    output_checked_deduct[index] = True
```
Notes on this text:
- The check is an inequality: `outputs[index].amount < output_min_amount[index]` fails. Extra value in a default-checked output passes.
- The output-amount check is applied cumulatively, at each CCV call, against the running `output_min_amount[index]`. The BIP text does not describe a separate end-of-transaction pass. Whether order-dependence matters is not discussed in the BIP (Not specified).

### 1.7 Sigops / cost accounting
§"sigops budget": "TODO". §"Policy changes": "TODO". **Not specified.** The BIP gives no sigops charge, varops cost, or weight cost for CCV.

### 1.8 Can CCV read or compare an arbitrary amount on the stack? Does it push amounts?
- **No.** No stack argument is an amount, and the opcode only pops 5 elements and pushes nothing (`stack.pop(5)`). Amounts enter only through the internal `residual_input_amount` and `outputs[index].amount`.
- The deduct mode cannot fix an exact output amount. §Output amounts: "Note that the *deduct* semantic does not allow to check the exact amount of its output. Therefore, in contracts using a scheme similar to figure 3 or 4 above, amounts should be constrained either with a signature, or with future introspection opcodes that allow fixing the amount. In lack of that, amounts would be malleable."
- Ignore mode, §Examples: "Remark: amounts are malleable with this check alone; therefore, it is expected that the amount is also checked with separate introspection opcodes."
- Fees, §Paying fees: "transaction fees must be paid exogenously. This can be achieved by adding an extra input to the transaction, by using an anchor output, or with other future mechanisms." Also: "The *ignore* amount mode is not a safe mechanism for paying endogenous fees ... This mode is included for forward compatibility with potential future soft forks that may introduce other amount-related logic".

### 1.9 Examples and sizes
§Examples gives parameter templates only:
- check current-input data: `<data> <index=-1> <pk=naked_pk> <taptree=-1> <mode=-1> OP_CHECKCONTRACTVERIFY`
- check input `in_i`
- output with data + mode 0
- output with `<data=<>> <index=out_i> <pk=output_pk> <taptree=<>> <mode=0>`
- output with mode 1
- a deduct (mode 2) to output 0 followed by a default (mode 0) to output 1 with `<pk=-1> <taptree=-1>`

**Script sizes: Not specified** (the BIP gives no byte counts). §Applications: "TODO". The BIP has **no vault example or vault script size** (Not specified). §Implementation points to Bitcoin Core PR https://github.com/bitcoin/bitcoin/pull/32080 (not opened here). §Deployment: "The activation mechanism, and the set of other BIPs to be concurrently deployed, are to be determined."

---

## 2. BIP 440 and BIP 441 ("Great Script Restoration")

### 2.1 Headers
- BIP 440: "Title: Varops Budget For Script Runtime Constraint / Authors: Rusty Russell, Julian Moik / Status: Draft / Type: Specification / Assigned: 2026-03-25 / Version: 0.2.1".
- BIP 441: "Title: Restoration of disabled script (Tapleaf 0xC2) / Authors: Rusty Russell, Julian Moik / Status: Draft / Assigned: 2026-03-25 / Version: 0.2.2 / Requires: 440".
- The BIP index (README) lists both as Draft.

### 2.2 BIP 441 scope (§Abstract)
"This BIP introduces a new tapleaf version (0xc2) which restores Bitcoin script to its pre-0.3.1 capability ... In particular, this BIP:
* Reenables disabled opcodes.
* Increases the maximum stack object size from 520 bytes to 4,000,000 bytes.
* Introduces a total stack byte limit of 8,000,000 bytes.
* Increases the maximum total number of stack objects from 1,000 to 32,768.
* Removes the 32-bit size restriction on numerical values.
* Treats all numerical values as unsigned."

§Execution: "If a taproot leaf has a version of 0xc2, execution of opcodes is as defined below. All opcodes not explicitly defined here are treated exactly as defined by BIP342."

GSR applies **only in leaf version 0xc2**. The control block's first byte uses 0xc2 instead of 0xc0, so the control block size is unchanged.

### 2.3 Re-enabled opcodes
§Enabled Opcodes: "Fifteen opcodes that were removed in v0.3.1 are re-enabled in 0xC2 Tapscript." ... "These are popped off the stack in right-to-left order, i.e. [A B] means pop B off the stack, then pop A off the stack."

| Mnemonic | Opcode (dec) | Input | Varops cost (verbatim) |
|---|---|---|---|
| OP_CAT | 126 | [A B] | (length(A) + length(B)) * 3 |
| OP_SUBSTR | 127 | [A BEGIN LEN] | (wordspan(LEN) + wordspan(BEGIN)) * 2 + MIN(Value of LEN, MAX(length(A) - Value of BEGIN, 0)) * 3 |
| OP_LEFT | 128 | [A OFFSET] | wordspan(OFFSET) * 2 |
| OP_RIGHT | 129 | [A OFFSET] | wordspan(OFFSET) * 2 + MIN(Value of OFFSET, length(A)) * 3 |
| OP_INVERT | 131 | [A] | wordspan(A) * 4 |
| OP_AND | 132 | [A B] | (wordspan(A) + wordspan(B)) * 2 |
| OP_OR | 133 | [A B] | MIN(wordspan(A), wordspan(B)) * 4 |
| OP_XOR | 134 | [A B] | MIN(wordspan(A), wordspan(B)) * 4 |
| OP_UPSHIFT (née OP_LSHIFT) | 152 | [A BITS] | wordspan(BITS) * 2 + (Value of BITS) / 8 * 2 + length(A) * 3. If BITS % 8 != 0, add wordspan(length(A) + (Value of BITS) / 8) * 4 |
| OP_DOWNSHIFT (née OP_RSHIFT) | 153 | [A BITS] | wordspan(BITS) * 2 + MAX((length(A) - (Value of BITS) / 8), 0) * 3 |
| OP_2MUL | 141 | [A] | wordspan(A) * 7 |
| OP_2DIV | 142 | [A] | wordspan(A) * 4 |
| OP_MUL | 149 | [A B] | (length(A) + length(B)) * 3 + wordspan(A) / 8 * wordspan(B) * 27 (BEWARE OVERFLOW) |
| OP_DIV | 150 | [A B] | wordspan(A) * 18 + wordspan(B) * 4 + wordspan(A)^2 * 2 / 3 (BEWARE OVERFLOW) |
| OP_MOD | 151 | [A B] | wordspan(A) * 18 + wordspan(B) * 4 + wordspan(A)^2 * 2 / 3 (BEWARE OVERFLOW) |

Extended (redefined) opcodes, §Extended Opcodes: "The opcodes OP_ADD, OP_SUB, OP_1ADD and OP_1SUB are redefined in 0xC2 Tapscript to operate on variable-length unsigned integers. These always produce minimal values (no trailing zero bytes)."
- OP_ADD (147): `MAX(wordspan(A), wordspan(B)) * 9`
- OP_1ADD (139): `MAX(wordspan(1), wordspan(A)) * 9`
- OP_SUB (148): "Subtract B from A where B is <= A". The rule: "If there was final underflow, fail validation." Cost `MAX(wordspan(A), wordspan(B)) * 6`.
- OP_1SUB (140): "Subtract 1 from (non-zero) A". Cost `MAX(wordspan(1), wordspan(A)) * 6`.

Opcodes turned into OP_SUCCESS in 0xc2, §SUCCESS Opcodes: "OP_1NEGATE = OP_SUCCESS79", "OP_NEGATE = OP_SUCCESS143", "OP_ABS = OP_SUCCESS144". Rationale: "Negative numbers are not natively supported in 0xC2 Tapscript."

Limited hashing: "OP_RIPEMD160 and OP_SHA1 are now defined to FAIL validation if their operands exceed 520 bytes."

### 2.4 Numeric semantics
- §Arbitrary-length Values: "the little-endianness of stack values is once more exposed to the Script author".
- "only arithmetic operations (those which treat operands as numbers) normalize their results: bit and byte operations do not." Arithmetic ops that normalize: "OP_1ADD, OP_1SUB, OP_2MUL, OP_2DIV, OP_ADD, OP_SUB, OP_MUL, OP_DIV, OP_MOD, OP_MIN, OP_MAX". Also: "Note that "0 OP_ADD" can always be used to cheaply normalize the top stack element."
- §Non-Arithmetic Opcodes: "The following opcodes are redefined in 0xC2 Tapscript to read numbers from the stack as arbitrary-length little-endian values (instead of CScriptNum): OP_CHECKLOCKTIMEVERIFY, OP_CHECKSEQUENCEVERIFY, OP_VERIFY, OP_PICK, OP_ROLL, OP_IFDUP, OP_CHECKSIGADD". For CLTV/CSV: "the decoded value MUST be less than 2^32". "These opcodes are redefined in 0xC2 Tapscript to write numbers to the stack as minimal-length little-endian values (instead of CScriptNum): OP_CHECKSIGADD, OP_DEPTH, OP_SIZE".
- Success rule: "4. (ii) If the execution results in anything but exactly one element on the stack which contains one or more non-zero bytes, fail." It costs "wordspan(A) * 2 (COMPARINGZERO)".
- Summary: numbers are **arbitrary-length, unsigned, little-endian**, and arithmetic results are minimal (no trailing zero bytes). Element size is up to 4,000,000 bytes. A raw 8-byte LE satoshi amount is therefore a valid operand. Arithmetic on it may yield a shorter, normalized result. This last point is an inference from the quoted rules.

### 2.5 Cost model (BIP 440)
- §Design: "A per-transaction integer "varops budget" is determined by multiplying the total transaction weight by the fixed factor 10,000 ... The budget is transaction-wide (rather than per-input) to allow for cross-input introspection: a small input may reasonably access larger inputs."
- "Opcodes consume budget as they are executed, based on the length (not generally the value) of their parameters".
- §Cost Categories: "Signature operations cost 500,000 (10,000 * 50) units each"; "Hashing costs 50 units per byte hashed"; "OP_ROLL costs an additional 48 units ... per stack entry moved"; "Fast operations cost 2 units per byte output"; "Copying operations cost 3 units per byte output"; "Arithmetic operations ... cost 6 units per byte output"; "Other operations cost 4 units per byte output."
- Word span: "`wordspan(n) = ((n + 7) / 8) * 8` is a byte count rounded up to the next 8-byte boundary".
- Examples: OP_EQUAL / OP_EQUALVERIFY cost "If length(A) != length(B): 0, otherwise length(A) * 2". OP_DUP costs `length(A) * 3`. OP_SHA256 costs `(Length of the operand) * 50`. OP_LESSTHAN / OP_GREATERTHANOREQUAL etc. cost `MAX(wordspan(A), wordspan(B)) * 2`.
- BIP 441 §Misc: OP_CHECKSIG / OP_CHECKSIGVERIFY cost "500,000". OP_CHECKSIGADD costs `MAX(wordspan(1), wordspan(number operand)) * 9 + 500,000`. CLTV/CSV cost `wordspan(operand) * 2`. "Any opcodes not mentioned in this document or the preceding list have a cost of 0".

### 2.6 Does GSR push input/output amounts?
**No.** Neither BIP 440 nor BIP 441 defines any transaction-introspection opcode. The only opcodes they define are the 15 re-enabled ones, the redefined arithmetic and number-reading opcodes, and the costing of existing opcodes. BIP 441's rationale mentions introspection only as a future use: "Putting the entire transaction on the stack is a foreseeable use case", and "(with introspection) parts of transactions". Amount introspection needs another proposal. Candidates found:

- **BIP 346 OP_TXHASH:** selects amounts but only **hashes** them (see §3).
- **CAT + CSFS sighash reconstruction:** BIP 341 SigMsg commits to amounts. It has "*sha_amounts* (32): the SHA256 of the serialization of all input amounts" and, with ANYONECANPAY, "*amount* (8): value of the previous output spent by this input". It also has "*sha_outputs* (32): the SHA256 of the serialization of all outputs in `CTxOut` format". A script could supply these as witness preimages and rebuild the hash with OP_CAT (BIP 347 / BIP 441) plus a signature check against a stack message (BIP 348). No BIP specifies this construction (it is a technique; Not specified as a BIP).
- **OP_INOUT_AMOUNT** (Chris Stewart; Delving 2024-02-12): not a numbered BIP. Its text was not re-read here (Unverified; see covenants.md §G).
- **Elements OP_INSPECTINPUTVALUE / OP_INSPECTOUTPUTVALUE:** Liquid/Elements only (see §4).
- **BIP index:** the README lists no numbered BIP whose title is amount introspection. Searching README.mediawiki for "amount", "inout" and "introspect" gave no hits.

---

## 3. BIP 346 OP_TXHASH

Header: "BIP: 346 / Title: OP_TXHASH / Authors: Steven Roose, Brandon Black / Status: Draft / Assigned: 2024-04-24".

- Opcode, §OP_TXHASH: "`OP_TXHASH` redefines the `OP_SUCCESS189` tapscript opcode (`0xbd`) as a soft fork upgrade."
- Semantics: "There is at least one element on the stack, fail otherwise. The element is interpreted as the TxFieldSelector and is popped off the stack. The TxFieldSelector must be valid, fail otherwise. The 32-byte TxHash of the transaction at the current input index, calculated using the given TxFieldSelector is pushed onto the stack."
- Amount selection, second byte of the TxFieldSelector:
  - "5: prevout values (`TXFS_INPUTS_PREV_VALUES`)"
  - "8: values (`TXFS_OUTPUTS_VALUES`)"
  - Short 1-byte form bit 6: "`TXFS_INPUTS_PREV_SCRIPTPUBKEYS | TXFS_INPUTS_PREV_VALUES`".
  - In/output selection: all, current, leading up to 8,191, or "up to 32 individually selected in/outputs".
- **Yes, a selector can pick input and output amounts.**
- **Output is a hash only (confirmed).** It is always "The 32-byte TxHash". Raw-field push is reserved for a hypothetical future opcode. §Motivation: "The TxFieldSelector construction would work well with a hypothetical opcode `OP_TX` that allows for directly introspecting the transaction by putting the fields selected on the stack instead of hashing them together." Also: "(For potential other uses of the TxFieldSelector (like a hypothetical `OP_TX`), this bit can be repurposed.)"
- Amount equality and arithmetic, §Comparing: "Constructions like `OP_IN_OUT_VALUE` used with `OP_EQUALVERIFY` can be emulated by two `OP_TXHASH` instances by using the TxFieldSelector to select a single input value first and a single output value second and enforcing equality on the hashes. Neither of these alternatives can be used to enforce small value differences without the availability of 64-bit arithmetic in Script."
- Special selectors:
  - "the empty value, zero bytes long: it is set equal to `TXFS_SPECIAL_TEMPLATE`, the de-facto default value which means everything except the prevouts and the prevout scriptPubkeys and amounts."
  - The 1-byte short form emulates sighash types (e.g. `ALL` = `0b11111111`).
- Cost, §Resource limits: "Using the same validation budget ("sigops budget") introduced in BIP-0342, each TransactionHash decreases the validation budget by 25."
- Exact per-field serialization inside the hash: defined in the reference implementation `bip-0346/ref-impl/src/main.rs`, which was not opened here (Unverified).

---

## 4. Elements tapscript introspection opcodes (alternative covenant composition)

Source: ElementsProject `doc/tapscript_opcodes.md`. These are Elements/Liquid only, not Bitcoin.

Introspection (quoted):
- "Define `OP_SUCCESS199` as `OP_INSPECTINPUTOUTPOINT`: Pop a `CScriptNum` input index `idx` and push the outpoint as a tuple. First push the `txid`(32) of the `prev_out`, followed by a 4 byte push of `vout` followed by a push for the outpoint_flag(1)".
- "Define `OP_SUCCESS200` as `OP_INSPECTINPUTASSET`: Pop a `CScriptNum` input index `idx` and push the `nAsset` onto the stack as two elements. The first push the assetID(32), followed by the prefix(1)".
- "Define `OP_SUCCESS201` as `OP_INSPECTINPUTVALUE`: Pop a `CScriptNum` input index `idx` and push the `nValue` as a tuple, value(8 byte LE, 32) followed by prefix(1),"
- "Define `OP_SUCCESS202` as `OP_INSPECTINPUTSCRIPTPUBKEY`: ... If the scriptPubKey is a native segwit program, push the witness program(2-40) followed by a push for segwit version(0-1)."
- "Define `OP_SUCCESS203` as `OP_INSPECTINPUTSEQUENCE`" and "Define `OP_SUCCESS204` as `OP_INSPECTINPUTISSUANCE`".
- "Define `OP_SUCCESS205` as `OP_PUSHCURRENTINPUTINDEX` that pushes the current input index as `CScriptNum`."
- "Define `OP_SUCCESS206` as `OP_INSPECTOUTPUTASSET`: Pop a `CScriptNum` input index `idx` and push the `nAsset` as a tuple, first push the assetID(32), followed by the prefix(1)"
- "Define `OP_SUCCESS207` as `OP_INSPECTOUTPUTVALUE`: Pop a `CScriptNum` input index `idx` and push the `nValue` as a tuple, value(8 byte LE, 32) followed by prefix"
- "Define `OP_SUCCESS208` as `OP_INSPECTOUTPUTNONCE`" and "Define `OP_SUCCESS209` as `OP_INSPECTOUTPUTSCRIPTPUBKEY`".
- "`OP_SUCCESS210` `OP_INSPECTVERSION`", "`OP_SUCCESS211` `OP_INSPECTLOCKTIME`", "`OP_SUCCESS212` `OP_INSPECTNUMINPUTS`: Push the number of inputs as CScriptNum", "`OP_SUCCESS213` `OP_INSPECTNUMOUTPUTS`", "`OP_SUCCESS214` `OP_TXWEIGHT`".

Arithmetic, §3 "Signed 64-bit arithmetic opcodes":
- "If the operation overflows, first the operands are pushed onto the stack followed by success bit. [`a_second` `a_top`] overflows, the stack state after the operation is [`a_second` `a_top` `0`] and if the operation does not overflow, the stack state is [`res` `1`]."
- "Define `OP_SUCCESS215` as `OP_ADD64`: pop the first number(8 byte LE) as `b` followed another pop for `a`(8 byte LE). Push a + b onto the stack. Push 1 `CScriptNum` if there is no overflow."
- `OP_SUB64` = OP_SUCCESS216, `OP_MUL64` = 217, `OP_DIV64` = 218 ("First push remainder `a%b` ... followed by quotient"), `OP_NEG64` = 219.
- `OP_LESSTHAN64` = 220, `OP_LESSTHANOREQUAL64` = 221, `OP_GREATERTHAN64` = 222, `OP_GREATERTHANOREQUAL64` = 223. Each is "(cannot fail!)" and pushes the comparison.
- Conversion: "`OP_SUCCESS224` as `OP_SCIPTNUMTOLE64`", "`OP_SUCCESS225` as `OP_LE64TOSCIPTNUM`", "`OP_SUCCESS226` as `OP_LE32TOLE64`" (spelling as in source).
- Crypto:
  - "`OP_SUCCESS227` as `OP_ECMULSCALARVERIFY`".
  - "`OP_SUCCESS228` as `OP_TWEAKVERIFY` ... Pop the three elements as: 1) 32 byte X-only internal key `P`, 2) a 32 byte big endian, unsigned scalar `k`, and 3) 33 byte compressed point `Q`. ... Abort if `Q != P + k*G`". "Each opcode counts as 50 towards the sigops budget."
  - CSFS: `OP_CHECKSIGFROMSTACK(VERIFY)` "pops three elements stack 1) 32 byte `pk` Xonly public key 2) Variable length message `msg` and 3) 64 byte Schnorr signature `sig`".
- Tip: "In order to inspect the current input, `OP_PUSHCURRENTINPUTINDEX` can be used in combination with `OP_INSPECTINPUTXX`".

Opcode byte values: the doc names only OP_SUCCESSn. Since the OP_SUCCESS number equals the byte value (BIP 342 naming), OP_INSPECTINPUTVALUE = 201 = 0xc9, OP_INSPECTOUTPUTVALUE = 207 = 0xcf, OP_ADD64 = 215 = 0xd7, OP_PUSHCURRENTINPUTINDEX = 205 = 0xcd. The hex values are derived, not quoted.

Prefix note: "value(8 byte LE, 32)" means an 8-byte LE explicit value or a 32-byte confidential commitment. The prefix byte distinguishes the two. The exact prefix values (e.g. 0x01 explicit) are not specified in this doc.

---

## 5. Byte sizes (BIP 341 / 342 / 141)

- **P2TR output**, BIP 341: "A Taproot output is a native SegWit output (see BIP141) with version number 1, and a 32-byte witness program." Reference code: `return bytes([0x51, 0x20]) + output_pubkey`. The scriptPubKey is 34 bytes. BIP 341 §SigMsg: "*scriptPubKey* (35): ... serialized as script inside `CTxOut`. Its size is always 35 bytes." That figure includes the 1-byte length prefix.
- **Control block**, BIP 341: "The last stack element is called the control block *c*, and must have length *33 + 32m*, for a value of *m* that is an integer between 0 and 128, inclusive." Layout example: "`<control byte with leaf version and parity bit> <internal key p> <C> <E> <AB>`". Leaf version: "Let *v = c[0] & 0xfe*". BIP 342 applies to "leaf version 0xc0".
- **Script-path witness**, BIP 341: "a witness stack consisting of the script's inputs, plus the script itself and the control block". Annex: "If there are at least two witness elements, and the first byte of the last element is 0x50, this last element is called annex".
- **Schnorr signature**, BIP 341: "A Taproot signature is a 64-byte Schnorr signature, as defined in BIP340, with the sighash byte appended in the usual Bitcoin fashion. This sighash byte is optional. If omitted, the resulting signatures are 64 bytes, and a SIGHASH_DEFAULT mode is implied." Also: "If the *sig* is 65 bytes long, return *sig[64] ≠ 0x00* and Verify(...)".
- **x-only key**, BIP 342: "If the public key size is 32 bytes, it is considered to be a public key as described in BIP340". In key path, the "32-byte witness program" is the x-only output key.
- **Witness serialization**, BIP 141: "A witness field starts with a `var_int` to indicate the number of stack items for the txin. It is followed by stack items, with each item starts with a `var_int` to indicate the length."
- **Weight**, BIP 141: "*Transaction weight* is defined as *Base transaction size* * 3 + *Total transaction size*". "*Virtual transaction size* is defined as *Transaction weight* / 4 (rounded up to the next integer)." "*Base transaction size* is the size of the transaction serialised with the witness data stripped." "*Total transaction size* is the transaction size in bytes serialized as described in BIP144, including base data and witness data." Equivalently, weight = 4·base + witness bytes. This is an algebraic restatement: witness bytes are counted once in Total.
- **Tapscript limits**, BIP 342:
  - "The maximum script size of 10000 bytes does not apply."
  - "The existing limit of maximum 520 bytes per stack element remains, both in the initial stack and in push opcodes."
  - "The existing limit of 1000 elements in the stack and altstack together after every executed opcode remains."
- **Sigops budget**, BIP 342: "The budget equals 50 + the total serialized size in bytes of the transaction input's witness (including the `CompactSize` prefix). Executing a signature opcode (`OP_CHECKSIG`, `OP_CHECKSIGVERIFY`, or `OP_CHECKSIGADD`) with a non-empty signature decrements the budget by 50."
- **MINIMALIF**, BIP 342: "the input argument to the `OP_IF` and `OP_NOTIF` opcodes must be either exactly 0 (the empty vector) or exactly 1 (the one-byte vector with value 1)".
- **OP_SUCCESS range**, BIP 342: "If any opcode numbered *80, 98, 126-129, 131-134, 137-138, 141-142, 149-153, 187-254* is encountered, validation succeeds". "The opcode 186 (`0xba`) is named as `OP_CHECKSIGADD`."
- **Push opcodes**, Bitcoin Core `script.h` (not a BIP):
  - `OP_0 = 0x00`, `OP_PUSHDATA1 = 0x4c`, `OP_1NEGATE = 0x4f`, `OP_1 = 0x51` ... `OP_16 = 0x60`.
  - Direct pushes of 1–75 bytes use the length as the opcode: `if (size < OP_PUSHDATA1)`.
  - So a 32-byte push costs 33 bytes and -1 costs 1 byte (OP_1NEGATE).
  - In 0xc2 tapscript, OP_1NEGATE is OP_SUCCESS79 (BIP 441), so -1 cannot be pushed that way there.
  - Other bytes: `OP_CHECKSIG = 0xac`, `OP_CHECKSIGVERIFY = 0xad`, `OP_EQUALVERIFY = 0x88`, `OP_DROP = 0x75`, `OP_CAT = 0x7e`.

## 6. BIP 65 / BIP 112 opcode values

- BIP 65: "CHECKLOCKTIMEVERIFY redefines the existing NOP2 opcode." BIP 112: "CHECKSEQUENCEVERIFY redefines the existing NOP3 opcode."
- Neither BIP text states the hex byte. Byte values from Bitcoin Core `script.h`: `OP_CHECKLOCKTIMEVERIFY = 0xb1, OP_NOP2 = OP_CHECKLOCKTIMEVERIFY, OP_CHECKSEQUENCEVERIFY = 0xb2, OP_NOP3 = OP_CHECKSEQUENCEVERIFY`.
- **Confirmed: CLTV = 0xb1, CSV = 0xb2.**
- The task brief mentioned BIP 68. BIP 68 defines nSequence relative-lock-time semantics, not an opcode. CSV is BIP 112.

## 7. Not specified / Unverified

- BIP 443 sigops/cost accounting: **Not specified** ("TODO").
- BIP 443 policy: **Not specified** ("TODO").
- BIP 443 example script sizes and a vault example: **Not specified**.
- BIP 443 reference implementation (Core PR #32080) cost handling: not opened (**Unverified**).
- BIP 346 per-field hash serialization: in the ref-impl, not opened (**Unverified**).
- OP_INOUT_AMOUNT exact stack effect: not re-read in this pass (**Unverified**).
- Elements value prefix byte values: **Not specified** in the opcode doc.
- Elements deployment date: **Not specified** in the doc.
- A BIP-specified CAT+CSFS amount-introspection template: **Not specified** (technique only).
