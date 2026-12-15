# Independent review: Lean development vs. the documented mathematics (cycle 3)

Date: 2026-12-15. Reviewer: an independent agent review (language model). Scope: `formal/lean/`
(`BitcoinInvariant/*.lean`, `Temporal.lean`, `SPEC.md`, `gen_vectors.py`, `check_axioms.py`)
compared with `research/mathematical-model/temporal-semantics.md`, `renewal-capacity.md`,
`research/reviews/t6-independent-review.md`, `formal/README.md`. The consensus facts are those of
`research/reviews/ccv-amount-review.md` Task B.

Procedure. I read every Lean file in full. I rebuilt and re-checked the development (Lean 4.37.0,
`lake build`, `check_axioms.py`, `leanchecker`). I wrote non-vacuity witnesses in a scratch file
that imports `BitcoinInvariant`, outside the repo (`NonVacuity.lean`, `CalSliding.lean`, in the
session scratchpad, **not committed**). I made no edits to the repo except this file.
`check_axioms.py` rewrites `axioms.json`, and the rewritten file was byte-identical (`git status`
clean for that path).

Labels: **CONFIRMED problem**, **PLAUSIBLE concern**, **OK**. Evidence labels follow AGENTS.md.
Agreement between this review and the repo's own analysis is not evidence of correctness. The
evidence is the kernel-checked Lean and the instances below.

---

## 1. Mechanical verification is real

| Check | Result | Label |
|---|---|---|
| `lake build` (Lean 4.37.0, pinned) | `Build completed successfully (25 jobs)`. One unused-variable linter warning, harmless. | OK |
| `python3 check_axioms.py` | `{"ok": true, "count": 28, "expected": 28, "violations": {}}`. Every reported theorem uses at most `propext`, `Classical.choice`, `Quot.sound`. `axioms.json` was unchanged after the run. | OK |
| `lake env leanchecker BitcoinInvariant Temporal` | exit 0. `--verbose` shows a replay of `Temporal`, `BitcoinInvariant`, and every submodule (`Vectors`, `Executable`, `Escrow`, `RenewalCounterexamples`, `Renewal`, `Spacing`, `Schedule`, `Basic`). As a control, a non-existent module gives exit 1, so the checker is not silently passing. | OK |
| Forbidden constructs | `grep` for `sorry`, `admit`, `axiom`, `native_decide`, `implemented_by`, `extern`, `unsafe`, `opaque`, `partial`, `set_option`, `instance`, `macro`, `elab`, `@[reducible]` and other attributes. The only attributes are three `@[simp]` lemmas in `Basic.lean:9,11,15`, all proved. No custom instances or `Decidable` overrides, so every `decide` runs in the kernel. | OK |
| The checker can fail | Appending a false `example : win 0 0 1 tr7 = 6 := by decide` to my scratch file produces an error ("decide proved that the proposition … is false"). | OK |
| `Vectors.lean` freshness | I re-ran a copy of `gen_vectors.py` with the output redirected to the scratchpad. The output is byte-identical to `BitcoinInvariant/Vectors.lean` (120 examples, 18/60 admissible). CI also checks this with `git diff --exit-code` (`.github/workflows/ci.yml:21`). | OK |
| `admissibleB_iff` in the axiom report | It is cited in SPEC.md §2 but absent from `AxiomReport.lean`. I checked it by hand: `[propext, Quot.sound]`. | PLAUSIBLE concern (minor): add it to `AxiomReport.lean` so the report covers every SPEC-cited name. |
| Makefile grep | `Makefile:38` matches only `^axiom ` at line start. It would miss `private axiom`/`noncomputable axiom` and does not grep `implemented_by`/`extern`. `check_axioms.py` catches any axiom a *reported* theorem uses, so the residual risk is only for unreported names. | PLAUSIBLE concern (minor) |
| `make check` | It does not include `make lean` (`Makefile:44`). Lean is checked only in CI and by `make lean`. | OK, but worth stating in AGENTS.md workflow |

## 2. Non-vacuity: instances built and compiled

All instances below are in the scratch file `NonVacuity.lean`. It compiles against the repo's
`BitcoinInvariant` with no errors and uses only the standard axioms (`#print axioms` on the
execution witnesses). Each one satisfies **all** hypotheses of the theorem and applies the
theorem.

