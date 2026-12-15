# Adversarial review: cycle-3 expressibility v2 (commit 20c804a)

Reviewer: independent agent. Scope: the revisions in `20c804a`, which claim to fix
`expressibility-review.md`. Nothing was rerun at full scale. Evidence is either a reading of
files at `HEAD` or small scripts run locally (see "Commands"). No repository file other than this
one was modified.

Evidence labels follow AGENTS.md: *formal proof*, *proof sketch*, *bounded verification*,
*empirical observation*, *conjecture*.

## Summary

| # | Item | Severity | Label of the reviewer's evidence |
|---|---|---|---|
| F1 | L6 / matrix: "CCV realizes `conserve` exactly with one leaf `CCV[default(o₀, SELF)]`" is false | **major** | counterexample (executed) |
| F2 | L5 heading still claims "not exactly — formal proof", but the body withdraws this to conjecture C-L5 | **major** (label integrity) | reading |
| F3 | Capability matrix §2 labels cells **C** that rest only on finite-model programs EXP-025 shows are unsafe or not exact (INTRO64 attenuation; CCV / CCV+TXHASH "C exact") | **major** | empirical (EXP-025 result.json) |
| F4 | Primary semantics uses instance semantics for non-recursive policies even when the program accepts SELF outputs. This breaks the stated rule in `formal-model.md` §2.3. The resulting validation failures go unreported | minor | empirical (EXP-021 result.json) |
| F5 | The EXP-025 `_cause` classifier cannot output UNEXPLAINED except through an engine bug, and it records only the first matching cause | minor | proof sketch + code reading |
| F6 | L5 liveness: the no-withdrawal leaf is written without `auth(hot)`, and so is the B = 0 remark in L4 | minor | counterexample (executed) |
| F7 | The L4 case analysis is incomplete as written, but the conclusion holds | minor (presentation) | proof sketch + bounded verification |
| F8 | The CCV vocabulary is a strict subset of BIP 443 leaf shapes, so "complete decision procedure" means complete for that vocabulary | minor | code reading |
| F9 | INTRO64 `outflow ≤ a` is a single atom that sums over *all* SELF outputs. That is not argued from any script. STATUS "64-bit comparison (exact)" depends on it | minor | reading |
| F10 | The CEGIS comment says "this bound is never hit". The argument for that is wrong, but no result is affected | minor | code reading + EXP-023 |
| OK1 | L1 revised safe+live condition | ok | proof check |
| OK2 | L4 conclusion with `1 ≤ B < in` | ok | proof sketch (reviewer) + bounded verification |
| OK3 | L5 safety for every amount, including extra inputs, 3 outputs and two covenant inputs | ok | proof sketch + bounded verification |
| OK4 | TXHASH can select the current input's prevout value | ok (serialization still Unverified) | spec extract citation |
| OK5 | The capability-matrix §1 table, the † list and EXP-025 counts match the result.json files | ok | executed comparison |
| OK6 | minimal-primitives.md table matches EXP-022 `primary` | ok | executed comparison |
| OK7 | The ccv_eval amount logic matches the BIP 443 pseudocode for one input | ok | code reading |
| OK8 | The † caption program (CCV+TXHASH `spend_limit` safe+live) is as described | ok | recomputed |

---

## F1 (major): the L6 "conserve exactly with one leaf" claim is false

Claim: `separation-results.md:164`: "**CCV realizes something CTV cannot:** `conserve`,
exactly. One leaf `CCV[default(o₀, SELF)]` does it for every amount". The same claim appears in
- summary table row `E0 ⊊ E4 | L1 + conserve exact in CCV` (`:172`);
- `capability-matrix.md:110` ("the single CCV atom `default(o₀, SELF)` for `conserve`" listed
  as a *general* construction);
- the CCV row of the matrix, "Value conservation: **C** exact" (`capability-matrix.md:73`).

The `conserve` policy (`policies.py`) is `self_amt ≥ in_amt`, with SELF outputs in *any* state.
The single leaf checks one output index and one state, so it misses policy contexts. Executed
with the repository's own `ccv_eval` and `catalog(in_amt=3)['conserve']`:

```
(Out(3,'SELF',1),)                     conserve: True  leaf default(o0,SELF/0): False
(Out(1,'SELF',0), Out(2,'SELF',0))     conserve: True  leaf default(o0,SELF/0): False
(Out(0,'ANY'), Out(3,'SELF',0))        conserve: True  leaf default(o0,SELF/0): False
```

