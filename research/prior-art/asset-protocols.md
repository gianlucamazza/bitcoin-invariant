# Prior art: resource-conservation and asset protocols on UTXO-style ledgers

Researcher B. Research cutoff and access date for every URL: **2026-12-14**.
Scope: primary-source review of existing systems that may already provide *divisible, transferable, non-duplicable rights* with per-class conservation (`sum(out) <= sum(in) + authorized_mint`), capability attenuation and authorized issuance in a UTXO (or UTXO-like) model.

Conventions:
- "Consensus" means the rule is enforced by every full node of the base ledger, so an invalid transfer cannot be mined.
- "Client-side" means Bitcoin miners accept the transaction and only asset-aware software rejects it, so an invalid transfer is mined but the asset is treated as invalid or destroyed.
- **Unverified** marks a claim I could not confirm in a primary source on the access date.
- BibTeX keys in `[brackets]` refer to `bib-b.bib`.

---

## Summary table

| System | Ledger model | Where conservation is enforced | Resource identity bound to | Authorized issuance | Capability attenuation | Tx-wide aggregation without double counting | Amount bound |
|---|---|---|---|---|---|---|---|
| Colored Coins (2012-13) | Bitcoin UTXO | Client-side (coloring rules) | Genesis output | Issuer key/genesis output | No | Client-side coloring algorithm | Satoshi values |
| Open Assets (2013) | Bitcoin UTXO + OP_RETURN marker | Client-side; an invalid marker makes outputs uncolored | `RIPEMD160(SHA256(script of first input))` | Holder of the first-input script key can re-issue | No | Order-based coloring over the whole tx | Per spec (LEB128 quantities) |
| Counterparty (2014) | Bitcoin + embedded data | Indexer consensus (Counterparty Core), not Bitcoin | Asset name registry | Issuer can lock or reissue | Lock only (one-way) | Indexer ledger | Unverified |
| Omni Layer (Mastercoin, 2013) | Bitcoin + embedded data, account-like balances | Indexer consensus (Omni Core); Bitcoin records invalid txs | Property ID | Managed properties (grant/revoke by issuer) | No | Account ledger in indexer | 1 .. 2^63-1 units |
| RGB (LNP/BP; mainnet v0.11.1 reported 2025) | Client-side state anchored to Bitcoin outpoints (single-use seals) | Client-side validation of consignments | Contract genesis | Schema-defined | Schema-programmable (not a fixed lattice) | Per state transition, validated by recipient | Schema-defined |
| Taproot Assets (bip-tap draft, 2021-) | Client-side, commitments in Taproot leaves | Client-side (MS-SMT sums + proofs) | `SHA256(genesis_outpoint ‖ SHA256(tag) ‖ meta_hash ‖ output_index ‖ type)` | Group key permits re-issuance | No | Merkle-sum split commitments | 64-bit (Unverified exact) |
| Elements / Liquid issued assets; Confidential Assets (FC 2018) | UTXO sidechain (federated) | **Consensus** (explicit or homomorphic balance per asset tag) | Entropy `E = H(H(outpoint) ‖ H(contract))`, asset tag from `H(E‖0)` | Reissuance token, tag from `H(E‖1)` | Two levels only: asset and reissuance capability; burn the token to freeze supply | Pedersen-commitment balance over the whole tx plus surjection proofs | 64-bit with range proofs |
| **BCH CashTokens** (CHIP-2022-02, activated 2023-05-15) | Bitcoin-style UTXO + per-output token prefix | **Consensus** | Category ID = txid of an outpoint with index 0 spent in the genesis tx | Genesis or minting NFT | **Yes: minting > mutable > none (fixed lattice)** | Consensus aggregates per category over all inputs/outputs | FT 1 .. 2^63-1; commitment <= 40 bytes |
| Cardano native assets (UTXOma / EUTXO, 2020) | EUTXO multi-asset | **Consensus** (value preservation including the mint field) | `PolicyID = hash(minting policy script)` + asset name | Policy script runs at mint/burn | Programmable in the policy; no built-in lattice | Policy runs **once per PolicyID per tx**; spending validators run per input (double-satisfaction hazard) | Unverified |
| Ergo | UTXO (boxes), ErgoScript | **Consensus** (per token id `in >= out`) | Token ID = box ID of the tx's **first input** | One new token id per tx, only at genesis | Programmable via script | Consensus per-token aggregation | 64-bit (Scala `Long` in code); <= 255 tokens/box per docs |
| Chia CAT2 | Coin set (UTXO-like), Chialisp | **Puzzle-enforced** (consensus executes the puzzles); XCH conservation by consensus | TAIL puzzle hash curried into the CAT layer | TAIL approves `extra_delta` | Programmable (TAIL / inner puzzles) | **Ring of announcements** summing per-coin deltas to 0 | CLVM integers |
| Chia singletons | Coin set | Puzzle-enforced | Launcher coin ID | n/a | n/a | Exactly one odd child | n/a |
| Nervos CKB sUDT / xUDT | Cell model (generalized UTXO), RISC-V scripts | **Type script** (consensus executes it) | Type script hash (code hash + owner lock hash in args) | Owner mode (owner lock present in inputs) | xUDT extension scripts | **Type script runs once per script group** over all group inputs/outputs | u128 |
| Zcash (Sapling/Orchard) | Shielded notes + transparent UTXO | **Consensus** (value commitments + binding signature) | Single asset (ZEC); shielded assets not in spec as fetched | Protocol issuance only | No | Homomorphic commitment sum, binding sig | 64-bit with range constraints |
| Move (Diem/Aptos) / Sui objects | Account/object model with linear resources | **Type system** (resources cannot be copied or dropped) | Type `T` (module address) | `TreasuryCap<T>` capability | Capability patterns (programmable) | Type-level linearity, no aggregation needed | u64 (Sui Coin, Unverified) |