| Theorem | Instance (compiled) | Non-trivial because |
|---|---|---|
| `T6a_logical`, `T6a_packing` | 2-tx DAG `mkDag [[],[0]] [((0,1),0)] [5,3] [4,4]`, `h = [5,7]`. `AbsoluteOnly` and `Admissible` are proved. Applied with `τ = 7` and with `K = 1`. | Has a real edge and binding `minHeight`s. Compression raises the one-height withdrawal total from 4 to 8 (`windowSum … 7 8`: 4 → 8, both checked by `decide`). |
| `T8_heights` | 3-tx lineage, `D = 3`, `rel = 3` per edge, `h = [0,3,100]`, `wd = 2`. `Lineage` and `Admissible` are proved. | The bound is tight (`windowSum h 1 4 = 2 = B`). A window of length `D+1` holds `2B` (`windowSum h 0 4 = 4`), so the length-`D` window convention matters. |
| `T8_mtp` | 2-step lineage, `T = 512`, `mtpBefore` an arbitrary non-monotone function with `mtp 10 = 1000`, `mtp 20 = 1600`. | Hypotheses are satisfiable with genuinely time-based spacing. |
| `C_cal` (both sides) | (i) `SafeScheme D B := Lineage G D ∧ wd ≤ B` satisfies the `safe` hypothesis for every `D ≥ 1` (via `T8_calendar_safety`). (ii) DAG `Gc` (two independent txs, `wd = 3`) at heights `9, 10` with `D = 5`, `k = 2` satisfies `hlast` and `hfirst`, and is admissible. I also proved `¬ SafeScheme 5 3 Gc`. | Neither hypothesis is vacuous on its own, so the theorem really says they are jointly unsatisfiable. |
| `T7_window`, `T7_root`, `step_potential` | `Exec exactClaim .reset 1 [rA, rB] 0 tr7` with 3 steps and **two domains**. (1) `t=0`, dom 0: split `rA` (cap 4, rate 2, tokens 4) into two buckets, withdraw 2. (2) `t=1`, dom 1: interleaved withdrawal from `rB`. (3) `t=1`, dom 0, same height: **merge** the two halves (claimed age 1 each), withdraw 3. `T7_window` is applied with `C = 4`, `R = 2`, and `step_potential` with the merge step. | Uses split, merge, cross-domain interleaving, a same-height step and positive withdrawals. `win 0 0 1 tr7 = 5 ≤ 4 + 2·1 = 6`, so the bound is nearly tight. |
| `T8prime`, `T8prime_root` | `EExec 3 [⟨10,0,0⟩] trE`. Split at `t=1` into `5+5`, then two withdrawals of 5 at `t=4` (same block), each spending one matured half. | Tight: `ewin 0 4 3 trE = 10 = root.b`. A split lineage reaches the bound in one block. |
| Counterexamples | I proved the combined statements `¬ ∀ s, Exec ceilClaim .reset 2 [cRoot] 0 s → ∀ x y, bound` and the same for `inheritOldest`. | The repo states `ceil_exec`/`ceil_breaks_T7` (and the inherit pair) as separate lemmas. The combined form ties the execution to the violated bound, and it does hold. |

Not built: an instance of `T6b_shift` beyond the above. It needs nothing beyond `Admissible`,
which the T6a and T8 instances already supply. `Cycle2Draft` theorems are trivially instantiable.

**Verdict on vacuity: no main theorem has vacuous hypotheses.** (*Bounded verification* of
satisfiability by explicit witnesses; each witness is a kernel-checked term.)

## 3. Faithfulness of definitions

### 3.1 `Admissible` (`Schedule.lean:28-29`)

- Absolute lock as `minHeight i ≤ h i`: **OK**. SPEC.md §1 correctly says
  `minHeight = nLockTime + 1` (IsFinalTx is strict `<`, Task B (iii)). Theorems quantify over
  arbitrary `minHeight`, so the encoding cannot weaken them.
- Relative lock `h p + rel p i ≤ h i`: **OK**. It matches Task B (i), `h ≥ nCoinHeight + n`. One
  value per `(p,i)` pair. Several inputs from the same parent with different locks are captured
  by taking the max, since `Admissible` applies the same `rel` to every occurrence of `p`.