EXP-021 agrees. The `E4 +CCV | conserve | exact` cell has **8 leaves** (result.json, uniform
cells), not one. EXP-025 reports that this 8-leaf program *misses* 298 sampled policy contexts
once the universe has 3 outputs, state 2, or amount 5.

What survives:
- The single leaf is **safe** for every amount. That is a formal proof: default mode forces
  `amt₀ ≥ in` on a SELF output.
- With the honest witness it is **safe+live**, so CCV realizes `conserve` safe+live in general.
- CTV cannot do that (L3, sketch). So the incomparability "CCV ⊄ CTV" survives if it is restated
  for safe+live.

What does not survive:
- "Exact" over unbounded output counts and state sets. Each leaf checks a fixed set of output
  indices. A general exact realization by a finite leaf set is at best open, for CCV just as
  for CCV+TXHASH.
- The "C exact" cells for CCV mean "exact in the ≤2-output, 2-state finite model" only.

**Fix.** Restate L6 (`:164`) and summary row `:172` as safe+live. Move the CCV "C exact" cells
to "C safe+live; exact only in the finite model". Remove "for `conserve`" from the list of
general exact constructions in `capability-matrix.md:110`, or say "safe+live".

## F2 (major, label integrity): the L5 heading contradicts its body

`separation-results.md:128` reads: "## L5 — CCV + TXHASH realizes the cap safe+live (uniformly)
but **not exactly — formal proof**".
- The body (`:144–157`) says exactness is "open (conjecture)" and states conjecture C-L5.
- AGENTS.md rule 3 requires every result to carry its correct label.
- The heading should read, for example: "… safe+live for every amount — formal proof (relative
  to the modelled semantics); exactness open (conjecture C-L5)".

STATUS.md states this correctly ("Exact realization … is open (conjecture C-L5)"), so only the
heading is wrong.

## F3 (major): "C" cells backed only by finite-model programs that EXP-025 shows unsafe or inexact

The legend (`capability-matrix.md` §Reading guide) defines **C** as "a program was found and
re-checked, or a construction is proved". "Re-checked" means re-checked *in the synthesis
universe*. §3 of the same file says: "Finite-model constructions are bounded evidence … Only the
paper constructions are general: L5, the single INTRO64 atom `outflow ≤ B`, the single CCV atom
`default(o₀, SELF)`".

Several §2 cells still read **C** with no paper construction behind them.

- **INTRO64, "State machine / attenuation" = C** (`capability-matrix.md:82`, evidence "EXP-021").
  - EXP-025: `E5 +INTRO64 | attenuate` is **unsafe** in both modes: 84 sampled unsafe
    acceptances each (amount 5, a third output, state 2).
  - The same holds for CAT+CSFS `attenuate` (row "A").
  - The reviewer believes a general safe+live construction exists (*proof sketch*, not in the
    repo): one leaf per pair of states, `in_data = d ∧ out[0] = SELF/d′ (d′ ≤ d) ∧
    amt[0] ≥ in ∧ …`.
  - The repository does not contain that construction. The cell needs a † or a proof.
- **CCV, "Value conservation" and "State machine / attenuation" = C exact** (`:73`).
  - Exact programs are not *unsafe* in EXP-025, but they *miss* policy contexts outside the
    universe: `conserve` 298, `attenuate` 192, `state_step` 8.
  - So "exact" is a finite-model property only (see F1).
  - `E4 +CCV | state_step | safe_live`, and the same cell in CCV+CTV and CCV+TXHASH, is
    **unsafe** (32 each). The cell is saved only because the exact program happens to be safe.
- **CCV + TXHASH, the vault / conservation / state machine / tx-wide cells = C**.
  - The `sweep_cold`/`vault` programs in that row accept SELF outputs and are unsafe at other
    amounts (see F4).
  - The `state_step` safe_live program is unsafe (EXP-025).

The † marks in §1 cover only the 7 programs listed in EXP-021
`primary_recursive_programs_unsafe_at_amounts_1_6`. They do not cover the 7 further unsafe
programs that EXP-025 found:
- `state_step` safe_live ×3;
- INTRO64 / CAT+CSFS `attenuate` ×4.

§3 lists these in prose, but the §1 table and the §2 labels do not reflect them.

## F4 (minor): primary semantics contradicts the stated rule; validation failures unreported

`formal-model.md:65–67` says: "Uniform semantics is **required** for any program that can
recreate itself through a SELF output". `model.py:5–7` says the same.

`_primary` (`campaign3.py`) nevertheless uses *instance* semantics for every non-recursive
policy, whatever the program does. EXP-021 `programs_accepting_self_and_unsafe_at_amounts_1_6`
(instance list) shows primary programs that accept SELF outputs and are unsafe at amounts 1..6.
Sampled unsafe acceptances out of 20,000:

