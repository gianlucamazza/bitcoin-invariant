"""Z3 checks of the rate-budget and attenuation theorems, written independently of src/.

Scope labels (AGENTS.md rule 3):
- T5-step / C6a-step: the *inductive step* of the potential arguments, checked over
  **unbounded non-negative integers** for every fixed arity (inputs, outputs) in 1..MAX_ARITY.
  This is a proof of the step for those arities only (a finite family), not for all arities.
- T2-sound: soundness of the up-set criterion on fixed small posets (unbounded amounts).
- naive-CE: satisfiability search for the fragmentation counterexample.
Run: make verify   (writes formal/z3/results.json)
"""

from __future__ import annotations

import itertools
import json
from pathlib import Path

from z3 import And, If, Int, IntVal, Or, Solver, Sum, sat, unsat

MAX_ARITY = 4


def nonneg(*xs):  # type: ignore[no-untyped-def]
    return And(*[x >= 0 for x in xs])


def rb_step_check(n_in: int, n_out: int, case: str, potential: str) -> bool:
    """Return True iff 'RB constraints AND potential increases beyond allowed' is UNSAT."""
    s = Solver()
    k, E, w, T = Int("k"), Int("E"), Int("w"), Int("Etau")
    A = [Int(f"A{i}") for i in range(n_in)]
    R = [Int(f"R{i}") for i in range(n_in)]
    e = [Int(f"e{i}") for i in range(n_in)]
    Ao = [Int(f"Ao{j}") for j in range(n_out)]
    Ro = [Int(f"Ro{j}") for j in range(n_out)]
    s.add(nonneg(k, E, w, *A, *R, *e, *Ao, *Ro))
    # RB rule
    s.add(And(*[e[i] <= E for i in range(n_in)]))
    Rp = [If(e[i] < E, A[i], R[i]) for i in range(n_in)]
    s.add(Sum(Ao) <= Sum(A))
    s.add(Sum(Ro) + w <= Sum(Rp))
    if potential == "T5":
        # psi_k(u) = R if e==k ; A if e<k ; 0 if e>k ; outputs are stamped e=E
        def psi(a, r, ep):  # type: ignore[no-untyped-def]
            return If(ep == k, r, If(ep < k, a, IntVal(0)))

        before = Sum([psi(A[i], R[i], e[i]) for i in range(n_in)])
        after = Sum([psi(Ao[j], Ro[j], E) for j in range(n_out)])
        s.add({"lt": k > E, "eq": k == E, "gt": k < E}[case])
        counted = w if case == "eq" else IntVal(0)
        s.add(after + counted > before)
    else:  # C6a: Phi = sum R + A*(Etau - e) over txs with claimed E <= Etau
        s.add(E <= T)
        before = Sum([R[i] + A[i] * (T - e[i]) for i in range(n_in)])
        after = Sum([Ro[j] + Ao[j] * (T - E) for j in range(n_out)])
        s.add(after + w > before)
    return s.check() == unsat


def upsets(elems, leq):  # type: ignore[no-untyped-def]
    out = []
    for r in range(len(elems) + 1):
        for c in itertools.combinations(elems, r):
            S = set(c)
            if all(p in S for q in S for p in elems if leq(q, p)):
                out.append(S)
    return out


def t2_sound(name: str, elems, leq) -> bool:  # type: ignore[no-untyped-def]
    """A downward flow exists AND some up-set total increases: must be UNSAT."""
    s = Solver()
    a = {p: Int(f"a_{i}") for i, p in enumerate(elems)}
    b = {q: Int(f"b_{i}") for i, q in enumerate(elems)}
    F = {(p, q): Int(f"F_{i}_{j}") for i, p in enumerate(elems) for j, q in enumerate(elems)}
    s.add(nonneg(*a.values(), *b.values(), *F.values()))
    for (p, q), f in F.items():
        if not leq(q, p):
            s.add(f == 0)
    for p in elems:
        s.add(Sum([F[(p, q)] for q in elems]) <= a[p])
    for q in elems:
        s.add(Sum([F[(p, q)] for p in elems]) == b[q])
    s.add(Or(*[Sum([b[q] for q in U]) > Sum([a[p] for p in U]) for U in upsets(elems, leq) if U]))
    return s.check() == unsat


def naive_counterexample(k_children: int, L: int = 100):  # type: ignore[no-untyped-def]
    """Naive rule: each child may withdraw <= L per epoch. Find aggregate > L in one epoch."""
    s = Solver()
    w = [Int(f"w{j}") for j in range(k_children)]
    s.add(And(*[And(x >= 0, x <= L) for x in w]))
    s.add(Sum(w) > L)
    if s.check() == sat:
        m = s.model()
        return {"k": k_children, "withdrawals": [m[x].as_long() for x in w]}
    return None


def main() -> None:
    results: dict[str, object] = {}
    rb = {}
    for n_in, n_out in itertools.product(range(1, MAX_ARITY + 1), repeat=2):
        for case in ("lt", "eq", "gt"):
            rb[f"T5-step/{n_in}x{n_out}/{case}"] = rb_step_check(n_in, n_out, case, "T5")
        rb[f"C6a-step/{n_in}x{n_out}"] = rb_step_check(n_in, n_out, "", "C6a")
    results["rate_steps_unsat"] = rb
    chain3 = ("none", "mutable", "minting")
    rank = {q: i for i, q in enumerate(chain3)}
    b2 = (frozenset(), frozenset("x"), frozenset("y"), frozenset("xy"))
    results["T2_sound"] = {
        "chain3": t2_sound("chain3", chain3, lambda q, p: rank[q] <= rank[p]),
        "bool2": t2_sound("bool2", b2, lambda q, p: q <= p),
    }
    results["naive_counterexample"] = naive_counterexample(2)
    from temporal import run as run_temporal  # same directory

    tmp = run_temporal()
    results["temporal"] = tmp
    tmp_ok = (
        all(tmp["T8_chain_unsat"].values())  # type: ignore[union-attr]
        and all(tmp["T7_step_unsat"].values())  # type: ignore[union-attr]
        and tmp["T7_growth_unsat"]
        and all(tmp["floor_refines_exact_unsat"].values())  # type: ignore[union-attr]
        and tmp["ceil_counterexample"] is not None
        and tmp["S1_all_dags_le4_unsat"]
        and tmp["T6_compression_refuted_sat"]
    )
    ok = (
        all(rb.values())
        and all(results["T2_sound"].values())
        and results["naive_counterexample"]
        and tmp_ok
    )
    results["all_expected"] = bool(ok)
    results["scope"] = (
        f"Inductive steps proven for arities 1..{MAX_ARITY} (unbounded integers); not a proof "
        "for all arities. T2 soundness on two fixed posets."
    )
    out = Path(__file__).with_name("results.json")
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"all_expected": results["all_expected"], "cycle1_checks": len(rb) + 3}))
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
