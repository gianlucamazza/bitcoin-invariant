# Covenant capability matrix (cycle 3)

Source: EXP-021 (`research/results/EXP-021/result.json`), the paper proofs in
`separation-results.md`, and the literature in `research/prior-art/script-expressibility.md`.

## Reading guide

Charter categories, and how each is labelled here:

| Category | Label |
|---|---|
| constructively realizable | **C**: a program was found and re-checked, or a construction is proved |
| realizable under additional assumptions | **A[…]**: assumption named |
| finite horizon only | **F** |
| formally impossible under the model | **I**: a paper proof (L1–L6) |
| unknown | **?** |

A finite-model negative with no paper proof is reported as **n (model)**. It is *not* "I".

## 1. Computed matrix — primary semantics (v2)

Cells are `exact / safe+live`, written Y or n, in the finite model with ≤ 2 outputs and one
covenant input.
- The recursive policies (`attenuate`, `conserve`, `rate_limit`, `spend_limit`, `state_step`)
  use uniform semantics over amounts {1..4}, with honest witnesses at every amount.
- All other policies use instance semantics (amount 3).
- Source: EXP-021 v2, `primary_table_exact_safe_live`.

| Set | attenuate | auth | auth_after | conserve | expiry | multisig | rate_limit | single_input | spend_limit | state_step | sweep_cold | vault |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E0 tapscript | nn | YY | YY | nn | nn | YY | nn | nn | nn | nn | nn | nn |
| E2 +CTV | nn | YY | YY | nn | nn | YY | nn | nY | nn | nn | nY | nY |
| E3 +TXHASH | nn | YY | YY | nn | nn | YY | nn | YY | nn | nn | YY | YY |
| E3 +TXHASHX* | nn | YY | YY | nY† | nn | YY | nY† | YY | nY† | nn | YY | YY |
| E4 +CCV | YY | YY | YY | YY | nn | YY | nn | nn | nn | YY† | YY | YY |
| E4 +CCV+CTV | YY | YY | YY | YY | nn | YY | nn | nY | nn | YY† | YY | YY |
| E4 +CCV+TXHASH | YY | YY | YY | YY | nn | YY | Y†Y† | YY | Y†Y† | YY† | YY | YY |
| E5 +CAT+CSFS* | Y†Y† | YY | YY | YY | nn | YY | YY | YY | YY | nn | YY | YY |
| E5 +INTRO64 | Y†Y† | YY | YY | YY | nn | YY | YY | YY | YY | YY | YY | YY |
| E6 +EXPIRY | nn | YY | YY | nn | YY | YY | nn | nn | nn | nn | nn | nn |

`*` marks a modelling assumption that was **not** verified against a specification
(`formal-model.md` §3).

`†` marks a synthesized program that is **unsafe outside the synthesis universe**. EXP-025 v2
found 14 such programs; 7 of them were also flagged by EXP-021's sampled amount validation. The
other 7 fail on output count or state value, not amount. The cause is a boundary artefact:
- The leaf `TXHASH.amt[0]=3 ∧ SELF ∧ sig(hot)` is safe while the largest covenant amount is 4,
  because outflow ≤ 1.
- At `in = 5`, the same leaf lets outflow reach 2.

For CCV + TXHASH safe+live, the cell remains **constructively realizable** through the general
L5 construction, which is proved for every amount. The synthesized program is not that
construction. For the *exact* cells, no general construction is known (conjecture C-L5): the
finite-model programs enumerate input values.

Prediction checks against H17:
- Instance semantics: 47/48. The miss is CAT+CSFS `state_step`, which fails after the
  refinement to "no tweak arithmetic".
- Uniform semantics: 45/48. The extra misses are CTV `sweep_cold` / `vault`, which are
  per-instance by nature; that is why primary semantics uses instance for non-recursive policies.

The v1 matrix, with amounts {2, 3} and no TXHASH input values, is in
`research/experiments/cycle3-v1/EXP-021.md`.

## 2. Classification per target (charter list)