| Program (instance semantics) | Unsafe acceptances |
|---|---|
| `E3 +TXHASH \| sweep_cold \| exact` | 615 |
| `E3 +TXHASH \| vault \| exact` | 1278 |
| `E4 +CCV+CTV \| sweep_cold \| exact` | 93 |
| `E4 +CCV+TXHASH \| vault \| exact` | 1278 |
| INTRO64 / CAT+CSFS `sweep_cold` / `vault` | 496–1460 |

- `exp021` computes `primary_unsound` only over `RECURSIVE`, so these never reach the verdict,
  the matrix or STATUS.
- EXP-025 cannot see them, because it samples instance policies only at `in = 3` (`BIG_I`).

Mitigation (*proof sketch*):
- For `sweep_cold` and `vault`, all covenant value must go to COLD/NEXT. Any SELF output is
  therefore funded by the extra input.
- So the mis-compiled successor holds only the spender's own value. The Y/n verdicts are
  probably unaffected.
- Still, the documented rule is violated silently.

Either restrict instance semantics to programs that accept no SELF output, or document the
exception and report these counts.

## F5 (minor): `_cause` makes H21 close to unfalsifiable

`_cause` (`campaign3.py`) returns the *first* field that lies outside the synthesis config;
otherwise it returns "UNEXPLAINED".

- *Proof sketch:* a BIG context whose every field is inside the synthesis sets is a member of
  the synthesis universe. Same programs, same signer sets, out amounts ≤ `amt + extra`, output
  count ≤ `max_outs`.
- `recheck` already proves the program has no unsafe acceptance there, and no missed target in
  exact mode.
- Hence UNEXPLAINED can occur only through:
  - (a) an engine/recheck bug, or
  - (b) `p.pred` and `oracle_policy` disagreeing *inside* the synthesis universe. EXP-019
    excludes this for the uniform universe.
- Any genuine generalization failure is always labelled with a universe parameter, by
  construction.
- The per-cause counts are first-match attributions, not root causes. For example, a context
  with `in = 5` *and* 3 outputs is counted under "amount".
- "Every disagreement is explained" (`capability-matrix.md` §3) is true, but it is close to
  tautological. It should be described as a consistency check of the engine, not as evidence
  about generalization.
- No misclassification that hides an in-universe failure was found.

## F6 (minor): missing `auth(hot)` in two constructions

- L5 liveness (`separation-results.md:140`) names "the no-withdrawal leaf
  `CCV[default(o₀, SELF)]`". `spend_limit` requires `hot ∈ signers`. Executed: the unsigned
  context `in=3, outs=[SELF:3]` is outside `spend_limit` but is accepted by that leaf.
- The L4 correction (`:92–93`) says "the leaf `default(o₀, SELF)` alone realizes the policy"
  for B = 0. This has the same omission, and the cell is only safe+live (not exact, see F1).
- Both should read `auth(hot) ∧ CCV[default(o₀, SELF)]`. The substance of the correction (L4 is
  false at B = 0) is right.

## F7 (minor, presentation): the L4 case analysis is incomplete as written, but the conclusion holds

The step-5 bullet list in `separation-results.md:110–121` has three gaps:
- It does not treat checks that run after the residual reaches 0.
- It does not treat repeated checks on the same output.
- The catch-all "deduct only, or ignore-mode checks: amounts are bounded above by `in` only" is
  not an argument.

A complete argument (*proof sketch* by the reviewer, relative to the BIP 443 pseudocode in
`spec-extracts.md` §1.6, one covenant input). Let `h = [SELF:in−B, X:B]` and
`d = [SELF:0, X:in]`, with the same scripts, so every key/state/input-mode check agrees.

1. The first amount-mode check at `h` cannot be a default:
   - `default(0)` needs `in − B ≥ in`;
   - `default(1)` needs `B ≥ in`.
2. So the first amount-mode check is a deduct:
   - `deduct(0)` gives residuals `B` at `h` and `in` at `d`;
   - `deduct(1)` gives residuals `in − B` at `h` and `0` at `d`.
3. The only legal second check on the other output drives both residuals to 0 with both
   accepting:
   - after `deduct(0)`: `deduct(1)` or `default(1)`;
   - after `deduct(1)`: `deduct(0)` or `default(0)`.