- Same block allowed, parent first: **OK**. `p < i` (topological index), with equal heights
  allowed iff `rel = 0`. This matches Task B (iv) and the same-block corollary.
- Not modelled (stated in SPEC §1/§4): time-type absolute locks, coinbase maturity, the
  `version ≥ 2`/disable-flag conditions of BIP 68, reorgs. **OK as stated.** These conditions
  are why `rel` must be *script-enforced* by CSV, not just set in `nSequence` by the spender.
  That belongs to the expressibility caveat, which SPEC §4 lists.
- **PLAUSIBLE concern (doc, minor).** `temporal-semantics.md:13` writes the absolute lock as
  `h(x) ≥ L` "for a constant `L` in the transaction/script". Under consensus it is `h ≥ L + 1`
  for `nLockTime`/CLTV `L` (Task B (iii)). The Python `Node.abs_lock`
  (`src/bitcoin_invariant/temporal/schedule.py:22,37`) is likewise a minimum height, not an
  `nLockTime`. No theorem is affected, but a reader mapping a real `nLockTime` into the Python
  model or the doc would be off by one. SPEC.md has the correct mapping.

### 3.2 `Lineage` (`Spacing.lean:77-78`)

`parents i = [i−1] ∧ D ≤ rel (i−1) i` for `0 < i < n`. This is the doc's T8 (i)+(iii) as a DAG
shape. (iv), "exactly one successor", follows because no other DAG tx lists `i−1` as a parent.
(ii) is the separate hypothesis `wd ≤ B`. **OK.** The shape and the per-tx cap are *assumed*, not
derived from a script. SPEC says so explicitly ("the *policy* enforces the lineage shape").

### 3.3 `Step` vs. rule RR (`Renewal.lean:44-58` vs. `renewal-capacity.md` §2)

| RR condition | Lean field | Match |
|---|---|---|
| 1 one domain | `hdom` | exact |
| 2 `g_i ≤ t − created_i` | `hage` (also `created ≤ t`, needed for `Nat` subtraction and true on chain) | exact |
| 3 rate/cap/value conservation | `hrate`, `hcap`, `hvalue` | exact |
| 4 `tokens_o ≤ cap_o` | `hout.1` | exact |
| 5 `Σ tokens_o + den·w ≤ Σ claim` | `hspend` (claim rule is a parameter; exact = `min(cap, tokens + rate·g)`) | exact, generalized |
| 6 outputs `created = t` | `stampOK .reset` | exact |
| inputs consumed once, any arity | `L ~ ins ++ rest`, `L' ~ outs ++ rest` | exact |

Extra conditions and whether they strengthen the hypothesis (weaken the theorem):

- **`Exec` requires non-decreasing heights** (`Renewal.lean:64-66`). The doc says "every
  execution". **OK with caveat.** Every real chain history linearizes to block order, which is
  non-decreasing with dependencies respected, so no real history is excluded. SPEC lists it as an
  undischarged assumption. (`EExec` for T8′ has no ordering assumption at all.)
- **`g : Bucket → Nat`** (`Renewal.lean:49`). The claimed age is a function of the bucket
  *value*, so two structurally identical inputs must claim the same age. **PLAUSIBLE concern
  (minor).** This shrinks the set of covered executions. For the monotone claim rules actually
  used (`exactClaim`, `floorClaim`) it is without loss of generality: replacing each claim by the
  larger one keeps `hspend` valid. For an arbitrary `SoundClaim` it is a small restriction. A
  per-occurrence age (e.g. `ins : List (Bucket × Nat)`) would remove it.
- `den = 0` makes the conclusion trivial (`0 ≤ …`), but the hypotheses then also allow unbounded
  `w`. Not a faithfulness problem, since the doc fixes `den ≥ 1` implicitly. **OK.**
- Outputs created exactly at `t`: this is rule 6 itself, not an extra condition. **OK.**
- Single-domain steps: this is rule 1. **OK.** Steps in another domain with no inputs can only
  create zero-rate, zero-cap outputs (`hrate`, `hcap`), so they cannot mint capacity. **OK.**

