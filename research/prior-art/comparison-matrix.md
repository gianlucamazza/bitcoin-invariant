# Comparison matrix

Status as of 2026-12-14. Category tags as in `docs/assumptions.md`. "—" means not provided.
Sources and per-row evidence: `covenants.md`, `bitcoin-script.md`, `asset-protocols.md`.

| System | Chain / status | Non-BTC fungible conservation | Identity bound to | Authorized issuance | Attenuation relation | Tx-wide aggregation mechanism | Fragmentation-safe rate limit | Enforcement category |
|---|---|---|---|---|---|---|---|---|
| Bitcoin base rules | Bitcoin, deployed | — (BTC only) | — | coinbase only | — | ledger sum (V1) | — | `[CONS]` |
| Presigned trees / deleted keys | Bitcoin, deployable | — | — | — | — | fixed by signatures | fixed schedules only | `[SETUP]` |
| BIP 119 CTV | Bitcoin, Draft | — | — | — | — | template equality | single-UTXO schedules | `[SCRIPT]` (if activated) |
| BIP 345 OP_VAULT | Bitcoin, **Closed** (→ 443) | — (BTC only) | — | — | — | deferred checks | per-UTXO only | — |
| BIP 443 CCV | Bitcoin, Draft; Inquisition PR open | — (BTC only, lower bound) | — | — | — | deferred default/deduct amount checks | no (needs arithmetic + state) | `[SCRIPT]` (if activated) |
| MCCV (CTV-only vault) | Bitcoin, proposal 2026 | — | — | — | — | precomputed graph | single UTXO only | `[SCRIPT]`+`[SETUP]` |
| RGB | Bitcoin, client-side | yes | single-use seals | contract schema | schema-defined | client validation | — | `[OFFCHAIN]`+`[COMMIT]` |
| Taproot Assets | Bitcoin, client-side | yes | genesis outpoint | asset group key | — | client validation (MS-SMT) | — | `[OFFCHAIN]`+`[COMMIT]` |
| Elements / Liquid | sidechain, deployed | yes (incl. confidential) | issuance outpoint entropy | reissuance token | 2 levels | ledger sum / homomorphic | — | `[CONS]` of federated chain |
| CashTokens | BCH, deployed 2023 | yes (≤ 2^63−1) | spent outpoint with index 0 | genesis / minting NFT | `none ⊑ mutable ⊑ minting` | ledger sum per category | — (singleton NFT pattern) | `[CONS]` |
| Cardano multi-asset | Cardano, deployed | yes | minting-policy hash | policy script | programmable | ledger sum; policy runs once | — (state-thread token) | `[CONS]` |
| Ergo | Ergo, deployed | yes | first input box id | genesis only | programmable | ledger rule in ≥ out | — | `[CONS]` |
| Nervos CKB (sUDT/xUDT) | CKB, deployed | yes (u128) | type script args | owner lock | programmable | type-script group runs once | — (Type ID singleton) | `[CONS]` executing script |
| Chia CAT2 | Chia, deployed | yes | TAIL hash | TAIL program | programmable | ring of announcements | — (singleton) | `[CONS]` executing puzzle |
| **This project (model)** | research model | yes | tagged hash of consumed outpoint | genesis / conserved baton | arbitrary poset (T2), chains linear | per-domain sum (single check) | per-claimed epoch via RB; real-time **impossible** (T6) | model; target layer open |
