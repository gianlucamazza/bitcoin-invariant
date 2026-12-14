# Prior art A1: Deployed Bitcoin Script primitives and conservation of rights

Researcher A. Research cutoff and access date for every source: 2026-12-14.
Companion file: `covenants.md` (proposed opcodes and L2 constructions).
BibTeX: `bib-a.bib` (keys given in brackets, e.g. [bip0341]).

## 0. Method, status vocabulary and enforcement layers

**Sources.** BIP text and status were read from the `bitcoin/bips` repository (`README.mediawiki` table plus each BIP's own
header), raw files fetched from `https://raw.githubusercontent.com/bitcoin/bips/master/` on 2026-12-14. Since BIP 3
(Assigned 2025-01-09, Status Deployed) the BIP headers carry `Assigned:` rather than `Created:`, and the status vocabulary is
Draft / Complete / Deployed / Closed. BIP 3 states that "Deferred, Obsolete, Rejected, Replaced, and Withdrawn are
gathered up into Closed", and replaces `Superseded-By` with `Proposed-Replacement` [bip0003]. The dates below are
therefore the **Assigned** dates in the current headers, not the original "Created" dates. Where I could not check
something it says **Unverified**.

**Enforcement layers used throughout:**

| Label | Meaning |
|---|---|
| **C (consensus-enforced)** | A validity rule every full node applies to every transaction or block, whatever script is used. Example: value conservation `sum(out) <= sum(in)` for BTC. |
| **S (script-enforced)** | Enforced by consensus, but only for outputs whose locking script opts in. The rule exists only when someone puts it in a scriptPubKey or tapleaf. |
| **W (wallet / policy)** | Enforced by signer software, hardware, mempool standardness, or co-signer policy. Not a validity rule: a miner or the key holder can bypass it. |
| **O (off-chain / client-side)** | Enforced by participants checking data that Bitcoin consensus never sees: presigned transaction sets, deleted keys, client-side validation, fraud-proof games. |

**The one conservation law in consensus today.** The base protocol makes outputs spend no more than inputs (BTC only;
the difference is the fee). This is a **C** rule. It is not a BIP: it dates to the original client. I am citing it from
general knowledge, not from a document read in this session (Unverified as to the exact Core source location). No
deployed rule conserves any other quantity, and no deployed opcode lets a script read an amount.

---

## 1. BIP 12: OP_EVAL

- **Identifier/title:** BIP 12, "OP_EVAL".
- **Authors:** Gavin Andresen.
- **Date:** Assigned 2011-10-18 (header). The planned rollout dates in the text: OP_EVAL treated as a no-op "until February 1, 2012".
- **Status (2026-12-14):** **Closed** (README table and BIP header) [bips-readme, bip0012].
- **Original contribution:** Let the receiver pick the redemption script ("the sender only needs to know the hash of the *serialized script*"). This idea became P2SH.
- **Technical mechanism:** Deserialize a stack item and run it as a script (a "data as code" eval).
- **Security assumptions:** None beyond Script. The BIP itself records the objection: "complexity is the enemy of security ... evaluating data as code has a long record of being a source of security vulnerabilities."
- **Consensus requirements:** Soft fork (redefine a NOP). Never activated.
- **Computational complexity:** Unbounded recursion and static analysis were the concern (sigop counting is hard). This is a general characterization, not quoted from the BIP.
- **Limitations:** Closed; P2SH replaced it.
- **Relationship to Bitcoin Invariant:** None directly. Historically it matters because the dynamic-code approach was rejected in favour of statically analyzable commitments, and that preference later shaped Taproot/MAST and covenant design.
- **Remaining gap:** n/a.
- **Primary references:** https://github.com/bitcoin/bips/blob/master/bip-0012.mediawiki (accessed 2026-12-14).
- **Classification:** Historical; **does not address** conservation.

## 2. BIP 16: Pay to Script Hash (P2SH)

