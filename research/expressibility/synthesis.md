# Bounded synthesis engine (cycle 3)

Code: `src/bitcoin_invariant/expressibility/realize.py`. CLI: `invariant synthesize | counterexample | classify | compare | benchmark`.
Prior art and design rationale: `research/prior-art/program-synthesis.md`.

## 1. Inputs and outputs

**Inputs:**
- a policy `(P, L)` from the policy language;
- a primitive set, i.e. its atom vocabulary;
- a bounded transaction model (a `UniverseConfig`);
- a mode: `exact` or `safe_live`.

**Outcomes.** These are the four outcomes the charter asks for:

| Outcome | Meaning | Evidence attached |
|---|---|---|
| `realized` | construction found | the program (leaves), estimated cost, independent re-check (`unsafe = 0`, `missed = 0`) |
| `none_in_model` | no program exists **in this finite model and vocabulary** | certificate: a target context `c`, and for each leaf variant an indistinguishable `c′ ∉ P` |
| general impossibility | established **only** by a parametric proof | `separation-results.md` L1–L6; never inferred from `none_in_model` |
| `unknown` | CEGIS iteration budget exhausted | iteration count |

Because Lemma R1 makes the finite-model decision complete, `none_in_model` is a *proof for the
finite model*. It is not a proof for Bitcoin. A universe that is too small can hide a
construction (more outputs, larger amounts). It can also hide an attack, which is the more
common case: EXP-025 measures this.

## 2. Methods

1. **Complete decision** (Lemma R1, `Engine.decide`/`solve`). For each target context, check
   whether its maximal conjunction is safe. This is fast because the universe factors as
   outer × inner and every atom is a bitmask over one factor. Unsafe outer indices are
   precomputed for each inner cone.
2. **Construction and minimization.**
   - Each uncovered target gets its maximal leaf. Atoms are then dropped greedily, most
     expensive first, while the leaf stays safe. The result is *irredundant*, not provably
     minimum.
   - Leaves are chosen by greedy cover, so reported leaf counts and costs are **upper bounds**.
3. **CEGIS** (`cegis`).
   - Start from one positive example. Propose maximal leaves consistent with the known negatives.
   - Ask the full-universe verifier for a counterexample: an unsafe acceptance becomes a
     negative, a missed target becomes a positive.
   - If a positive cannot be separated from the known negatives, the indistinguishability
     certificate settles non-realizability.
   - EXP-023 measures agreement with method 1 and the number of examples needed.
4. **Independent re-check** (`Engine.recheck`). Every synthesized program is evaluated directly,
   atom by atom, on every context. No bitmasks are used, so the decision code is not reused.
5. **Cross-universe validation** (EXP-025). Programs are re-evaluated by atom *name* in a
   larger universe against the independent oracle (`oracle/policy_oracle.py`).

Methods explored but not used, and why:
- **Enumerative search over leaf trees**: subsumed by R1. Enumerating up to size 2 serves only as
  a test oracle (`tests/unit/test_expressibility.py`).
- **SMT / Z3**: unnecessary for the finite boolean model. Kept for the cycle-2 bounded checks.
- **Symbolic execution of real Script bytes**: out of scope for cycle 3. The atoms abstract
  opcode sequences, and no byte-level script is generated or executed. The gap is stated in
  `capability-matrix.md` §4.

## 3. Limits

- The vocabulary is hand-written from the BIPs, with two **Unverified** assumptions (TXHASHX,
  INTRO64 tweak).
- The program class is assert-only conjunctions. Scripts with internal branching on witness
  data are equivalent to several leaves, so this loses nothing for assert-only checks. Branching
  on *introspected* values is captured only through E5 comparison atoms.
- Costs are estimates.
