# Adversarial review: cycle-3 expressibility (formal model, engine, L1–L6)

Reviewer: an independent agent session that had no part in writing the material. Date: 2026-12-15.
Scope: the documents and code the brief listed. `separation-results.md` and
`capability-matrix.md` changed while this review ran. Line numbers refer to the versions read at
the end of the review.

Labels:
- **CONFIRMED**: reproduced; the reproduction is given.
- **PLAUSIBLE**: argued, not reproduced.
- **OK**: checked and found sound.

Result labels follow AGENTS.md:
- every reproduction below is a *bounded verification* or an *empirical observation* in the
  finite model;
- the arguments about the paper proofs are *proof sketches*.

Scratch scripts are in
`~/.cache/claude-code/tmp/claude-1000/s/133768156954/scratchpad/exprreview/`, named `t1_*.py` …
`t6_*.py`. Run each with `uv run --python 3.11 python <script>` from the repository root.

Sources read:
- BIP text, only as extracted in `spec-extracts.md`. The BIPs themselves were not re-fetched.
- `ccv-amount-review.md`.
- All files listed in the brief, plus `capability-matrix.md` and the EXP-021, EXP-022 and EXP-025
  result JSON.

---

## A. Recursion soundness: the uniform semantics fix (formal-model §2.3) is insufficient

### A1. CONFIRMED (major): uniform over `in_amts = {2, 3}` still accepts programs that are unsafe under recursion

Files:
- `formal-model.md:58-72`;
- `campaign3.py:26` (`CFG_U = UniverseConfig(in_amts=(2, 3))`);
- `capability-matrix.md:44-56`.

**What the code does.** The engine (`primitives.py`, `_txhash_atoms`, `_intro_atoms`) draws
amount constants from `0..max_value`. It is free to pick a constant that equals "in" or
"in − B" on the amounts {2, 3} and differs on every other amount. A `SELF` successor runs the
same script with whatever amount the transaction gave it. That amount is often outside {2, 3}:
- A `SELF` output can exceed `in` when an extra input funds it.
- `conserve` and `attenuate` let the value be split across two `SELF` outputs.

**Reproduction.** `t1_recursion.py` re-evaluates every `realized` program of the uniform matrix,
by atom name, against the oracle on `in_amts = 0..5`. It runs in about 2 minutes.

Programs that can create `SELF` outputs and are unsafe at a reachable amount:

| Cell (uniform matrix) | Synthesized program | Unsafe context |
|---|---|---|
| E4 +CCV+TXHASH, `spend_limit`, safe_live | `[ccv[o0:SELF/0/m0], sig(hot)]`, `[TXHASH.amt[0]=2, ccv[o0:SELF/0/m1], sig(hot)]` | `in=4, hot, outs=[SELF:2]`: outflow 2 > B = 1 |
| E4 +CCV+TXHASH, `rate_limit`, safe_live | same leaves, plus `older(2)` | same, with `age=2` |
| E3 +TXHASHX\*, `spend_limit` / `rate_limit` / `conserve`, safe_live | `TXHASHX.amt[0]=3 ∧ prog[0]=SELF/same`, … | `in=4, outs=[SELF:3]` |
| E5 +INTRO64 and +CAT+CSFS\*, `conserve`, exact | the leaf `amt[0]>=in ∧ n_out=1 ∧ outflow<=1` | `in=1, outs=[NEXT:1]` |

The last row is reachable inside the policy: `[SELF:1, SELF:2]` from `in = 3` satisfies
`conserve`, and the 1-sat child is then drained.

Further unsafe cells:
- E5 +INTRO64 and +CAT+CSFS\*, safe_live: `conserve`, `spend_limit`, `rate_limit`,
  `attenuate`, `state_step`;
- the same two rows, exact: `attenuate`.