- **Identifier/title:** BIP 16, "Pay to Script Hash".
- **Authors:** Gavin Andresen.
- **Date:** Assigned 2012-01-03. Rules apply to "blocks with timestamps >= 1333238400 (Apr 1 2012)" (BIP text).
- **Status:** **Deployed** [bip0016].
- **Original contribution:** The output commits to `HASH160(redeemScript)`. The spender reveals the script and its satisfaction.
- **Technical mechanism:** The scriptPubKey template `HASH160 <h> EQUAL`. On a match, the last scriptSig push is deserialized and run as a second script.
- **Security assumptions:** HASH160 collision resistance (about 80-bit collision security for multi-party P2SH, a later-known weakness; general knowledge, not quoted from the BIP).
- **Consensus requirements:** Deployed soft fork.
- **Computational complexity:** One extra script evaluation, bounded by the existing limits.
- **Limitations:** The revealed script can only check the spending *witness* and signatures. It has no access to the spending transaction's outputs or amounts except through `CHECKSIG`'s sighash.
- **Relationship to Bitcoin Invariant:** Gives *commitment to spending conditions* (S). Gives no conservation of rights.
- **Remaining gap:** No output introspection.
- **Primary references:** https://github.com/bitcoin/bips/blob/master/bip-0016.mediawiki (accessed 2026-12-14).
- **Classification:** Already establishes script commitment by hash. **Does not** establish any output or amount constraint.

## 3. BIP 65: OP_CHECKLOCKTIMEVERIFY (CLTV)

- **Identifier/title:** BIP 65, "OP_CHECKLOCKTIMEVERIFY".
- **Authors:** Peter Todd.
- **Date:** Assigned 2014-10-01.
- **Status:** **Deployed** [bip0065].
- **Original contribution:** Absolute timelocks inside script.
- **Technical mechanism:** Redefines OP_NOP2. Fails unless the transaction's `nLockTime` is at least the stack argument (and of the same type, height or time), and the input's `nSequence` is not final. The check is *indirect*: consensus already enforces `nLockTime` against the chain, and the script only compares against that transaction field.
- **Security assumptions:** Miner timestamp honesty (median-time-past, BIP 113) for time-based locks.
- **Consensus requirements:** Deployed soft fork.
- **Computational complexity:** O(1).
- **Limitations:** Constrains *when* a coin can move, never *where* or *how much*. `nLockTime` is transaction-wide, so height-based and time-based CLTV inputs cannot be co-spent. Chris Stewart raises this as the precedent for cross-input "mutually exclusive spend conditions" in the CCV discussion [delving-ccv-amount].
- **Relationship to Bitcoin Invariant:** Gives time gating (S), which is useful for challenge periods, vault delays and expiry of rights. It is the deployed precedent for a script check against a *transaction-wide* field.
- **Remaining gap:** No rate per unit of time over amounts. Time locks cannot bound the *quantity* moved.
- **Primary references:** https://github.com/bitcoin/bips/blob/master/bip-0065.mediawiki (accessed 2026-12-14).
- **Classification:** Already establishes time-conditioned spending. **Does not** establish amount or rights conservation.

## 4. BIP 68 (relative lock-time via nSequence) and BIP 112 (CHECKSEQUENCEVERIFY)