### 3.4 `EStep` vs. rule ES (`Escrow.lean:139-150` vs. `temporal-semantics.md:85-93`, `renewal-capacity.md` §4)

Conservation `Σ b_out ≤ Σ b_in` (`hcons`), `w ≤ Σ b_in` (`hw`), maturity of **every** input
when `w > 0` (`hmat`, `created + D ≤ t`, matching BIP 68), outputs created at `t` (`hout`),
inputs existing (`created ≤ t`). **OK, exact.** As in the doc, the withdrawal does *not* reduce
`b`: authority is a per-window allowance, not a balance. Lean is more general than the doc in two
ways: non-withdrawing steps may spend immature inputs, and there is no ordering of the trace.
Both make the theorem stronger.

### 3.5 Window conventions

| Theorem | Doc | Lean | Match |
|---|---|---|---|
| T8 | `W([x, x+D−1])` (`temporal-semantics.md:76`) | `windowSum h x (x+D)` = `[x, x+D)` (`Schedule.lean:201-202`, `Spacing.lean:15-16`) | exact |
| T8′ | `W([x, x+D−1])` | `ewin` = `[x, x+D)` (`Escrow.lean:162-163`) | exact |
| T7 | `W([x, y])` closed, bound `C + R·(y−x)` (`renewal-capacity.md:164`) | `win` closed `x ≤ t ≤ y` (`Renewal.lean:76-77`), bound `C + R*(y−x)` | exact. The closed interval with `y − x` (not `y − x + 1`) is the right pairing: one bucket can spend `C` at `x` and `R(y−x)` at `y`. My instance has `win[0,1] = 5 ≤ 6`. |
| C-cal | periods `[kD, (k+1)D)` | `[k*D, k*D+D)` | exact |

`T7_window` requires `t0 ≤ x` (`Renewal.lean:275`). `T7_root` removes this restriction
(`Renewal.lean:302-327`), so the doc's "all `x ≤ y`" is covered for a single root. **OK.**

### 3.6 C-cal: is "realize `B` before and at the boundary" the right formalization?

Lean (`Schedule.lean:261-265`): no scheme `F` has both (i) every calendar period `≤ B` on all
admissible schedules of all its DAGs, and (ii) **one** admissible schedule of **one** DAG with
`≥ B` in block `kD−1` and `≥ B` in block `kD`, for **one** `k ≥ 1`. Needs `D ≥ 2`, `B ≥ 1`.

- **Strength:** (ii) is existential in `k`, whereas the doc says "for every `k`". So Lean refutes
  more schemes than the doc. **OK (stronger than the doc).** Exact reset semantics certainly
  require (ii), since they require full `B` at the end of a period and again at the start of the
  next. So (ii) is a *necessary* consequence of exact reset, and refuting it refutes exact reset.
  Not too weak.
- **CONFIRMED problem (doc, minor).** `temporal-semantics.md:65-69` states C-cal without
  `D ≥ 2` and `B ≥ 1`, and the doc claim is **false** without them. With `D = 1`, each period is
  one block and "B then B" puts `B` in each of two periods, which is consistent with (i). With
  `B = 0` the statement is trivially consistent. The doc's proof step "puts `2B` inside period
  `k+1`" fails for `D = 1`. Lean and SPEC.md carry the hypotheses; the doc should add them.
- **Stronger result available (not in the repo).** I proved in Lean (scratch `CalSliding.lean`,
  compiled) that for any lock-only scheme and `D ≥ 1`, a calendar bound `≤ B` on every period
  *implies* the same bound on **every** sliding window `[x, x+D)`. Proof: shift by
  `x·D − x` (S2 + `windowSum_shift`). This mechanizes the doc's sentence "the enforceable notion
  is a sliding-window limit" (`temporal-semantics.md:70-71`), which is currently only prose. It
  subsumes `C_cal`, and the authors may want to adopt it. *Formal proof (Lean, reviewer's
  scratch, not committed).*