**Liveness under recursion is not checked either.** The same script found that the CCV+TXHASH,
TXHASHX, INTRO64 and CAT+CSFS `spend_limit` / `rate_limit` programs reject the honest withdrawal
`[SELF: in−1, ANY: 1]` at `in ∈ {1, 2, 4, 5}`. "Safe+live" for a recursive policy is therefore
one-step liveness at `in = 3` only. Neither `formal-model.md` nor `policy-language.md §4` says so.

**Effect on a published cell.** `t6_wider.py` re-solves the cell for wider amount sets. E3
+TXHASHX\* `spend_limit` safe_live is `realized` for {2, 3} and `none_in_model` for {2, 3, 4} and
for {1..5}. That Y in the primary matrix (`capability-matrix.md` §1; EXP-021 uniform table) is a
finite-amount artefact.

Other headline cells keep their Y because a parametric construction exists. With {1..5} the
engine itself picks `ccv[o0:SELF/0/m2; o1:*/0/m0] ∧ TXHASH.amt[1]=1` for CCV+TXHASH. The programs
the matrix actually reports for those cells are still unsound.

**Why EXP-025 does not catch it.**
- `exp025` validates only `mode == "exact"` programs (`campaign3.py:392`).
- `BIG.in_amts = (2, 3, 4)` omits 1 (`campaign3.py:337-343`), so the `in=1` split attack is never
  sampled.
- `_cause` classifies an amount-outside-universe failure as "explained" (`campaign3.py:371-373`),
  so H21 passes. For a `SELF`-accepting program that failure is a recursion-soundness bug, not a
  benign artefact.

**Wording to change.**
- `formal-model.md:133` says "realizes the per-step policy *for every amount* (uniform
  semantics)". Uniform over {2, 3} is not "every amount", and the Lean composition sketch needs
  every amount.
- `capability-matrix.md:52-56` says uniform semantics is primary *because* the recursion failure
  is real. The uniform programs fail the same way.

**Suggested fix** (not applied). Either of:
1. For `SELF`-accepting cells, use only amount-parametric atoms: no amount constant that a
   successor could reach.
2. Decouple the amount-constant range from the amount range and prove a cutoff lemma. Example:
   with constants ≤ K, amounts in {0, …, K + max_extra + 1} suffice.

Without one of these, label `SELF`-policy Y cells "bounded witness" and rely only on L5 and the
parametric INTRO64 leaf.

### A2. CONFIRMED: uniform semantics is applied to non-recursive cells, which produces false `none_in_model`

Files: `formal-model.md:65-72`; `capability-matrix.md:44-49`.

A CTV template or a TXHASH constant program for `sweep_cold` / `vault` never recreates itself. It
is compiled per instance, and instance semantics is the faithful one for it.

Under the "primary" uniform matrix:
- E3 +TXHASH `sweep_cold` and `vault` exact become **n**. They are Y under instance semantics
  (EXP-021 tables).
- t1 also flags CTV / TXHASH `sweep_cold` / `vault` programs as "unsafe at in = 4". Those
  programs never run at another amount, so this is not a real failure.

Recommendation: choose the semantics per cell by whether the program can accept a `SELF` output.
Do not present uniform semantics as primary for everything.

### A3. PLAUSIBLE: the state-data domain is closed by construction, not by the program

The universe only ever has `SELF` outputs with `data ∈ datas`. In real CCV:
- `data` can come from the witness;
- a `*`-key check can produce a `SELF`-looking P2TR with another state.

A successor in state 2 is never evaluated. EXP-025 sees this: 70 unsafe acceptances with "state
value outside synthesis universe". For the catalog this looks harmless:
- `attenuate` and `state_step` do not count off-domain states as kept value;
- `spend_limit` counts any `SELF` data as kept, but those outputs are adversary-created.

This should still be listed as a modelling assumption.

`NEXT` is trusted by definition. Its own policy is never checked, which is fine but should be
stated.

---

## B. Faithfulness of the atom vocabularies

### B1. CONFIRMED (major): TXHASH is under-approximated, so `none_in_model` is false for CCV+TXHASH exact `spend_limit` / `rate_limit` and for TXHASH exact `sweep_cold` / `vault`