**Bottom line:** per-class scalar conservation with authorized issuance is a solved problem at consensus level on several UTXO chains: BCH CashTokens, Elements/Liquid, Cardano, Ergo, and, via consensus-executed scripts, CKB and Chia. A fixed, consensus-enforced capability-attenuation lattice exists in CashTokens (minting, mutable, none). On Bitcoin mainnet itself, every scheme reviewed is client-side or indexer-based. Rate-limited or periodic budgets that stay safe under splitting are not a consensus primitive anywhere I found. They are built from a singleton or state-thread token that serializes state.

---

## 1. Colored Coins

- **Original contribution:** The idea of "coloring" specific Bitcoin outputs so that satoshis represent an external asset and the color propagates through transactions.
- **Publication date:** Rosenfeld, "Overview of Colored Coins", 4 Dec 2012 (date from secondary sources; the original PDF was not retrieved, so **Unverified**). BitcoinX paper by Assia, Buterin, Hakim, Rosenfeld and Lev, 2013 (hosted copy found; content not reviewed).
- **Authors:** Meni Rosenfeld; Yoni Assia, Vitalik Buterin, Lior Hakim, Meni Rosenfeld, Rotem Lev.
- **Technical mechanism:** Coloring rules (various "kernels", e.g. order-based) assign colors from inputs to outputs. The genesis output defines the color.
- **Security assumptions:** Client-side. Bitcoin consensus is unaware of colors, so a mis-colored spend is valid on Bitcoin and destroys or uncolors the asset.
- **Consensus requirements:** None.
- **Computational complexity:** Validation requires back-tracing the color history (proof size grows with history).
- **Limitations:** No consensus conservation. Colors are carried by satoshi amounts, which creates dust and fungibility coupling. No issuance policy beyond the genesis output.
- **Relationship to Bitcoin Invariant:** The historical baseline: rights carried by UTXOs, with conservation enforced only by convention.
- **Remaining research gap:** Consensus enforcement on Bitcoin.
- **Primary references:** Rosenfeld 2012 (copy at https://www.scribd.com/document/218550271/BitcoinX, not reviewed, **Unverified**). BitcoinX paper: https://www.etoro.com/wp-content/uploads/2022/03/Colored-Coins-white-paper-Digital-Assets.pdf (found via search, not read in full). Accessed 2026-12-14.
- **Classification:** Historical / client-side / not a solution.

## 2. Open Assets Protocol

- **Original contribution:** A concrete colored-coin specification with an OP_RETURN marker output (tag `0x4f41`) that carries an asset quantity list, and order-based coloring.
- **Publication date:** Created 2013-12-12.
- **Authors:** Flavien Charlon.
- **Technical mechanism:**
  - Asset ID = `RIPEMD-160(SHA-256(script))`, where the script is the output script referenced by the **first input** of the issuing transaction.
  - Outputs before the marker are issuance outputs. Outputs after it are transfers, colored by matching asset units positionally between the input and output sequences.
  - If there are fewer input units than output units, or an output mixes asset IDs, "the marker output is considered invalid" and all outputs are uncolored.
- **Security assumptions:** Client-side ("does not require any change to the existing Bitcoin protocol"). An invalid transfer is mined, and the assets are effectively lost.
- **Consensus requirements:** None.
- **Computational complexity:** Linear per transaction, but full validation needs the full asset history.
- **Limitations:**
  - Issuance identity is tied to a *script*, not a unique outpoint, so the holder of that script's key can re-issue indefinitely.
  - No attenuation.
  - Conservation is only "interpreted", never enforced.
- **Relationship to Bitcoin Invariant:** Shows the failure mode of non-consensus conservation: violations are mined and the assets are burned, not rejected.
- **Remaining research gap:** Consensus rejection of non-conserving transactions.
- **Primary references:** https://github.com/OpenAssets/open-assets-protocol/blob/master/specification.mediawiki, accessed 2026-12-14 [charlon2013openassets].
- **Classification:** Client-side metaprotocol.

## 3. Counterparty

- **Original contribution:** A metaprotocol embedding asset issuance, DEX and other operations in Bitcoin transactions, with its own deterministic ledger computed by every Counterparty node.
- **Publication date:** 2014 (launch via proof-of-burn: **Unverified**; the docs page reviewed did not state it).
- **Authors:** Counterparty developers (individuals **Unverified**).
- **Technical mechanism:** Counterparty Core reads data from Bitcoin transactions and applies its rules: "they all run the same code on the same data", so ledgers agree. Issuance, locking and reissuance mechanics were not described on the page reviewed (**Unverified** details).
- **Security assumptions:** Indexer consensus. Bitcoin orders and timestamps data but does not validate asset rules, so invalid operations are mined and ignored by the indexer.
- **Consensus requirements:** None on Bitcoin.
- **Computational complexity:** Full replay of Counterparty history by each node.
- **Limitations:** No Bitcoin-level enforcement. The asset ledger is account-based inside the indexer, not UTXO-bound.
- **Relationship to Bitcoin Invariant:** A counterexample: conservation is global indexer state, which is exactly what Bitcoin Invariant wants to avoid.
- **Remaining research gap:** Same as Omni.
- **Primary references:** https://docs.counterparty.io/docs/basics/what-is-counterparty/, accessed 2026-12-14 [counterpartydocs].
- **Classification:** Indexer metaprotocol (global mutable state outside Bitcoin).

## 4. Omni Layer (Mastercoin)

- **Original contribution:** The first large-scale token layer on Bitcoin, with fixed, crowdsale and *managed* properties.
- **Publication date:** Exodus-address distribution began August 2013 (per the spec). J.R. Willett's 2012 "second Bitcoin whitepaper" origin: **Unverified** (not shown in the spec fetched).
- **Authors (spec page):** JR Willett, Maran Hidskes, David Johnston, Ron Gross, Marv Schneider, Zathras, Dexx, Sean Gilligan.
- **Technical mechanism:**
  - Tx type 50 = fixed supply, 51 = crowdsale, 54 = managed property.
  - On managed properties, 55 = grant and 56 = revoke, and only the issuer on record may grant.
  - Amounts are 64-bit signed, "1 to 9,223,372,036,854,775,807" indivisible units.
  - Balances are kept per address by Omni Core.
- **Security assumptions:** Indexer consensus. Bitcoin "accepts and records invalid Omni transactions". Omni Core ignores them.
- **Consensus requirements:** None on Bitcoin.
- **Computational complexity:** Full replay. Account state is maintained by the indexer.
- **Limitations:** Account model (address balances), not UTXO-bound. Global mutable state lives in the indexer.
- **Relationship to Bitcoin Invariant:** Its authorized issuance (grant/revoke) is the managed-supply analogue, but it is implemented with exactly the global state Bitcoin Invariant forbids.
- **Remaining research gap:** UTXO-local enforcement.
- **Primary references:** https://github.com/OmniLayer/spec/blob/master/OmniSpecification.adoc, accessed 2026-12-14 [omnispec].
- **Classification:** Indexer metaprotocol, account model.

## 5. RGB (client-side validation, single-use seals; LNP/BP)

- **Original contribution:**
  - Single-use seals (Todd 2016): an object that can be closed over exactly one message.
  - Bitcoin outpoints as seals (LNPBP-10).
  - Client-side validated smart contracts whose state transitions are committed into the Bitcoin transactions that close seals.
- **Publication date:** Todd, 7 Dec 2016. LNPBP-10 created 2019-05-12 (status: Proposal). RGB v0.11.1 mainnet launch July 2025 is reported only by press (**Unverified** in primary sources). The RGB-WG/rgb GitHub releases page shows v0.11.0-beta.x and v0.12.0-rc.2 tags without years. docs.rgb.info calls v0.12 an "unfinished proposal".
- **Authors:** Peter Todd (seals). LNPBP-10: Maxim Orlovsky, Peter Todd, Federico Tenga, Giacomo Zucco.
- **Technical mechanism:**
  - A seal is a Bitcoin outpoint. It is closed by a witness tx that spends it and commits (LNPBP-8 style) to the message, here an RGB state transition.
  - An `Opout` (owned-state output) "can only be spent by a single State Transition".
  - The recipient validates the full consignment history under the RGB consensus library.
  - Fungible conservation is a schema rule. The exact v0.11 mechanism (explicit amounts vs Pedersen commitments with bulletproofs) is **Unverified** (not found on the pages reviewed).
- **Security assumptions:**
  - Bitcoin provides double-spend prevention of seals (outpoint uniqueness) and ordering.
  - Validity (including conservation) is client-side. Data availability is the holder's responsibility.
  - Invalid transitions can be anchored on-chain, and the recipient must reject them.
- **Consensus requirements:** None beyond standard Bitcoin, using tapret/opret commitments.
- **Computational complexity:** Validation is proportional to the asset's history (consignment). Bitcoin itself does O(1) work.
- **Limitations:**
  - No miner-level rejection.
  - Data loss can cause asset loss.
  - Interaction with Bitcoin scripts (covenants) is limited, because Bitcoin script cannot see RGB state.
- **Relationship to Bitcoin Invariant:** The closest *Bitcoin-native, no-new-global-state* design: rights bound to UTXOs, non-duplicability from outpoint single-use, and conservation in a client-validated schema. Bitcoin Invariant's question of *consensus* enforcement is precisely what RGB gives up.
- **Remaining research gap:** Making conservation a Bitcoin-consensus or script-enforced property rather than a client-side one.
- **Primary references:**
  - https://petertodd.org/2016/commitments-and-single-use-seals [todd2016seals]
  - https://github.com/LNP-BP/LNPBPs [lnpbps]
  - https://github.com/LNP-BP/LNPBPs/blob/master/lnpbp-0010.md [lnpbp10]
  - https://docs.rgb.info/ and https://docs.rgb.info/rgb-state-and-operations/state-transitions [rgbdocs]
  - https://github.com/RGB-WG/rgb/releases
  - All accessed 2026-12-14.
- **Classification:** Client-side validation on Bitcoin.

## 6. Taproot Assets (Lightning Labs; bip-tap)

- **Original contribution:** Assets committed in a Taproot tapscript leaf as a nested Merkle-Sum Sparse Merkle Tree (MS-SMT), whose sums make split conservation verifiable with compact proofs. Lightning integration.
- **Publication date:** bip-tap created 2021-12-10. Status: Draft.
- **Authors:** Olaoluwa Osuntokun.
- **Technical mechanism:**
  - `asset_id = SHA256(genesis_outpoint ‖ SHA256(asset_tag) ‖ asset_meta_hash ‖ output_index ‖ asset_type)`. This is unique because outpoints are unique.
  - Types: 0 = normal (divisible), 1 = collectible.
  - Re-issuance: assets sharing an `asset_group_key` (a BIP-340 key tweaked with the asset ID and a script root) are fungible across issuances. Without a group key an asset is single-issuance.
  - Splits: the change output carries a `split_commitment_root`, and MS-SMT node sums let verifiers check that splits add up to the input amount.
  - Burns: send to a provably unspendable script key.
- **Security assumptions:** Client-side ("verifiers walk back through full proof files or Universes"). Bitcoin sees only an opaque tapscript leaf ("MUST be the leftmost or rightmost leaf"). Universes are optional proof servers that act as a data-availability aid.
- **Consensus requirements:** None (Taproot only).
- **Computational complexity:** Proof size and verification are linear in history depth. MS-SMT inclusion proofs are logarithmic.
- **Limitations:**
  - Not consensus-enforced.
  - The asset leaf version is still "???" in the draft.
  - Re-issuance authority is a key, not an on-chain capability with attenuation.
- **Relationship to Bitcoin Invariant:** Demonstrates that outpoint-bound identity plus merkle-sum commitments give efficient *proofs* of conservation. A soft-fork version would need nodes to check those sums.
- **Remaining research gap:** On-chain checkability of merkle-sum conservation (would require introspection opcodes).
- **Primary references:**
  - https://github.com/Roasbeef/bips/blob/bip-tap/bip-tap.mediawiki [osuntokun2021biptap]
  - https://github.com/lightninglabs/taproot-assets
  - All accessed 2026-12-14.
- **Classification:** Client-side validation on Bitcoin.

## 7. Elements / Liquid issued assets and Confidential Assets

- **Original contribution:** A *consensus-level* multi-asset UTXO ledger in which asset identity derives from a spent outpoint. Issuance is gated by a *reissuance capability token*. Amounts and asset types can be blinded while a homomorphic per-asset balance stays publicly verifiable.
- **Publication date:** Confidential Assets paper presented at FC 2018 workshops (LNCS 10958, pp. 43–63, published online 10 Feb 2019). The Elements implementation predates the paper. Liquid launch date: **Unverified**.
- **Authors:** Andrew Poelstra, Adam Back, Mark Friedenbach, Gregory Maxwell, Pieter Wuille (Blockstream).
- **Technical mechanism (paper, Defs. 18–22):**
  - Asset entropy is `E = Hash(Hash(I) ‖ Hash(C))`, where `I` is the spent outpoint and `C` the Ricardian contract hash. The asset tag is derived from `Hash(E‖0)`.
  - "a maximum of one issuance per specific UTXO achieves this uniqueness property."
  - The reissuance capability is the asset derived from `Hash(E‖1)`, created at issuance as an output of amount 1.
  - Reissuance spends a UTXO holding the capability and reveals `E` and the blinding factor.
  - Balance: "instead of checking that amounts are balanced, the value commitments are checked for balance". Asset surjection proofs show each output's asset commitment matches some input (or issuance) asset, and range proofs prevent overflow.
  - The paper notes the reissuance mechanism "is a specific instance of a general capability-based authentication scheme". In the authors' implementation "there exists separate capabilities for increasing and decreasing issuance". It also proposes generalizing the capability to "the hash of a script that validates the spending transaction".
- **Security assumptions:** Consensus within Elements. Liquid adds federation trust for block signing and the BTC peg (operational details **Unverified** here). Hiding and binding of Pedersen commitments (discrete log).
- **Consensus requirements:** A new chain, or a sidechain with new tx fields (issuance per input, asset commitments).
- **Computational complexity:** O(n_in + n_out) commitment arithmetic plus range proofs. Surjection proofs are O(n_in) per output.
- **Limitations:**
  - The capability is two-level (holder of the reissuance token may mint *any* amount).
  - Attenuation is limited to: separate increase/decrease capabilities (implementation), or burning the token to freeze supply.
  - The reissuance token is itself an ordinary divisible asset (exact Elements semantics for its divisibility: **Unverified**).
- **Relationship to Bitcoin Invariant:** Direct prior art for (a) origin-bound asset identity from an outpoint, (b) consensus per-asset conservation including authorized issuance, and (c) issuance as a transferable capability.
- **Remaining research gap:** A richer attenuation relation, rate limits, and deployment on Bitcoin mainnet rather than a sidechain.
- **Primary references:**
  - Paper: https://blockstream.com/bitcoin17-final41.pdf (DOI 10.1007/978-3-662-58820-8_4) [poelstra2018confidential]
  - https://elementsproject.org/features/issued-assets [elementsissued]
  - All accessed 2026-12-14.
- **Classification:** **Consensus-level solution (sidechain / federated deployment).**

## 8. Bitcoin Cash CashTokens (CHIP-2022-02) and the BCH VM upgrades

- **Original contribution:** Native fungible tokens and NFTs on a Bitcoin-derived UTXO chain, enforced by consensus, with a three-level NFT capability lattice and introspection opcodes for covenants. No global state: token data lives in a per-output prefix.
- **Publication date:** CHIP published 2022-02-22. Version 2.2.2, status Final. Activated on mainnet at MTP 1684152000 (2023-05-15T12:00:00Z).
- **Authors:** Jason Dreyzehner (maintainer).
- **Technical mechanism (from the spec):**
  - **Genesis:**
    - "only token genesis inputs – inputs which spend output `0` of their parent transaction – are eligible". The category ID is the txid of that outpoint.
    - Correction to the brief: it is *any input spending an outpoint whose index is 0*, not specifically input 0.
    - A tx can create multiple categories.
  - **Per-output token prefix (`PREFIX_TOKEN = 0xef`):**
    - One category per output.
    - At most one NFT, plus an optional fungible amount in `[1, 9223372036854775807]` (zero amounts are encoded by omission).
    - NFT commitment of 0–40 bytes by consensus.
  - **Fungible conservation:**
    - For every category, the output sum must be <= `Available_Sums_By_Category` (the sum over inputs).
    - For a genesis category, the output sum must be <= 2^63-1.
    - Burning (`out < in`) is allowed.
  - **NFT capability lattice:** `none=0x00`, `mutable=0x01`, `minting=0x02`. Formally, let `cap ∈ {none ⊑ mutable ⊑ minting}`. For each category with no minting input and not genesis:
    - (i) each output immutable NFT must either match an input immutable NFT (same category and commitment, consumed one-to-one) or consume one input mutable NFT;
    - (ii) the number of output mutable NFTs must be <= the input mutable NFTs remaining after (i).
    - If the category is in `Available_Minting_Categories` (genesis ∪ categories with an input minting NFT), any number of NFTs of any capability and commitment may be created.
    - The allowed transitions per input token are therefore:
      - minting → {minting, mutable, none}* (unbounded);
      - mutable → at most one of {mutable, none} with any commitment;
      - none → exactly itself (or burn).
    - The capability can never increase.
  - **Introspection (CashTokens):** `OP_UTXOTOKENCATEGORY` 0xce, `OP_UTXOTOKENCOMMITMENT` 0xcf, `OP_UTXOTOKENAMOUNT` 0xd0, and `OP_OUTPUT*` 0xd1–0xd3.
  - **Native introspection (CHIP-2021-02):** `OP_UTXOVALUE`, `OP_OUTPUTVALUE`, `OP_TXINPUTCOUNT`, etc. Owners: Jason Dreyzehner and Jonathan Silverblood. Deployed 2022-05-15 together with CHIP-2021-03 Bigger Script Integers.
  - **2025-05-15 upgrade:** CHIP-2021-05 VM Limits (density-based operation cost of 800 per byte; stack elements up to 10,000 bytes) and CHIP-2024-07 BigInt (removes `nMaxNumSize`; numbers are bounded only by the 10,000-byte element limit and op-cost).
  - **2026-05-15 upgrade (activated per the BCHN upgrade spec):**
    - CHIP-2024-12 P2S
    - CHIP-2021-05 Loops (`OP_BEGIN`/`OP_UNTIL`; the CHIP's own example sums `OP_UTXOVALUE` across all inputs)
    - CHIP-2025-05 Functions
    - CHIP-2025-05 Bitwise
    - With loops, a script can now compute transaction-wide aggregates itself.
- **Security assumptions:** Full consensus (PoW). No trusted party.
- **Consensus requirements:** Hard fork (BCH upgrade process).
- **Computational complexity:** Single pass over inputs and outputs with per-category maps: O((n_in + n_out) log k) or expected linear. No explicit cap on categories per tx; it is bounded indirectly by tx size and output count.
- **Limitations:**
  - Exactly one category per output.
  - A fixed, non-programmable 3-level lattice. Finer attenuation such as "may mint at most X" or "rate" must be done in covenant scripts that hold minting or mutable NFTs.
  - The FT amount cap is 2^63-1 (consensus encoding, unchanged by BigInt).
  - The commitment is 40 bytes.
- **Relationship to Bitcoin Invariant:** **The closest existing realization of the Bitcoin Invariant thesis on a Bitcoin-derived codebase.** It provides scalar per-class conservation with authorized issuance (genesis or minting), origin-bound identity (genesis outpoint), consensus aggregation across inputs without double counting, and a formally specified downgrade-only capability relation, all without global mutable state.
- **Remaining research gap:**
  - Porting to Bitcoin requires a soft-fork-compatible encoding, because CashTokens is a hard fork with new output serialization.
  - Richer attenuation algebra beyond 3 levels.
  - Native time- or rate-bounded budgets.
  - Formal (machine-checked) proof of the conservation invariants (none found).
- **Primary references:**
  - https://github.com/cashtokens/cashtokens [dreyzehner2022cashtokens]
  - https://gitlab.com/GeneralProtocols/research/chips/-/raw/master/CHIP-2021-02-Add-Native-Introspection-Opcodes.md [dreyzehner2021introspection]
  - https://github.com/bitjson/bch-vm-limits [dreyzehner2021vmlimits]
  - https://github.com/bitjson/bch-bigint [dreyzehner2024bigint]
  - https://github.com/bitjson/bch-loops [dreyzehner2021loops]
  - https://upgradespecs.bitcoincashnode.org/2022-05-15-upgrade/ [bchn2022upgrade]
  - https://upgradespecs.bitcoincashnode.org/2025-05-15-upgrade/ [bchn2025upgrade]
  - https://upgradespecs.bitcoincashnode.org/2026-05-15-upgrade/ [bchn2026upgrade]
  - All accessed 2026-12-14.
- **Classification:** **Consensus-level solution (closest prior art).**

## 9. Cardano: Extended UTXO and native multi-asset (UTXOma)

- **Original contribution:**
  - EUTXO: datum and redeemer, with validators that see the whole tx. Constraint Emitting Machines are compiled to EUTXO, with weak bisimulation proved in Agda.
  - UTXOma: token bundles in outputs, a **forge (mint) field** that enters the balance equation, and forging policy scripts whose hash names the asset group.
- **Publication date:** EUTXO, Feb 2020. UTXOma, ISoLA 2020 (LNCS 12478, pp. 112–130). "Native Custom Tokens in the Extended UTXO Model", Oct 2020 (venue **Unverified**). Mainnet native assets (Mary hard fork, 2021): **Unverified** date.
- **Authors:**
  - EUTXO: Chakravarty, Chapman, MacKenzie, Melkonian, Peyton Jones, Wadler.
  - UTXOma: Chakravarty, Chapman, MacKenzie, Melkonian, Müller, Peyton Jones, Vinogradova, Wadler, Zahnentferner.
  - Native Custom Tokens: the same as UTXOma minus Zahnentferner.
- **Technical mechanism:**
  - `PolicyID = hash(policy script)`, "eternally linking a currency to a governing forging policy via a hash". The asset ID is the pair (policy ID, asset name).
  - Value preservation: `sum(inputs) + forge = sum(outputs) + fee`, where the forge may be negative (burn).
  - A tx with a non-zero forge entry for a policy must include and satisfy that policy's script.
  - Plutus docs: the minting script runs "for each unique `CurrencySymbol`", i.e. **once per policy per tx**, and sees the whole tx (including its own forged quantity).
  - Spending validators run **once per script input**. This yields the documented **double-satisfaction** weakness.
  - Community mitigations: tag each output with its input's `OutputReference`, or the "withdraw-zero" pattern that forwards validation to a stake/withdrawal script that runs once.
  - One-shot policies (parameterized by an `OutputReference` that must be spent) give unique, origin-bound issuance.
  - State thread tokens (STT): a unique NFT carrying the datum forward serializes state.
- **Security assumptions:** Full consensus (Ouroboros PoS).
- **Consensus requirements:** Native ledger feature.
- **Computational complexity:** Each policy runs once per tx. Balance checking is linear in the size of the multi-asset values. Plutus execution is bounded by budgets (exact limits **Unverified** here).
- **Limitations:**
  - No built-in attenuation lattice; it must be programmed in policies.
  - Spending-validator per-input execution is a double-counting trap (mitigated by convention, not by the ledger).
  - Policy identity is a script hash, so origin uniqueness requires the one-shot pattern.
- **Relationship to Bitcoin Invariant:** Direct prior art for "resource class = hash of its issuance policy" and "mint authorization is a script run once per class per tx". The once-per-class execution is the key anti-double-counting device.
- **Remaining research gap:** A Bitcoin-compatible analogue, and a canonical, ledger-level attenuation relation.
- **Primary references:**
  - https://www.iog.io/en/research/library/papers/the-extended-utxo-model/ [chakravarty2020eutxo]
  - https://www.iog.io/api/research/pdf/6EY4YE7D (UTXOma PDF) [chakravarty2020utxoma]
  - https://www.iog.io/en/research/library/papers/native-custom-tokens-in-the-extended-utxo-model/ [chakravarty2020nativetokens]
  - https://docs.cardano.org/developer-resources/native-tokens [cardanonativetokens]
  - https://plutus.cardano.intersectmbo.org/docs/working-with-scripts/script-purposes [plutusscriptpurposes]
  - https://aiken-lang.org/fundamentals/common-design-patterns [aikenpatterns]
  - All accessed 2026-12-14.
- **Classification:** **Consensus-level solution (programmable policies).**

## 10. Ergo / ErgoScript

- **Original contribution:** A UTXO (box) chain with native tokens in register R2 and Σ-protocol-based scripting. Multi-stage contracts are built from transaction trees.
- **Publication date:** ErgoScript paper, 7 Mar 2019. Whitepaper v1.0, 14 May 2019. "Multi-Stage Contracts in the UTXO Model", DPM/CBT@ESORICS 2019.
- **Authors:** "Ergo Developers" (both whitepapers). Alexander Chepurnoy and Amitabh Saxena (multi-stage).
- **Technical mechanism:**
  - Consensus code (`ErgoTransaction.verifyAssets`): `newAssetId = inputs.head.boxId`.
  - For each output token: `inAmount >= outAmount || (outAssetId == newAssetId && outAmount > 0)`.
  - The result: exactly one new token ID per tx, equal to the **first input's box ID**, minted in arbitrary amount. Afterwards, conservation is per token ID with burns allowed.
  - Docs: <= 255 tokens per box. The whitepaper describes R2 as an "array of (token identifier → amount) pairs".
- **Security assumptions:** Full consensus (PoW).
- **Consensus requirements:** Native.
- **Computational complexity:** Linear per-token aggregation.
- **Limitations:**
  - Native issuance happens exactly once (at genesis). Further "authorized issuance" must be emulated by a contract holding a reserve.
  - No native attenuation.
- **Relationship to Bitcoin Invariant:** Prior art for origin-bound identity (first input box ID) and consensus per-token conservation with burn.
- **Remaining research gap:** Native re-issuance capability and attenuation.
- **Primary references:**
  - https://old.ergoplatform.com/docs/ErgoScript.pdf [ergo2019ergoscript]
  - https://old.ergoplatform.com/docs/whitepaper.pdf [ergo2019whitepaper]
  - https://docs.ergoplatform.com/dev/data-model/box/tokens/ [ergotokens]
  - https://github.com/ergoplatform/ergo/blob/master/ergo-core/src/main/scala/org/ergoplatform/modifiers/mempool/ErgoTransaction.scala [ergocode]
  - https://rd.springer.com/chapter/10.1007/978-3-030-31500-9_16 [chepurnoy2019multistage]
  - All accessed 2026-12-14.
- **Classification:** **Consensus-level solution (fixed issuance).**

## 11. Chia: coin set model, CAT2, singletons

- **Original contribution:**
  - Coin set model: coin = (parent ID, puzzle hash, amount), and ID = hash of these fields.
  - Asset conservation enforced by a *wrapping puzzle layer* (CAT) through a **ring of announcements** that proves the sum of per-coin deltas is zero.
  - Issuance and melting are delegated to a TAIL program.
  - Singletons provide unique evolving state.
- **Publication date:** CAT1 end-of-life at block 2,311,760 on 26 Jul 2022, the same day Chia 1.5.0 shipped CAT2. CVE-2022-36447.
- **Authors:** Chia Network (individual authors **Unverified**).
- **Technical mechanism:**
  - XCH: consensus rejects "Value added > value spent". The difference is the fee.
  - CAT2:
    - Each CAT coin in a spend computes `delta = input_amount − output_amount`.
    - The coins form a ring ("'previous' and 'next' have intuitive k-1 and k+1 semantics").
    - Each coin announces (prefix `0xcb`) its previous neighbor's ID and its running subtotal, and asserts the next coin's announcement. The ring must close, so "the total debts must be 0".
    - The CAT layer rejects inner-puzzle announcements beginning with `0xcb` (anti-forgery). Each coin gets lineage proofs that its neighbors are the same CAT type.
    - A non-zero `extra_delta` forces the TAIL to run (magic condition `51 0 -113 <TAIL> <solution>`), and the TAIL must approve it.
  - CAT1 bug: the coin ID was hashed over concatenated fields without length checks, so moving bytes between `puzzle_hash` and `amount` kept the same hash but changed the amount. This allowed arbitrary inflation (CVE-2022-36447). The fix validates components before hashing.
  - Singleton:
    - The coin amount must be odd.
    - Exactly one odd child is allowed ("verifying that only one of its children is odd"). Melting uses -113.
    - Identity is the launcher coin ID, verified at the eve spend.
- **Security assumptions:** Consensus executes the puzzles, so conservation is as strong as consensus *given correct puzzle code*. CAT1 shows that puzzle-level conservation is fragile.
- **Consensus requirements:** Native CLVM + conditions (announcements / `ASSERT_*`).
- **Computational complexity:** O(n) announcements for n CAT coins of one type. Each coin runs the CAT layer once.
- **Limitations:**
  - Conservation lives in library code, not ledger rules, so it carries audit risk (CAT1).
  - Announcements add cost.
  - Attenuation must be programmed (TAIL / inner puzzle).
- **Relationship to Bitcoin Invariant:** The canonical answer to "how do per-input scripts enforce a tx-wide invariant without double counting when there is no once-per-class execution?" Each coin contributes its delta exactly once to a cryptographically linked cycle.
- **Remaining research gap:** Bitcoin script has no announcement mechanism or per-coin cross-input messaging. Emulating the ring would require introspection plus loops, or a consensus aggregation rule.
- **Primary references:**
  - https://chialisp.com/cats/ [chiacats]
  - https://chialisp.com/singletons/ [chiasingletons]
  - https://docs.chia.net/coin-set-intro/ [chiacoinset]
  - https://docs.chia.net/cat2-intro/ [chiacat2intro]
  - https://www.chia.net/2022/07/29/cat1-vulnerability-explained-cve-and-cwe/ [chiacat1vuln]
  - https://nvd.nist.gov/vuln/detail/CVE-2022-36447 [cve202236447]
  - All accessed 2026-12-14.
- **Classification:** **Consensus-executed, library-enforced solution.**

## 12. Nervos CKB: cell model, sUDT, xUDT

- **Original contribution:** A generalized UTXO ("cell") with lock and type scripts on a RISC-V VM. **Script groups** ensure that a type script runs once over all cells of that type in a tx.
- **Publication date:** RFC 0022 (tx structure) created 2019-08-26 (Draft, reflects CKB v0.25.0). RFC 0025 sUDT created 2020-09-03 (Proposal). RFC 0052 xUDT created 2024-01-09 (Proposal). RFC 0019 data structures created 2019-03-26 (Withdrawn).
- **Authors:** Ian Yang (0022). Xuejie Xiao (0019, 0025). Xuejie Xiao and Xu Jiandong (0052).
- **Technical mechanism:**
  - "CKB groups the inputs by lock script and runs the same script only once." "Type scripts in both inputs and outputs will be used to form script groups". The script reads `CKB_SOURCE_GROUP_INPUT` and `CKB_SOURCE_GROUP_OUTPUT`.
  - sUDT:
    - Amount: u128 LE in the first 16 bytes of data.
    - Type args[0..32] = owner lock hash.
    - Unless an input uses the owner lock (owner mode), `sum(in) >= sum(out)` ("enables burning tokens").
  - xUDT adds flags and extension scripts ("Only when all extension scripts pass validation"). Owner mode can also come from output type, input type, or a witness `owner_script`.
  - Type ID: group of at most one input and one output. At creation, the args hash the first `CellInput` and the output index, giving a singleton.
- **Security assumptions:** Consensus executes scripts (PoW). Correctness depends on script code.
- **Consensus requirements:** Native.
- **Computational complexity:** O(group size) per type group. Cycles are bounded by the VM budget (exact value **Unverified**).
- **Limitations:**
  - sUDT identity is (code hash, owner lock hash), not a unique genesis outpoint. Unique issuance needs Type ID or an xUDT extension.
  - Owner mode is all-or-nothing minting (no attenuation unless done via extensions).
- **Relationship to Bitcoin Invariant:** Shows the cleanest structural answer to double counting: the *VM* groups by resource class and executes the class's rule once.
- **Remaining research gap:** Bitcoin has no script grouping. An analogue would be a consensus rule "evaluate class-rule once per class".
- **Primary references:**
  - https://github.com/nervosnetwork/rfcs/blob/master/rfcs/0022-transaction-structure/0022-transaction-structure.md [yang2019ckbtx]
  - https://github.com/nervosnetwork/rfcs/blob/master/rfcs/0025-simple-udt/0025-simple-udt.md [xiao2020sudt]
  - https://github.com/nervosnetwork/rfcs/blob/master/rfcs/0052-extensible-udt/0052-extensible-udt.md [xiao2024xudt]
  - https://github.com/nervosnetwork/rfcs/blob/master/rfcs/0019-data-structures/0019-data-structures.md [xiao2019ckbdata]
  - All accessed 2026-12-14.
- **Classification:** **Consensus-executed, script-enforced solution.**

## 13. Zcash: note value conservation via commitments

- **Original contribution:** Conservation of a *hidden* scalar. Value commitments of spends and outputs are combined homomorphically, and a **binding signature** under the resulting key proves that the net equals the public `valueBalance`.
- **Publication date:** Protocol spec version fetched: v2026.9.1-256-ga8afa3 [NU7], dated December 14, 2026. It covers Sapling, Orchard, and an "Ironwood pool" (NU6.3).
- **Authors:** Daira-Emma Hopwood, Sean Bowe, Taylor Hornby, Nathan Wilcox.
- **Technical mechanism:** §4.13 and §4.14 "Balance and Binding Signature (Sapling/Orchard)". Range constraints in the SNARK prevent overflow.
- **Security assumptions:** Consensus. Discrete log (binding). SNARK soundness.
- **Consensus requirements:** Native.
- **Computational complexity:** O(n) curve operations plus one signature verification.
- **Limitations:**
  - Single asset class (ZEC).
  - I found no "ZSA" / ZIP 226/227 text in the spec version fetched, so multi-asset shielded issuance is **not in consensus as of this spec** (ZSA status otherwise **Unverified**).
- **Relationship to Bitcoin Invariant:** A technique reference for confidential scalar conservation (shared with Confidential Assets).
- **Remaining research gap:** Not directly applicable (no issuance or attenuation of user rights).
- **Primary references:** https://zips.z.cash/protocol/protocol.pdf, accessed 2026-12-14 [hopwood2026zcashspec].
- **Classification:** Consensus, single-asset (technique only).

## 14. Move resources (Diem/Aptos) and Sui objects

- **Original contribution:** Resource types with linear-logic semantics: "a resource can never be copied or implicitly discarded, only moved between program storage locations", enforced statically by the type system. Capabilities are first-class values (e.g. `TreasuryCap<T>`).
- **Publication date:** Move paper dated 2019-06-18 (per URL path; the paper text itself is undated in the extract).
- **Authors:** Sam Blackshear, Evan Cheng, David L. Dill, Victor Gao, Ben Maurer, Todd Nowacki, Alistair Pott, Shaz Qadeer, Rain, Dario Russi, Stephane Sezer, Tim Zakian, Runtian Zhou.
- **Technical mechanism:**
  - Sui: every object has a 32-byte UID derived from the tx digest and a counter. Ownership is address-owned, shared, immutable, wrapped, or party.
  - `Coin<T>`: "You need the `TreasuryCap` object to mint new coins or to burn current ones". `TreasuryCap` tracks `total_supply`.
- **Security assumptions:** Bytecode verifier and type safety, plus consensus.
- **Consensus requirements:** A new chain and VM.
- **Computational complexity:** Static checking. No runtime aggregation needed, because linearity holds per value.
- **Limitations:** Not UTXO/Bitcoin. Relies on a rich VM. Conservation is a property of module code under the type system (modules can still mint if they hold the capability).
- **Relationship to Bitcoin Invariant:** The conceptual model of "rights as linear resources plus capabilities". Bitcoin Invariant can be seen as asking for linearity at the UTXO-ledger level instead of the type level.
- **Remaining research gap:** Carrying linearity guarantees to a script-poor UTXO chain.
- **Primary references:**
  - https://developers.diem.com/papers/diem-move-a-language-with-programmable-resources/2019-06-18.pdf [blackshear2019move]
  - https://docs.sui.io/concepts/object-model [suiobjects]
  - https://docs.sui.io/standards/coin [suicoin]
  - All accessed 2026-12-14.
- **Classification:** Type-system solution (non-UTXO).

---

## Cross-cutting answers

### Q1. Consensus-level per-class conservation in a UTXO model, and identity binding

| System | Rule | Identity binding |
|---|---|---|
| CashTokens | `Σout_c ≤ Σin_c` per category, or genesis ≤ 2^63-1 | txid of a spent outpoint with index 0 |
| Elements | homomorphic balance per asset tag + surjection proofs | `H(H(outpoint)‖H(contract))` |
| Cardano | `Σin + mint = Σout + fee` per (policy, name) | policy script hash (+ one-shot outpoint for uniqueness) |
| Ergo | `in ≥ out` per token ID, except new ID = first input's box ID | first input box ID |
| CKB (script) | sUDT `Σin ≥ Σout` unless owner mode | type script hash; Type ID = H(first input, index) |
| Chia (puzzle) | ring Σdelta = 0 unless TAIL-approved extra_delta | TAIL hash in the CAT layer; singleton = launcher ID |

On Bitcoin itself, all schemes (Colored Coins, OAP, Omni, Counterparty, RGB, Taproot Assets) are client-side or indexer-based.

### Q2. Capability attenuation

- **CashTokens** has the only *consensus-native* lattice found: `none ⊑ mutable ⊑ minting`.
  - minting → any multiset of {minting, mutable, none}.
  - mutable → ≤1 of {mutable, none}.
  - none → identity (or burn).
  - Genesis acts like minting.
- **Elements** has two levels (asset vs reissuance token). The paper mentions separate increase and decrease capabilities in the implementation.
- **Omni** has managed grant/revoke by the issuer (indexer).
- **Counterparty** locking is a one-way downgrade (indexer, details **Unverified**).
- **Cardano, CKB (xUDT extensions), Chia (TAIL), Sui (capability objects)** can program arbitrary attenuation, but none has a ledger-level attenuation relation.

### Q3. Transaction-wide invariants without double counting (critical)

There are four distinct techniques:

1. **Consensus aggregation** (CashTokens, Elements, Ergo, Cardano value preservation): the ledger itself sums per class over all inputs and outputs, so scripts never sum.
2. **Once-per-class script execution:**
   - CKB script groups: a type script runs once per group and sees all group inputs and outputs.
   - Cardano minting policies: run once per `CurrencySymbol`.
   - Cardano's withdraw-zero pattern: a spending check is forwarded to one withdrawal script.
3. **Ring of announcements** (Chia CAT2): each coin commits its delta and running subtotal to its neighbor, and the closed cycle forces Σdelta = 0. A reserved prefix (`0xcb`) and lineage proofs prevent forgery.
4. **Per-input scripts with output tagging** (Cardano double-satisfaction mitigation): each input claims outputs uniquely tagged with its outpoint.
   - BCH after 2026-05 can also loop over all inputs with introspection (`OP_BEGIN`/`OP_UNTIL` + `OP_UTXOTOKENAMOUNT`), so one designated input can compute the aggregate. To stop several inputs each "claiming" the aggregate, the designated input must be identified, e.g. by index or a token marker (pattern described generally, specific BCH contracts **Unverified**).

The known failure mode of naive per-input checks is *double satisfaction*, documented by Plutus and Aiken.

### Q4. Rate-limited / periodic budgets under splitting

I found no consensus primitive in any system. The standard technique is a **singleton or state-thread token** that serializes state, so the budget can't be multiplied by splitting:

- Chia singleton (odd-amount, single odd child, launcher ID).
- Cardano state thread token / one-shot NFT with a datum counter (Aiken patterns). CEMs in the EUTXO paper.
- CKB Type ID (≤1 input, ≤1 output per group).
- Ergo multi-stage contracts (tx trees).
- CashTokens: a minting or mutable NFT held by a covenant, with the counter in the ≤40-byte commitment. Exact deployed rate-limit contracts are **Unverified**.

Fungible balances split freely in every system. A budget is safe only if the *right to mint or spend per period* sits in a non-splittable singleton and the period is checked against locktime or sequence.

### Q5. Complexity and limits

- **CashTokens:** FT amount 1..2^63-1 per output and per genesis category (BigInt in 2025 did not change the token encoding). Commitment ≤ 40 bytes. One category and ≤1 NFT per output. No explicit per-tx category cap. Validation is linear with per-category maps.
- **BCH VM (2025):** op-cost 800 × (41 + unlocking length) per input. Stack elements ≤ 10,000 bytes. `nMaxNumSize` removed.
- **Omni:** 1..2^63-1.
- **CKB sUDT/xUDT:** u128.
- **Ergo:** ≤ 255 tokens/box (docs), 64-bit amounts (code), one new token ID per tx.
- **Chia:** O(n) announcements per CAT type.
- **Cardano:** policy once per policy ID; Plutus budgets **Unverified** values.
- **Elements:** O(n_in) surjection proof per output plus range proofs.
