# Prior art D: transaction expiry, relative timelocks, and rate-limited / non-accumulating spending

Researcher D. Research cutoff and access date for every source: 2026-12-14. Every source below was fetched as a
primary text (raw BIP mediawiki, Discourse `/raw/<topic>` plus `/t/<topic>.json` metadata, public-inbox raw
mail or mail-archive.com HTML, Bitcoin Core source on `master`, GitHub raw files). Quotes are verbatim, apart from
whitespace and the quoted-printable decoding of mail bodies. Items that could not be read in full are marked
**Unverified**.

Short answer to the key question: **yes.** The idea of rate-limiting withdrawals with a relative timelock on the
re-vaulted change output, so that the next withdrawal has to wait D blocks after the previous one, appears in at least
these places:

- ZmnSCPxj (bitcoin-dev, 2021-08-13), §B5.
- Billy Tetrud (bitcoin-dev, 2021-07-27), §B5.
- Jeremy Rubin's Sapio "time-release vault" (2021-12-07), §B7.
- Greg Sanders / instagibbs (bitcoin-dev 2023-03-09; Delving 2023-08-22), §B6.
- ademan's MCCV, where the delay scales with the amount withdrawn (Delving 2026-05-28), §B8.

ZmnSCPxj also says outright that the `nLockTime` (absolute) version "does not *quite* implement a window", and that the
`nSequence` (relative) version does. Nobody found uses the words "accumulate" or "back-dated" for the absolute case.
That consequence has to be inferred (see §C).

---

## Part A: core sources

### A1. Delving Bitcoin #2667: "Input-triggered transaction expiry"

- **Identifier:** delvingbitcoin.org topic 2667.
- **Authors:** `josh` (OP). Replies from `ajtowns`, `cmp_ancp` and `instagibbs`.
- **Date:** topic created 2026-06-29T01:13:39Z (JSON `created_at`). Post #1 was last edited 2026-06-29T02:25:47Z,
  which is the timestamp the `/raw` view shows. Replies run to 2026-07-16T22:06:22Z.