Files: `formal-model.md:91`; `primitives.py:157-178`.

`spec-extracts.md §3` quotes BIP 346 selector byte 5, `TXFS_INPUTS_PREV_VALUES`. It states "Yes,
a selector can pick input and output amounts", and per-input selection includes the current
input. A TXHASH leaf can therefore assert, by hash equality with a constant:
- the current input's value equals `a`;
- an extra input's value equals `a`.

Neither atom is in the vocabulary.

**Reproduction.** `t2_vocab.py` adds `TXHASH.in_value=a` and `TXHASH.in1_value=a` and keeps
uniform {2, 3}.

| Cell | Before | After | Leaves after |
|---|---|---|---|
| E4 +CCV+TXHASH `spend_limit` exact | `none_in_model` | `realized` | 16 |
| E4 +CCV+TXHASH `rate_limit` exact | `none_in_model` | `realized` | 16 |
| E3 +TXHASH `sweep_cold` exact | `none_in_model` | `realized` | |
| E3 +TXHASH `vault` exact | `none_in_model` | `realized` | |

Consequences:
- **L5 "Not exact"** (`separation-results.md:131-141`) states that TXHASH equality with a
  constant "does not distinguish" the fee-burn context `in=2, [SELF:1]` from `in=3, [SELF:1]`.
  This is false for real BIP 346: `in_value = 2` distinguishes them.
  - The earlier extra-input witness fails the same way, since `in1_value` attributes the extra
    input.
  - The phrase "a formal argument within the modelled atoms" is true but vacuous, because the
    modelled atoms omit a selector the repository's own extract documents.
  - A parametric non-exactness claim needs a different argument. A candidate (*conjecture*): a
    finite program pins finitely many input values. For `in` above all pins, the remaining
    leaves cannot separate fee-burn from over-withdrawal. Nobody has written this argument.
- **EXP-022 / H18.** The "uniform: falsified" verdict (`{CCV, SIG, TXHASH}` drops out of the exact
  minimal sets) depends on this omission.
- **capability-matrix.md §2.** The row "CCV + TXHASH … exact: **I** for fee-only spends (L5)" is
  unsupported as stated.

Note that leaves pinning `in_value` are recursion-safe, since they never fire at other amounts.
They are not live at other amounts.

### B2. PLAUSIBLE: other TXHASH and CTV under-approximations (no catalog flip found by argument)

- TXHASH can commit to any input count, including `n_in = 2` and `n_in ≠ 1`. The model has only
  `n_in = 1`.
- TXHASH pushes a hash and the script compares it with `OP_EQUAL`. **Negated** equalities are
  therefore usable: `amt[i] ≠ a`, `n_in ≠ 1`.
  - `formal-model.md:79` ("a script cannot usefully negate a check") is right for signatures, CTV
    and CCV, but not for TXHASH or INTRO64 comparisons.
  - In the finite model, a negation equals a union of leaves. Parametrically it does not, so this
    matters for any unbounded claim built on "assert-only".
- CTV templates may commit to `n_in = 2`, which leaves a free fee input. The model forces
  `extra_in == 0` (`primitives.py`, CTV atom).
  - Catalog cells do not change: exact realization still fails on `ANY` outputs, and honest sets
    have `extra_in = 0`.
  - The model does understate CTV's practical fee story.
- CTV's commitments to nSequence and nLockTime are not modelled. As L2 says, they only add lower
  bounds, which CSV and CLTV already provide. OK for L2.

### B3. PLAUSIBLE: the CCV `*` key is broader than the BIP allows

Per the BIP pseudocode, the checked output must be `P2TR(final_key)`. With pk taken from the
witness and empty data and taptree, that means *any P2TR*. A non-taproot destination is not
allowed. The model lets `*` match `ANY`, which overstates liveness for withdrawals to non-taproot
scripts. Safety is unaffected.

### B4. OK: CCV amount semantics and missing check sequences

