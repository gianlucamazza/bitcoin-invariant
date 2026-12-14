# Fundamental operations (charter §6.2)

Notation from `scalar-model.md` (fungible), `capabilities.md` (graded) and `rate-limits.md`
(rate budgets). "Local" means validity depends only on the transaction, its spent outputs and the
claimed time (I5). Complexity is per transaction with `n = |I| + |O|`, support size `s`.

| Op | Pre / authorization | Transition & conservation | Data needed | Cost | Local? |
|---|---|---|---|---|---|
| **Issue** | genesis outpoint spent (one-shot) or `mint(d)` baton held (V3) | `G_d > 0`; totals rise by exactly `G` | genesis outpoint / baton input | `O(n·s)` | Yes |
| **Transfer** | `S` of each input accepts | `ΣR(O) = ΣR(I)` | spent outputs | `O(n·s log n)` | Yes |
| **Split** | as Transfer, 1 input | `Σ_j R(o_j) = R(i)` (C1) | — | same | Yes |
| **Merge** | as Transfer, `k` inputs | sum equality; graded: output qualifier `⊑` meet (T2) | — | same; graded `O(k^3)` worst | Yes |
| **Delegate** | holder authorizes | Split whose outputs carry new `S` (delegate's key) and qualifiers `⊑` parent | qualifier poset | T3 | Yes |
| **Attenuate** | holder authorizes | downward flow exists (T2) | qualifier poset | chains `O(k log k)` | Yes |
| **Consume** | holder authorizes; consumption predicate | units leave circulation *for a purpose* (`B_d > 0`), purpose recorded in tx | — | `O(n·s)` | Yes |
| **Burn** | holder authorizes | `B_d > 0`; totals fall by `B` | — | `O(n·s)` | Yes |
| **Renew** (stock) | issuance authority | = Issue | baton | `O(n·s)` | Yes |
| **Renew** (rate, RB) | claimed epoch `E > e` | lazy refresh `ρ := A`; `A` conserved (T5) | claimed time `t` (CLTV-proven lower bound) | `O(n)` | Yes, **but** only per *claimed* epoch (T6) |
| **Revoke** | principal acts **without** holder | impossible as a standalone principal action: the principal cannot spend an outpoint it does not control (I5) | — | — | **No** — needs a principal key path in every descendant `[SCRIPT]`, or expiry |
| **Recover** | recovery key / timeout path | arbitrary re-issuance of the holder's units to a new `S`; conservation unchanged | recovery path in `S` | `O(n·s)` | Yes; but every recovery path is also an *authority bypass* that must itself be constrained (charter §10.5) |

## Failure conditions (all explicit errors in the reference model)
Missing input, duplicate input, money imbalance, resource imbalance per domain, unauthorized
issuance, amount overflow / bound violation, attenuation violation (no downward flow),
non-monotone epoch, rate allowance or remaining overdraw.

## Operations that require additional state or coordination
1. **Revoke** — not local. Either every descendant script embeds the revoker's key (making the
   principal a co-owner, `[SCRIPT]`), or rights expire (time-bounded, `[CONS]` lower bounds only).
2. **Real-time windowed renewal** — not enforceable (T6); only cumulative schedules are.
3. **Global caps across independent lineages** (e.g. "all operators together ≤ L/epoch") — require
   that the cap is partitioned among lineages (T4) or a singleton.
4. **Unlimited issuance with a supply cap** — requires the baton to carry the remaining cap as a
   conserved quantity; otherwise a baton holder can issue without bound per transaction.
