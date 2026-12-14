# Related work (synthesis for the paper)

**Conservation of non-native assets in UTXO ledgers.** Consensus-level, per-class conservation with
outpoint-derived identity is deployed in Elements/Liquid (issued and confidential assets),
Bitcoin Cash (CashTokens, 2023), Cardano (multi-asset EUTXO with minting policies; formalized as
UTXO_ma), Ergo, and — via scripts executed by consensus — Nervos CKB and Chia. CashTokens is the
closest to this project: a Bitcoin-derived ledger with fungible amounts bounded by 2^63−1, a category
id taken from a consumed outpoint, and a downgrade-only capability chain for NFTs. On Bitcoin, RGB
and Taproot Assets provide conservation by client-side validation: Bitcoin enforces only the
single-use of the anchoring outputs.

**Covenants on Bitcoin.** No covenant opcode is deployed on mainnet. BIP 443 (CCV, Draft) introduces
deferred, transaction-wide checks for *satoshi* amounts: inputs may add their value to an output's
minimum (default mode, several inputs may target one output) or deduct an output's exact amount
(deduct mode, at most once and never mixed with default), explicitly to prevent duplicate counting.
BIP 345 (OP_VAULT) introduced deferred checks first and is now Closed in favour of 443. CTV, TXHASH,
TEMPLATEHASH and sighash commitments support equality, not summation. Amount arithmetic beyond
32-bit script numbers is the subject of the "Great Script Restoration" proposals (BIPs 440/441).

**Double counting.** The failure of naive per-input checks is known under several names: Cardano's
"double satisfaction", the reason for CCV's deduct/default exclusivity, and — at the level of
Bitcoin's own monetary rule — CVE-2018-17144 (a skipped duplicate-input check enabling inflation).
Chia avoids it with a ring of coin announcements; CKB and Cardano run class-wide scripts once.

**Capabilities and attenuation.** Object-capability systems, macaroons, SPKI, UCAN and Biscuit
attenuate by intersecting caveats, a monotone operation checkable locally; their tokens are
copyable bearer credentials, so aggregate limits always rely on state held elsewhere. Move's
resources supply linearity (no copy, no implicit drop) at the language level. Our up-set
characterization of attenuation (T2) is a direct application of the Gale/Hall supply–demand
theorem.

**Coordination-free invariants.** Bailis et al. (PVLDB 8(3), 2014) prove that coordination-free
execution preserves an invariant iff transactions are I-confluent, and show that a lower-bound
threshold under decrements is not (Claim 13). Escrow (O'Neil 1986), demarcation (Barbará and
Garcia-Molina) and bounded counters (Balegas et al. 2015) restore safety by partitioning the slack.
Input-disjoint Bitcoin transactions commute and are validated locally, so the UTXO set behaves as a
coordination-free system whose unit of coordination is the outpoint; our T4/T5 are this theory
transposed to UTXOs. Bitcoin vault work reaches the same practical conclusion: MCCV consolidates
funds into a single UTXO, and Optech notes that its rate limiting "is not fully possible in
multi-UTXO vaults".

**Time.** Bitcoin proves time only as a lower bound (CLTV/CSV); Nakamoto rejected
`OP_BLOCKNUMBER` because transactions must remain includable after a reorg. This is the root of our
T6: carryover of unused allowance cannot be prevented by script.

**Formal UTXO reasoning.** Atzei et al. (FC 2018) formalize Bitcoin transactions; the EUTXO and
UTXO_ma papers formalize Cardano's ledger; Simplicity has Coq semantics. Tang et al. (arXiv
2609.26305, OOPSLA 2026) give a deduction system for per-transaction recursive invariants over
staged UTXO workflows — the nearest formal competitor, not yet read in full.
