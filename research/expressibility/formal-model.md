# Formal model of Bitcoin spending-condition expressibility (cycle 3)

Status: definitions plus a reference implementation (`src/bitcoin_invariant/expressibility/`).
Every result built on this model is a statement **about this model**. How faithful the model is
to Bitcoin is argued in §3 and listed as assumptions in §6.

## 1. Question

Given an invariant or policy `P` over spends of a covenant instance and a set `F` of consensus
primitives, can some Script program built from `F` enforce `P`?
- **Exact realization:** it accepts exactly `P`.
- **Safety plus liveness:** it accepts only `P`, and accepts every transaction the honest owner
  needs.

A minimal primitive set for `P` is a set `F` that realizes `P` while no proper subset of `F` does.

## 2. Spend contexts

### 2.1 Contexts

A context `c` describes one transaction that spends the covenant input. Its fields:

| field | meaning | controlled by |
|---|---|---|
| `in_amt` | value of the covenant input | creator (instance) |
| `in_data` | state committed in the covenant output (CCV data) | previous step |
| `age` | blocks since the covenant input confirmed (BIP 68) | spender (by waiting) |
| `height` | height of the including block | spender (by waiting) |
| `signers` | keys with valid signatures (adversary: `hot` only) | spender |
| `extra_in` | value of one extra, adversary-owned input (0 = none) | spender |
| `outs` | list of `(amount, program, data)` | spender |

Output programs:
- `SELF`: the same covenant program, with any state `data`.
- `NEXT`: a fixed next-stage covenant.
- `COLD` / `HOT`: fixed scripts known at creation.
- `ANY`: any script chosen at spend time.

Fees are exogenous: `Σ amounts ≤ in_amt + extra_in`.

### 2.2 Finite universes

`UniverseConfig` bounds every dimension:
- amounts;
- at most `max_outs` outputs;
- state values;
- two ages and two heights;
- three signer sets;
- extra input values.

A universe factors as **outer** × **inner**:
- **outer** = (outputs, extra input, input amount, input state);
- **inner** = (age, height, signers).

Every modelled atom reads only one of the two factors (§3). That is a property of the primitives,
and the decision procedure exploits it.

### 2.3 Instance semantics and uniform semantics

- **Instance semantics** fixes `in_amt`. The program is compiled for a known amount, as a CTV
  template is.
- **Uniform semantics** lets `in_amt` range over several values, and a program must be correct
  for all of them.

Uniform semantics is **required** for any program that is *meant to* recreate itself through a `SELF`
output: the successor runs *the same program* with a different amount. A program that pins the
successor amount to a constant is correct for one step and wrong for the next.

*Qualification (v2 re-review, F4).* The primary semantics uses instance semantics for
`sweep_cold` and `vault`. Some of their programs also accept SELF outputs, and EXP-021's sampled
validation shows those programs unsafe at other amounts (93–1460 of 20,000 samples). This is
expected, because those policies are not recursive. It is nevertheless reported here, because
such a program must not be deployed at an amount it was not compiled for.

*Scope (F8).* "Complete decision procedure" means complete *for the modelled atom vocabulary*.
The CCV vocabulary covers a subset of BIP 443 leaf shapes, at most two checks. No negative
result in `separation-results.md` relies on this completeness; those results are proved
separately.

*INTRO64 (F9).* The atom `outflow ≤ a` sums over every SELF output. A script would need a loop
over outputs to compute that sum, and no script construction for it is given here. The E5
"exact" results therefore assume such a sum is computable in script. This is a modelling
assumption.

This distinction was *discovered while running cycle 3*. The first matrix run used instance
semantics only, and it accepted such programs; see the journal for 2026-12-15 and
`capability-matrix.md` §3. **Primary semantics (v2, after the independent review).**
- Uniform over amounts {1, 2, 3, 4} for the recursive policies (`conserve`, `spend_limit`,
  `rate_limit`, `state_step`, `attenuate`).
- Instance semantics (amount 3) for the non-recursive ones.
- Honest witnesses are required at *every* amount of the universe.
- Every realized program that can create SELF outputs is also validated on 20,000 sampled
  contexts with amounts 1..6.

Version 1 used amounts {2, 3} and one honest amount. The review found recursion-unsafe programs
that survived those bounds (e.g. a TXHASH equality with the constant 2 standing in for "in − B").
Uniform semantics remains a *finite* approximation of "all amounts": a program can only be
trusted beyond the amounts checked if its constants are amount-relative, as in the paper
constructions.

## 3. Primitive families as atom vocabularies

An **atom** is a predicate on contexts that one tapscript leaf can assert. Bitcoin checks are
assert-only:
- `CHECKSIGVERIFY`, `CLTV`, `CSV`, `CTV` and `CCV` fail or continue;
- the adversary can always supply an empty signature, so a script cannot usefully negate a check.

Qualification (review): hash *inequality* can be checked with `EQUAL NOT`. TXHASH and
introspection results can therefore be negated, while CSV, CLTV, CTV and CCV cannot. The model
does not include negated atoms, which under-approximates TXHASH and E5 (cells may read "n" too
often), never over-approximates them. For the same reason it does not model:
- CTV templates that commit to 2 inputs (a fee input);
- the restriction that CCV's `*` key admits only taproot outputs, which slightly overstates
  withdrawal liveness.