- **PLAUSIBLE concern (scope).** The `Scheme`/`Admissible` abstraction fixes a set of
  transactions that are all eventually mined. Validity depends only on lock lower bounds, and the
  adversary picks any admissible schedule. That is the single-key-holder model. It does **not**
  model *conflicting* spends: e.g. a counterparty's presigned sweep with CLTV `kD` that
  invalidates an unspent period-`k` withdrawal by racing it. That is the pseudo-upper-bound used
  by Lightning HTLC timeouts, and it is an economic/liveness assumption, not consensus.
  C-cal and the taxonomy row "Calendar-aligned limit with reset: **No**"
  (`temporal-semantics.md:110`) are correct for consensus-only, single-controller schemes. They
  should be scoped as such, or the doc should say that race-based constructions are outside the
  model.

### 3.7 T6b: is the "scheme" abstraction meaningful?

`T6b_shift` (`Schedule.lean:250-253`) is a three-term proof:
`⟨fun i => h i + Δ, hF, S2_shift_preserves …, windowSum_shift …⟩`. The quantifier over
`F : Scheme := Dag → Prop` is cosmetic. `F G` is taken as a hypothesis and handed back
unchanged, and `F` plays no role. The real content is S2 (uniform shift preserves `Admissible`)
plus the modelling decision that a scheme's *only* time constraints are those in `Admissible`.
That decision is what "built from §1 primitives" means. It is encoded by definition, not proved.

**PLAUSIBLE concern (presentation).** `temporal-semantics.md:60-63` presents T6b as a theorem
about "every scheme built from §1 primitives", labelled *Formal proof*. That is accurate for the
model, but it oversells the depth. The load-bearing assumptions are lock-only validity, tx
content independent of inclusion height (true on Bitcoin: no height introspection except through
CLTV/CSV lower bounds), the adversary controlling timing, and no conflict races (§3.6). They
should be stated next to T6b, not only as one SPEC.md cell. The subtree-delay half of T6b is S1,
which is proved separately (`S1_delay_preserves`) and is the more substantive lemma.

### 3.8 T6a

Lean `T6a_logical` gives *one height* `τ ≥ max h`. `T6a_packing` gives physical inclusion in
`⌈n/K⌉` consecutive blocks with `≤ K` txs each. **OK.** **PLAUSIBLE concern (doc).**
`temporal-semantics.md:53-58` still says "executed in a single block", which is physically true
only when `n ≤ K` (`one_block_needs_capacity`). SPEC.md is correct; the doc text is not updated.
`K` is a count parameter. The 16,664 bound of Task B (vi) is not mechanized, and SPEC labels it
an abstraction. **OK.**

### 3.9 T8 MTP

`MtpLineageAdmissible` (`Spacing.lean:107-108`):
`mtpBefore (h (i−1)) + T ≤ mtpBefore (h i)`. This matches Task B (ii),
`MTP(h−1) ≥ MTP(c−1) + 512n`, with `T = 512n`. The `max(c−1, 0)` clamp at genesis is
irrelevant. **OK.** `T8_mtp` is `T8_clock` instantiated with `c := mtpBefore ∘ h`. It has no
`Dag` and no `Lineage`, so the lineage shape is folded into the hypothesis. The bound is in MTP
units, as SPEC says. **OK.** **CONFIRMED problem (doc staleness).**
`temporal-semantics.md:127-132` §5 still says "*Status: not formalized; open*". The MTP-unit
statement is now mechanized. The wall-clock statement is not, and SPEC §4 says so correctly.

### 3.10 Counterexamples

- `ceil_exec` / `ceil_breaks_T7` match the doc scenario exactly (`renewal-capacity.md:195`).
  **OK.**
- **PLAUSIBLE concern (labelling).** `inherit_exec` (`RenewalCounterexamples.lean:54-89`) is a
  chain of two **1-in/1-out** steps, not a merge. With one input, `inheritOldest` means "keep the
  input's `created`", i.e. *no age reset at all*. The doc's witness is about inheriting the oldest
  age **on merge** ("merged with idle B", `renewal-capacity.md:197`). The Lean witness is a valid
  and even simpler counterexample to the `inheritOldest` rule as defined. It does not mechanize
  the merge scenario, and SPEC.md's one-line description does not say it is a non-merge witness.

## 4. Claims of mechanical verification not covered by a Lean statement

