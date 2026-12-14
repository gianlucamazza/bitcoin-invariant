# Status

_Last updated: 2026-12-14 — end of research cycle 1 (milestones M0–M4 complete, M1 partial)._

## Headline
1. **The core thesis is not novel.** Per-class conservation of rights in a UTXO model with
   outpoint-bound identity, authorized issuance and downgrade-only capabilities is deployed at
   consensus level on Bitcoin Cash (CashTokens, 2023) and elsewhere (Elements, Cardano, Ergo, CKB,
   Chia). On Bitcoin, no deployed or proposed opcode conserves a non-BTC resource across a
   transaction; BIP 443 (CCV, Draft) aggregates satoshis only.
2. **Rate budgets ("0.1 BTC per period") cannot mean "per real period" on Bitcoin.** Under local
   validation a fragmentable budget needs its per-epoch authority partitioned as a conserved
   resource (T4, which is Bailis et al.'s I-confluence result transposed to UTXOs); the safe rule RB
   bounds withdrawals per *claimed* epoch (T5); and because Bitcoin proves time only as a lower
   bound, unused allowance always carries over and can be withdrawn in one block (T6). No opcode
   can fix T6 without an upper time bound, which Bitcoin deliberately lacks.
3. **No new consensus primitive is justified yet** (BIP-readiness criteria 1 and 3 unmet).

## Verified results
| Result | Label | Where |
|---|---|---|
| T1 local balance ⇒ global conservation | formal proof | `research/mathematical-model/scalar-model.md` |
| L1 double counting under per-input checks | formal proof | same |
| T2 attenuation ⇔ up-set conservation | formal proof (classical) + Z3 soundness on 2 posets | `capabilities.md`, `formal/z3` |
| T3 chains `O(k log k)`, general posets max-flow | analytical + EXP-010 (slopes 1.0 vs 2.6) | `capabilities.md` |
| T4 partition necessity | formal proof | `rate-limits.md` |
| T5 RB per-claimed-epoch bound | formal proof + Z3 step check (arities 1–4) | `rate-limits.md`, `formal/z3` |
| T6 / C6a carryover unavoidable; bound tight | formal proof + Z3 step check + EXP-005 | same |
| C6b token-bucket capacity does not bound bursts | proof sketch + EXP-005 v2 | same |

## Hypotheses
H1 falsified (analytical) · H2 open · H3 open · **H4 supported** · **H5 supported** (fungible) ·
**H6 (a) supported, (b) falsified for real-time windows** · **H7 supported** · H8–H10 open.
Registry: `research/hypotheses/registry.md`.

## Counterexamples
CE-1 naive renewal: 16 children → 1,600 per epoch against L = 100. CE-2 delayed claims under RB:
1,100 in one block after 10 idle epochs. CE-3 token bucket: bursts `B + r·Δ`.
(`research/counterexamples/rate-budgets.md`)

## Tests and experiments executed
- `make check`: ruff, mypy --strict, pytest — 64 tests (unit, hypothesis properties,
  exhaustive small-scope incl. > 10,000 fungible transactions and 3 posets, 40 differential
  histories).
- `make experiments`: EXP-001 (100,000 txs, 100,000 mutants, 0 disagreements), EXP-002, EXP-003,
  EXP-004, EXP-005 v2, EXP-007, EXP-010. `result.json` files are byte-identical on rerun.
- `make verify`: 66 Z3 checks, all as expected.

## Failed / corrected
EXP-005 v1 used a mis-specified check for C6b; kept in `research/negative-results/`, corrected in v2
with an erratum.

## Originality (see `research/prior-art/novelty-assessment.md`)
Established / rediscovered: C-1…C-4, C-7, C-8. Incremental: C-5, C-6. Potentially novel but
unverified: C-9 (T6 as a precise statement about Bitcoin's time model).

## Outstanding uncertainties
- Tang et al. (arXiv 2609.26305, OOPSLA 2026) not yet read in full — closest formal competitor.
- Deeper search needed for prior statements of T6 / escrowed allowances in Bitcoin covenants.
- H2/H3 depend on concrete CCV + arithmetic constructions (not yet built).
- No regtest work was done; nothing here has touched Bitcoin Core.

## Architectural decisions
ADR-0001, 0002, 0003, 0005, 0006, 0010 accepted. ADR-0004, 0007, 0008, 0009 pending.

## Reproduce
```sh
make setup && make check && make experiments && make verify
```

## Next highest-value experiment
**EXP-009 (covenant expressibility):** write the RB rule and one-domain V2 as CCV scripts with an
aggregator input, assuming BIP 440/441 arithmetic; measure witness bytes and opcode counts versus
a hypothetical per-domain deferred-sum primitive. This decides H2 and H3, the only remaining paths
to a consensus contribution. In parallel: read Tang et al. 2026 in full.