A **program** is therefore a set of leaves (a taproot tree), and each leaf is a conjunction of
atoms. A context is accepted iff some leaf has all its atoms true. Costs are *estimated* leaf
bytes.

| Family | E-class | Atoms modelled | Source and faithfulness |
|---|---|---|---|
| SIG | E0 | `sig(hot)`, `sig(cold)` | BIP 340/342. An adversary signature constrains nothing about outputs. |
| CLTV | E0 | `after(n)`: `height ≥ n` | BIP 65, using earliest-admissible-height convention (Lean SPEC §1) |
| CSV | E0 | `older(n)`: `age ≥ n` | BIP 68/112 |
| CTV | E2 | `ctv[t]`: exact output list `t` over fixed programs, one input | BIP 119. Templates commit outputs, output count and input count. **No SELF** (hash cycle). |
| TXHASH | E3 | `n_in = 1`, `n_out = k`, `in_value = a`, `in1_value = a` (prevout values), `amt[i] = a`, `prog[i] = P` for fixed `P` | BIP 346: equality of selected-field hashes with constants. Input values were added in v2 after the review (`TXFS_INPUTS_PREV_VALUES`). |
| TXHASHX* | E3 | TXHASH plus `prog[i] = SELF/same` and `amt[i] = in` | assumes current-input and output field hashes are comparable. **Unverified** (ref-impl serialization not read). |
| CCV | E4 | whole per-leaf CCV programs (1–2 checks, modes ignore/default/deduct, `*` = witness key), `ccv.in_data = d` | BIP 443 amount semantics as reviewed in `research/reviews/ccv-amount-review.md`. At most one CCV atom per leaf, because checks interact through the residual. |
| INTRO64 | E5 | output program/state, `amt[i] ≤ a`, `≥ a`, `≥ in`, `outflow ≤ a`, counts | Elements-style introspection plus 64-bit arithmetic (not Bitcoin). SELF with *new* state assumes a key-tweak opcode (**Unverified**). |
| CATCSFS* | E5 | as INTRO64, but SELF only with the *same* state | modelling claim: sighash reconstruction plus limb arithmetic. Not checked as a script (`capability-matrix.md` §4). |
| EXPIRY | E6 | `before(n)`: `height < n` | hypothetical; no such Bitcoin primitive |

E-classes from the charter, and how each is treated:
- **E1** (finite presigned transaction trees) is not a separate vocabulary. A presigned
  `SIGHASH_ALL` signature by a deleted key is observationally a CTV template that also commits to
  input amounts. It is classified with E2 under the extra assumption `[SETUP]` (key deletion).
- **APO** (BIP 118) covenants via a known key are classified with E2 from the literature
  (`research/prior-art/script-expressibility.md`), not by computation.
- **OP_VAULT** (BIP 345) is classified as a special case of E4 from the literature (O'Beirne's
  claim, as recorded there).
- **Simplicity** is outside the model: it expresses any finitary function (Coq-checked,
  `script-expressibility.md`), so within a single spend it subsumes every column. Recursion and
  state are still bounded by its own introspection jets, which were not reviewed here.

## 4. Realization

- `Acc(Π)` is the set of contexts accepted by program `Π`.
- A policy is a pair `(P, L)`: `P` is the allowed set and `L ⊆ P` is the finite honest set.
- **Exact:** `Acc(Π) = P`.
- **Safe+live:** `Acc(Π) ⊆ P` and `L ⊆ Acc(Π)`.

Safety is about the adversary. Liveness and availability are about the honest owner. They are
reported separately because a family can be safe+live without being exact: CTV realizes
`sweep_cold` safe+live, but not exactly.

Exact realization and safe+live realization are **finite-universe** notions. Statements about
unbounded Bitcoin come only from the parametric proofs in `separation-results.md`.

## 5. Multi-transaction properties

Window bounds, renewal and lineage are not single-context policies. They follow from per-step
policies through the mechanically verified theorems:
- T8 / T8′ (`rate_limit` is one step of the T8 lineage);
- T7 (renewal);

(`formal/lean/SPEC.md`).

The composition argument: a covenant that realizes the per-step policy *for every amount*
(uniform semantics) forces every execution to satisfy the Lean step hypotheses. Hence the Lean
bound holds. This composition is on paper (*proof sketch*). The per-step realization is computed
in the finite model.

## 6. Modelling assumptions (complete list)

1. One covenant input per transaction (no aggregation across covenant inputs). CCV's
   cross-input aggregation is therefore not exercised. Lineage multiplication across copies is
   discussed in `capability-matrix.md` §5.
2. At most `max_outs` outputs in the finite universe. Universe parameters bound everything else.
3. The adversary holds the hot key and nothing else; the cold key is honest.
4. Atom semantics as in §3, including the two **Unverified** assumptions (TXHASHX
   comparability, INTRO64 tweak).
5. Costs are estimates, not measured script sizes.
6. The key path is unspendable (NUMS). Otherwise every covenant is bypassed.
7. No reorgs; no fee or anchor paths that skip the covenant.
