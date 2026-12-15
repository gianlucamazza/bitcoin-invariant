# Trace-level (protocol) synthesis for temporal invariants — cycle 4

Status: cycle 4, 2026-12-15.
- Hypotheses H23–H29 were pre-registered in `79f4916`, before any of this code existed.
- Code: `src/bitcoin_invariant/protocol/`, `src/bitcoin_invariant/lowering/`, and the oracles
  `oracle/trace_oracle.py` and `oracle/trace_smt.py`.
- Experiments: EXP-027..033.

**Scope, stated up front** (from `research/reviews/cycle-4-novelty-gate.md`):
- The search space is *leaf sets for one covenant coin lineage*, not arbitrary transaction graphs.
- Liveness is checked against **one fixed honest trace**.
- The atoms are the hand-modelled cycle-3 vocabulary, including its Unverified assumptions.
- "None within bounds" is bounded verification relative to that vocabulary and those bounds.
- The pairing with Lean theorems is a separate argument, made by hand, not an automatic mechanism.
- The underlying methods are known: version-space / FCA closure (R1), most-permissive strategies
  for safety games, and minimal-set enumeration under a monotone predicate.

## 1. Trace model

**State and adversary.**
- One covenant coin of `A0` units is created at height 0.
- An adversary holding the hot key repeatedly spends any live covenant coin at a non-decreasing
  height. Several spends per block are allowed, including same-block chains.
- Each spend is a cycle-3 `Ctx`:
  - `age = height − created` (BIP 68 height form);
  - `signers = {hot}`, `extra_in = 0`, data 0;
  - ≤ 2 outputs, with programs SELF / ANY / HOT.
- SELF outputs of positive value become new covenant coins created at that height.
- A spend's withdrawal is `outflow = in − Σ SELF`. Fees count as withdrawn.

**Bounds.**
- Horizon `H`: heights `0..H−1`.
- At most `k` spends.
- Two adversary models:
  - *lineage*: ≤ 1 SELF output per spend, which is T8's `Lineage` hypothesis;
  - *split*: any number of SELF outputs.

**Specifications.**
- `Window(W, L)`: in every `W` consecutive heights, total outflow ≤ L.
- `Calendar(P, L)`: total outflow ≤ L in every period `[jP, (j+1)P)`.
- Liveness: every step of a given honest trace is accepted.

**Checker** (`protocol/trace.py`).
- Exhaustive depth-first search with memoisation on (coins, last height, spends left, window
  log trimmed to the relevant suffix).
- Window maxima are attained by windows ending at a spend height; this is the argument behind
  checking only at spend heights.
- The checker returns a violating trace, or none *within the bounds*.

**Independent checks.**
- `oracle/trace_oracle.py`: breadth-first search over full histories, with limits checked from
  their definitions, and its own move enumeration.
- `oracle/trace_smt.py`: a Z3 encoding where each spend picks an accepted context and a parent
  coin, with no search code shared.

## 2. Default parameters
- `D = 2`, `B = L = 1`, `A0 = 3`, `H = 8`, `k = 4`.
- Honest window trace: withdraw `B` to ANY at heights 2, 4, 6, keeping the rest in one SELF output.
- Sentinel model for every found program: `H + 2D = 12`, `k + 2 = 6`.

## 3. Lemma R1-T and the decision procedure (formal proof, relative to the model)

Notation:
- `Acc(P)` is the set of spends a program accepts.
- `Safe(S)` means: no trace within the bounds, all of whose spends are in `S`, violates the spec.
- `c_1..c_n` are the honest spends.
- For a spend `c`, `Max_e(c)` is the set of non-exclusive atoms true at `c` plus one exclusive
  (CCV) atom `e` true at `c`. If no exclusive atom is true at `c`, it is just the non-exclusive
  atoms.

**Lemma R1-T.** A safe+live program over the vocabulary exists iff some choice
`σ = (e_1, …, e_n)` makes `P_σ = {Max_{e_i}(c_i)}` safe.

*Proof.*
- (⇐) `P_σ` accepts each `c_i`, because every atom of `Max_{e_i}(c_i)` is true at `c_i`. It is
  safe by assumption.
