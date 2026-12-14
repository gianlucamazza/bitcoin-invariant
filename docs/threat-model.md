# Threat model (initial)

## Assets
Resource balances per domain; capability levels; issuance authority; renewal authority of rate
budgets; Bitcoin value of carrier UTXOs.

## Adversaries
1. **Holder** of some resources trying to amplify them (inflate amounts, upgrade capabilities,
   duplicate renewal rights through splitting, double-count inputs).
2. **Third party** creating outputs that *look* like legitimate resources (forged provenance, I9).
3. **Untrusted agent** (e.g. an autonomous software agent) holding a delegated budget and acting
   arbitrarily within its interface (§8.3 of the charter). Treated as fully adversarial.
4. **Miner** reordering/censoring transactions (affects liveness, not conservation).
5. **Data withholder** (client-side validation settings): deletes history needed by future holders.

## Out of scope (this cycle)
Signature forgery, consensus failures, network-level attacks, side channels.

## Security goals
I1–I13 as defined in `research/mathematical-model/scalar-model.md`. Each goal is stated together
with the guarantee category under which it holds (see `docs/assumptions.md`).