`ccv_eval` (`primitives.py:72-93`) agrees with the BIP 443 pseudocode for a single covenant
input. The only difference: it compares against `residual` rather than the cumulative
`output_min_amount`. These are equal with one CCV input, because `residual` is 0 after a default.

The vocabulary omits some check sequences:
- deduct + deduct and deduct + ignore (`primitives.py:141-143`);
- three or more checks.

Adding deduct + deduct and deduct + ignore changed **no** cell of E4 +CCV or E4 +CCV+TXHASH
(uniform; `t2_vocab.py`, section c).

CCV cannot bound the input count: mode −1 checks for the *presence* of an input at an index,
never its absence. The modelled omission of CCV input-mode checks (other than `in_data`)
therefore does not affect `single_input`. Cross-input aggregation is excluded by assumption 1.

### B5. OK: atom scopes really are single-factor

`t3_scope.py` evaluated all 487 atoms (uniform config). Each outer atom was evaluated on 3000
random outer parts × all 12 inners. Each inner atom was evaluated on all inners × 500 outers.
Result: no scope violations. The outer×inner factorization the bitmask engine relies on is valid
for this vocabulary.

---

## C. Lemma R1 and the decision code (`realize.py`)

- **OK. R1 proof** (`separation-results.md:13-31`). A leaf accepting `c` uses only atoms in
  `T(c)` and has at most one exclusive atom `e`, so it is a subset of `Max_e(c)`. Smaller atom
  sets accept more, so if `ℓ` is safe then `Max_e(c)` is safe.
  - The code checks `base`, then `base + e` for each exclusive atom `e` (`max_leaf`). This is
    exactly the variant set.
  - The proof is sound *for the leaf class "conjunction of modelled atoms with ≤ 1 exclusive atom"*.
- **OK. `bad()` / `safe()`.** `bad(cm)` is the set of outers having some inner in `cm` outside
  `P`, and `safe ⇔ co ∩ bad(cm) = ∅` is correct. The cache is per Engine.
- **OK. `minimize()`.** It removes atoms only while the leaf stays safe. The result is a subset of
  a leaf accepting the target, so it still accepts the target. The cover remains sound; "upper
  bound" labelling is correct.
- **OK. CEGIS** (`realize.py:253-294`).
  - *Termination:* every iteration adds a new example. A negative lies in a leaf chosen to avoid
    all known negatives. A positive is an uncovered target, so it is not already a positive. The
    process is therefore bounded by |U|. `max_iter = 10000` is below |U| ≈ 37,728 (uniform), so
    `unknown` is possible.
  - *Soundness of `none_in_model`:* every variant of a true target contains a known negative, and
    then R1 applies.
- **PLAUSIBLE. Recheck independence** (`realize.py:237-250`). The recheck is independent of the
  bitmasks only. It reuses the same atom functions and the same `policy.pred`. The cross-universe
  check uses the oracle, but only for exact programs (A1).
- **PLAUSIBLE. `accepts_self`** (`realize.py:201-207`). It is correct as a filter. It then feeds
  `_validate(..., "uniform")`, which validates against {2, 3} only, so "10 instance programs
  unsound under recursion" undercounts (A1). `capability-matrix.md:52` now cites 47 for amounts
  1..5. The number reported in EXP-021 and the code path that produces it should agree.
- **CONFIRMED, latent. Policy-table cache key** (`realize.py:126`). The key is
  `policy.name + policy.description`. The `rate_limit` description (`policies.py:105-106`) does
  not contain `B`. Reproduction (`t5_l1.py`):
  `catalog(B=1)["rate_limit"].description == catalog(B=2)["rate_limit"].description` → `True`.
  A second Engine for `rate_limit` with another `B` in the same config would silently reuse the
  wrong table. No current caller does this (EXP-026 varies `B` only for `spend_limit`).
