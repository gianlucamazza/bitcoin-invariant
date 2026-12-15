# Negative result: H24 T8-schema part falsified (EXP-028 v1)

**Prediction (pre-registered in `79f4916`).** Programs found for Window(2,1) with
{CSV, CCV, TXHASH} or {CSV, INTRO64}, once greedily minimized in the sentinel model
(H = 12, k = 6), satisfy the T8 schema: every withdrawing leaf has a proved per-spend outflow bound
≤ B and requires `older(d)` with d ≥ D.

**Observed.** Both minimized programs are bounded-safe (checker, independent oracle and Z3 agree)
but **not** T8-shaped. The INTRO64 program:

    {INTRO64.out[0]=SELF/same ∧ INTRO64.amt[0]≥2}
    {older(2) ∧ INTRO64.outflow≤1}
    {older(2) ∧ INTRO64.amt[1]≤1 ∧ INTRO64.amt[1]≥in}

The first leaf has no `older` and allows an immediate withdrawal of 1 from the initial 3 units. It is
safe only because the initial amount `A0 = 3` is fixed: the leaf pins stage amounts. The sentinel
extends horizon and spend count but **not amounts**, so it cannot detect this.

**Verdict.** The cell outcomes of H24 are supported; the T8-schema part is falsified as registered.
The found programs are bounded results for A0 = 3 only, with no unbounded lift.

**Lesson.** This is the cycle-3 over-fitting (EXP-025) again at trace level. Minimization must
require safety across several initial amounts (amount-uniform minimization) before a schema check is
meaningful. That requires a new pre-registration; v1 and its result are kept unchanged.
