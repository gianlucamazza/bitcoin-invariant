# Terminology

- **Resource / right.** A quantity or capability carried by a UTXO in addition to its BTC value.
- **Domain (resource class).** A namespace of interchangeable resource units; units of different
  domains never combine (invariant I8).
- **Resource identity / ResourceId.** The identifier of a domain, derived from the outpoint consumed
  by its genesis transaction plus a domain tag (ADR-0003).
- **Resource vector.** A finitely supported map `Domain → ℕ` held by one UTXO; the free commutative
  monoid `ℕ^(D)` with pointwise order.
- **Capability.** A non-fungible right whose level belongs to a partially ordered set; *attenuation*
  moves a capability down the order.
- **Conservation (per transaction).** `R_out + R_burned = R_in + R_issued` per domain, with
  `R_issued` non-zero only when authorized.
- **Fragmentation.** Splitting one UTXO into several independently spendable UTXOs.
- **Rate budget.** A right to spend at most `L` units per period; distinct from a *stock* budget.
- **Singleton / state thread.** A UTXO lineage of which at most one live member exists at any time,
  used to serialize shared state.
- **Oracle (testing).** An independent, deliberately naive re-implementation used for differential
  testing. Not a blockchain oracle.