- (⇒) Let `P` be safe and live.
  1. For each `i`, some leaf `ℓ_i ∈ P` accepts `c_i`. Its atoms are true at `c_i`, and it
     contains at most one exclusive atom.
  2. Choose `e_i` as that atom if there is one, otherwise any exclusive atom true at `c_i` (if
     any). Then `atoms(ℓ_i) ⊆ Max_{e_i}(c_i)`.
  3. A conjunction with more conjuncts accepts fewer spends, so
     `Acc(P_σ) ⊆ ⋃ Acc(ℓ_i) ⊆ Acc(P)`.
  4. `Safe` is downward closed: a trace over a subset is a trace over the superset. Hence
     `P_σ` is safe. ∎

**Nogoods.**
- Suppose `P_σ` has a violating trace `τ`, and each spend of `τ` is accepted by a leaf from a
  set `S` of honest indices.
- Every `σ'` with `σ'_i = σ_i` for `i ∈ S` contains those leaves, so it also accepts `τ` and is
  unsafe.
- Skipping such `σ'` therefore loses no solution.
- The search over `σ` is complete for the vocabulary and the bounds, and terminates because the
  choices are finite.

**Labels.** Lemma R1-T is a *formal proof* (paper), relative to the model. Each "found" and
"none within bounds" is *bounded verification*.

## 4. Lifting to an unbounded result (T8 schema)

`protocol/lift.py` checks, syntactically, that every leaf has a *proved* per-spend outflow
bound `b ≤ B`. The recognised bounds are:
- the `INTRO64.outflow≤b` atom;
- the L5 pattern: CCV deduct on `o₁` then default on `o₀` (SELF), plus `TXHASH.amt[1]=b`;
- the single CCV default `o₀` SELF, which gives `b = 0`.

It also checks that every leaf with `b > 0` requires `older(d)` with `d ≥ D`.

**Glue argument (paper).** In the lineage model, the withdrawing spends of a trace form a
subsequence. Consecutive members are at least `D` apart in height, because a zero-outflow spend
only restarts the age. Applying `T8_clock` (Lean, mechanically verified) to that subsequence
gives `≤ B` in every `D`-window, for every horizon.

So the label for a schema-conforming program is "unbounded: Lean `T8_clock` + paper glue". It is
not "mechanically verified".

## 5. Results

### EXP-027 (H23): checker correctness — supported
- For `P_T8 = sig(hot) ∧ older(2) ∧ INTRO64.outflow≤1`, the maximum window outflow over all
  bounded traces equals `min(A0, B·⌈min(W, H−D)/D⌉)` for W = 1..5: values 1, 1, 2, 2, 3.
- `temporal/windows.max_window_sum` and `calendar_max` give the same values on the witness
  traces.
- The independent oracle agrees on all 24 (program × model × spec) cases. These include
  fragmentation under the split model.

### EXP-028 (H24): sliding window, lineage model — cells supported; T8-schema part falsified

| Primitive set | Outcome |
|---|---|
| E0 tapscript, E2 +CTV, E3 +TXHASH, E4 +CCV, E4 +CCV+CTV, E6 +EXPIRY | none within bounds |
| {SIG, CLTV, CCV, TXHASH} (no CSV) | none within bounds: 1,540 candidate choices, each refuted (T6a: absolute locks let a stage be delayed and caught up) |
| E4 +CCV+TXHASH, E5 +INTRO64 | found |
| E3 +TXHASHX\*, E5 +CAT+CSFS\* | found (not predicted; Unverified modelling assumptions) |

- **Falsified part.** After greedy minimization in the sentinel model, the programs are valid
  but **instance-specific**, not T8-shaped. The INTRO64 program is:
  `{out[0]=SELF/same ∧ amt[0]≥2}`, `{older(2) ∧ outflow≤1}`, `{older(2) ∧ amt[1]≤1 ∧ amt[1]≥in}`.
  - The first leaf allows an immediate withdrawal of 1 from the initial 3.
  - It is safe only because `A0` is fixed.
  - The sentinel extends `H` and `k`, but not `A0`, so it cannot detect this.
  - This is the same over-fitting seen in cycle 3 (EXP-025), now at trace level.
- SIG is dropped by minimization. Authorization is orthogonal to the window invariant.