- **CONFIRMED, minor. CLI default** (`cli.py:71`). `invariant synthesize | classify | compare |
  counterexample` use `UniverseConfig()`, which is *instance* semantics, and print no warning.
  This contradicts "All primary results use uniform semantics" (`formal-model.md:71`). For
  example, `invariant synthesize conserve "E5 +INTRO64"` returns one of the programs EXP-021 lists
  as unsound under recursion.
- **Minor.** The `realize.py:6` docstring says the R1 proof is in "synthesis.md §2". It is in
  `separation-results.md`.

---

## D. Paper proofs L1–L6

### L1. CONFIRMED (statement too strong for safe+live)

File: `separation-results.md:41-46`.

The lemma says any `P` not closed under output change has no E0 safe+live realization. That is
false in general: safe+live needs the separating pair `(c, c′)` with `c ∈ L`, not just
`c ∈ P`.

Counterexample (`t5_l1.py`):
- `P = cold signs ∨ COLD ≥ in`;
- `L = {(hot+cold, [ANY:3])}`.

E0 realizes it safe+live with `[sig(cold)]`. The conclusion does hold for each catalog policy
listed, because each honest witness has such a `c′`. Restate L1 with `c ∈ L`.

### L2. OK

Every modelled atom except `before` is upward-closed in height and age. CTV and TXHASH
commitments to nLockTime and nSequence give only lower bounds. The honest witness is at height 0.

### L3. OK as a proof sketch

The `[COMMIT]` assumption is stated.

### L4. CONFIRMED (false at `B = 0`); OK for `B ≥ 1`, and robust beyond the model

File: `separation-results.md:83-85, 103-104`.

The setting allows `0 ≤ B < in`. At `B = 0`:
- `h = [SELF:in, ANY:0]` is accepted by `default(o0, SELF)`;
- `d = [SELF:0, ANY:in]` is **not** accepted by that check, since `0 ≥ in` fails.

The "roles exchanged" sentence in step 5 is wrong. With `B = 0`, `spend_limit` is `conserve ∧
hot`, which CCV realizes exactly (L6 itself relies on this).

Reproduction (`t2_vocab.py`): `catalog(B=0)["spend_limit"]` on E4 +CCV (uniform) gives
`realized` both exact and safe_live, with leaf `[ccv[o0:SELF/0/m0], sig(hot)]`. Fix: require
`1 ≤ B < in`.

For `B ≥ 1` I tried to break L4 beyond the model's "≤ 2 checks" restriction. `t4_l4.py` is an
independent re-implementation of the BIP 443 pseudocode. It enumerates **all** leaves of up to 5
CCV checks on indices {0, 1, 2}, with modes {default, ignore, deduct}, including repeated checks
on the same output, for `in ∈ 1..6` and `0 ≤ B < in`. The only leaves that accept `h` and reject
`d` occur at `B = 0`. So L4 for `B ≥ 1` holds with any number of checks, repeated checks and
ignore combinations. *Bounded verification*, plus the case analysis in the proof.

Two further scope limits:
- **Single covenant input.** I did not find a multi-input CCV design that caps amounts, but I did
  not rule one out. An example would be a helper covenant UTXO whose residual is aggregated.
  State L4 as single-covenant-input, consistent with assumption 1.
- **Data and `*` keys** do not help: they constrain programs, never amounts.

### L5 safety. OK; L5 not-exact. CONFIRMED wrong for real TXHASH (B1)

Safety holds for every `in`:
- deduct(o1) ≤ residual, with `amt1 = B`;
- then default(o0) ≥ `in − B`.

