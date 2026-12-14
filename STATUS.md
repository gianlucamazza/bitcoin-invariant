# Status

_Last updated: 2026-12-15, end of research cycle 2 (temporal conservation and coordination-free
renewable rights). Cycle-1 status is in git history (`a86ac79`)._

## Headline
1. **Cycle 1's T6 was wrong as stated, and it has been corrected.** T6 holds only for schemes with
   absolute time conditions (T6a). Relative locks (BIP 68/112) defeat its one-block compression
   step. With a serialized budget lineage and `CSV D`, withdrawals stay `≤ B` in **every** window of
   `D` blocks, whatever the idle time (T8). The original text is kept, with a correction notice in
   `rate-limits.md` §6.
2. **The mechanism is folklore.** ZmnSCPxj (2021), Sanders (2023), Rubin (Sapio) and MCCV (2026)
   all use relative delays between withdrawals. Minimum spacing is a textbook network-calculus
   regulator. What is new here is narrow: a precise account of which closure properties Bitcoin's
   lock primitives impose on schedules (T6a/T6b, Corollary C-cal), and fragmentation-safe
   versions of the bounds (T7, T8′) with counterexamples for the unsafe variants.
3. **No new consensus primitive is justified.** The time side needs only CSV plus any recursive
   covenant. The binding gap is amount introspection with comparison. No numbered Bitcoin BIP
   provides it, BIP 443 CCV included.

## Final decision (cycle-2 charter §9)
1. **Is T6 correct as stated?** No. It is false for any scheme that uses relative locks `≥ 1` on a
   dependent chain. *Counterexample (formal)*: CE-4.
2. **Strongest defensible T6?**
   - T6a: absolute-only schemes are closed under compression into one block, so they reduce to
     cumulative vesting (C6a, and C6b for absolute timestamps).
   - T6b: every scheme is closed under uniform shift and subtree delay.
   - Corollary C-cal: calendar-aligned reset limits cannot be enforced; sliding-window limits can.
     *Formal proofs.*
3. **Can relative timelocks prevent accumulation?** Yes. For a serialized lineage, T8 gives
   `≤ B` per `D`-window. This is a formal proof, backed by EXP-015 and Z3 checks for chains of 2–6
   withdrawals. It needs a forced successor, i.e. a covenant or a presigned chain.
4. **Can renewable capacity be conserved through splits?** Yes, under four conditions: rate and
   capacity are partitioned; refill is measured by relative age; merged outputs reset their age;
   and refill is never rounded up.
   - The resulting bound is `den·W[x,y] ≤ C + r·(y−x)` (T7). The proof is on paper; the Z3 checks
     cover the step lemmas for arity ≤ 3 and the refill-growth bound. EXP-016 found 0 excess.
   - Rounding up (ceil) and inheriting the oldest age on merge both fail (CE-6, CE-7).
5. **Can unused capacity be shared without coordination?** No. P1 ∧ P2 ∧ P4 is impossible. Sharing
   needs either a shared outpoint (conflicting spends) or joint transactions (R2, R3).