| Doc claim | Covered? | Label |
|---|---|---|
| SPEC.md §2 table rows | Each named theorem exists and states what SPEC says. I checked every row against the source. | OK |
| `formal/README.md` cycle-3 table | Matches the files. | OK |
| "Unbounded executions … bounds transfer" | On paper. SPEC says so (§2 last paragraph, §4). | OK |
| T8 corollary `W ≤ B·⌈W/D⌉` (`temporal-semantics.md:82`) | Not mechanized, and not claimed in SPEC. | OK (not claimed) |
| "the enforceable notion is a sliding window" (C-cal discussion) | Not mechanized in the repo. My scratch `calendar_implies_sliding` proves it. | PLAUSIBLE gap |
| T8′ "≤ b_root" | `T8prime_root` bounds only domain `root.dom`. With one root this is the whole claim. | OK |
| `Temporal.lean:1-9` header: "STATUS: NOT MACHINE-CHECKED" | False now. The file is built and in the axiom report. | **CONFIRMED problem (stale, underclaims)** |
| `README.md:43` "Lean 4 drafts (unchecked)", `STATUS.md:76,92`, `ROADMAP.md:15,33` | Stale; they contradict `formal/README.md` and SPEC.md. | **CONFIRMED problem (stale, underclaims)** |
| `renewal-capacity.md:175` T7 "proof (pen and paper), with machine-checked step lemmas for bounded arity" | Stale: T7 is now mechanized for all arity under the stated model. | CONFIRMED (stale, underclaims) |
| SPEC.md §2 row T8′ "(conserved `b`, …)" | Accurate. | OK |

None of these is an *overclaim* of mechanical verification. All the inconsistencies are
underclaims or stale status text, except the C-cal hypotheses (§3.6), which are a doc-level
error.

## 5. Python ↔ Lean bridge (`gen_vectors.py`, `Vectors.lean`, `Executable.lean`)

- `admissibleB_iff` (`Executable.lean:12-14`) is a real proof that the Bool checker equals the
  `Prop`, so each `decide` vector certifies `Admissible` or its negation for that instance.
  **OK.**
- The admissibility vectors compare Lean against the Python `admissible`
  (`src/.../temporal/schedule.py:31-44`). The two definitions agree structurally: `h ≥ abs_lock`,
  `0 ≤ p < i`, `h ≥ h_p + r`. **OK, meaningful but weak.**
- **CONFIRMED limitation.** The 60 `windowSum` vectors do **not** test `src/`. The expected value
  comes from `window()` defined *inside* `gen_vectors.py:18-19`, a one-line re-implementation. No
  `src/` windowing code (`temporal/windows.py`) is exercised. Those vectors check Lean against a
  helper written for the test.
- **CONFIRMED limitation.** There is no differential link at all for rule RR (`renewal.py`
  `validate_renewal`/`refill`) or rule ES (`spacing.py` `validate_escrow`) against Lean
  `Step`/`EStep`. T7 and T8′ are the results where the Python model and the Lean model could most
  plausibly diverge (rounding modes, stamping, conservation checks).
- Sample characteristics: `n ≤ 6`, heights `0..12`, locks `{0,1,2,3}`, `abs_lock ∈ {0,2,5}`,
  distinct parents only. That leaves `mkDag`'s `lookup`-first behaviour for duplicate `(p,i)`
  pairs untested. 18 of 60 are positive. Random, not boundary-targeted: there are no vectors at
  exactly `h = h_p + r` except by chance.
- SPEC.md labels the bridge correctly: "differential testing, not proof of the Python code".
  *Empirical observation.* Suggested improvements: take expected windows from
  `windows.py`/`calendar_max`, add RR/ES vectors (Bool versions of `Step`/`EStep` validity for
  concrete small instances), and add boundary-targeted DAGs.

## 6. Summary table

