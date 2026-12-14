# ADR-0003 — Resource identity and provenance

- Status: Accepted (for cycle 1 model)
- Date: 2026-12-14

## Decision
`ResourceId = TaggedHash("BitcoinInvariant/domain", genesis_txid ‖ genesis_vout ‖ tag)` where
`(genesis_txid, genesis_vout)` is an outpoint **consumed** by the genesis transaction. Because an
outpoint can be spent only once (A1), at most one genesis exists per id (single-use-seal
argument). Further issuance requires a conserved `mint(d)` baton domain created at genesis.

A commitment to a resource amount is never treated as proof of legitimate issuance (charter
§10.2); provenance is established only by the genesis/baton rules.

## Prior art
This mirrors identity-from-consumed-outpoint designs in existing systems (e.g. category ids in
CashTokens, asset ids in Elements, single-use seals in RGB); see `research/prior-art/`.