6. **What is already established in distributed systems?**
   - Arrival curves, minimum spacing and token buckets (Le Boudec & Thiran).
   - Sporadic versus deferrable servers, and the 2× burst at fixed-window edges.
   - Escrow and I-confluence (O'Neil 1986; Bailis et al. 2014).
   - "Accuracy needs communication" for distributed rate limiters. This is only asserted
     (Raghavan et al. 2007), not proved as a theorem.
7. **Does Bitcoin add a new constraint?** No new logical constraint. Bitcoin-specific facts
   determine which closure class applies:
   - no upper bound on time;
   - relative locks are measured from a moving reference, the confirmation of the spent output;
   - the outpoint is the only shared state;
   - there are no read-only references.
8. **Are covenant proposals sufficient?**
   - For spacing, yes: CCV alone (or CTV for finite depth) plus CSV.
   - For amount caps or refill, no single Bitcoin BIP is enough. TXHASH supports only enumerated
     equality checks. CAT+CSFS sighash reconstruction is an unspecified technique. Elements
     introspection would be enough, but it is not Bitcoin.
9. **Is a new primitive justified?** No. No minimality or efficiency advantage over general amount
   introspection plus 64-bit arithmetic was shown.
10. **Strongest reproducible contribution?**
    - The corrected temporal semantics: closure classes, an executable schedule checker, and the
      taxonomy in `temporal-semantics.md` §4.
    - The fragmentation-safe bounds T7 and T8′, with machine-checked step lemmas and four minimal
      counterexamples (CE-4…CE-7).
    - The documented correction of cycle 1.
    - It is incremental work and a negative result for the opcode track. Novelty classification:
      `research/prior-art/novelty-assessment.md`.

## Verified results (cycle 2 additions; cycle 1 table unchanged except T6)
| Result | Label | Where |
|---|---|---|
| T6 (cycle 1) | **false as stated**; superseded by T6a/T6b | `rate-limits.md` §6, review |
| Lemma S1: subtree delay preserves admissibility | formal proof + Z3 for all DAGs ≤ 4 nodes + property test | `temporal-semantics.md` |
| T6a: absolute-only schemes compress into one block | formal proof | same |
| T6b / C-cal: shift closure; calendar reset unenforceable | formal proof | same |
| T8: serialized spacing gives `≤ B` per `D`-window | formal proof + Z3 (chains 2–6) + EXP-015 + Lean draft (unchecked) | same |
| T8′: escrowed spacing across splits/merges | formal proof + bounded exhaustive + property tests | same |
| T7: relative-age buckets satisfy the arrival curve | proof + Z3 step (arity ≤ 3×3) + growth lemma + EXP-016 | `renewal-capacity.md` |
| Floor rounding is safe; ceil and inherit-oldest are unsafe | Z3 (UNSAT/SAT) + EXP-016 witnesses | same |
| R1–R4 (coordination) | proofs as applications of Bailis/escrow + EXP-017 | `coordination-trilemma.md` |

## Hypotheses
H1 falsified · H2 **partially answered**: CCV suffices for spacing, not for amount caps · H3: no
primitive justified · H4, H5, H7 supported · H6 (a) supported, (b) narrowed (see registry
amendment) · **H11, H12, H13 supported** (pre-registered in `b44873f`) · H8–H10 open.

## Tests and experiments executed
- `make check`: ruff, mypy --strict, pytest, 77 tests. Cycle 2 added unit, property, bounded
  exhaustive (T8′ over all interleavings, ≤ 3 transactions) and linear-vs-oracle cross-checks.
- `make experiments`: cycle 1 plus EXP-015, EXP-016 and EXP-017; deterministic.
- `make verify`: cycle-1 Z3 checks plus the temporal family, all as expected.
- Lean 4: `formal/lean/Temporal.lean` is **not machine-checked**. No toolchain is installed, and
  installing one needs the owner's approval.

## Failed / corrected
- Cycle 1: EXP-005 v1, a mis-specified check (kept).
- Cycle 2: T6 and O-T6 are wrong. The originals are kept, the corrections are appended, and the
  CE-2 wording was narrowed.
- `linear-logic.md` §7.8 attributes a static L/n baseline to the DRL paper. The cycle-2 reader
  did not find it in the sections read (noted in `distributed-rate-limiting.md`; not yet edited).

## Outstanding uncertainties
- The search for an explicit earlier "non-accumulation" theorem covered bitcoin-dev, Delving and
  Optech, not Stack Exchange or the academic databases.
- Time-based (MTP) relative locks: not formalized.
- The CAT+CSFS amount-introspection route was neither built nor measured.
- Byte sizes in `ccv-comparison.md` are hand estimates.
- No regtest work has been done.

## Reproduce
```sh
make setup && make check && make experiments && make verify
```

## Next highest-value step
Build one concrete script for property S+A+V (target B, presigned, deployable today) and one for
target D (CAT+CSFS sighash introspection plus CCV), then measure both on an isolated regtest. Only
the second can settle H2 for amount caps. Before any external claim, extend the prior-art search
for non-accumulation and escrowed allowances (Stack Exchange, academic databases).