- **Identifier/title:** BIP 68, "Relative lock-time using consensus-enforced sequence numbers". BIP 112, "CHECKSEQUENCEVERIFY".
- **Authors:** BIP 68: Mark Friedenbach, BtcDrak, Nicolas Dorier, kinoshitajona. BIP 112: BtcDrak, Mark Friedenbach, Eric Lombrozo.
- **Date:** BIP 68 Assigned 2015-05-28. BIP 112 Assigned 2015-08-10.
- **Status:** Both **Deployed** [bip0068, bip0112].
- **Original contribution:** *Per-input* relative timelocks, measured from the confirmation of the coin being spent.
- **Technical mechanism:** BIP 68 gives `nSequence` consensus meaning (tx version >= 2): an input is invalid until its prevout has the given age in blocks or 512-second units. BIP 112 adds an opcode (OP_NOP3) that checks the input's `nSequence` against a stack argument. BIP 112: "By comparing the argument to CHECKSEQUENCEVERIFY against the nSequence field, we indirectly verify a desired minimum age of" the output.
- **Security assumptions:** As for CLTV, plus the age is measured *per UTXO*.
- **Consensus requirements:** Deployed soft fork.
- **Computational complexity:** O(1) per input.
- **Limitations:** The relative age resets whenever a coin is re-created. A "spend at most X per period" rule enforced per UTXO with CSV can be bypassed by splitting: N UTXOs give N parallel periods. See the fragmentation analysis in `covenants.md` §F.
- **Relationship to Bitcoin Invariant:** This is the per-input indirection pattern (a transaction field pre-validated by consensus, then asserted by script). AntoineP proposes the same pattern ("an indirection akin to that of `CSV`", per-input annex constraints) as an alternative to CCV's cross-input amount accounting [delving-ccv-amount]. That is directly relevant to designing a transaction-wide invariant that stays parallel-validatable.
- **Remaining gap:** Relative age is per coin, not per *right* or per *owner*. There is no notion of an accumulated budget.
- **Primary references:** https://github.com/bitcoin/bips/blob/master/bip-0068.mediawiki, https://github.com/bitcoin/bips/blob/master/bip-0112.mediawiki (accessed 2026-12-14).
- **Classification:** Already establishes per-UTXO relative time gating and the "pre-validated field + script assertion" design pattern. **Does not** give per-owner or global rate limits.

## 5. BIP 340 / 341 / 342: Schnorr, Taproot, Tapscript

- **Identifier/title:** BIP 340 "Schnorr Signatures for secp256k1". BIP 341 "Taproot: SegWit version 1 spending rules". BIP 342 "Validation of Taproot Scripts".
- **Authors:** BIP 340: Pieter Wuille, Jonas Nick, Tim Ruffing. BIP 341/342: Pieter Wuille, Jonas Nick, Anthony Towns.
- **Date:** All Assigned 2020-01-19. BIP 341: "The deployment did activate at height 709632 on Bitcoin mainnet."
- **Status:** All **Deployed** [bip0340, bip0341, bip0342]. BIP 341 requires 340. BIP 342 requires 340 and 341.
- **Original contribution:**
  - Schnorr signatures (linear, batch-verifiable; MuSig2, FROST, adaptor signatures).
  - Output = internal key tweaked by a Merkle root of tapleaves (MAST).
  - Tapscript, with `OP_SUCCESSx` for clean future opcode upgrades.
- **Technical mechanism, as it bears on outputs and amounts:**
  - **Sighash (BIP 341).** The signature message includes *sha_amounts*, "the SHA256 of the serialization of all input amounts", and *sha_scriptpubkeys*. It also includes *sha_outputs* unless SIGHASH_NONE/SINGLE. The rationale for committing to all input amounts: "This eliminates the possibility to lie to offline signing devices about the fee of a transaction." So a **signature** can bind amounts. Script itself cannot read them.
  - **Key tweaking.** `Q = P + H_TapTweak(P||m)G` commits to a script tree. The same algebra can commit to arbitrary data (e.g. pay-to-contract, and BIP 443 reuses it for "state-carrying UTXOs").
  - **OP_SUCCESSx (BIP 342).** Opcodes 80, 98, 126-129, 131-134, 137-138, 141-142, 149-153, 187-254 make the script succeed unconditionally. The BIP notes they "may also write to the stack" (unlike NOPs) and that a new opcode working with 64-bit integers "may also allow the existing arithmetic opcodes in the *same script* to do the same." This is the upgrade hook every covenant proposal in `covenants.md` uses.
  - BIP 342 also defines `OP_CHECKSIGADD` and replaces the sigop limit with a per-input weight-based budget.
