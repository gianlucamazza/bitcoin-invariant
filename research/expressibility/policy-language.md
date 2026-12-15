# Policy language and operational semantics (cycle 3)

Status: a small language with a denotational semantics (a set of contexts) and an operational
semantics (a transition system over UTXO states). The catalog is executable
(`src/bitcoin_invariant/expressibility/policies.py`). An independently written oracle
(`src/bitcoin_invariant/oracle/policy_oracle.py`) agreed with the catalog on every context
(EXP-019).

## 1. Syntax

```
φ ::= auth(k)                     -- signature by key k
    | age ≥ n | height ≥ n        -- relative / absolute time (lower bounds)
    | height < n                  -- expiration (upper bound; not available in Bitcoin)
    | n_in = 1                    -- transaction-wide predicate: no other inputs
    | value(Q) ≥ e                -- value sent to outputs with program class Q
    | outflow ≤ e                 -- value leaving the SELF lineage (spending limit)
    | state(SELF) ∈ S             -- state transition / capability attenuation
    | φ ∧ φ | φ ∨ φ
e ::= in | c | in − c             -- input amount, constants
Q ::= SELF[d] | NEXT | COLD | HOT | ANY
```

Coverage of the charter's requirements:

| Requirement | Construct |
|---|---|
| authorization, threshold | `auth(k)`; `auth(hot) ∧ auth(cold)` (k-of-n as a disjunction of conjunctions) |
| absolute / relative time | `height ≥ n`, `age ≥ n` |
| expiration | `height < n` |
| output restrictions | `value(Q) ≥ e`, with Q naming the allowed programs |
| value conservation | `value(SELF) ≥ in` |
| resource conservation | per-domain conservation is the cycle-1 validator (I1/I8), **not** a Script-level construct; Script sees only BTC amounts |
| spending limits | `outflow ≤ B` |
| renewable budgets | per-step `outflow ≤ B ∧ age ≥ D` + lineage, composed with Lean T7/T8 (§4) |
| state transitions | `in_data = d ∧ value(SELF[d′]) ≥ in` |
| capability attenuation | `value(SELF[≤ in_data]) ≥ in` |
| mandatory successors | `value(SELF) ≥ …` or `value(NEXT) ≥ in` |
| transaction-wide predicates | `n_in = 1` (more require E5 introspection) |
| historical predicates | only through state carried in `data` (no primitive reads history; §5) |

## 2. Denotational semantics

`⟦φ⟧ ⊆ Ctx` is defined pointwise over the context fields of `formal-model.md` §2:
- `outflow = in_amt − Σ{amt : out.prog = SELF}`;
- `value(Q) = Σ{amt : out ∈ Q}`;
- `∧` and `∨` are intersection and union.

A policy is `(⟦φ⟧, L)`, where `L` is the honest set (liveness witnesses).

## 3. The catalog (EXP-019)

All twelve policies are defined in `policies.py`, with honest sets:
- auth, auth_after, multisig;
- expiry;
- single_input;
- sweep_cold, vault;
- conserve;
- spend_limit, rate_limit;
- state_step, attenuate.

## 4. Operational semantics

- A UTXO state `U` is a finite multiset of covenant outputs `(amt, program, data, created)`.
- A step `U —tx→ U′` is allowed iff, for every covenant input `u` of `tx`, the context `c(tx, u)`
  is in `⟦φ_{program(u)}⟧`.
- `U′` replaces the spent inputs by the transaction's outputs, all with `created = height(tx)`.

An execution is a finite sequence of steps with non-decreasing heights. Unbounded executions are
covered through all of their finite prefixes (Lean SPEC §2).

Separation of concerns:
- **Safety** is a predicate on every execution (window sums, conservation).
- **Liveness and availability** say that the honest owner can extend any reachable state with a
  step from `L`. That needs `L ⊆ Acc(Π)` *and* economic assumptions (fees, mempool inclusion:
  `[ECON]`), which are outside the model.
- **Exact policy realization** is `Acc(Π) = ⟦φ⟧`. It is strictly stronger than safety plus
  liveness and rarely needed. EXP-021 shows the two can differ, for example CTV on `sweep_cold`.

## 5. What the language cannot express, and why

- **Historical predicates** (e.g. "at most k spends since creation") have no primitive in any
  modelled family. They are expressible only by carrying the history in `data` (a counter in
  CCV state), which turns them into state transitions.
- **Cross-UTXO predicates** (e.g. a global budget over independently held UTXOs) are not
  single-context policies. Cycle 2 showed they need serialization or a partitioned budget
  (H13 / T7).
- **Calendar-reset budgets** cannot be enforced by lock-only schemes (Lean `C_cal`).