- **Status:** discussion only. There is no BIP and no implementation. JSON metadata gives `posts_count` 13 and
  `highest_post_number` 18. Posts #5, #7, #9, #11 and #13 are not served, i.e. deleted. Fragments of #5, #7 and #11
  survive inside quotes. instagibbs (#12) refers to "your now-deleted idea".
- **Mechanism (post #1, exact rule):**
  > If `nSequence` enforces a height-based relative timelock $R$ and bit 21 is set, fail if $R < 100$, `nLockTime` is time-based, or the BIP68 min-height exceeds `nLockTime`.

  > For example, to enforce expiry by height $H$, a transaction would set bit 21 in `nSequence`, enforce a height-based relative timelock $R = 100$, and set $\text{nLockTime} = H$. Mining the input after $H-100$ will then trigger expiry.

  Bit 21 is one of the six bits that BIP 68 leaves undefined (1<<16 to 1<<21; see A3). Put another way, the
  transaction's own `nLockTime` caps the height at which the parent may have confirmed. Follow-up #2 reframes it:
  > "Input expiry" may be the best description of this primitive:
  > * `nLockTime` specifies the height the transaction can be mined.
  > * `nSequence` specifies how many blocks earlier the input expires.
- **Reorg-safety / free-relay argument (#1):**
  > The 100 block minimum relative timelock ensures a valid transaction cannot become invalid without a 100 block reorg, guaranteeing the same level of maturity as a coinbase output and preventing free relay.

  The proposal contrasts itself with Peter Todd's `OP_EXPIRE` (§B2), saying input-triggered expiry "is immune to free
  relay". Drawback (#1): "this approach imposes an absolute timelock of $H$, preventing early publication if the input
  is mined early."
- **Objections and discussion:**
  - ajtowns (#3) restates the difference: "normal 'expiry' proposals say 'this transaction is invalid after X
    happens', whereas this approach says 'this spending path is invalid if this transaction was confirmed after X'".
  - ajtowns (#3) compares it with script-level coin-height introspection (`TXSEL_HEIGHT` in OP_TX, §B3).
  - ajtowns (#3) challenges the 100-block floor: "I don't see a strong argument for why the consensus-enforced minimum
    delay here should be 100 blocks rather than 50, 20, 10, 6 or even 1".
  - josh (#14) concedes: "the more I think about it the more I come to the conclusion that the delay is unnecessary."
    He argues for a consensus-context rule over script introspection, on four grounds: scriptless expiry, minimal
    power, readability, and separation of concerns.
  - josh (#15) restates the rule with the 100-block minimum dropped: "(3a) Fail if a height-based relative timelock
    remains active after a height-based `nLockTime` and bit 21 of `nSequence` is set on that input." He notes that a
    0-confirmation input would reopen free relay unless a minimum of one block is enforced. He adds that the BIP68
    wording "automatically enforces a 1-confirmation input".
  - josh (#18) recasts the primitive as a statement of "Now" that makes reorgs costlier: "Reorg attacks can be made
    more costly by users enforcing input expiry. This applies to shallow reorgs as well, but only if the 100-block
    delay is reduced (or removed)."
- **Use cases given:**
  - Mempool-free HTLC forwarding (companion topic #2663, created 2026-06-27, same author).
  - "(pseudo) contract-level relative timelocks" for LN-Symmetry, which needs CSFS + TEMPLATEHASH (+ a vector-commit
    opcode).
- **Relationship to rate-limited / non-accumulating spending:** indirect. It is an upper bound on how old a parent may
  be relative to the child's `nLockTime`, i.e. a "use it by" constraint. That is the dual of a "wait at least D" rate
  limit. With it you could build an allowance that lapses if it is not claimed within a window ("use-it-or-lose-it"
  rather than "wait-between-uses"). The thread does not discuss spending limits or vaults.
- **Remaining gap:** consensus change, with no deployment path. The status of the 100-block floor is unresolved.
- **References:** https://delvingbitcoin.org/t/input-triggered-transaction-expiry/2667 ;
  https://delvingbitcoin.org/raw/2667 ; https://delvingbitcoin.org/t/2667.json ;
  https://delvingbitcoin.org/raw/2663 (all accessed 2026-12-14).

### A2. Satoshi Nakamoto, "Re: Need OP_BLOCKNUMBER to allow 'time' limited transactions" (BitcoinTalk topic 1786)

- **Identifier:** SNI bitcointalk post 504 / SNI thread 243 / bitcointalk.org topic=1786.msg22119.
- **Authors:** thread started by ByteCoin. Replies from theymos, satoshi, MoonShadow and RHorning.
- **Date:** 2010-11-15 (OP 01:17:03 UTC; satoshi 18:37:44 UTC). The thread ends 2010-11-18 (12 posts, one page;
  full thread read on bitcointalk.org).
- **Status:** forum discussion. OP_BLOCKNUMBER was never implemented.
- **Proposal (ByteCoin, #1):**
  > If you could cause the current block number to be pushed on the stack and do some maths with it then you could implement a payment that must be spent by the recipient before a certain block number is reached or else the script would allow it to be spent again by the sender for example.
- **Satoshi's objection (#6, full text of the key paragraph):**
  > We can't safely do OP_BLOCKNUMBER.  In the event of a block chain reorg after a segmentation, transactions need to be able to get into the chain in a later block.  The OP_BLOCKNUMBER transaction and all its dependants would become invalid.  This wouldn't be fair to later owners of the coins who weren't involved in the time limited transaction.

  He goes on to say that nLockTime "does the reverse. It's an open transaction that can be replaced with new versions
  until the deadline. It can't be recorded until it locks."
- **Counter-arguments in the thread:**
  - theymos (#2) argues that scripts should stay stateless.
  - ByteCoin (#8, #10) argues that segmentation double-spends already exist, and that accidental failure needs "a
    long list of coincidences".
  - theymos (#9): "Problems with OP_BLOCKNUMBER might happen accidentally, whereas exploiting segmentation for
    double-spending is very difficult and requires someone to be attacking you."
  - RHorning (#12) gives a Murphy's-law rebuttal.
- **Reorg assumption:** validity must be *monotone*, i.e. it cannot be lost through confirmation height alone, so
  that descendants survive reorgs. This is the founding "reorg safety" principle that later expiry proposals are
  measured against (see A1, B1, B2, B4).
- **Relationship:** forbids "expires after" semantics. It does not touch "not before" (relative-lock) semantics, which
  stay monotone. Rate limiting by relative timelocks therefore does **not** conflict with Satoshi's principle.
- **References:** https://satoshi.nakamotoinstitute.org/posts/bitcointalk/504/ ;
  https://satoshi.nakamotoinstitute.org/posts/bitcointalk/threads/243/ ; https://bitcointalk.org/index.php?topic=1786.0
  (accessed 2026-12-14).

### A3. BIP 68: Relative lock-time using consensus-enforced sequence numbers

- **Identifier:** BIP 68. **Authors:** Mark Friedenbach, BtcDrak, Nicolas Dorier, kinoshitajona.
- **Date:** Assigned 2015-05-28. **Status:** Deployed (BIP9 bit 0 with BIPs 112/113; mainnet window 2016-05-01 to
  2017-05-01).
- **Exact semantics:**
  - Scope: "This specification defines the meaning of sequence numbers for transactions with an nVersion greater than
    or equal to 2".
  - Disable flag: "If bit (1 << 31) of the sequence number is set, then no consensus meaning is applied to the
    sequence number".
  - Type flag and time unit: "Bit (1 << 22) determines if the relative lock-time is time-based or block based: If the
    bit is set, the relative lock-time specifies a timespan in units of 512 seconds granularity. The timespan starts
    from the median-time-past of the output's previous block, and ends at the MTP of the previous block. If the bit is
    not set, the relative lock-time specifies a number of blocks."
  - Value field: "a mask of 0x0000ffff MUST be applied to the sequence field to extract the relative lock-time".
    Maximum is 65,535 blocks or 65,535 × 512 s (the BIP gives "0 <= nTime < 33,554,431 seconds (1.06 years)").
  - Reserved bits: "a further 6 are unused (1 << 16 through 1 << 21 inclusive)". Bit 21 is the bit that Delving #2667
    proposes to use. Bits 23 to 30 "have no meaning at all when bit (1 << 31) is unset."
  - **Measured from the spent input's confirmation:** "a relative block lock-time n can be included n blocks after
    the mining date of the output it is spending, or any block thereafter." For time-based locks, "The mining date of
    the output is equal to the median-time-past of the previous block which mined it", and "The block produced time is
    equal to the median-time-past of its previous block."
  - **Lock = 0:** "A relative block-based lock-time of zero indicates an input which can be included in any block."
    The same holds for time-based locks. In the reference code `nMinHeight = nCoinHeight + value - 1`, and the
    lock fails iff `nMinHeight >= block.nHeight`. With value 0 and a parent in the *same* block
    (`nCoinHeight == block.nHeight`) the check passes, so **a child may share its parent's block when the lock is 0.**
    With value R ≥ 1 the earliest valid height is `nCoinHeight + R`. Mempool code "Assume[s] all mempool transactions
    are confirmed in the next block" (`prevheights = tip->nHeight + 1`). This same-block conclusion is derived from the
    code, not stated in the BIP prose.
  - **MTP (BIP 113):** "All references to median-time-past (MTP) are as defined by BIP113". BIP 113 uses "The median
    of the last 11 blocks" and the rule "applies to all transactions, including the coinbase transaction". Time-based
    relative locks compare `MTP(block containing coin − 1) + (value << 9) − 1` against `MTP(pprev)` of the block being
    validated (`EvaluateSequenceLocks`). Current Bitcoin Core `src/consensus/tx_verify.cpp` (master, last commit to
    the file 2026-08-04) keeps this logic unchanged.
  - Coinbase: "The new rules are not applied to the nSequence field of the input of the coinbase transaction."
- **Relationship:** BIP 68 is *the* per-UTXO age primitive. A rule of the form "the next spend requires the previous
  output to be D blocks old" is exactly `nSequence = D` on the input that spends the re-created output. The clock
  restarts at every confirmation, so idle time does not build up credit beyond one period (see §C).
- **References:** https://raw.githubusercontent.com/bitcoin/bips/master/bip-0068.mediawiki ;
  https://raw.githubusercontent.com/bitcoin/bips/master/bip-0113.mediawiki ;
  https://raw.githubusercontent.com/bitcoin/bitcoin/master/src/consensus/tx_verify.cpp (accessed 2026-12-14).

### A4. BIP 112: CHECKSEQUENCEVERIFY

- **Identifier:** BIP 112. **Authors:** BtcDrak, Mark Friedenbach, Eric Lombrozo. **Assigned:** 2015-08-10.
  **Status:** Deployed.
- **Semantics:** CSV fails if "the top item on the stack has the disable flag (1 << 31) unset; and the transaction
  version is less than 2; or the transaction input sequence number disable flag (1 << 31) is set; or the relative
  lock-time type is not the same; or the top stack item is greater than the transaction input sequence (when masked
  according to the BIP68)". In other words, "we indirectly verify a desired minimum age of the output being spent".
  CSV checks only the `nSequence` field. BIP 68 enforces the actual age.
- **Examples:**
  - "Escrow with Timeout": `"30d" CHECKSEQUENCEVERIFY DROP <Alice's pubkey> CHECKSIG`, with "The clock does not start
    ticking until the payment to the escrow address confirms."
  - "Retroactive Invalidation", HTLCs, revocable Lightning outputs (`"24h" CHECKSEQUENCEVERIFY`), 2-way-peg
    `withdrawLockTime CHECKSEQUENCEVERIFY`.
- **Absolute vs relative (closest BIP 112 statement):**
  > Absolute locktime necessitates closing the channel and reopen it when getting close to the timeout, whereas with relative locktime, the clock starts ticking the moment the transactions confirms in a block.

  The CLTV variant is also noted: "if the anchor is unspent on 2015/12/16, Alice can use this commitment even if it
  has been revoked, simply by spending it immediately, giving no time for Bob to claim it."
- **Relationship:** BIP 112 contains no "rate", allowance or recurring-withdrawal example. It does state the key
  asymmetry: an absolute deadline that has already passed gives no delay at all after publication, whereas a relative
  lock always gives a fresh delay after each confirmation. That is the mechanism behind non-accumulation, though BIP
  112 does not apply it to spending limits.
- **References:** https://raw.githubusercontent.com/bitcoin/bips/master/bip-0112.mediawiki (accessed 2026-12-14).

### A5. Coinbase maturity (100 blocks)

- **Identifier:** Bitcoin Core `src/consensus/consensus.h`, `src/consensus/tx_verify.cpp` (`CheckTxInputs`). No BIP
  defines it.
- **Exact rule:** `/** Coinbase transaction outputs can only be spent after this number of new blocks (network rule) */ inline constexpr int COINBASE_MATURITY = 100;`
  and `if (coin.IsCoinBase() && nSpendHeight - coin.nHeight < COINBASE_MATURITY) { ... "bad-txns-premature-spend-of-coinbase"`.
  A coinbase output confirmed at height h can be spent at height h+100 or later.
- **Reorg rationale (primary, but stated by Peter Todd, not in the code):** "coinbase outputs: they only become
  spendable after 100 more blocks have been found; a 100 block reorg is quite unlikely" (§B2). Delving #2667 reuses
  the same 100.
- **Relationship:** a consensus-hardwired relative age constraint that, unlike BIP 68, needs no opt-in. It is the
  standard precedent for a "minimum age before spend".
- **References:** https://raw.githubusercontent.com/bitcoin/bitcoin/master/src/consensus/consensus.h ;
  https://raw.githubusercontent.com/bitcoin/bitcoin/master/src/consensus/tx_verify.cpp (accessed 2026-12-14).

---

## Part B: transaction-expiry proposals and rate-limited spending

### B1. "maximum block height on transaction" (bitcoin-dev, 2021-04/05)

- **Authors / date:**
  - Erik Aronesty, 2021-04-09: "is there any way to specify a maximum block height on a transaction?"
  - Russell O'Connor, 2021-04-09: quotes Satoshi and says "limiting the maximum block height for a specific
    transaction would have exactly the same problem as cited above for OP_BLOCKNUMBER."
  - Jeremy Rubin, 2021-04-09: emulate expiry with a conflicting `nLockTime H` transaction.
  - Billy Tetrud, 2021-04-12: argues that 6-confirmation finality makes expiry acceptable.
  - ZmnSCPxj, 2021-04-16: script-cache objection.
  - ZmnSCPxj, 2021-05-03: "non-serious" `nMaxHeight` / `OP_SETMAXHEIGHT` proposal.
- **Key quote (ZmnSCPxj 2021-04-16):** "the mempool assumes that once a SCRIPT accepts, it will always accept in the
  future. Thus, any SCRIPT opcode cannot change from 'accept' ... to 'reject' ... Thus, we cannot use an opcode to
  impose the max-block cosntraint." He also explains that CLTV/CSV "only imposes constraints on `nLockTime` and
  `nSequence` fields".
- **ZmnSCPxj 2021-05-03:** "Create a new field `u32 nMaxHeight` on `CTransaction` that is not serialized in any
  transaction format. A block is not valid if any transaction in it has an `nMaxHeight` larger than the block height of
  the block." He concludes that the scheme "only moves risks from one participant to another".
- **Status:** discussion only. **Relationship:** none to rate limiting.
- **Note:** on mirror.b10c.me the thread is threaded under a 2017 MAST thread (39 messages). Only the six 2021 messages
  belong to this topic.
- **Reference:** https://mirror.b10c.me/lists/bitcoindev/CAJowKg+kbnExgKt7H8GD6Kc-iLJEOvZhtw0uVbophhLCszvOHg@mail.gmail.com/T/
  (accessed 2026-12-14).

### B2. OP_EXPIRE + Coinbase Bit (Peter Todd, 2023-10-21)

- **Identifier:** bitcoin-dev message `ZTMWrJ6DjxtslJBn@petertodd.org`, "OP_Expire and Coinbase-Like Behavior: Making
  HTLCs Safer by Letting Transactions Expire Safely".
- **Mechanism (exact):** "Coinbase Bit ... Such a transaction's outputs would be treated similarly to a coinbase
  transaction, and would be spendable only after 100 more blocks had been mined." OP_Expire "would terminate script
  evaluation with an error if: 1) the Coinbase Bit was not set; or 2) the stack is empty; or 3) the top item on the
  stack was >= the block height of the containing block". He calls it "conceptually an AntiCheckLockTimeVerify".
- **Reorg assumption:** "the reorg security of OP_Expire-using transactions is no worse than transactions spending
  miner coinbases."
- **Mempool:** "nodes should require higher minimum relay fees for transactions close to their expiration height ...
  it is probably acceptable to always require a fee rate high enough to be mined in the next block." Delving #2667
  reports that the community found this unsatisfactory because of free relay. That is a secondary characterisation
  and was not independently verified across the full reply thread.
- **Status:** mailing-list proposal. No BIP was found.
- **Relationship:** expiry for HTLC preimage paths. Nothing on rate limiting.
- **Reference:** https://mirror.b10c.me/lists/bitcoindev/ZTMWrJ6DjxtslJBn@petertodd.org/raw (accessed 2026-12-14).

### B3. Coin-height introspection, `TXSELECT_INPUT_OUTPOINT_HEIGHT` (Anthony Towns, 2025-10-06)

- **Identifier:** bitcoindev message `aOOq-Pw0ht_R0OAK@erisian.com.au`, "Re: [3/4] OP_TX".
- **Quote:** "which pushes the height of the block at which the coin being spent was confirmed. (In order to make that
  not terrible wrt reorgs, it should also imply somewhere between '6 CHECKSEQUENCEVERIFY' and '100
  CHECKSEQUENCEVERIFY')". The motivation is to "turn a relative timelock into an absolute one via script", because in
  eltoo-style protocols an adversary "can double the delay -- ... publish state n ..., wait x blocks, then publish
  state n+1, and force you to wait another x blocks."
- **Relationship:** this is the converse of rate limiting. Here, the fact that a relative timelock *restarts* on every
  spend is the problem being solved. For a spending limit, that restart is exactly what makes the allowance
  non-accumulating.
- **Status:** review comment on a Draft proposal.
- **Reference:** https://mirror.b10c.me/lists/bitcoindev/aOOq-Pw0ht_R0OAK@erisian.com.au/raw (accessed 2026-12-14).

### B4. OP_BEFOREBLOCKVERIFY / OP_BBV (Billy Tetrud)

- **Identifier:** draft "BIP-BEFOREBLOCKVERIFY" in github.com/fresheneesz/bip-efficient-bitcoin-vaults (file
  `bbv/bip-beforeblockverify.md`; header `Created: 2020-06-06`; last commit to the file 2022-01-21). Mailing-list thread
  "OP_BEFOREBLOCKVERIFY - discussing and opcode that invalidates a spend path after a certain block", 2021-06-10 to
  2021-06-13 (11 messages).
- **Status:** `Draft`, "Looking for co-authors". It was never assigned a BIP number (none found).
- **Mechanism (draft):** "Pops the top of the stack and interprets it as `relativeBlockHeight`. `absoluteBlockHeight =
  UTXO confirmation block + numberOfBlocks`. Then it marks the transaction invalid if the block that the transaction
  is being evaluated for has a height of greater than or equal to that `absoluteBlockHeight`." This is a *relative*
  expiry, counted from the UTXO's confirmation. There is a "UTXO Quieting Period": "A UTXO that calls OP_BBV with a
  blockheight within 6 blocks of when it was confirmed may not be spent until the UTXO has at least 6 confirmations."
  (The 2021 email describes it as taking "a block height", which is inconsistent with the relative formula in the
  current draft.)
- **Reorg assumption:** "if a person waited for the standard 6 blocks before accepting a transaction as confirmed,
  there should be no significantly likely scenario where any finalized transaction needs to be reverted."
- **Objection (Russell O'Connor, 2021-06-10):** "with, pretty much any change to Bitcoin that leads to non-monotonic
  validity rules ... one can design a wallet to passively take advantage of reorgs by always spending through an
  OP_BBV that is on the verge of becoming invalid ... Think of it as an auto-double spend wallet." He also suggests
  placing maxheight in the taproot annex so that script validity stays cacheable (2021-06-12).
- **Relationship:** motivated by "Efficient Wallet Vaults", not by rate limits. It is still the clearest relative
  *expiry* (as opposed to relative *delay*) proposal.
- **References:** https://github.com/fresheneesz/bip-efficient-bitcoin-vaults ;
  https://raw.githubusercontent.com/fresheneesz/bip-efficient-bitcoin-vaults/main/bbv/bip-beforeblockverify.md ;
  https://mirror.b10c.me/lists/bitcoindev/CAMZUoK=EM6cN2YYrZ=YxtrAi5GfxTuY5_6nb5HGWD-WL4RNOCg@mail.gmail.com/T/
  (accessed 2026-12-14).

### B5. Rate-limited addresses: Greenwood / Tetrud / ZmnSCPxj (bitcoin-dev, 2021-07 to 2021-09) ★ key source

- **Threads:** "Covenant opcode proposal OP_CONSTRAINDESTINATION" (sub-thread from 2021-07-27) and "Exploring:
  limiting transaction output amount as a function of total input value" (Zac Greenwood, 2021-07-31 to 2021-09-01,
  12 messages, all read).
- **Billy Tetrud, 2021-07-27 (relative-timelocked change output):**
  > What you could do is design a system where coins would be combined in a single output, and then encumber that output with a script that allows a limited amount of coin be sent to a destination address and requires all other bitcoins be returned to sender in a new change output that is also timelocked. That way, the new change output can't be used again until the timelock expires (eg a week).

  The text does not say "relative", but "can't be used again until the timelock expires (eg a week)" after the change
  is created describes a relative lock. This is an interpretation.
- **Zac Greenwood, 2021-07-28:** "also the transaction frequency must be limited. I would propose this to be expressed
  as a number of blocks before a next transaction can be sent from the encumbered address(es)."
- **Greenwood's original design (2021-07-31)** uses **absolute epochs** (`h0`, `h1`, `a`, `a_remaining`). His later
  design (2021-09-01) switches to sliding windows that track per-spend residuals.
- **ZmnSCPxj, 2021-08-09:** a consensus-free chain of presigned transactions with future `nLockTime` (+1 day, +2
  days, …) that each release a "warm TXO".
- **ZmnSCPxj, 2021-08-13 (absolute vs relative):**
  > My proposal does not *quite* implement a window. However, that is because it uses `nLockTime`. With the use of `nSequence` in relative-locktime mode, however, it *does* implement a window, sort of. More specifically, it implements a timeout on spending --- if you spend using a presigned transaction (which creates an unencumbered specific-valued TXO that can be arbitrarily spent with your online keyset) then you cannot get another "batch" of funds until the `nSequence` relative locktime passes. However, this *does* implement a window that limits a maximum value spendable per any window of the relative timelock you select.
- **ZmnSCPxj, 2021-08-16:** "Since the basic 'just use `nSequence`' scheme already implements what you need, what
  the covenant opcodes buy you is that you do not need the offline keyset to be onlined and there is no need to keep
  signatures ... With a proper looping covenant opcode, there is also no limit on the number of windows."
- **ZmnSCPxj, 2021-08-31:** "that 'change outputs must also be rate-limited' is the big sticking point".
- **Relationship:** the most direct prior statement of relative-timelock rate limiting and of the absolute/relative
  distinction. With `nLockTime` steps, all past-due steps become valid together, so unclaimed budget can be drained at
  once. ZmnSCPxj says only "does not *quite* implement a window" and does not spell out the accumulation.
- **Remaining gap:** presigned (needs the offline keyset or key deletion); a finite number of windows; no
  amount-proportional delay; no formal invariant.
- **References:** https://www.mail-archive.com/bitcoin-dev@lists.linuxfoundation.org/msg10303.html (Tetrud 07-27) ;
  msg10304 (Greenwood 07-28) ; msg10309 (Greenwood 07-31) ; msg10311 (Tetrud 08-02) ; msg10337 (ZmnSCPxj 08-09) ;
  msg10354 (ZmnSCPxj 08-13) ; msg10358 (ZmnSCPxj 08-16) ; msg10400 (ZmnSCPxj 08-31) ; msg10409 (Greenwood 09-01) —
  all under https://www.mail-archive.com/bitcoin-dev@lists.linuxfoundation.org/ (accessed 2026-12-14).

### B6. Greg Sanders (instagibbs): per-UTXO rate-limited unvaulting (2023)

- **bitcoin-dev 2023-03-09 ("Re: BIP for OP_VAULT", reply to aj's OP_FORWARD_* opcodes):**
  > $withdrawal = <deposit-delay> OP_CSV OP_DROP <pubkey> OP_CHECKSIG OP_DUP <V> OP_LESSTHANOREQUAL OP_VERIFY OP_FORWARD_PARTIAL OP_FORWARD_TARGET OP_FORWARD_SELF

  > where "V"  is the max allowed withdrawal value, and "deposit-delay" the required gap in withdrawals

  > This rate-limiting(in either the two-stage or one-stage scheme) can limit the risk of theft during a watchtower outage to a constant value per utxo per time period of watchtower failure.

  The mechanism: `OP_FORWARD_SELF` re-creates the same scriptPubKey for the remainder, so the CSV applies again to the
  new output. The next withdrawal is therefore at least `deposit-delay` blocks after the previous one.
- **Contrast in the same thread (aj, 2023-03-07, quoted in the message above):** without CSV on the revault, "Output 0
  is just 1.6BTC back in your vault, and immediately available for use."
- **bitcoin-dev 2023-03-16:** "Rate-limiting like usual can be bolted on as well using OP_FORWARD_* opcodes".
- **Delving #55 "OP_VAULT fanfiction for rate-limited and collateralized unvaulting" (created 2023-08-22):**
  > Or per-utxo-rate-limited unvaults(by committing to the unvaulting amount):
  > ```
  > <deposit-delay> OP_CSV
  > OP_DROP OP_DUP <max-val> OP_LEQ OP_VERIFY
  > <leaf-update-script-body> OP_VAULT OP_REVAULT
  > ```

  In #4: "Percentage-based rate-limiting of unvaults would also be great". In #5 he put the ideas into a BIP PR
  (jamesob/bips#4). That PR was **Unverified** (not read).
- **Status:** design sketches on top of BIP 345, which is now Closed (`Proposed-Replacement: 443`). Plain BIP 345 has
  no CSV on the revault output: "the revaulted portion ... into the same `scriptPubKey`".
- **Relationship:** an exact "fixed cap V per `deposit-delay` blocks" design using a relative timelock between
  successive spends, which by construction does not accumulate. The delay does not scale with the amount.
- **References:** https://mirror.b10c.me/lists/bitcoindev/CAB3F3Dt_0JB1W-JEEFs5j3HHNGfmXd9uU6civ7Ue8go=+z79Eg@mail.gmail.com/raw ;
  https://mirror.b10c.me/lists/bitcoindev/CAB3F3DsDefXiHsGxOsqHQHPEgHcjVi6QrvUVenCW2HwQJBr9Ng@mail.gmail.com/raw ;
  https://delvingbitcoin.org/raw/55 ; https://delvingbitcoin.org/t/55.json ;
  https://raw.githubusercontent.com/bitcoin/bips/master/bip-0345.mediawiki (accessed 2026-12-14).

### B7. Jeremy Rubin: Sapio "time-release vault" and CTV congestion-control backpressure (2021-12)

- **"Building Vaults on Bitcoin", Rubin's Bitcoin Advent Calendar day 10, 07 Dec 2021:**
  > Suppose we want to have a vault where once a week you can claim a trickle of bitcoin into a hot wallet, or you can send it back to a cold storage key. This is a "structured liquidity vault" that gives you time-release Bitcoin.

  In the code, `VaultTwo::step` sends `amt - self.amount_per_step` to the next `VaultTwo` and `amount_per_step` to
  `hot_key`, with:
  ```
  // restrict that we have to wait a week
  .set_sequence(-1, RelTime::try_from(Duration::from_secs(7 * 24 * 60 * 60))?.into())
  ```
  Each step is a CTV-committed transaction whose input (the previous vault output) carries a 7-day BIP 68 relative
  lock. So step k+1 needs the output of step k to be a week old, and unclaimed weeks do **not** build up. The meaning
  of index `-1` in Sapio's `set_sequence` is an interpretation (presumably the last or current input) and was not
  checked against Sapio's API documentation. Rubin's prose ("claim 1 Bitcoin a month") does not discuss
  accumulation.
- **"Congestion Control", day 12, 09 Dec 2021:** `TreePay` has a field "Relative Timelock Backpressure — When
  enabled, exert backpressure by slowing down tree expansion node by node either by time or blocks".
- **Status:** blog posts plus Sapio code. CTV (BIP 119) is still Draft. BIP 119 itself has no rate-limit example. It
  notes that committing to the sequences hash "allows us to enforce a relative sequence lock without an OP_CSV".
- **References:** https://rubin.io/bitcoin/2021/12/07/advent-10/ ; https://rubin.io/bitcoin/2021/12/09/advent-12/ ;
  https://raw.githubusercontent.com/bitcoin/bips/master/bip-0119.mediawiki (accessed 2026-12-14).

### B8. MCCV: "More Complicated CTV Vault" (ademan, Delving #2539, 2026) ★ amount-scaled relative delay

- **Identifier:** delvingbitcoin.org topic 2539 "CTV-only Vault Concept v0.1.0 release" (created
  2026-05-28T20:42:54Z; OP edited 2026-05-30). Code and spec at github.com/LNHANCE-Expedition/mccv
  (`docs/protocol.md`, "Draft", last commit 2026-05-28).
- **Authors:** `ademan`. Replies from reardencode and 1440000bytes.
- **Status:** "experimental proof-of-concept software and should be used only on signet (or regtest)". Runs on
  Bitcoin Inquisition v29 (CTV).
- **Key quotes (Delving #1):**
  > Withdrawals are made in predefined increments, and are subject to a relative timelock scaled according to the amount withdrawn.

  > Because the timelock scales linearly with the amount withdrawn, the vault provides consensus-enforced limits on withdrawal rate, reducing potential losses.
- **Key quotes (protocol.md):**
  > The vault outputs on withdrawal transactions always commit to vault transactions with a relative timelock equal to the relative timelock on the withdrawal output. This ensures that an attacker can't just bypass the overall rate limit by issuing several withdrawals.

  > The withdrawal transaction includes a timelock which is derived from the amount withdrawn by taking the number of increments withdrawn and multiplying it by the delay parameter. The withdrawal output on the withdrawal transaction enforces the delay with a CSV, and the vault output (if present) enforces the delay indirectly with CTV which ensures the next vault transaction has the correct `nSequence`.

  Parameters: "`delay` - blocks of delay per increment withdrawn". Also: "the operation before that defines the
  `nSequence` relative timelock."
- **Nuances:**
  - "The vault output following a deposit transaction does not have a relative timelock". A deposit resets the next
    operation's delay to 0. Whether a deposit lets the owner bypass a pending delay was not analysed by the author.
  - "Tight velocity control requires funds to be consolidated into a single UTXO."
  - The state space is finite: `max-depth`, and "potentially millions of transactions".
  - The author says OP_VAULT/CCV "largely supersede my design".
- **Relationship:** the closest match found to "timelock scales with amount withdrawn" with a relative lock between
  successive spends. Non-accumulation follows from BIP 68, though the author never uses that word.
- **References:** https://delvingbitcoin.org/t/ctv-only-vault-concept-v0-1-0-release/2539 ;
  https://delvingbitcoin.org/raw/2539 ; https://delvingbitcoin.org/t/2539.json ;
  https://raw.githubusercontent.com/LNHANCE-Expedition/mccv/master/docs/protocol.md (accessed 2026-12-14).

### B9. Bryan Bishop: pre-signed vaults and "stipend" (bitcoin-dev, 2019-08)

- **Identifier:** "Bitcoin vaults with anti-theft recovery/clawback mechanisms", 2019-08-07 (12-message thread read in
  full). Prototype in github.com/kanzure/python-vaults.
- **Quotes:**
  - 2019-08-07 13:48: "Relative locktimes are useful here because there is no knowledge as to when the transactions
    might be broadcasted in the future. The delays need to be relative to after the transaction is included in the
    blockchain, not to setup initialization time."
  - 2019-08-07 13:48 (change handling): "upfront work can be done to set a regular withdrawal stipend".
  - 2019-08-07 20:32: "it is important to choose a stipend or withdrawal amount per withdrawal period like x% of the
    funds. This limits the total stolen funds to x%".
  - 2019-08-13 02:09: "limit losses to k% where k is selected by the user, e.g. 1 input 100 outputs each with
    succesively increasing timeouts".
  - python-vaults README: "The advantage of sharding into many UTXOs with different relative timelocks is that it
    gives the user an opportunity to observe on-chain thefts and react to them".
- **Relationship:** this is rate limiting by *sharding*. The staggered timeouts all count from **one** confirmation
  (the sharding transaction), so after a long idle period all matured shards can be spent at once, which is a
  *cumulative* schedule. This is the contrast case to B5–B8. Bishop does not discuss accumulation.
- **References:** https://mirror.b10c.me/lists/bitcoindev/CABaSBawe_oF_zoso2RQBX+7OWDoCwC7T2MeKSX9fYRUQaY_xmg@mail.gmail.com/T/ ;
  https://raw.githubusercontent.com/kanzure/python-vaults/master/README.md (accessed 2026-12-14).

### B10. Other vault and allowance sources (brief)

- **Sergio Demian Lerner, "Tick" method (BitcoinTalk, 2013-10-09):** a pre-CSV emulation of a delay clock using a
  chain of `nLockTime` "ticks" that must be broadcast "Each tick-interval". "if a tick is missing for too long, then
  you MUST also follow the theft procedure." It is a delay mechanism, not an allowance.
  https://bitcointalk.org/index.php?topic=307211.msg3308565 (accessed 2026-12-14).
- **Revault (practical-revault `introduction.md`):** spend and unvault policies are enforced *off-chain* by
  watchtowers and co-signing servers ("allows any unvault or spending policy to be set and enforced by
  watchtowers"). This is not consensus rate limiting.
  https://raw.githubusercontent.com/revault/practical-revault/master/introduction.md (accessed 2026-12-14).
- **BIP 345 OP_VAULT (O'Beirne, Sanders; Closed):** supports "unbounded partial withdrawals". The revault output must
  have "an identical scriptPubKey to the current input", with no rate limit built in.
- **MIT DCI vault comparison (2026):** compares partial withdrawal, address commitment and fees across presigned,
  CTV, APOAS, TXHASH, CCV and CAT vaults. It has no rate-limiting criterion.
  https://www.dci.mit.edu/posts/bitcoin-vault-comparison (accessed 2026-12-14).
- **Optech topic "vaults":** lists the 2023 OP_VAULT and OP_TLUV-style threads and "CTV-only vault proof of concept"
  (2026). There is no Optech topic page for transaction expiry or OP_EXPIRE (`/en/topics/op_expire/` and
  `/en/topics/transaction-expiry/` return 404). https://bitcoinops.org/en/topics/vaults/ (accessed 2026-12-14).

### B11. Zcash ZIP 203: `nExpiryHeight` (contrast)

- **Identifier:** ZIP 203 "Transaction Expiry". **Owner:** Daira-Emma Hopwood. **Original author:** Jay Graber.
  **Status:** Final. **Created:** 2018-01-09. Deployed with Overwinter.
- **Rule:** "If the expiry is at block height $N\!$, then the transaction must be included in block $N$ or earlier."
  `nExpiryHeight` is a `uint32_t`, "will never be a UNIX timestamp". `0` means no expiry. "Every time a transaction
  expires and should be removed from the mempool, so should all of its dependent transactions." Wallet guidance: "UIs
  and services must never rely on zero-confirmation transactions in Zcash."
- **Contrast:** an absolute, transaction-level, consensus expiry with no maturity or reorg buffer. Zcash accepts the
  non-monotonicity that Satoshi rejected. It is not a spending-rate mechanism.
- **Reference:** https://raw.githubusercontent.com/zcash/zips/main/zips/zip-0203.rst (accessed 2026-12-14).

---

## Part C: answer to the key question

1. **Relative timelock between successive spends as a rate limit: yes, described several times.** In chronological
   order:
   - Tetrud, 2021-07-27: change output "also timelocked ... can't be used again until the timelock expires (eg a
     week)".
   - ZmnSCPxj, 2021-08-13: "you cannot get another 'batch' of funds until the `nSequence` relative locktime passes
     ... limits a maximum value spendable per any window of the relative timelock you select".
   - Rubin, 2021-12-07: Sapio `VaultTwo`, with a 7-day `RelTime` sequence on each step.
   - Sanders, 2023-03-09: "'deposit-delay' the required gap in withdrawals". Also Delving #55 (2023-08-22).
   - ademan / MCCV, 2026-05-28: "relative timelock scaled according to the amount withdrawn".
2. **Timelock that scales with the amount withdrawn:** only MCCV (2026) was found ("delay - blocks of delay per
   increment withdrawn"). Sanders' and Greenwood's ideas of "percentage-based rate-limiting" cap the amount per period
   rather than scaling the delay.
3. **"Absolute timelocks allow accumulated / back-dated withdrawals; relative timelocks prevent it."**
   - The closest explicit statement is ZmnSCPxj 2021-08-13: the `nLockTime` version "does not *quite* implement a
     window", whereas the `nSequence` version "*does* implement a window".
   - BIP 112 states the underlying asymmetry for channels: under CLTV, once the date has passed, "Alice can use this
     commitment ... simply by spending it immediately", while under CSV "the clock starts ticking the moment the
     transactions confirms".
   - aj (2025) states the converse property: relative locks restart, so an adversary "can double the delay".
   - **No source found says explicitly that absolute schedules let *unused allowance accumulate* or allow *back-dated*
     withdrawals, or that relative locks make allowances *non-accumulating*.** Using that framing, as a named
     invariant, appears to be new compared with everything read here.
4. **Remaining gap relative to "Bitcoin Invariant":** all designs found are either presigned or CTV-enumerated (finite
   depth) or depend on non-deployed opcodes (OP_VAULT, OP_FORWARD_*, CCV). None states or proves a conservation /
   non-accumulation invariant. MCCV's deposit path resets the delay, and its interaction with the rate bound is
   unanalysed.

## Unresolved uncertainties

- **Delving #2667, posts #5, #7, #9, #11 and #13:** deleted. Their content is known only from quoted fragments, and
  who deleted them is **Unverified**. Timestamps differ between the `/raw` view (last-edit time) and the JSON
  (`created_at`). The JSON values are used above.
- **jamesob/bips PR #4** (instagibbs' %-based rate-limiting / collateral BIP changes): **Unverified**, not read.
- **Sapio `set_sequence(-1, …)` input-index semantics:** an interpretation, **Unverified** against Sapio docs.
- **OP_EXPIRE reception** (the community's free-relay critique): known only through the Delving #2667 summary. The
  full reply thread to Peter Todd's 2023-10-21 message was **Unverified**.
- **Billy Tetrud's 2021-07-27 "timelocked" change output:** he does not say "relative" explicitly. Classifying it as
  a relative lock is interpretive.
- **Search coverage:** Bitcoin Stack Exchange and academic databases (beyond the papers linked in the sources above)
  were not searched systematically for "non-accumulating" or "allowance" phrasing. An earlier explicit statement may
  exist: **Unverified** negative result.
- **ByteCoin's original "OP_BLOCKNUMBER" use case** (refund of unclaimed payments) and Bishop's mention of
  "SECURETHEBAG / CHECKOUTPUTVERIFY": no further sources were followed.
- **"Recursive timelocks", "annuity" and "payment stream" phrasing:** no primary Bitcoin source using these exact
  terms for covenant payment streams was found, beyond Rubin's "time-release" vault and "backpressure". The negative
  result is **Unverified** beyond the searches listed.