- **Security assumptions:** DL hardness on secp256k1 (and so not post-quantum), random-oracle hash, x-only key encoding.
- **Consensus requirements:** Deployed soft fork (Speedy Trial/BIP 9 variant).
- **Computational complexity:** One Schnorr verification per signature, batchable. Merkle-path verification is O(log leaves). The sighash uses precomputed transaction-wide hashes to avoid quadratic hashing.
- **Limitations:** Tapscript has no opcode that pushes amounts, output scripts or any other transaction field. Arithmetic is 32-bit signed (`CScriptNum`, 4-byte operands), too small for 64-bit satoshi values. `OP_CAT` and other splice/bitwise ops stay disabled (BIP 347 proposes to re-enable CAT; see `covenants.md`).
- **Relationship to Bitcoin Invariant:**
  1. Signature commitments (C, enforced at signing time by the key holder) are the **only** deployed way to bind outputs and amounts. Their strength is exactly that of key control: the signer can always sign something else. So they give "presigned" covenants (§8), not consensus covenants.
  2. Taproot tweaks give a *data-commitment slot in every P2TR output* without enlarging the UTXO set. A rights ledger could live in such a commitment, but deployed consensus cannot check that the output's commitment equals f(input commitment).
  3. OP_SUCCESSx is the deployment path for any "rights conservation" opcode.
- **Remaining gap:** There is no introspection opcode and no 64-bit arithmetic. Cross-input invariants exist only via sighash (each signer commits to all input amounts and all outputs). A signature-based invariant is enforced by signers, not by script logic.
- **Primary references:** https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki, .../bip-0341.mediawiki, .../bip-0342.mediawiki (accessed 2026-12-14). Optech timelocks/tapscript context: https://bitcoinops.org/en/topics/timelocks/ (accessed 2026-12-14).
- **Classification:** Already establishes (a) signature commitment to all input amounts and outputs, (b) a data-commitment slot in outputs, and (c) a soft-fork upgrade path. **Does not** establish script-level output or amount predicates, nor conservation of any non-BTC quantity.

## 6. Sighash modes (legacy, BIP 143 segwit v0, BIP 341)

- **Identifier/title:** SIGHASH_ALL / NONE / SINGLE, each optionally |ANYONECANPAY. BIP 341 adds SIGHASH_DEFAULT (0x00). (BIP 143 was not re-read in this session; its segwit-v0 amount commitment is from general knowledge, Unverified here.)
- **Status:** Deployed.
- **Mechanism and what each binds:**
  - ALL: all inputs (in BIP 341 also all spent amounts and scriptPubKeys) and all outputs.
  - NONE: no outputs.
  - SINGLE: only the output with the same index as the input.
  - ANYONECANPAY: only this input, so other inputs can be added.
- **Relationship to Bitcoin Invariant:**
  - SINGLE|ANYONECANPAY is the deployed primitive closest to "this input's value must go to this particular output". Each input binds one output, and inputs and outputs can be aggregated by third parties. It is per-input, needs a signature (key holder cooperation), and binds an *exact* output (script + amount). It cannot say "at least x" or "a proportion of".
  - Proposed sighash extensions are in `covenants.md`: ANYPREVOUT (BIP 118), ZmnSCPxj's `SIGHASH_OUTPUTDELTABOUNDS` (Delving 2024-01-31; it bounds output amount relative to input amount via signature), and TXHASH+CSFS (BIP 346/348).
- **Limitations:** Every guarantee depends on a private key that can also sign alternatives (W/O unless the key is deleted).
- **Primary references:** BIP 341 (above). https://delvingbitcoin.org/raw/504 (`sighash_outputdeltabounds`, accessed 2026-12-14).
- **Classification:** Already establishes signer-bound output and amount commitments. **Does not** establish script-enforced conservation.

## 7. BIP 379: Miniscript