4. After that:
   - A further deduct needs an output amount `≤ 0`. Both `h` amounts are ≥ 1, because
     `1 ≤ B < in`. So it fails at `h`.
   - A further default adds 0 to an already-met minimum, so it holds at `d`.
   - Checks on index ≥ 2 fail at `h`.
   - Mode −1, mode 1 and undefined (OP_SUCCESS) modes behave identically at `h` and `d`.

**Bounded verification** (reviewer's own reimplementation, independent of `primitives.py`):
- Setup: one covenant input, `in = 2..6`, `1 ≤ B < in`.
- Up to 3 checks over indices {0,1,2}, keys {*, SELF, X, Y} and modes {−1,0,1,2,3}.
- Up to 5 checks over a reduced set: indices {0,1,2}, keys {*, SELF}, modes {0,1,2}.
- Result: 1,154,835 (sequence, in, B) combinations accepted at `h`; **0** not accepted at `d`.

## F8 (minor): the CCV vocabulary is narrower than BIP 443

`_ccv_atoms` (`primitives.py`) generates the following:
- all single checks;
- these ordered pairs on *distinct* outputs: deduct→default, ignore→default, ignore→ignore.

It does not generate:
- default→anything, deduct→deduct, deduct→ignore;
- repeated outputs, ≥ 3 checks;
- `CHECK_INPUT` on other inputs.

Effects:
- **Positive cells:** unaffected.
- **Negative CCV cells:** each still has a paper argument, so no listed "I" depends on the
  narrowing:
  - `spend_limit`, `rate_limit` (L4);
  - `single_input` (L1-style);
  - `expiry` (L2).
- **Wording:** "complete finite-model decision procedure" (STATUS.md:16, R1) should say
  "complete for the modelled vocabulary". `formal-model.md` §3 does document "≤ 2 checks".
- **L6 wording:** "CCV atoms are invariant under adding an extra input" is literally false for
  `CHECK_INPUT` (mode −1) on index 1. The conclusion still holds, because such a check fails on
  the honest single-input `h`.

## F9 (minor): the INTRO64 `outflow ≤ a` atom

`primitives.py` models `INTRO64.outflow<=a` as one atom over `in − Σ SELF outputs`. That needs
to:
- identify *every* SELF output, in any state;
- sum over an unbounded output count.

`formal-model.md:113` justifies it only as "Elements-style introspection plus 64-bit
arithmetic". Elements scripts inspect fixed indices, and no loop construction is given.

Consequences:
- STATUS.md:34, "64-bit amount comparison (exact)", and separation-results "Parametric
  argument: `outflow ≤ B` is a single E5 atom" inherit this unverified assumption.
- It should be marked as a modelling assumption, as TXHASHX and CATCSFS already are.

## F10 (minor): the CEGIS bound comment

`realize.py` `cegis`: "every iteration adds a distinct example: this bound is never hit".
- After a new negative, deleted leaves are re-added as positives that are *not* new. So the
  stated reason is wrong.
- The real bound is larger.
- No effect: EXP-023 has outcomes only in {realized, none_in_model}, max 5552 iterations, below
  `2·O·M + 1`, and 0 disagreements.

---

## OK1: L1 revised safe+live condition is correct

- If the program is live, it accepts the honest `h`.
- Every E0 atom reads only (signers, height, age).
- So it accepts any `c′` agreeing with `h` on those fields. If some such `c′ ∉ P`, the program
  is unsafe.
- The `sig(cold)` counterexample to v1 is right.
- The claim that the condition holds for all seven listed covenant policies checks out against
  `policies.py`. Every honest witness is hot-signed (`_h` default `signers=HOT`), and replacing
  the outputs by `ANY` violates each policy. For `state_step`, the replacement keeps
  `in_data = 0`.

Status: valid *formal proof* relative to the stated semantics.

## OK2: L4 with `1 ≤ B < in`

The conclusion is correct. See F7 for the complete case analysis and the bounded check. The
cross-input aggregation of BIP 443 is not needed: the adversary's `d` uses one covenant input.

## OK3: L5 safety for every amount

- **Proof.** Accepted ⇒ `amt₁ = B ≤ in`, residual `in − B`, `amt₀ ≥ in − B` with `o₀` SELF ⇒
  `self_amt ≥ in − B` ⇒ `outflow ≤ B`. No constant depends on `in`. Correct (*formal proof*
  relative to the semantics, single covenant input).
- **Bounded verification (single input).** Reviewer's BIP 443 reimplementation: `in = 0..8`,
  extra input 0..3, `B = 0..4`, 2–3 outputs over {SELF, X}, all amount splits. **0** unsafe
  acceptances.
- **Two covenant inputs.** Not covered by the paper proof.
  - Check: two same-program inputs (amounts 1..5), each using either the withdrawal leaf or
    `default(o₀, SELF)`, 3 outputs.
  - **0** cases where total outflow exceeds `B ×` (number of withdrawal leaves).
  - Reason: a second deduct on `o₁` is rejected by BIP 443 ("multiple times with the deduct
    logic").
  - This supports the "every amount" claim beyond the one-input model. It is *bounded
    verification*, not a proof.

## OK4: TXHASH selects the current input's prevout value

This is supported by repository extracts:
- `research/expressibility/spec-extracts.md:234` ("5: prevout values (`TXFS_INPUTS_PREV_VALUES`)");
- `:237` ("In/output selection: all, current, leading …, or up to 32 individually selected");
- `:238` ("Yes, a selector can pick input and output amounts");
- also `research/prior-art/covenants.md:273`.

Caveat, already recorded at `spec-extracts.md:245`: the per-field serialization is
**Unverified**. Comparing the hash with a creation-time constant needs a serialization that is
deterministic given (selector, value). That is plausible but **Unverified**. If the hash also
commits to the current input *index*, the constant depends on the input's position.

L5 itself uses only `amt[1] = B`, an individually selected output value (`TXFS_OUTPUTS_VALUES`,
`:235`). It does not need input values.

## OK5: the matrix agrees with result.json

- The §1 table in `capability-matrix.md` was compared cell by cell with EXP-021
  `primary_table_exact_safe_live`. No mismatch (daggers stripped).
- "7 such programs" = `primary_recursive_programs_unsafe_at_amounts_1_6` (7).
- EXP-025: 147 validated, 38 with failures, 14 unsafe. The listed 14 match `programs_unsafe`.
- H17 counts 47/48 and 45/48 match the verdict string.

## OK6: minimal-primitives.md agrees with EXP-022

Every row equals EXP-022 `primary` (`H18 instance: supported; uniform: supported; primary:
supported`). Footnote †, attaching C-L5 to the exact CCV+TXHASH sets, is honest.

## OK7: ccv_eval matches the BIP 443 pseudocode for one input

Default and deduct match `spec-extracts.md:106–122`:
- the deduct-after-default ban;
- the double-deduct ban;
- residual reset to 0 after default;
- a repeated default adds 0.

Mode 1 ignores amounts. Not modelled: mode −1 and OP_SUCCESS modes (harmless, see F8).

## OK8: the † caption program

Recomputed (`Space(CFG_U, vocabulary(SIG, CLTV, CSV, CCV, TXHASH))`; atom order is preserved
by restriction). `E4 +CCV+TXHASH | spend_limit | safe_live` gives:

```
[TXHASH.in_value=1, sig(hot)], [ccv[o0:SELF/0/m0], sig(hot)],
[TXHASH.amt[0]=1, TXHASH.in_value=2, ccv[o0:SELF/0/m1], sig(hot)],
[TXHASH.amt[0]=2, TXHASH.in_value=3, ccv[o0:SELF/0/m1], sig(hot)],
[TXHASH.amt[0]=3, ccv[o0:SELF/0/m1], sig(hot)]          recheck {unsafe: 0, missed: 0}
```

- The last leaf has no `in_value` guard. That is exactly the artefact the caption describes.
- The program is *not* the L5 construction, as the matrix states.

## STATUS.md cycle-3 section

Mostly calibrated:
- labels for L3, L6, C-L5;
- 14/147 unsafe;
- H22 falsified;
- unverified assumptions listed.

Overclaims:
- **Item 3 / L6** inherits F1 ("incomparable" holds for safe+live; the exact `conserve` witness
  is wrong).
- **Item 2:** "complete finite-model decision procedure" needs "for the modelled vocabulary"
  (F8).
- **Item 5:** "64-bit amount comparison (exact)" rests on the unverified `outflow` atom (F9).
- **Item 5:** the minimal set is `{SIG, CSV, CCV, TXHASH}`; SIG is omitted (trivial).

## Commands (reproducible)

- Scripts:
  - `scratchpad/l4l5.py`: independent BIP 443 reimplementation; L4/L5 bounded checks.
  - `scratchpad/l6.py`: F1 and F6 counterexamples, using the repo's `ccv_eval` and `catalog`.
  - `scratchpad/cell.py`: recomputes the OK8 cell.
  - They ran with `python3` and `uv run --python 3.11 python`.
  - The scratchpad is outside the repository and is not committed.
- Result inspection: `research/results/EXP-021/result.json`, `EXP-022/result.json`,
  `EXP-023/result.json`, `EXP-025/result.json`, read with small `json` one-liners.
