# Expressibility, cycle 1 (analytical; full study is M5/M6)

Evidence label: **analytical argument from primary sources** (`research/prior-art/bitcoin-script.md`,
`covenants.md`). No construction was executed on regtest in cycle 1.

## What V2 / RB need from a spending script
For a script to enforce conservation of a resource carried by its own UTXO it must:
- **(N1) Read successor state** — inspect the outputs it creates (scripts/commitments and amounts).
- **(N2) Recurse** — force successors to carry the same rules (otherwise any child escapes).
- **(N3) Aggregate without double counting** — Lemma L1: an injective assignment with summation,
  or one transaction-wide check.
- **(N4) Arithmetic** — sums/comparisons of amounts up to the chosen bound (2^63−1 for parity with
  CashTokens/satoshi ranges).
- **(N5) No bypass path** — the Taproot key path must be unspendable (NUMS) or itself constrained,
  and every recovery leaf must preserve the invariant or be an accepted authority bypass.
- For RB additionally **(N6) time**: CLTV-proven lower bound on claimed epoch.

## Deployed Bitcoin (H1)

| Need | Deployed capability | Holds? |
|---|---|---|
| N1 | Signatures commit to outputs (sighash), but a signature *authorizes*, it does not *constrain* the signer | No, except `[SETUP]` (presigned / deleted keys) |
| N2 | None | No |
| N3 | Only the native BTC sum | No (for other resources) |
| N4 | `CScriptNum` arithmetic is 32-bit signed (4-byte operands) | Insufficient for 64-bit amounts |
| N5 | NUMS internal keys | Yes |
| N6 | CLTV/CSV | Yes (lower bounds only) |

**Verdict for H1: falsified (analytical)** for `[SCRIPT]`/`[CONS]` enforcement: without N1–N3 no
deployed construction can prevent a holder from creating outputs with more resource than it
received, except through `[SETUP]` trust (presigned trees with deleted keys, which fix the schedule
in advance) or `[OFFCHAIN]` client-side validation (RGB, Taproot Assets), where Bitcoin enforces only
single-use (I2). To be re-examined in M5 with explicit constructions.

## Proposed covenants (H2)

| Candidate | N1 | N2 | N3 | N4 | Notes |
|---|---|---|---|---|---|
| CTV / TEMPLATEHASH | equality only | via precomputed templates | no | no | fixed schedules; MCCV-style single-UTXO velocity limits |
| CCV (BIP 443) | yes (output script/data, BTC amount) | yes | **BTC only**, lower-bound default/deduct | no | closest; a non-BTC domain would need a designated aggregator input and in-script sums |
| CAT + CSFS (+ INTERNALKEY) | yes (via sighash reconstruction) | yes | in-script, quadratic if per input | 32-bit | known general covenant; costly |
| TXHASH | yes (field selection) | yes | equality on hashes | no | |
| GSR (BIPs 440/441) | — | — | — | yes (big numbers) | supplies N4; combined with CCV/CAT would close N1–N4 |

**Status of H2: Open.** Expected outcome (to be tested in M6): CCV + 64-bit (or bignum) arithmetic
suffices for one non-BTC domain if one input acts as aggregator per domain (N3 via "single check"),
with witness cost linear in inputs; RB likewise, subject to T6's per-claimed-epoch semantics.
Whether a dedicated per-domain deferred-sum primitive is *cheaper* (H3) is a cost question.