- **Identifier/title:** BIP 379, "Miniscript".
- **Authors:** Pieter Wuille, Andrew Poelstra, Sanket Kanjalkar, Antoine Poinsot, Ava Chow.
- **Date:** Assigned 2023-10-10. Requires BIP 380 (descriptors).
- **Status:** **Deployed** (README and header) [bip0379]. Optech lists ongoing wallet adoption (e.g. "Passport Core firmware 2.4.0 adds miniscript support", newsletter 2026-12-11) [optech-miniscript].
- **Original contribution:** A structured, analyzable subset of Script for *spending policies* (keys, hashlocks, timelocks, thresholds). Given a policy it gives correctness, malleability and resource analysis.
- **Technical mechanism:** Typed fragments that compile one-to-one to Script, with a satisfier and static analysis.
- **Security assumptions:** Same as Script, plus a correct compiler/analyzer.
- **Consensus requirements:** None (an application-layer BIP).
- **Computational complexity:** Linear-time analysis per policy.
- **Limitations:** It can only express what deployed Script can: *who* and *when*, never *where* or *how much*. It has no fragments for introspection.
- **Relationship to Bitcoin Invariant:** A model for how a future rights-checking script language could stay statically analyzable. Today it gives access control (S), not conservation.
- **Remaining gap:** Miniscript extensions for covenant opcodes. There is discussion of descriptors for CTV vaults (Optech 2025-07-04 "vault output script descriptor"); a "Miniscript for covenants" standard is **Unverified / not found**.
- **Primary references:** https://github.com/bitcoin/bips/blob/master/bip-0379.md; https://bitcoinops.org/en/topics/miniscript/ (accessed 2026-12-14).
- **Classification:** Already establishes analyzable access policies. **Does not address** conservation.

## 8. Presigned transaction trees and deleted-key ("emulated") covenants