| Target | Rate limit / spend limit | Vault (unvault + recovery) | Value conservation / mandatory successor | State machine / attenuation | Tx-wide (`n_in = 1`) | Expiry | Evidence |
|---|---|---|---|---|---|---|---|
| Deployed Script (tapscript) | **I** | **I** | **I** | **I** | **I** | **I** | L1, L2 |
| Taproot / Miniscript | same as above. Miniscript compiles a subset of tapscript, so it adds nothing to expressibility. | | | | | | L1, L2; Miniscript compiler is not complete (program-synthesis prior art) |
| Presigned trees (E1) | **F + A[SETUP]**: enumerate amounts and steps | **A[SETUP]** | **F + A[SETUP]** | **F + A[SETUP]** | **A[SETUP]** (SIGHASH_ALL commits inputs) | **I** | observational equivalence to CTV + key deletion |
| CTV | **F**: NEXT-stage chains, no SELF (L3) | **C** safe+live (exact: n) | **F** | **F** | **C** safe+live | **I** | EXP-021, L3 (sketch), L2 |
| CCV | **I** for an absolute cap (L4); the spacing part is C (T8 lineage) | **C** safe+live; exact in finite model only | **C** safe+live (one-leaf construction, L6); exact in finite model only | finite model only: `state_step` safe+live program unsafe outside it (EXP-025); `attenuate` exact in finite model | **n (model)**, **I** by the L1-style extra-input argument | **I** | EXP-021, L4, L6, L2 |
| TXHASH (with input values) | **n (model)** | **C** exact per instance | **n (model)** | **n (model)** | **C** exact | **I** | EXP-021 v2 |
| CCV + TXHASH | **C** safe+live (L5, general); exact: finite-model only, by enumerating input values; general exactness is open (conjecture C-L5) | as CCV | as CCV | as CCV | **C** exact per instance | **I** | EXP-021 v2, L5 |
| CAT (alone) | **?** (not modelled separately) | **?** | **?** | **?** | **?** | **I** | ColliderScript-style constructions are Unverified |
| CSFS (alone) | not a covenant; behaves as an oracle signature | | | | | **I** | literature |
| CAT + CSFS | **A[construction]**: modelled as E5 | **A** | **A** | **A**; state change n (model) | **A** | **I** | CATCSFS\* modelling claim; Liu et al. preprint covers CTV emulation only |
| APO (BIP 118) | **F** | **C/A** (CTV-like) | **F** | **F** | **C** | **I** | literature, not computed |
| OP_VAULT (BIP 345) | **I** for an amount cap; spacing C | **C** (purpose-built) | partial | **n** | **?** | **I** | literature: CCV generalizes OP_VAULT |
| Simplicity | **C** within a spend: any finitary function | **C** | **C** | **C** | **C** | **I** unless the chain exposes an upper time bound | Coq theorem (literature); recursion via its introspection jets not reviewed |
| Elements-style introspection (INTRO64) | **C** exact, assuming the multi-output sum is computable in script (`formal-model.md`, F9) | **C** | **C** | state machine: finite model; attenuate: **unsafe** outside the finite model (EXP-025) | **C** | **I** | EXP-021 |
| Hypothetical EXPIRY | — | — | — | — | — | **C** | L2 |

Rows CAT alone, CSFS alone, APO, OP_VAULT and Simplicity are classified from the literature only.
They are **not computed** in this model, and their cells must be read as such.

## 3. Generalization caveat (EXP-025 v2)

EXP-025 v2 re-validated all 147 primary programs, in both modes, against the independent
oracle in larger universes:
- recursive policies: amounts 1..5;
- all policies: 3 outputs, states 0..2, extra inputs 0..2.

**Outcome.**
- 38 programs disagree somewhere. Of these, 14 are **unsafe**:
  - TXHASHX `conserve`, `rate_limit` and `spend_limit`;
  - CCV + TXHASH `rate_limit` and `spend_limit`, both modes;
  - CCV / CCV+CTV / CCV+TXHASH `state_step` safe+live;
  - INTRO64 and CAT+CSFS `attenuate`.
- Every disagreement is explained by a universe parameter: amount, state value, output count or
  extra input. This meets the H21 criterion.
- Caveat (v2 re-review, F5): the classifier reports UNEXPLAINED only for a context *inside* the
  synthesis universe, which can only happen through an engine bug. H21 is therefore a weak test.
  It checks the engine's consistency, not the generality of its programs.

**Reading.**
- Finite-model *constructions* are bounded evidence. They over-fit the universe: they drop guards
  that are vacuous inside it.
- Only the paper constructions are general:
  - L5 for CCV + TXHASH safe+live;
  - the single INTRO64 atom `outflow ≤ B`;
  - the single CCV atom `default(o₀, SELF)` for `conserve`, which is **safe+live only, not
    exact** (v2 re-review, F1).
- A remedy for future versions: check safety over a *sentinel* universe that is larger than the
  target universe.

## 4. What is not modelled

- No byte-level scripts are generated or executed, and costs are estimates.
- Each atom stands for an opcode sequence whose existence is argued from the BIP text, not
  tested on regtest.
- A cross-check of each atom against Bitcoin Inquisition or Core implementations is future work.
- One covenant input per transaction: CCV's cross-input aggregation is not exercised.

## 5. Lineage multiplication (CCV review qualification)

Per-lineage spacing (T8) bounds each lineage separately. A hot key can send the withdrawal into a
fresh vault copy, which starts a new lineage. That copy holds already-withdrawn value, so the
value-at-risk bound per window is unchanged. Throughput statements, however, are per lineage.