Additional outputs do not change this. Two covenant inputs cannot both deduct o1 (BIP: "multiple
times with deduct fails"), and a default from a second input aggregates correctly.

The non-exactness argument and its "formal" label do not survive TXHASH prevout values. See B1.

### L6. OK

The "CTV ⊄ CCV" direction holds: no CCV mode can assert the absence of an input. The other
direction depends on L3 (sketch), as now labelled.

### Summary table (`separation-results.md:157-168`)

- "E4 ⊊ E4 + TXHASH" survives, using L4 for `B ≥ 1` and L5 safety.
- "E5 realizes the whole catalog": the parametric INTRO64 `outflow ≤ B` leaf supports it. The
  EXP-021 programs cited as evidence are partly recursion-unsound (A1).
- "A larger catalog could only add separations" is correct only for the "X realizes something Y
  doesn't" form. A **richer vocabulary** can remove separations, as B1 shows.

---

## E. Claims more general than the evidence

1. `formal-model.md:133-136` and `policy-language.md:184` compose the per-step realization with
   Lean T7/T8 "for every amount". The finite evidence covers {2, 3} only and is unsound outside
   it (A1). Only L5 and the INTRO64 one-atom leaf are parametric.
2. Two cells in `ccv-comparison.md §5` and `capability-matrix.md §2` are stated as general
   impossibilities (**I**):
   - "TXHASH + CCV … exact: **I**" depends on the omitted TXHASH selector (B1);
   - "TXHASHX\* … spend_limit Y" is a finite-amount artefact (A1, `t6_wider.py`).
3. `synthesis.md §1` says "`none_in_model` is a proof for the finite model". That is accurate,
   but readers should be told it is also relative to the **vocabulary**, which is
   hand-written and, per B1, misses a documented BIP 346 capability.

---

## Summary table

| # | Finding | Label | Location |
|---|---|---|---|
| A1 | Uniform semantics over {2, 3} still yields recursion-unsafe "realized" programs (CCV+TXHASH, TXHASHX, INTRO64, CAT+CSFS); liveness checked at `in = 3` only; one cell (TXHASHX `spend_limit`) flips with wider amounts; EXP-025 cannot detect this | **CONFIRMED (major)** | formal-model.md:58-72, 133; campaign3.py:26, 337-343, 371-373, 392; capability-matrix.md:52-56 |
| A2 | Uniform semantics applied to non-recursive CTV/TXHASH cells gives false `n` | **CONFIRMED** | formal-model.md:65-72; capability-matrix.md:44-49 |
| A3 | State-data domain closed by construction; `NEXT` trusted | PLAUSIBLE | model.py:96 |
| B1 | TXHASH lacks input prevout values; flips four exact cells; L5 non-exactness and H18-uniform depend on it | **CONFIRMED (major)** | formal-model.md:91; primitives.py:157-178; separation-results.md:131-141 |
| B2 | TXHASH `n_in = k` and negations; CTV `n_in = 2`; "cannot negate" overstated | PLAUSIBLE | formal-model.md:79 |
| B3 | CCV `*` = any P2TR, not ANY | PLAUSIBLE | primitives.py `ccv_eval` |
| B4 | CCV amount semantics and missing sequences | OK (no cell changes) | primitives.py:72-143 |
| B5 | Atoms single-scope | OK | t3_scope.py |
| C1 | R1, `bad()`, `minimize()`, CEGIS termination and soundness | OK | realize.py |
| C2 | Recheck shares atoms and predicate; `accepts_self` path validates against {2, 3} only | PLAUSIBLE | realize.py:201-250; campaign3.py:64-67 |
| C3 | Cache key omits `B` for `rate_limit` | CONFIRMED (latent) | realize.py:126; policies.py:105-106 |
| C4 | CLI defaults to instance semantics | CONFIRMED (minor) | cli.py:71 |
| D1 | L1 general safe+live statement false | CONFIRMED (statement) | separation-results.md:41-46 |
| D2 | L2, L3, L6 | OK | — |
| D4 | L4 false at `B = 0`; holds for `B ≥ 1` even with ≤ 5 checks under BIP pseudocode; single-input scope | **CONFIRMED** (B = 0) / OK | separation-results.md:83-85, 103-104 |
| D5 | L5 safety OK; "not exact" unsupported for real TXHASH | OK / **CONFIRMED** | separation-results.md:115-141 |
| E | Parametric claims rest on finite programs; vocabulary-relative negatives presented as general | **CONFIRMED** | formal-model.md:133; ccv-comparison.md §5; capability-matrix.md §2 |