- **Identifier/title:** Not a BIP. The family includes:
  - the Möser–Eyal–Sirer vault concept (FC 2016 Bitcoin Workshop paper "Bitcoin Covenants", cited by BIP 347 and BIP 345);
  - presigned vaults "without covenants" (Bitcoin-Dev 2019, cited by Optech);
  - Revault multiparty vaults (2020);
  - all presigned-tree L2s (Lightning, Ark's v1 trees, timeout trees, channel factories).
- **Authors:** Möser, Eyal, Sirer (2016 paper; I did not open the PDF, so the citation is via BIP 347 and BIP 345, Unverified). Bryan Bishop is commonly credited for the 2019 email (Optech links to the 2019-08 Bitcoin-Dev post; the author name is **Unverified** in this session). Revault: see Optech vaults topic.
- **Date:** 2016 to present.
- **Status:** Deployable today (no consensus change).
- **Original contribution:** Emulate a covenant by (1) creating a coin locked to a one-time key or an n-of-n set, (2) signing the only allowed spending transactions in advance, and (3) deleting the key (or relying on at least one of n co-signers to refuse anything else).
- **Technical mechanism:** Ordinary signatures with SIGHASH_ALL (or ANYONECANPAY variants for fee bumping), plus timelocks.
- **Security assumptions (O/W):**
  - The key really was deleted (unverifiable to third parties), or at least one honest co-signer exists.
  - The presigned set must be stored forever.
  - BIP 345 lists the shortcomings: "generating and securely deleting ephemeral keys ... is required", "amounts and withdrawal patterns must be precommitted to", "coin loss follows if a vault address is reused", "the transaction data that represents the 'bearer asset' of the vault must be stored for perpetuity" [bip0345].
  - Optech (2025-07-04) records Gregory Maxwell's counterpoint that software can delete a key immediately after signing; no hardware signer is known to support this directly [optech-nl-2025-07-04].
- **Consensus requirements:** None.
- **Computational complexity:** Exponential blow-up if every possible amount, split and time must be pre-enumerated. MCCV (a CTV DAG, see `covenants.md`) is the same structure with CTV replacing deleted keys. It "generates potentially millions of transactions" [delving-mccv].
- **Limitations:**
  - All amounts and destinations are fixed when the transactions are signed.
  - No deposits to the same address (address reuse makes the second coin unspendable, or exposes it to half-spend if ANYONECANPAY/APO is used).
  - Trust in deletion.
  - In co-signer emulation, the guarantee is only as good as the co-signer's policy. Optech 2026-11-06 reports a draft (Luke Carriere) to standardize such policies, whose first principle is "Anything that can be enforced by Bitcoin script must be enforced there" [optech-nl-2026-11-06].
- **Relationship to Bitcoin Invariant:** Today this is the **only** way to make a UTXO's *future* outputs and amounts binding without a soft fork. Conservation of a non-BTC right (e.g. "these 100 units can only move as 60+40") can be pre-enumerated into the signed set, but each split must be foreseen. It is O/W, not C.
- **Remaining gap:** Dynamic amounts, open membership, and verifiability of deletion.
- **Primary references:** BIP 345 motivation; Optech vaults topic https://bitcoinops.org/en/topics/vaults/; Optech newsletter 2025-07-04 https://bitcoinops.org/en/newsletters/2025/07/04/; Optech 2026-11-06 https://bitcoinops.org/en/newsletters/2026/11/06/ (all accessed 2026-12-14).
- **Classification:** Already establishes emulated covenants under O/W trust. **Partially** establishes fixed-schedule conservation. **Does not** establish dynamic, consensus-enforced conservation.

## 9. Scriptless Scripts and adaptor signatures

- **Identifier/title:** "Scriptless Scripts" (adaptor signatures).
- **Authors:** Andrew Poelstra. The 2017 Milan meetup slides are the earliest Optech-listed primary source. Later formalizations include Fournier's "one-time verifiably encrypted signatures".
- **Date:** 2017 (slides). Unverified beyond the slide URL path `2017-05-milan-meetup`.
- **Status:** Deployed technique (no consensus change). Used for PTLCs (planned), DLCs, atomic swaps.
- **Original contribution:** Encode contract conditions in signature *algebra* (s' = s + t, revealing t on completion) rather than in Script. Nothing beyond a normal signature appears on chain.
- **Security assumptions:** DL hardness, correct nonce handling, and the off-chain protocol.
- **Consensus requirements:** None; Schnorr (BIP 340) makes it simpler.
- **Computational complexity:** Constant on chain.
- **Limitations:** It can enforce "signature implies secret revealed" (atomicity), but it cannot constrain *what* a transaction does beyond what the co-signed transaction says. It has no amount predicates.
- **Relationship to Bitcoin Invariant:** Gives atomicity and privacy for transferring rights between parties (O). It cannot enforce a conservation law on its own.
- **Primary references:** https://bitcoinops.org/en/topics/adaptor-signatures/ (accessed 2026-12-14), which links the slides https://download.wpsoftware.net/bitcoin/wizardry/mw-slides/2017-05-milan-meetup/slides.pdf (not opened, Unverified) and https://github.com/BlockstreamResearch/scriptless-scripts (not opened).
- **Classification:** Already establishes off-chain atomic exchange. **Does not** establish conservation.

## 10. Summary table: what deployed Bitcoin can and cannot enforce

| Property | Deployed? | Layer | Mechanism |
|---|---|---|---|
| BTC value conservation `sum(out) <= sum(in)` per tx | Yes | C | base consensus |
| No double spend of a UTXO (non-duplicability of a coin) | Yes | C | UTXO set |
| Who may spend (keys, thresholds, hashlocks) | Yes | S | Script / Tapscript / Miniscript |
| When (absolute or relative) | Yes | S | BIP 65/68/112 |
| Exact next transaction (outputs + amounts) | Only via signatures | W/O | presigned sighash; deleted keys |
| "Output i must have script X and >= input amount" (covenant) | **No** | – | needs CTV/CCV/TXHASH/CAT etc. |
| Amount arithmetic in script (64-bit) | **No** | – | needs GSR (BIP 440/441) or 64-bit opcodes |
| Read the input or output amount in script | **No** | – | needs OP_INOUT_AMOUNT / TXHASH / CAT+CSFS-style tricks |
| Transaction-wide aggregate across inputs | Only via sighash commitments | W | each signer commits to all amounts and outputs |
| Conservation of a non-BTC quantity | **No** (consensus) | O | client-side validation protocols only (out of scope here; see Researcher B) |
| Data commitment in an output without UTXO growth | Yes (passively) | – | Taproot tweak; consensus never checks it |

**Bottom line for the project.** Deployed Bitcoin gives the project two building blocks: non-duplicable UTXOs and BTC
value conservation (C), plus who/when gating (S). It gives *no* script-level way to bind outputs or amounts. Any
conservation of a non-BTC "right" today has to be O (client-side or presigned) or W (co-signer or wallet policy).