### EXP-029 (H26): calendar reset — supported
- Exact-reset liveness (withdraw `B` at heights `P−1` and `P`): **none within bounds for all ten**
  cycle-3 rows. This agrees with C-cal, the independent theorem: lower-bound locks are closed
  under shifting.
- It is found only when the hypothetical EXPIRY is added to INTRO64 or to CCV + TXHASH.
- The safety-only calendar (spaced honest trace) is found with {CSV, CCV, TXHASH} and
  {CSV, INTRO64} (`T8_calendar_safety`).

### EXP-030 (H25): fragmentation — supported
- (a) Counterexample to the per-coin cap that allows splitting:
  - `3 → [SELF:2]` at height 2;
  - `2 → [SELF:1, SELF:1]` at height 4;
  - each `1`-coin then withdraws 1 at height 6: 2 > B in one block.
- (b) With honest withdrawals to ANY: **none within bounds** for {CSV, CCV, TXHASH} (3,332
  choices refuted) and for {CSV, INTRO64}. The vocabulary has no atom that forbids a second SELF
  output. This is a statement about the model, which under-approximates TXHASH (no negated
  atoms).
- (c) With withdrawals pinned to the fixed program HOT: **found** for all four sets. Pinning the
  destination serializes the lineage.

### EXP-031 (H27): minimal primitive sets — supported
- 160 subsets of {SIG, CLTV, CSV, CTV, TXHASH, CCV, INTRO64, EXPIRY} decided (monotone pruning).
- The inclusion-minimal sets realizing Window(2,1) safe+live are exactly the four predicted:
  {CSV, CCV, TXHASH}, {CSV, INTRO64}, {CLTV, EXPIRY, CCV, TXHASH}, {CLTV, EXPIRY, INTRO64}.
- SIG is in none of them: authorization is orthogonal to the window invariant.
- This is *selection* from a fixed, hand-modelled catalog, relative to the bounds; not discovery of
  new primitives, and not a statement about real covenant proposals beyond their modelled atoms.

### EXP-032 (H28): regtest differential test — supported
- Bitcoin Core v32.1.0 (`/Satoshi:32.1.0/`), isolated regtest, synthetic keys.
- 15 boundary spends (signature, wrong key, `older(3)` age/nSequence combinations, `after(n)`
  around the height boundary, non-final lock times, combined leaves): **0 mismatches** with the
  model; every address equals Bitcoin Core's descriptor address; every accepted spend was mined.
- B'SST (commit `150e603`, no Z3) reports CHECKSIG / CLTV(n−1) / CSV(n), consistent with the
  lowering. With Z3 it did not finish within 300 s per leaf.
- Label: empirical observation (differential testing), not a proof of the lowering.

### EXP-033 (H29): independent SMT encoding — supported
- 38 programs recorded by EXP-027..030 (found, minimized and last rejected candidates) re-decided
  by the Z3 encoding: **0 disagreements** with the checker.

### Exploratory (not pre-registered)
An amount-uniform minimization (safety required for A0 ∈ {3, 4, 5}) was started to see whether
T8-shaped programs reappear. It is not a result of this cycle; see `ROADMAP.md`.

## 6. Lowering of deployed-opcode leaves (EXP-032)

| Model atom | Tapscript | Rule checked |
|---|---|---|
| `sig(k)` | `<k> CHECKSIG` / `<k> CHECKSIGVERIFY` | BIP 340/341/342 |
| `older(n)` | `<n> CHECKSEQUENCEVERIFY` | BIP 68 + 112: valid iff `n ≤ nSequence ≤ age` |
| `after(n)` | `<n−1> CHECKLOCKTIMEVERIFY` | BIP 65 + IsFinalTx: valid iff `n−1 ≤ nLockTime < height` |

- `after(n)` uses the model's earliest-inclusion-height convention (Lean `minHeight = nLockTime + 1`).
- Leaves follow the Miniscript `and_v(v:pk(K), …)` layout, so addresses can be compared with
  Bitcoin Core descriptors.
- Signing is stdlib only: BIP 340 (test vector 0 reproduced) and the BIP 341 script-path sighash.
- Covenant atoms are not lowered: none of them is deployed.
