# Guarantee categories and global assumptions

Every enforcement claim in this repository is tagged with exactly one category. They are not
interchangeable: a property that is "wallet-enforced" can be violated by any party running
different software, whereas a "consensus-enforced" property cannot be violated by any valid block.

| Tag | Category | Who enforces | Violated by |
|---|---|---|---|
| `[CONS]` | Consensus-enforced | Every fully validating node, for every transaction | Nobody (short of a consensus failure / >50% reorgs of history) |
| `[SCRIPT]` | Script-enforced | Spending conditions committed in the output being spent | Any spend path not covered by the script (e.g. Taproot key path) |
| `[WALLET]` | Wallet-enforced policy | Software of a cooperating party | Any party running different software |
| `[OFFCHAIN]` | Off-chain convention | Clients that agree to interpret data a certain way (e.g. client-side validation) | Data unavailability, client disagreement; Bitcoin itself does not care |
| `[COMMIT]` | Cryptographic commitment | Binding of a hash/commitment scheme | Hash collision / second-preimage (computational assumption) |
| `[ECON]` | Economic assumption | Rational incentives | Irrational or externally-motivated actors |
| `[SETUP]` | Trusted-setup assumption | Honest deletion / honest setup ceremony (e.g. deleted-key covenants, presigned trees) | A setup participant who kept a key |

## Global modelling assumptions (A-series)

- **A1 (UTXO single-spend).** Each outpoint is spent at most once in the active chain `[CONS]`.
- **A2 (Local validation).** A transaction is validated against the transaction itself, the
  outputs it spends, and permitted consensus context (height / median-time-past) only `[CONS]`.
- **A3 (No new global state).** The model may not introduce any shared mutable state beyond the
  UTXO set itself.
- **A4 (Integer arithmetic).** All amounts are non-negative integers bounded by an explicit
  `MAX_AMOUNT`; overflow is a validation failure, never wraparound.
- **A5 (Abstract authorization).** "Authorized" in the reference model means a predicate supplied
  by the spending condition evaluated true; no concrete signature scheme is modelled.
- **A6 (Hash idealization).** Tagged SHA-256 is treated as collision-resistant `[COMMIT]`.