| # | Finding | Location | Label |
|---|---|---|---|
| 1 | Build, axioms (28/28 standard only), leanchecker replay, no forbidden constructs, vectors fresh | `formal/lean/*` | OK |
| 2 | All main theorems have satisfiable, non-trivial hypotheses (instances compiled) | scratch `NonVacuity.lean` | OK |
| 3 | `Admissible`, `Lineage`, `Step`, `EStep`, window conventions match docs and Task B | §3.1–3.5 | OK |
| 4 | C-cal in the doc lacks `D ≥ 2`, `B ≥ 1` and is false without them; Lean has them | `temporal-semantics.md:65-69` | CONFIRMED (doc) |
| 5 | C-cal / T6b scope: lock-only, single-controller, no conflict races; should be stated in the doc | `temporal-semantics.md:60-71,110` | PLAUSIBLE |
| 6 | T6b_shift is nearly definitional; `Scheme` quantifier is cosmetic; doc oversells depth | `Schedule.lean:250-253` | PLAUSIBLE (presentation) |
| 7 | Calendar ⇒ sliding-window equivalence is prose only; provable in 10 lines | scratch `CalSliding.lean` | PLAUSIBLE gap |
| 8 | `g : Bucket → Nat` forces equal ages on identical inputs (WLOG for exact/floor) | `Renewal.lean:49` | PLAUSIBLE (minor) |
| 9 | `Exec` non-decreasing heights: extra but harmless (block order), stated in SPEC | `Renewal.lean:64` | OK |
| 10 | `inherit_exec` is a non-merge (1×1) witness; doc describes a merge witness | `RenewalCounterexamples.lean:54-89` | PLAUSIBLE (labelling) |
| 11 | T6a doc still says "single block"; Lean says one height / `⌈n/K⌉` blocks | `temporal-semantics.md:53-58` | PLAUSIBLE (doc) |
| 12 | Absolute lock written `h ≥ L` in doc/Python vs consensus `h ≥ L+1` | `temporal-semantics.md:13`, `schedule.py:22` | PLAUSIBLE (doc, minor) |
| 13 | Stale "unchecked" status for Lean | `Temporal.lean:1-9`, `README.md:43`, `STATUS.md:76,92`, `ROADMAP.md:15,33`, `renewal-capacity.md:175`, `temporal-semantics.md:132` | CONFIRMED (stale) |
| 14 | windowSum vectors test a helper in `gen_vectors.py`, not `src/`; no RR/ES differential vectors | `gen_vectors.py:18-19,48` | CONFIRMED (limitation) |
| 15 | `admissibleB_iff` missing from axiom report; Makefile grep is narrow | `AxiomReport.lean`, `Makefile:38` | PLAUSIBLE (minor) |

## 7. Verdict per theorem

| Theorem | Verdict |
|---|---|
| `T6a_logical` | **faithful**. Matches Lemma S3 / T6a in its logical form. |
| `T6a_packing` | **faithful**, with the stated caveat that `K` is a count parameter. The doc's "single block" wording needs the `n ≤ K` qualifier (finding 11). |
| `T6b_shift` | **faithful with stated caveats**. Correct but nearly definitional. Its content is S2 plus the lock-only modelling assumption (findings 5, 6). |
| `C_cal` | **faithful with stated caveats**. Stronger than the doc (existential `k`). It correctly adds `D ≥ 2`, `B ≥ 1`, which the doc lacks and needs (finding 4). Scope is single-controller, lock-only (finding 5). |
| `T8_clock` | **faithful**. |
| `T8_heights` | **faithful with stated caveats**. Lineage shape and `wd ≤ B` are assumed policy properties (SPEC §4). |
| `T8_mtp` | **faithful with stated caveats**. MTP units, not wall-clock. The lineage shape is folded into the hypothesis. The doc §5 status is stale. |
| `T8prime` / `T8prime_root` | **faithful**. Rule ES is exact, and Lean is more general (no ordering, immature non-withdrawing spends). |
| `step_potential` | **faithful**. Arbitrary arity, any sound claim, reset stamping. |
| `T7_window` / `T7_root` | **faithful with stated caveats**. Non-decreasing heights (harmless, stated). `g` is per bucket value (finding 8, WLOG for exact/floor). |
| `ceil_*`, `floor_sound` | **faithful**. |
| `inherit_*` | **faithful with stated caveats**. A valid counterexample to `inheritOldest`, but not the doc's merge scenario (finding 10). |

**Overall.** The mechanical verification is genuine. The Lean statements are what SPEC.md says
they are, and each has non-vacuous hypotheses. Every problem found is in the prose around the
Lean development (stale status lines, the missing C-cal side conditions, scope statements). None
of the Lean statements misstates a claim in a way that silently strengthens its hypotheses.
